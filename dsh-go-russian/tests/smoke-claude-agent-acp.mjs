import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const agent = process.env.CLAUDE_AGENT_ACP_BIN || 'claude-agent-acp';
const cli = process.env.CLAUDE_CODE_EXECUTABLE;
assert.ok(cli, 'CLAUDE_CODE_EXECUTABLE must point to the installed Claude CLI');

const home = await mkdtemp(join(tmpdir(), 'dsh-claude-acp-home-'));
const child = spawn(agent, [], {
  env: { ...process.env, HOME: home, NO_BROWSER: '1', CLAUDE_CODE_EXECUTABLE: cli },
  stdio: ['pipe', 'pipe', 'pipe'],
});

let stdout = '';
let stderr = '';
const pending = new Map();
let nextId = 1;
let closed = false;

child.stdout.setEncoding('utf8');
child.stderr.setEncoding('utf8');
child.stdout.on('data', (chunk) => {
  stdout += chunk;
  for (;;) {
    const newline = stdout.indexOf('\n');
    if (newline < 0) break;
    const line = stdout.slice(0, newline).trim();
    stdout = stdout.slice(newline + 1);
    if (!line) continue;
    let message;
    try { message = JSON.parse(line); } catch { continue; }
    if (message.id !== undefined && pending.has(message.id)) {
      const resolve = pending.get(message.id);
      pending.delete(message.id);
      resolve(message);
    }
  }
});
child.stderr.on('data', (chunk) => { stderr = (stderr + chunk).slice(-12000); });

function request(method, params) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error(`ACP ${method} timed out. stderr: ${stderr}`));
    }, 15000);
    pending.set(id, (message) => {
      clearTimeout(timer);
      resolve(message);
    });
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
  });
}

try {
  const response = await request('initialize', {
    protocolVersion: 1,
    clientInfo: { name: 'dsh-claude-acp-smoke', version: '1.0.0' },
    clientCapabilities: { auth: { terminal: true } },
  });
  assert.equal(response.jsonrpc, '2.0');
  assert.equal(response.error, undefined, JSON.stringify(response.error));
  assert.equal(response.result?.protocolVersion, 1, 'ACP v1 must be negotiated');
  const methods = response.result?.authMethods ?? [];
  const login = methods.find((method) =>
    ['claude-login', 'claude-ai-login'].includes(method.id),
  );
  assert.ok(login, 'Claude subscription login method must be advertised to terminal-capable clients');
  assert.equal(login.type, 'terminal');
  assert.ok(Array.isArray(login.args), 'terminal login must provide executable arguments');
  assert.ok(login.args.includes('--cli'), 'terminal login must invoke the bundled Claude CLI');

  console.log(JSON.stringify({
    ok: true,
    protocolVersion: response.result.protocolVersion,
    loginMethod: login.id,
    loginType: login.type,
    loginArgs: login.args,
    cliVersion: process.env.CLAUDE_CLI_VERSION || 'verified by workflow',
    inferencePerformed: false,
  }));
} finally {
  if (!closed) {
    child.stdin.end();
    await Promise.race([
      new Promise((resolve) => child.once('exit', resolve)),
      new Promise((resolve) => setTimeout(resolve, 5000)),
    ]);
    if (child.exitCode === null && child.signalCode === null) child.kill('SIGTERM');
  }
  await rm(home, { recursive: true, force: true });
}
