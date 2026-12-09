import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { access, chmod, mkdir, mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const binary = process.argv[2];
if (!binary) throw new Error('usage: node smoke-agy-acp.mjs /path/to/agy');

const home = await mkdtemp(join(tmpdir(), 'dsh-agy-acp-smoke-'));
const fakeBin = join(home, 'bin');
const browserMarker = join(home, 'xdg-open-called');
const browserUrlFile = join(home, 'private', 'browser-url.txt');
await mkdir(join(home, 'private'), { mode: 0o700 });
const chatAgentDir = join(home, '.gemini', 'config', 'agents', 'dsh-chat');
await mkdir(chatAgentDir, { recursive: true, mode: 0o700 });
await writeFile(join(chatAgentDir, 'agent.md'), [
  '---',
  'name: dsh-chat',
  'description: DSH Gemini chat agent without native tools.',
  'tools: []',
  'mainAgent: true',
  'subagent: false',
  'commandExecutionPolicy: off',
  '---',
  'Answer directly. Do not invoke built-in file, shell, browser, or other native tools.',
].join('\n') + '\n', { mode: 0o600 });
await mkdir(fakeBin);
const fakeXdgOpen = join(fakeBin, 'xdg-open');
await writeFile(fakeXdgOpen, '#!/bin/sh\n: > "$DSH_ACP_SMOKE_BROWSER_MARKER"\numask 077\nprintf \'%s\' "$1" > "$DSH_ACP_BROWSER_URL_FILE"\nexit 0\n');
await chmod(fakeXdgOpen, 0o755);

const child = spawn(binary, ['acp', '--agent', 'dsh-chat'], {
  cwd: home,
  env: {
    ...process.env,
    HOME: home,
    PATH: fakeBin + ':' + (process.env.PATH ?? '/usr/bin:/bin'),
    DISPLAY: ':0',
    XDG_CONFIG_HOME: join(home, '.config'),
    XDG_DATA_HOME: join(home, '.local', 'share'),
    XDG_CACHE_HOME: join(home, '.cache'),
    DSH_ACP_SMOKE_BROWSER_MARKER: browserMarker,
    DSH_ACP_BROWSER_URL_FILE: browserUrlFile,
    AGY_CLI_DISABLE_AUTO_UPDATE: '1',
    // If the CLI starts honoring BROWSER instead of xdg-open, the test must fail.
    BROWSER: '/bin/false',
    TERM: 'dumb',
    NO_COLOR: '1',
  },
  stdio: ['pipe', 'pipe', 'pipe'],
});

let buffer = '';
let resolveInitialize;
let rejectInitialize;
const initializePromise = new Promise((resolve, reject) => {
  resolveInitialize = resolve;
  rejectInitialize = reject;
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
      rejectInitialize(new Error('agy acp emitted non-JSON stdout'));
      return;
    }
    if (message.id === 1) resolveInitialize(message);
  }
});
child.stderr.resume();
child.once('error', (error) => rejectInitialize(new Error('agy spawn failed (' + (error.code ?? error.name) + ')')));
child.once('exit', (code, signal) => {
  rejectInitialize(new Error('agy acp exited (code=' + (code ?? 'null') + ', signal=' + (signal ?? 'none') + ')'));
});

let timer;
try {
  child.stdin.write(JSON.stringify({
    jsonrpc: '2.0',
    id: 1,
    method: 'initialize',
    params: {
      protocolVersion: 1,
      clientInfo: { name: 'dsh-antigravity-acp', version: '0.3.7' },
      clientCapabilities: { fs: { readTextFile: false, writeTextFile: false }, terminal: false },
    },
  }) + '\n');

  const message = await Promise.race([
    initializePromise,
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
  if (result.agentCapabilities?.mcpCapabilities?.http !== true) {
    throw new Error('agy acp did not advertise HTTP MCP support required by the DSH tool bridge');
  }
  console.log('AGY_ACP_INITIALIZE_OK protocol=1 oauth-personal=true http-mcp=true');

  // Exercise the real ACP authenticate request without completing OAuth or
  // using an account. A fake xdg-open stores the generated URL only in a private
  // temporary file so the test can validate its host; it is never logged and the
  // entire temporary directory is deleted in the finally block.
  child.stdin.write(JSON.stringify({
    jsonrpc: '2.0',
    id: 2,
    method: 'authenticate',
    params: { methodId: 'oauth-personal' },
  }) + '\n');

  let opened = false;
  for (let attempt = 0; attempt < 100; attempt++) {
    try {
      await access(browserMarker);
      opened = true;
      break;
    } catch {}
    await new Promise((resolve) => setTimeout(resolve, 50));
  }
  if (!opened) throw new Error('agy acp OAuth authenticate did not invoke xdg-open with DISPLAY=:0');
  const rawUrl = (await readFile(browserUrlFile, 'utf8')).trim();
  const authUrl = new URL(rawUrl);
  if (authUrl.protocol !== 'https:' || authUrl.hostname !== 'accounts.google.com' || authUrl.username || authUrl.password) {
    throw new Error('agy acp did not hand off an approved Google authorization URL');
  }
  if (((await stat(browserUrlFile)).mode & 0o777) !== 0o600) {
    throw new Error('OAuth URL handoff file is not private');
  }
  console.log('AGY_ACP_OAUTH_XDG_OPEN_OK display=true browser=private-url-file host=accounts.google.com url=redacted');

  // MCP tools are supplied separately in the ACP session/new mcpServers field.
  // Antigravity's frontmatter tools allowlist is for its own registered native tools;
  // putting dynamic DSH MCP names there makes executor construction fail.
  const bridgeAgentName = 'dsh-bridge-smoke';
  const bridgeAgentDir = join(home, '.gemini', 'config', 'agents', bridgeAgentName);
  await mkdir(bridgeAgentDir, { recursive: true, mode: 0o700 });
  const bridgeAgentText = [
    '---',
    'name: dsh-bridge-smoke',
    'description: DSH MCP-only agent with native tools disabled.',
    'tools: []',
    'inheritMcp: true',
    'mainAgent: true',
    'subagent: false',
    'commandExecutionPolicy: off',
    '---',
    'Use only DSH MCP tools supplied in this ACP session.',
  ].join('\n') + '\n';
  if (bridgeAgentText.includes('dsh_probe_smoke_0123456789ab')) {
    throw new Error('DSH MCP names leaked into Antigravity native tools allowlist');
  }
  await writeFile(join(bridgeAgentDir, 'agent.md'), bridgeAgentText, { mode: 0o600 });

  const bridgeChild = spawn(binary, ['acp', '--agent', bridgeAgentName], {
    cwd: home,
    env: { ...process.env, HOME: home, DISPLAY: ':0', PATH: fakeBin + ':' + (process.env.PATH ?? '') },
    stdio: ['pipe', 'pipe', 'pipe'],
  });
  let bridgeBuffer = '';
  let resolveBridgeInitialize;
  let rejectBridgeInitialize;
  const bridgeInitializePromise = new Promise((resolve, reject) => {
    resolveBridgeInitialize = resolve;
    rejectBridgeInitialize = reject;
  });
  bridgeChild.stdout.setEncoding('utf8');
  bridgeChild.stdout.on('data', (chunk) => {
    bridgeBuffer += chunk;
    for (;;) {
      const newline = bridgeBuffer.indexOf('\n');
      if (newline < 0) break;
      const line = bridgeBuffer.slice(0, newline).trim();
      bridgeBuffer = bridgeBuffer.slice(newline + 1);
      if (!line) continue;
      let message;
      try { message = JSON.parse(line); }
      catch { rejectBridgeInitialize(new Error('bridge agent emitted non-JSON stdout')); return; }
      if (message.id === 1) resolveBridgeInitialize(message);
    }
  });
  bridgeChild.stderr.resume();
  bridgeChild.once('error', (error) => rejectBridgeInitialize(new Error('bridge agent spawn failed (' + (error.code ?? error.name) + ')')));
  bridgeChild.once('exit', (code, signal) => rejectBridgeInitialize(new Error('bridge agent exited (code=' + (code ?? 'null') + ', signal=' + (signal ?? 'none') + ')')));
  let bridgeTimer;
  try {
    bridgeChild.stdin.write(JSON.stringify({
      jsonrpc: '2.0',
      id: 1,
      method: 'initialize',
      params: {
        protocolVersion: 1,
        clientInfo: { name: 'dsh-antigravity-acp', version: '0.3.7' },
        clientCapabilities: { fs: { readTextFile: false, writeTextFile: false }, terminal: false },
      },
    }) + '\n');
    const bridgeMessage = await Promise.race([
      bridgeInitializePromise,
      new Promise((_, reject) => { bridgeTimer = setTimeout(() => reject(new Error('bridge custom agent initialize timed out')), 45000); }),
    ]);
    if (bridgeMessage.error || bridgeMessage.result?.protocolVersion !== 1 || bridgeMessage.result?.agentCapabilities?.mcpCapabilities?.http !== true) {
      throw new Error('agy acp rejected the DSH MCP-only custom agent configuration');
    }
    console.log('AGY_ACP_DSH_BRIDGE_AGENT_OK native_tools=none inherit_mcp=true http_mcp=true');
  } finally {
    if (bridgeTimer) clearTimeout(bridgeTimer);
    try { bridgeChild.stdin?.end(); } catch {}
    if (bridgeChild.exitCode === null && bridgeChild.signalCode === null) bridgeChild.kill('SIGTERM');
    if (bridgeChild.exitCode === null && bridgeChild.signalCode === null) {
      await Promise.race([once(bridgeChild, 'exit').catch(() => {}), new Promise((resolve) => setTimeout(resolve, 2000))]);
    }
    if (bridgeChild.exitCode === null && bridgeChild.signalCode === null) bridgeChild.kill('SIGKILL');
  }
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
