#!/usr/bin/env node
import { pathToFileURL } from 'node:url';
const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-acp-cancel.mjs /path/to/dist/acp/client.js');
const { AcpClient } = await import(pathToFileURL(entry).href);
function makeClient(failCancel) {
  const events = [];
  let closed = false;
  const client = new AcpClient({ cancelGraceMs: 100, disposeGraceMs: 100 },
    { spawn() { throw new Error('unexpected ACP process spawn'); } },
    (message) => events.push(String(message)));
  client.connection = {
    signal: new AbortController().signal,
    agent: { async notify() { if (failCancel) { const error = new Error('private cancellation detail'); error.code = 'ECONNRESET'; throw error; } } },
    close() { closed = true; },
  };
  return { client, events, isClosed: () => closed };
}
const clean = makeClient(false);
await clean.client.cancelAndReset('session-clean');
if (clean.client.diagnostics().cancelFailure !== null || !clean.isClosed()) throw new Error('successful cancellation misclassified or not reset');
if (clean.events.some((event) => event.includes('ACP_CANCEL_FAILED'))) throw new Error('successful cancellation emitted false failure');
const failed = makeClient(true);
await failed.client.cancelAndReset('session-failed');
const snapshot = failed.client.diagnostics();
if (snapshot.cancelFailure !== 'ACP_CANCEL_FAILED' || !failed.isClosed()) throw new Error('failed cancellation not diagnosed and reset');
if (!failed.events.some((event) => event.includes('cancel_failed code=ACP_CANCEL_FAILED reason=ACP_DISCONNECTED'))) throw new Error('missing precise safe cancellation diagnostic');
if (failed.events.some((event) => event.includes('private cancellation detail'))) throw new Error('cancellation diagnostics leaked exception text');
console.log('ANTIGRAVITY_ACP_CANCEL_DIAGNOSTICS_OK');
