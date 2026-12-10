#!/usr/bin/env node
import { pathToFileURL } from 'node:url';
const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-reasoning.mjs /path/to/dist/acp/client.js');
const { AcpClient } = await import(pathToFileURL(entry).href);
const requests = [];
const client = new AcpClient({ requestTimeoutMs: 100 }, { spawn() { throw new Error('unexpected ACP process spawn'); } });
client.connection = {
  signal: new AbortController().signal,
  agent: { async request(method, params) { requests.push({ method, params }); return { configOptions: [] }; } },
};
const options = [{
  id: 'thinking_level', category: 'thought_level', type: 'select', currentValue: 'high',
  options: [{ value: 'low', name: 'Low' }, { value: 'high', name: 'High' }, { value: 'xhigh', name: 'Extra high' }],
}];
await client.selectThinkingLevel('session-low', options, 'low');
await client.selectThinkingLevel('session-max', options, 'max');
await client.selectThinkingLevel('session-off', options, 'off');
if (requests.length !== 2) throw new Error('unexpected reasoning effort request count');
if (requests[0].params.sessionId !== 'session-low' || requests[0].params.value !== 'low') throw new Error('low effort not forwarded');
if (requests[1].params.sessionId !== 'session-max' || requests[1].params.value !== 'xhigh') throw new Error('max effort not mapped to xhigh');
if (requests.some((request) => request.params.configId !== 'thinking_level')) throw new Error('wrong ACP thinking config option');
console.log('ANTIGRAVITY_REASONING_EFFORT_FORWARDING_OK');
