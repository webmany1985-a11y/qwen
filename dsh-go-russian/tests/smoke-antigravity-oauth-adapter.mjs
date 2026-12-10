#!/usr/bin/env node
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-oauth-adapter.mjs /path/to/oauth-adapter.js');
const { AntigravityOAuthAdapter } = await import(pathToFileURL(entry).href);

const config = {
  provider: 'antigravity-oauth',
  defaultModel: 'gemini-4-neon',
  contextWindow: 110000,
  contextWindows: {},
  maxPromptBytes: 180000,
  toolPolicy: 'bridge',
  ignoreUnsupportedOptions: false,
};
const token = { accessToken: 'fixture-access-token', refreshToken: 'fixture-refresh-token', expiresAt: Date.now() + 3600000 };
const project = { projectId: 'fixture-project', currentTierId: 'fixture-plus', paidTierId: 'fixture-plus' };
const modelResponse = {
  models: {
    'gemini-4-neon': { displayName: 'Gemini 4 Neon', modelName: 'gemini-4-neon' },
  },
};
const makeOptions = (extra = {}) => ({
  model: 'gemini-4-neon',
  system: 'Follow the supplied DSH system instructions.',
  messages: [{
    id: 'conversation-1',
    role: 'user',
    content: [{ type: 'text', text: 'Say hello.' }],
  }],
  tools: [{
    name: 'test/tool',
    description: 'A test tool',
    parameters: { type: 'object', properties: { value: { type: 'integer' } }, required: ['value'] },
  }],
  temperature: 0.2,
  maxTokens: 512,
  ...extra,
});

let fetchCalls = 0;
let lastRequest;
const adapter = new AntigravityOAuthAdapter(config, () => {}, {
  getAccessToken: async () => token,
  loadProject: async () => project,
  fetchModels: async () => modelResponse,
  fetchStream: async (url, init) => {
    fetchCalls++;
    lastRequest = { url, init, body: JSON.parse(init.body) };
    const event = {
      response: {
        candidates: [{
          content: { role: 'model', parts: [{ text: 'Hello from direct OAuth.' }] },
          finishReason: 'STOP',
        }],
        usageMetadata: { promptTokenCount: 12, candidatesTokenCount: 5, totalTokenCount: 17 },
      },
    };
    return new Response('data: ' + JSON.stringify(event) + '\n\n', {
      status: 200,
      headers: { 'Content-Type': 'text/event-stream' },
    });
  },
});

try {
  const models = await adapter.listModels('antigravity-oauth');
  assert.equal(models[0].id, 'server-default');
  assert.ok(models.some((item) => item.id === 'gemini-4-neon'));
  assert.equal(adapter.diagnostics().paidTierId, 'fixture-plus');
  assert.equal(adapter.diagnostics().authSource, 'antigravity-oauth-token-file');

  const resolved = await adapter.resolveModel('antigravity-oauth', 'server-default');
  assert.equal(resolved.id, 'server-default');
  assert.equal(resolved.context.contextWindow, 110000);

  const chunks = [];
  for await (const chunk of adapter.stream(makeOptions())) chunks.push(chunk);
  assert.equal(fetchCalls, 1);
  assert.equal(lastRequest.url.includes('v1internal:streamGenerateContent?alt=sse'), true);
  assert.equal(lastRequest.init.headers.Authorization, 'Bearer fixture-access-token');
  assert.equal(lastRequest.body.project, 'fixture-project');
  assert.equal(lastRequest.body.model, 'gemini-4-neon');
  assert.equal(lastRequest.body.requestType, 'agent');
  assert.equal(lastRequest.body.request.tools[0].functionDeclarations[0].name, 'test_tool');
  assert.equal(lastRequest.body.request.tools[0].functionDeclarations[0].parameters.type, 'OBJECT');
  assert.equal(lastRequest.body.request.tools[0].functionDeclarations[0].parameters.properties.value.type, 'INTEGER');
  assert.ok(chunks.some((chunk) => chunk.type === 'text-delta' && chunk.text === 'Hello from direct OAuth.'));
  assert.ok(chunks.some((chunk) => chunk.type === 'usage' && chunk.usage.totalTokens === 17));
  assert.equal(chunks.at(-1).reason.kind, 'stop');

  const toolAdapter = new AntigravityOAuthAdapter(config, () => {}, {
    getAccessToken: async () => token,
    loadProject: async () => project,
    fetchModels: async () => modelResponse,
    fetchStream: async () => {
      const event = {
        response: {
          candidates: [{
            content: { role: 'model', parts: [{ functionCall: { name: 'test_tool', args: { value: 7 } } }] },
            finishReason: 'OTHER',
          }],
        },
      };
      return new Response('data: ' + JSON.stringify(event) + '\n\n', {
        status: 200,
        headers: { 'Content-Type': 'text/event-stream' },
      });
    },
  });
  const toolChunks = [];
  for await (const chunk of toolAdapter.stream(makeOptions())) toolChunks.push(chunk);
  const toolDelta = toolChunks.find((chunk) => chunk.type === 'tool-call-delta');
  assert.equal(toolDelta.name, 'test/tool');
  assert.equal(toolDelta.argumentsDelta, '{"value":7}');
  assert.equal(toolChunks.at(-1).reason.kind, 'tool-calls');
  await toolAdapter.dispose();

  const deniedAdapter = new AntigravityOAuthAdapter(config, () => {}, {
    getAccessToken: async () => token,
    loadProject: async () => project,
    fetchModels: async () => modelResponse,
    fetchStream: async () => new Response(JSON.stringify({
      error: { status: 'PERMISSION_DENIED', message: 'Your location is not eligible for this service at this time.' },
    }), { status: 403, headers: { 'Content-Type': 'application/json' } }),
  });
  await assert.rejects(
    async () => {
      for await (const _chunk of deniedAdapter.stream(makeOptions())) {}
    },
    (error) => error?.code === 'REGION_NOT_SUPPORTED',
  );
  await deniedAdapter.dispose();
  console.log('ANTIGRAVITY_DIRECT_OAUTH_ADAPTER_OK');
} finally {
  await adapter.dispose();
}
