#!/usr/bin/env node
import { pathToFileURL } from 'node:url';

const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-mcp-bridge.mjs /path/to/dsh-antigravity-acp/dist/mcp/bridge.js');

const { DshMcpBridge } = await import(pathToFileURL(entry).href);
const seen = [];
const bridge = new DshMcpBridge([
  {
    name: 'echo',
    description: 'Return the supplied text.',
    parameters: {
      type: 'object',
      properties: { text: { type: 'string' } },
      required: ['text'],
      additionalProperties: false,
    },
  },
], async (call) => {
  seen.push(call);
  const args = JSON.parse(call.arguments);
  return { isError: false, content: [{ type: 'text', text: 'echo:' + args.text }] };
});

if (!bridge.owns({ name: bridge.tools[0].mcpName })) {
  throw new Error('bridge did not recognize the exact hashed DSH MCP name when ACP omits optional metadata');
}
if (!bridge.owns({ title: bridge.tools[0].mcpName })) {
  throw new Error('bridge did not recognize the exact hashed DSH MCP title when ACP omits optional metadata');
}
if (!bridge.owns({ _meta: { mcp: { server: 'dsh-bridge', tool: bridge.tools[0].mcpName } } })) {
  throw new Error('bridge did not recognize its explicit MCP origin metadata');
}
if (bridge.owns({ name: 'read_file' }) || bridge.owns({ title: 'read_file' })) {
  throw new Error('bridge accepted an unrelated native tool name');
}
if (bridge.owns({ _meta: { mcp: { server: 'untrusted-server', tool: bridge.tools[0].mcpName } } })) {
  throw new Error('bridge accepted an MCP tool from an untrusted server');
}
if (bridge.owns({ _meta: { mcp: { server: 'dsh-bridge', tool: 'read_file' } } })) {
  throw new Error('bridge accepted an unknown DSH tool name');
}

try {
  const descriptor = await bridge.start();
  const authorization = descriptor.headers.find((header) => header.name.toLowerCase() === 'authorization')?.value;
  if (!authorization || descriptor.type !== 'http') throw new Error('bridge did not return an authenticated HTTP descriptor');
  const headers = {
    Authorization: authorization,
    'Content-Type': 'application/json',
    Accept: 'application/json, text/event-stream',
    'MCP-Protocol-Version': '2025-03-26',
  };
  const send = async (id, method, params) => {
    const response = await fetch(descriptor.url, {
      method: 'POST',
      headers,
      body: JSON.stringify({ jsonrpc: '2.0', id, method, ...(params === undefined ? {} : { params }) }),
    });
    if (method.startsWith('notifications/')) {
      if (response.status !== 202 && response.status !== 200) throw new Error(method + ' returned HTTP ' + response.status);
      return null;
    }
    if (!response.ok) throw new Error(method + ' returned HTTP ' + response.status);
    const result = await response.json();
    if (result.error) throw new Error(method + ' returned MCP error ' + result.error.message);
    return result.result;
  };

  const initialized = await send(1, 'initialize', {
    protocolVersion: '2025-03-26',
    capabilities: {},
    clientInfo: { name: 'dsh-bridge-smoke', version: '1.0.0' },
  });
  if (initialized?.serverInfo?.name !== 'dsh-bridge') throw new Error('MCP initialize did not identify dsh-bridge');
  await send(undefined, 'notifications/initialized');
  const catalog = await send(2, 'tools/list');
  if (!catalog?.tools?.some((tool) => tool.name === bridge.tools[0].mcpName)) throw new Error('MCP tools/list omitted the DSH echo tool');
  const called = await send(3, 'tools/call', { name: bridge.tools[0].mcpName, arguments: { text: 'hello' } });
  if (called?.content?.[0]?.text !== 'echo:hello' || seen.length !== 1 || seen[0].name !== 'echo') {
    throw new Error('MCP tools/call did not round-trip to the DSH tool callback');
  }
  console.log('ANTIGRAVITY_DSH_MCP_BRIDGE_OK transport=http auth=loopback tool_roundtrip=true');
} finally {
  await bridge.close();
}
