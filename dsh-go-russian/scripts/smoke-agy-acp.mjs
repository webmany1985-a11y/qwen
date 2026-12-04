import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const binary = process.argv[2];
if (!binary) throw new Error('usage: node smoke-agy-acp.mjs /path/to/agy');

const home = await mkdtemp(join(tmpdir(), 'dsh-agy-acp-smoke-'));
const child = spawn(binary, ['acp'], {
  cwd: home,
  env: {
    ...process.env,
    HOME: home,
    XDG_CONFIG_HOME: join(home, '.config'),
    XDG_DATA_HOME: join(home, '.local', 'share'),
    XDG_CACHE_HOME: join(home, '.cache'),
    AGY_CLI_DISABLE_AUTO_UPDATE: '1',
    BROWSER: '/bin/true',
    TERM: 'dumb',
    NO_COLOR: '1',
  },
  stdio: ['pipe', 'pipe', 'pipe'],
});
let buffer = '';
let responseSeen = false;
let resolveResponse;
let rejectResponse;
const responsePromise = new Promise((resolve, reject) => {
  resolveResponse = resolve;
  rejectResponse = reject;
});
child.stdout.setEncoding('utf8');
child.stdout.on('data', (chunk) => {
  buffer += chunk;
  for (;;) {
    const newline = buffer.indexOf('\n');
    if (newline < 0) break;
    const line = buffer.slice(0, newline).trim();
    buffer = buffer.slice(newline + 1);
    if (!line) continue;
    let message;
    try {
      message = JSON.parse(line);
    } catch {
      rejectResponse(new Error('agy acp emitted non-JSON stdout'));
      return;
    }
    if (message.id === 1) {
      responseSeen = true;
      resolveResponse(message);
      return;
    }
  }
});
child.stderr.resume();
child.once('error', (error) => rejectResponse(new Error('agy spawn failed (' + (error.code ?? error.name) + ')')));
child.once('exit', (code, signal) => {
  if (!responseSeen) rejectResponse(new Error('agy acp exited before initialize (code=' + (code ?? 'null') + ', signal=' + (signal ?? 'none') + ')'));
});

let timer;
try {
  const request = {
    jsonrpc: '2.0',
    id: 1,
    method: 'initialize',
    params: {
      protocolVersion: 1,
      clientInfo: { name: 'dsh-antigravity-acp', version: '0.3.6' },
      clientCapabilities: { fs: { readTextFile: false, writeTextFile: false }, terminal: false },
    },
  };
  child.stdin.write(JSON.stringify(request) + '\n');
  const message = await Promise.race([
    responsePromise,
    new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error('agy acp initialize timed out')), 45000);
    }),
  ]);
  if (message.error) throw new Error('agy acp initialize returned error ' + (message.error.code ?? 'unknown'));
  const result = message.result;
  if (result?.protocolVersion !== 1) throw new Error('agy acp did not negotiate ACP protocol v1');
  const methods = Array.isArray(result.authMethods) ? result.authMethods : [];
  if (!methods.some((method) => method?.id === 'oauth-personal')) {
    throw new Error('agy acp did not advertise oauth-personal authentication');
  }
  child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized', params: {} }) + '\n');
  console.log('AGY_ACP_INITIALIZE_OK protocol=1 oauth-personal=true');
} finally {
  if (timer) clearTimeout(timer);
  try { child.stdin?.end(); } catch {}
  if (child.exitCode === null && child.signalCode === null) child.kill('SIGTERM');
  if (child.exitCode === null && child.signalCode === null) {
    await Promise.race([once(child, 'exit').catch(() => {}), new Promise((resolve) => setTimeout(resolve, 2000))]);
  }
  if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL');
  await rm(home, { recursive: true, force: true });
}
