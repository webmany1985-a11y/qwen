import { spawnSync } from 'node:child_process';
import { chmod, mkdir, mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const source = process.argv[2];
if (!source) throw new Error('usage: node smoke-android-browser-shim.mjs /path/to/xdg-open');
const original = await readFile(source, 'utf8');
for (const marker of ['DSH_ACP_BROWSER_URL_FILE', 'umask 077', 'accounts.google.com/*']) {
  if (!original.includes(marker)) throw new Error('Android browser shim missing: ' + marker);
}
if (original.includes('/system/bin/am')) throw new Error('Android browser shim must not access Binder through am');

const home = await mkdtemp(join(tmpdir(), 'dsh-android-browser-shim-'));
try {
  const privateDir = join(home, 'acp-private');
  await mkdir(privateDir, { recursive: true, mode: 0o700 });
  const urlFile = join(privateDir, 'browser-url.txt');
  const shim = join(home, 'xdg-open');
  await writeFile(shim, original);
  await chmod(shim, 0o755);

  const run = (url, target) => spawnSync('/bin/sh', [shim, url], {
    encoding: 'utf8',
    env: {
      PATH: process.env.PATH ?? '/usr/bin:/bin',
      HOME: home,
      ...(target ? { DSH_ACP_BROWSER_URL_FILE: target } : {}),
    },
  });

  const testUrl = 'https://accounts.google.com/o/oauth2/v2/auth?state=DO_NOT_LOG';
  const success = run(testUrl, urlFile);
  if (success.error || success.status !== 0) throw new Error('Google URL was not queued for the host app');
  const queued = await readFile(urlFile, 'utf8');
  if (queued !== testUrl) throw new Error('private OAuth URL handoff was altered');
  const permissions = (await stat(urlFile)).mode & 0o777;
  if (permissions !== 0o600) throw new Error('OAuth URL file permissions are not private: ' + permissions.toString(8));

  const log = join(home, '.gemini', 'antigravity-cli', 'log', 'dsh-android-browser-handoff.log');
  const firstLog = await readFile(log, 'utf8');
  if (!firstLog.includes('event=url_queued')) throw new Error('URL handoff event was not persisted');
  if (firstLog.includes('DO_NOT_LOG') || firstLog.includes('accounts.google.com')) {
    throw new Error('OAuth URL leaked into the diagnostic log');
  }

  const blocked = run('https://evil.example/path?secret=DO_NOT_LOG', urlFile);
  if (blocked.error || blocked.status !== 3) throw new Error('non-Google URL was not rejected');
  const afterBlocked = await readFile(urlFile, 'utf8');
  if (afterBlocked !== testUrl) throw new Error('blocked URL overwrote the pending Google URL');

  const missingTarget = run(testUrl, undefined);
  if (missingTarget.error || missingTarget.status !== 127) throw new Error('missing host handoff target was not reported');
  const fullLog = await readFile(log, 'utf8');
  if (!fullLog.includes('event=missing_target')) throw new Error('missing target diagnostic was not persisted');
  if (fullLog.includes('DO_NOT_LOG') || fullLog.includes('accounts.google.com')) {
    throw new Error('OAuth URL leaked into the diagnostic log');
  }

  console.log('ANDROID_BROWSER_SHIM_SMOKE_OK private_file=0600 google_host_only=url_redacted binder=not_exposed');
} finally {
  await rm(home, { recursive: true, force: true });
}
