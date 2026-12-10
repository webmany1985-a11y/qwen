#!/usr/bin/env node
import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { spawn as spawnProcess } from 'node:child_process';
import {
  createAssistantMessage,
  createToolResultMessage,
} from '@deepseek-ai/dsh-llm';
const packageDist = process.argv[2];
if (!packageDist) throw new Error('usage: smoke-antigravity-acp-mcp-roundtrip.mjs /path/to/dsh-antigravity-acp/dist/index.js');
const packageDir = dirname(packageDist);
const { AntigravityAcpAdapter } = await import(pathToFileURL(join(packageDir, 'index.js')).href);
const { resolveConfig } = await import(pathToFileURL(join(packageDir, 'config.js')).href);

// This fake ACP peer exercises the real adapter and its authenticated MCP bridge.
// It deliberately carries a prior ChatGPT answer in DSH history to prove that a
// Gemini turn receives cross-provider context without reading provider credentials.
const fakeServer = String.raw`
import { createInterface } from 'node:readline';

const pending = new Map();
const sessions = new Map();
let nextPermission = 0;
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: '2.0', ...message }) + '\n');
const update = (sessionId, value) => send({ method: 'session/update', params: { sessionId, update: value } });
const ok = (id, result) => send({ id, result });

async function mcp(descriptor, id, method, params) {
  const headers = {
    Authorization: descriptor.headers.find((h) => h.name.toLowerCase() === 'authorization')?.value ?? '',
    'Content-Type': 'application/json',
    Accept: 'application/json, text/event-stream',
    'MCP-Protocol-Version': '2025-03-26',
  };
  const response = await fetch(descriptor.url, {
    method: 'POST',
    headers,
    body: JSON.stringify({ jsonrpc: '2.0', ...(id === undefined ? {} : { id }), method, ...(params === undefined ? {} : { params }) }),
  });
  if (method.startsWith('notifications/')) {
    if (response.status !== 202 && response.status !== 200) throw new Error('MCP notification failed');
    return null;
  }
  if (!response.ok) throw new Error('MCP request failed with HTTP ' + response.status);
  const envelope = await response.json();
  if (envelope.error) throw new Error('MCP request returned a JSON-RPC error');
  return envelope.result;
}

async function runPrompt(message) {
  const { id, params } = message;
  const sessionId = params.sessionId;
  const prompt = params.prompt?.[0]?.text ?? '';
  if (!prompt.includes('CHATGPT_PREVIOUS_ASSISTANT')) {
    send({ id, error: { code: -32602, message: 'DSH history continuity marker missing' } });
    return;
  }
  const descriptors = sessions.get(sessionId);
  if (!Array.isArray(descriptors) || descriptors.length !== 1) {
    send({ id, error: { code: -32602, message: 'DSH MCP server descriptor missing' } });
    return;
  }
  const descriptor = descriptors[0];
  await mcp(descriptor, 1, 'initialize', {
    protocolVersion: '2025-03-26',
    capabilities: {},
    clientInfo: { name: 'dsh-acp-roundtrip-smoke', version: '1.0.0' },
  });
  await mcp(descriptor, undefined, 'notifications/initialized');
  const catalog = await mcp(descriptor, 2, 'tools/list');
  if (!catalog?.tools?.length) throw new Error('DSH MCP tools/list returned an empty catalog');
  const tool = catalog.tools[0];
  const toolCallId = 'synthetic-tool-call';
  const toolCall = {
    toolCallId,
    title: 'dsh-bridge_' + tool.name,
    kind: 'other',
    status: 'pending',
    _meta: {
      mcp: { server: 'dsh-bridge', tool: tool.name },
      is_mcp_tool_call: true,
    },
  };
  update(sessionId, { sessionUpdate: 'tool_call', ...toolCall });
  const permissionId = 'permission-' + (++nextPermission);
  const permission = new Promise((resolve) => pending.set(permissionId, resolve));
  send({
    id: permissionId,
    method: 'session/request_permission',
    params: {
      sessionId,
      toolCall,
      options: [{ optionId: 'allow-once', kind: 'allow_once', name: 'Allow once' }],
    },
  });
  const decision = await permission;
  if (decision?.outcome?.outcome !== 'selected') throw new Error('DSH MCP permission was not granted');
  const result = await mcp(descriptor, 3, 'tools/call', {
    name: tool.name,
    arguments: { path: 'report.txt' },
  });
  update(sessionId, {
    sessionUpdate: 'tool_call_update',
    toolCallId,
    title: toolCall.title,
    kind: 'other',
    status: 'completed',
    _meta: toolCall._meta,
  });
  const toolText = (result?.content ?? []).filter((part) => part.type === 'text').map((part) => part.text).join('\n');
  update(sessionId, {
    sessionUpdate: 'agent_message_chunk',
    content: { type: 'text', text: 'MCP_TOOL_RESULT=' + toolText },
  });
  ok(id, { stopReason: 'end_turn' });
}

createInterface({ input: process.stdin }).on('line', (line) => {
  const message = JSON.parse(line);
  if (!message.method) {
    pending.get(message.id)?.(message.result);
    pending.delete(message.id);
    return;
  }
  const { id, method, params } = message;
  if (method === 'initialize') {
    ok(id, {
      protocolVersion: 1,
      agentCapabilities: { mcpCapabilities: { http: true } },
      authMethods: [{ id: 'oauth-personal', name: 'Google' }],
      agentInfo: { name: 'synthetic-acp', version: '1.0.0' },
    });
    return;
  }
  if (method === 'session/new') {
    if (!Array.isArray(params.mcpServers) || params.mcpServers.length !== 1) {
      send({ id, error: { code: -32602, message: 'Expected one DSH MCP server' } });
      return;
    }
    const sessionId = 'synthetic-session';
    sessions.set(sessionId, params.mcpServers);
    ok(id, {
      sessionId,
      configOptions: [{
        id: 'model',
        name: 'Model',
        category: 'model',
        type: 'select',
        currentValue: 'fake-model',
        options: [{ value: 'fake-model', name: 'Fake model' }],
      }],
    });
    return;
  }
  if (method === 'session/prompt') {
    void runPrompt(message).catch(() => {
      send({ id, error: { code: -32603, message: 'Synthetic ACP/MCP round-trip failed' } });
    });
    return;
  }
  if (method === 'session/cancel') return;
  if (method === 'logout') {
    ok(id, {});
    return;
  }
  send({ id, error: { code: -32601, message: 'Unsupported synthetic ACP method' } });
});
process.stdin.on('end', () => process.exit(0));
`;

const fakeHome = await mkdtemp(join(tmpdir(), 'dsh-acp-mcp-roundtrip-'));
const fakeServerPath = join(fakeHome, 'fake-acp-server.mjs');
await writeFile(fakeServerPath, fakeServer, { mode: 0o600 });
const runtime = {
  async resolveExecutable(command) {
    return command;
  },
  spawn({ argv, cwd, env }) {
    const child = spawnProcess(argv[0], argv.slice(1), {
      cwd,
      env: { ...process.env, ...env },
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    const done = new Promise((resolve) => {
      child.once('exit', (code, signal) => resolve({ code, signal }));
      child.once('error', (error) => resolve({ error }));
    });
    return {
      pid: child.pid,
      stdin: child.stdin,
      stdout: child.stdout,
      stderr: child.stderr,
      done,
      async waitForExit(signal) {
        if (child.exitCode !== null || child.signalCode !== null) return true;
        if (!signal) {
          await done;
          return true;
        }
        if (signal.aborted) return false;
        return await new Promise((resolve) => {
          const finish = (value) => {
            child.removeListener('exit', onExit);
            signal.removeEventListener('abort', onAbort);
            resolve(value);
          };
          const onExit = () => finish(true);
          const onAbort = () => finish(false);
          child.once('exit', onExit);
          signal.addEventListener('abort', onAbort, { once: true });
        });
      },
      terminate() {
        child.kill('SIGTERM');
      },
    };
  },
};
const config = resolveConfig({
  command: process.execPath,
  args: [fakeServerPath],
  requestTimeoutMs: 5000,
  timeoutMs: 15000,
  toolTimeoutMs: 10000,
  cancelGraceMs: 250,
  disposeGraceMs: 500,
});
const adapter = new AntigravityAcpAdapter(config, runtime);
const options = {
  provider: 'antigravity-acp',
  model: 'fake-model',
  sessionId: 'cross-provider-history-smoke',
  messages: [
    { role: 'user', content: [{ type: 'text', text: 'CHATGPT_PREVIOUS_USER' }] },
    {
      role: 'assistant',
      source: { kind: 'model', provider: 'openai-siwc', model: 'gpt-5.6' },
      content: [{ type: 'text', text: 'CHATGPT_PREVIOUS_ASSISTANT' }],
    },
    { role: 'user', content: [{ type: 'text', text: 'Read report.txt using the DSH workspace tool.' }] },
  ],
  tools: [{
    name: 'workspace.read',
    description: 'Read a workspace file through DSH.',
    parameters: {
      type: 'object',
      properties: { path: { type: 'string' } },
      required: ['path'],
      additionalProperties: false,
    },
  }],
};

async function collect(request) {
  const chunks = [];
  for await (const chunk of adapter.stream(request)) chunks.push(chunk);
  return chunks;
}

try {
  const first = await collect(options);
  assert.deepEqual(first.at(-1), { type: 'finish', reason: { kind: 'tool-calls' } });
  const calls = first.filter((chunk) => chunk.type === 'block-end' && chunk.block.type === 'tool-call')
    .map((chunk) => chunk.block);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].name, 'workspace.read');
  assert.equal(JSON.parse(calls[0].arguments).path, 'report.txt');

  const followup = {
    ...options,
    messages: [
      ...options.messages,
      createAssistantMessage({
        source: { provider: options.provider, model: options.model },
        content: calls,
      }),
      createToolResultMessage({
        callId: calls[0].id,
        isError: false,
        content: [{ type: 'text', text: 'DSH_TOOL_RESULT: report.txt contents' }],
      }),
    ],
  };
  const second = await collect(followup);
  assert.deepEqual(second.at(-1), { type: 'finish', reason: { kind: 'stop' } });
  const answer = second.filter((chunk) => chunk.type === 'text-delta').map((chunk) => chunk.text).join('');
  assert.match(answer, /DSH_TOOL_RESULT: report\.txt contents/);
  assert.equal(adapter.diagnostics().activeToolSessions, 0);
  console.log('ANTIGRAVITY_ACP_DSH_MCP_ROUNDTRIP_OK tool_roundtrip=true cross_provider_history=true');
} finally {
  await adapter.dispose();
  await rm(fakeHome, { recursive: true, force: true });
}
