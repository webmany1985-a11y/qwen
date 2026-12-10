import { randomUUID } from 'node:crypto';
import { LlmAdapter, LlmError, ReasoningEffortId } from '@deepseek-ai/dsh-llm';
import {
  ANTIGRAVITY_ENDPOINT_DAILY,
  AgyRequestSessionStore,
  buildAgyAgentRequestMetadata,
  buildAntigravityHarnessBootstrapHeaders,
  buildAntigravityHarnessUserAgent,
  fetchAvailableModels,
  fetchWithAgyCliTransport,
  orderAgyRequestPayloadInPlace,
} from '@cortexkit/antigravity-auth-core';
import { planPrompt } from './prompt.js';
import { getAntigravityAccessToken } from './oauth-token-store.js';

const PROVIDER = 'antigravity-oauth';
const UA = buildAntigravityHarnessUserAgent('1.5.27', 'linux', 'arm64', 'consumer');
const MODEL_CACHE_MS = 5 * 60_000;
const PROJECT_CACHE_MS = 30 * 60_000;
const REASONING_META = {
  efforts: [
    { id: ReasoningEffortId('off'), name: 'Off' },
    { id: ReasoningEffortId('low'), name: 'Low' },
    { id: ReasoningEffortId('medium'), name: 'Medium' },
    { id: ReasoningEffortId('high'), name: 'High' },
    { id: ReasoningEffortId('max'), name: 'Max' },
  ],
};

function safeError(status, payload = {}) {
  const message = typeof payload?.error?.message === 'string' ? payload.error.message : '';
  const upstream = typeof payload?.error?.status === 'string' ? payload.error.status : '';
  const location = /location.{0,50}(not eligible|not supported)|region.{0,50}(not eligible|not supported)/i.test(message);
  const code = status === 401 ? 'AUTHENTICATION_ERROR'
    : status === 429 ? 'RATE_LIMIT'
    : status === 403 && location ? 'REGION_NOT_SUPPORTED'
    : status === 403 ? 'PERMISSION_DENIED'
    : status === 404 ? 'MODEL_NOT_FOUND'
    : 'ANTIGRAVITY_API_ERROR';
  return new LlmError(
    status === 403 && location
      ? 'Google rejected this OAuth request for regional eligibility.'
      : `Google Gemini request failed (HTTP ${status}${upstream ? ' ' + upstream : ''}).`,
    code,
    { status },
  );
}

function projectIdOf(payload) {
  const value = payload?.cloudaicompanionProject;
  if (typeof value === 'string' && value.trim()) return value.trim();
  if (typeof value?.id === 'string' && value.id.trim()) return value.id.trim();
  return undefined;
}

function paidTierIdOf(payload) {
  const value = payload?.paidTier;
  if (typeof value === 'string') return value;
  return typeof value?.id === 'string' ? value.id : undefined;
}

function currentTierIdOf(payload) {
  return typeof payload?.currentTier?.id === 'string' ? payload.currentTier.id : undefined;
}

function safeSchema(value) {
  if (Array.isArray(value)) return value.map(safeSchema);
  if (!value || typeof value !== 'object') return value;
  const out = {};
  for (const [key, child] of Object.entries(value)) {
    if (['$schema', '$id', '$ref', '$defs', 'definitions', 'default', 'examples', 'title'].includes(key)) continue;
    if (key === 'const') {
      out.enum = [child];
      continue;
    }
    if (key === 'anyOf') out.any_of = safeSchema(child);
    else if (key === 'allOf') out.all_of = safeSchema(child);
    else if (key === 'oneOf') out.one_of = safeSchema(child);
    else out[key] = safeSchema(child);
  }
  return out;
}

function functionDeclarations(tools = []) {
  const used = new Set();
  const names = new Map();
  const declarations = [];
  for (const [index, tool] of tools.entries()) {
    const original = String(tool?.name ?? `dsh_tool_${index}`);
    let name = original.replace(/[^A-Za-z0-9_.:-]/g, '_').replace(/^[^A-Za-z_]/, '_').slice(0, 64);
    if (!name) name = `dsh_tool_${index}`;
    const base = name;
    let suffix = 2;
    while (used.has(name)) {
      const tail = `_${suffix++}`;
      name = base.slice(0, 64 - tail.length) + tail;
    }
    used.add(name);
    names.set(name, original);
    const schema = tool?.parameters ?? tool?.inputSchema ?? tool?.schema ?? { type: 'object', properties: {} };
    declarations.push({
      name,
      ...(typeof tool?.description === 'string' && tool.description ? { description: tool.description } : {}),
      parameters: safeSchema(schema),
    });
  }
  return { declarations, names };
}

function directPrompt(options, config) {
  let prompt = planPrompt({
    ...options,
    system: undefined,
    temperature: undefined,
    maxTokens: undefined,
    stop: undefined,
  }, config).prompt;
  prompt = prompt.replace(
    'Use only tools supplied by the dsh-bridge MCP server. These are the real DeepSeek Harness tools, including file and terminal tools. Call them using their MCP names and schemas.',
    'Use only the supplied DSH function tools. These are the real DeepSeek Harness tools. Call them using their exact names and JSON schemas.',
  );
  prompt = prompt.replace(
    'Never use built-in Antigravity tools, slash commands, skills, file access, terminals, or network tools outside dsh-bridge. Do not use a native tool to find MCP tools; the MCP catalog is already supplied.',
    'Do not use any other native tools, slash commands, skills, file access, terminals, or network tools. Only the DSH function tools supplied with this request are available.',
  );
  return prompt;
}

function parseArguments(value) {
  if (value && typeof value === 'object' && !Array.isArray(value)) return value;
  if (typeof value === 'string') {
    try {
      const parsed = JSON.parse(value);
      if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) return parsed;
    } catch {}
  }
  return {};
}

async function* sseEvents(response, signal) {
  if (!response.body) throw new LlmError('Google returned an empty streaming response.', 'EMPTY_RESPONSE');
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  try {
    while (true) {
      signal?.throwIfAborted();
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split(/\r?\n\r?\n/);
      buffer = frames.pop() ?? '';
      for (const frame of frames) {
        const data = frame.split(/\r?\n/)
          .filter((line) => line.startsWith('data:'))
          .map((line) => line.slice(5).trimStart())
          .join('\n');
        if (!data || data === '[DONE]') continue;
        try { yield JSON.parse(data); } catch {}
      }
    }
    buffer += decoder.decode();
    if (buffer.trim()) {
      const data = buffer.split(/\r?\n/)
        .filter((line) => line.startsWith('data:'))
        .map((line) => line.slice(5).trimStart())
        .join('\n');
      if (data && data !== '[DONE]') {
        try { yield JSON.parse(data); } catch {}
      }
    }
  } finally {
    try { await reader.cancel(); } catch {}
  }
}

function finishKind(reason, hasToolCalls) {
  if (hasToolCalls) return { kind: 'tool-calls' };
  if (reason === 'MAX_TOKENS') return { kind: 'length' };
  return { kind: 'stop' };
}

export class AntigravityOAuthAdapter extends LlmAdapter {
  constructor(config, warn = () => {}, deps = {}) {
    super();
    this.config = config;
    this.warn = warn;
    this.deps = deps;
    this.lifetime = new AbortController();
    this.tail = Promise.resolve();
    this.disposed = false;
    this.connected = false;
    this.project = undefined;
    this.projectExpiresAt = 0;
    this.catalog = [];
    this.catalogExpiresAt = 0;
    this.entitlement = {};
    this.sessionStore = new AgyRequestSessionStore();
    this.generations = 0;
  }

  providerInfo(provider) {
    return { id: provider, name: 'Google Gemini (OAuth token)', description: 'Direct Google account OAuth integration using the saved Antigravity session.' };
  }

  async acquire(signal) {
    if (this.disposed) throw new LlmError('Gemini OAuth adapter has been disposed.', 'ADAPTER_DISPOSED');
    signal?.throwIfAborted();
    const previous = this.tail;
    let release;
    this.tail = new Promise((resolve) => { release = resolve; });
    try {
      await Promise.race([
        previous,
        new Promise((_, reject) => {
          if (!signal) return;
          const abort = () => reject(new DOMException('The operation was aborted', 'AbortError'));
          signal.addEventListener('abort', abort, { once: true });
          if (signal.aborted) abort();
        }),
      ]);
      if (this.disposed) throw new LlmError('Gemini OAuth adapter has been disposed.', 'ADAPTER_DISPOSED');
      return release;
    } catch (error) {
      void previous.then(release);
      throw error;
    }
  }

  async accessToken(signal) {
    if (this.deps.getAccessToken) return this.deps.getAccessToken({ signal });
    return getAntigravityAccessToken({ signal });
  }

  async loadProject(accessToken, signal) {
    if (this.deps.loadProject) {
      const project = await this.deps.loadProject(accessToken, signal);
      this.project = project;
      this.projectExpiresAt = Date.now() + PROJECT_CACHE_MS;
      this.entitlement = {
        currentTierId: project?.currentTierId,
        paidTierId: project?.paidTierId,
      };
      this.connected = true;
      return project;
    }
    if (this.project && Date.now() < this.projectExpiresAt) return this.project;
    const headers = buildAntigravityHarnessBootstrapHeaders(accessToken);
    headers['User-Agent'] = UA;
    const response = await fetchWithAgyCliTransport(
      `${ANTIGRAVITY_ENDPOINT_DAILY}/v1internal:loadCodeAssist`,
      {
        method: 'POST',
        headers,
        body: JSON.stringify({ metadata: { ideType: 'ANTIGRAVITY' } }),
        signal,
      },
      { timeoutMs: 15_000, signal },
    );
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw safeError(response.status, payload);
    const projectId = projectIdOf(payload);
    if (!projectId) throw new LlmError('Google did not return a managed project for this OAuth account.', 'PROJECT_NOT_FOUND');
    this.entitlement = {
      currentTierId: currentTierIdOf(payload),
      paidTierId: paidTierIdOf(payload),
    };
    this.project = { projectId };
    this.projectExpiresAt = Date.now() + PROJECT_CACHE_MS;
    this.connected = true;
    return this.project;
  }

  async loadModels(accessToken, projectId, signal) {
    if (this.deps.fetchModels) return this.deps.fetchModels(accessToken, projectId, signal);
    return fetchAvailableModels({
      accessToken,
      projectId,
      endpoints: [ANTIGRAVITY_ENDPOINT_DAILY],
      timeoutMs: 15_000,
      userAgent: UA,
      fetchVia: (url, init, extra) => fetchWithAgyCliTransport(url, init, { ...extra, signal: signal ?? extra?.signal }),
    });
  }

  async refreshCatalog(signal) {
    if (this.catalog.length && Date.now() < this.catalogExpiresAt) return this.catalog;
    const access = await this.accessToken(signal);
    const project = await this.loadProject(access.accessToken, signal);
    const response = await this.loadModels(access.accessToken, project.projectId, signal);
    const models = response?.models && typeof response.models === 'object' ? response.models : {};
    const entries = Object.entries(models).map(([id, entry]) => ({
      id,
      name: entry?.displayName || entry?.modelName || id,
      description: 'Google account OAuth session',
    }));
    if (!entries.length) throw new LlmError('Google returned no available Gemini models for this OAuth account.', 'MODEL_CATALOG_EMPTY');
    this.catalog = entries;
    this.catalogExpiresAt = Date.now() + MODEL_CACHE_MS;
    this.connected = true;
    return this.catalog;
  }

  async listModels(provider) {
    const release = await this.acquire(this.lifetime.signal);
    try {
      const catalog = await this.refreshCatalog(this.lifetime.signal);
      return [
        {
          id: 'server-default',
          name: 'Gemini — Server default',
          description: 'Uses the first model currently available to this Google account.',
          provider,
          inputModalities: ['text'],
          reasoning: REASONING_META,
        },
        ...catalog.map((model) => ({
          ...model,
          provider,
          inputModalities: ['text'],
          reasoning: REASONING_META,
        })),
      ];
    } finally {
      release();
    }
  }

  async resolveModel(provider, model, signal) {
    signal?.throwIfAborted();
    const requested = typeof model === 'string' ? model : model?.id;
    const configured = this.config.defaultModel;
    const target = requested === 'server-default'
      ? (this.catalog.some((item) => item.id === configured) ? configured : this.catalog[0]?.id || configured)
      : requested;
    const entry = this.catalog.find((item) => item.id === target);
    return {
      provider,
      id: requested || model,
      name: requested === 'server-default' ? 'Gemini — Server default' : (entry?.name || target || model),
      inputModalities: ['text'],
      context: {
        contextWindow: this.config.contextWindows?.[target] ?? this.config.contextWindow ?? 110000,
      },
      reasoning: REASONING_META,
    };
  }

  diagnostics() {
    return {
      connected: this.connected,
      generations: this.generations,
      modelCount: this.catalog.length,
      currentTierId: this.entitlement.currentTierId,
      paidTierId: this.entitlement.paidTierId,
      authSource: 'antigravity-oauth-token-file',
    };
  }

  async *stream(options) {
    const signal = options.signal
      ? AbortSignal.any([options.signal, this.lifetime.signal])
      : this.lifetime.signal;
    const release = await this.acquire(signal);
    try {
      const prompt = directPrompt(options, this.config);
      const access = await this.accessToken(signal);
      const project = await this.loadProject(access.accessToken, signal);
      if (!this.catalog.length && !this.deps.fetchModels) await this.refreshCatalog(signal);
      const selectedModel = typeof options.model === 'string' ? options.model : options.model?.id;
      const configured = this.config.defaultModel;
      const model = selectedModel && selectedModel !== 'server-default'
        ? selectedModel
        : (this.catalog.some((item) => item.id === configured) ? configured : this.catalog[0]?.id || configured);
      if (!model) throw new LlmError('Select a Gemini model before sending a message.', 'MODEL_REQUIRED');

      const requestPayload = {
        contents: [{ role: 'user', parts: [{ text: prompt }] }],
        generationConfig: {
          maxOutputTokens: Number.isSafeInteger(options.maxTokens ?? options.maxOutputTokens) &&
            (options.maxTokens ?? options.maxOutputTokens) > 0
            ? (options.maxTokens ?? options.maxOutputTokens)
            : 8192,
          ...(typeof options.temperature === 'number' ? { temperature: options.temperature } : {}),
          ...(typeof options.topP === 'number' ? { topP: options.topP } : {}),
          ...(Array.isArray(options.stop) && options.stop.length ? { stopSequences: options.stop } : {}),
        },
      };
      if (typeof options.system === 'string' && options.system.trim()) {
        requestPayload.systemInstruction = { parts: [{ text: options.system }] };
      }
      const { declarations, names } = functionDeclarations(options.tools ?? []);
      if (declarations.length) requestPayload.tools = [{ functionDeclarations: declarations }];

      const firstMessageId = options.messages?.[0]?.id;
      const conversationKey = typeof firstMessageId === 'string' && firstMessageId
        ? firstMessageId
        : 'dsh-default-conversation';
      const scope = this.sessionStore.beginRequest(conversationKey);
      const metadata = buildAgyAgentRequestMetadata(scope.session, requestPayload, model, scope.timestamp);
      requestPayload.sessionId = metadata.sessionId;
      requestPayload.labels = metadata.labels;
      orderAgyRequestPayloadInPlace(requestPayload);

      const body = JSON.stringify({
        project: project.projectId,
        requestId: metadata.requestId,
        request: requestPayload,
        model,
        userAgent: 'antigravity',
        requestType: 'agent',
      });
      const url = `${ANTIGRAVITY_ENDPOINT_DAILY}/v1internal:streamGenerateContent?alt=sse`;
      const response = this.deps.fetchStream
        ? await this.deps.fetchStream(url, {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${access.accessToken}`,
              'Content-Type': 'application/json',
              'User-Agent': UA,
              'Accept-Encoding': 'gzip',
            },
            body,
            signal,
          }, { timeoutMs: 30_000, idleTimeoutMs: 180_000, signal })
        : await fetchWithAgyCliTransport(url, {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${access.accessToken}`,
              'Content-Type': 'application/json',
              'User-Agent': UA,
              'Accept-Encoding': 'gzip',
            },
            body,
            signal,
          }, { timeoutMs: 30_000, idleTimeoutMs: 180_000, signal });

      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        throw safeError(response.status, payload);
      }

      let textIndex;
      let reasoningIndex;
      let text = '';
      let reasoning = '';
      let hasToolCalls = false;
      let finishReason = '';
      let usage;
      let nextIndex = 0;
      for await (const event of sseEvents(response, signal)) {
        const result = event?.response ?? event;
        const candidate = result?.candidates?.[0];
        const parts = candidate?.content?.parts ?? [];
        for (const part of parts) {
          if (part?.functionCall) {
            const call = part.functionCall;
            const id = typeof call.id === 'string' && call.id ? call.id : `call_${randomUUID()}`;
            const apiName = typeof call.name === 'string' ? call.name : '';
            const name = names.get(apiName) ?? apiName;
            const args = JSON.stringify(parseArguments(call.args));
            const index = nextIndex++;
            yield { type: 'block-start', index, blockType: 'tool-call' };
            yield { type: 'tool-call-delta', index, id, name, argumentsDelta: args };
            yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: args } };
            hasToolCalls = true;
            continue;
          }
          if (typeof part?.text === 'string' && part.text) {
            const isReasoning = part.thought === true || typeof part.thoughtSignature === 'string';
            if (isReasoning) {
              if (reasoningIndex === undefined) {
                reasoningIndex = nextIndex++;
                yield { type: 'block-start', index: reasoningIndex, blockType: 'reasoning' };
              }
              reasoning += part.text;
              yield { type: 'reasoning-delta', index: reasoningIndex, text: part.text };
            } else {
              if (textIndex === undefined) {
                textIndex = nextIndex++;
                yield { type: 'block-start', index: textIndex, blockType: 'text' };
              }
              text += part.text;
              yield { type: 'text-delta', index: textIndex, text: part.text };
            }
          }
        }
        if (result?.usageMetadata) usage = result.usageMetadata;
        if (typeof candidate?.finishReason === 'string') finishReason = candidate.finishReason;
      }

      if (textIndex !== undefined) yield { type: 'block-end', index: textIndex, block: { type: 'text', text } };
      if (reasoningIndex !== undefined) yield { type: 'block-end', index: reasoningIndex, block: { type: 'reasoning', text: reasoning } };
      if (usage) {
        const inputTokens = Number.isSafeInteger(usage.promptTokenCount) ? usage.promptTokenCount : undefined;
        const outputTokens = Number.isSafeInteger(usage.candidatesTokenCount) ? usage.candidatesTokenCount : undefined;
        const totalTokens = Number.isSafeInteger(usage.totalTokenCount) ? usage.totalTokenCount : undefined;
        const reasoningTokens = Number.isSafeInteger(usage.thoughtsTokenCount) ? usage.thoughtsTokenCount : undefined;
        yield {
          type: 'usage',
          usage: {
            ...(inputTokens === undefined ? {} : { inputTokens }),
            ...(outputTokens === undefined ? {} : { outputTokens }),
            ...(totalTokens === undefined ? {} : { totalTokens }),
            ...(reasoningTokens === undefined ? {} : { reasoningTokens }),
          },
        };
      }
      if (textIndex === undefined && reasoningIndex === undefined && !hasToolCalls) {
        throw new LlmError('Google completed the stream without assistant content.', 'EMPTY_RESPONSE');
      }
      this.generations++;
      yield { type: 'finish', reason: finishKind(finishReason, hasToolCalls) };
    } catch (error) {
      if (signal.aborted) throw new LlmError('Gemini request was cancelled.', 'CANCELLED');
      if (error instanceof LlmError) throw error;
      throw new LlmError('Direct Gemini OAuth request failed.', 'ANTIGRAVITY_OAUTH_ERROR');
    } finally {
      release();
    }
  }

  async dispose() {
    this.disposed = true;
    this.lifetime.abort();
  }
}
