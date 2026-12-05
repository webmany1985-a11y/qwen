import { spawnSync } from 'node:child_process';
import { chmod, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const source = process.argv[2];
if (!source) throw new Error('usage: node smoke-android-browser-shim.mjs /path/to/xdg-open');
const original = await readFile(source, 'utf8');
if (!original.includes('/system/bin/am start')) throw new Error('Android am invocation is missing');

const home = await mkdtemp(join(tmpdir(), 'dsh-android-browser-shim-'));
try {
  const fakeAm = join(home, 'fake-am');
  const shim = join(home, 'xdg-open');
  const marker = join(home, 'am-environment.txt');
  const fakeAmSource = [
    '#!/bin/sh',
    '{',
    "  printf 'ANDROID_DATA=%s\\\\n' \"\${ANDROID_DATA-unset}\"",
    "  printf 'ANDROID_ROOT=%s\\\\n' \"\${ANDROID_ROOT-unset}\"",
    "  printf 'ANDROID_STORAGE=%s\\\\n' \"\${ANDROID_STORAGE-unset}\"",
    "  printf 'PATH=%s\\\\n' \"$PATH\"",
    "  printf 'LD_LIBRARY_PATH=%s\\\\n' \"\${LD_LIBRARY_PATH-unset}\"",
    "  printf 'LD_PRELOAD=%s\\\\n' \"\${LD_PRELOAD-unset}\"",
    '} > "$DSH_AM_SMOKE_MARKER"',
    '[ "$#" -eq 5 ] || exit 90',
    '[ "$1" = start ] && [ "$2" = -a ] && [ "$3" = android.intent.action.VIEW ] && [ "$4" = -d ] || exit 91',
    "[ \"$5\" = 'https://example.invalid/oauth?state=DO_NOT_LOG' ] || exit 92",
    'exit "${DSH_AM_SMOKE_EXIT:-0}"',
  ].join('\\n');
  await writeFile(fakeAm, fakeAmSource);
  await chmod(fakeAm, 0o755);
  const rewritten = original.replaceAll('/system/bin/am', fakeAm);
  if (rewritten === original) throw new Error('could not substitute fake Android am');
  await writeFile(shim, rewritten);
  await chmod(shim, 0o755);

  const run = (exitCode) => spawnSync('/bin/sh', [shim, 'https://example.invalid/oauth?state=DO_NOT_LOG'], {
    encoding: 'utf8',
    env: {
      PATH: process.env.PATH ?? '/usr/bin:/bin',
      HOME: home,
      DSH_AM_SMOKE_MARKER: marker,
      DSH_AM_SMOKE_EXIT: String(exitCode),
      LD_LIBRARY_PATH: '/rootfs/lib',
      LD_PRELOAD: '/rootfs/lib/preload.so',
    },
  });

  const success = run(0);
  if (success.error || success.status !== 0) throw new Error('successful Android am handoff did not return zero');
  const env = await readFile(marker, 'utf8');
  for (const required of [
    'ANDROID_DATA=/data',
    'ANDROID_ROOT=/system',
    'ANDROID_STORAGE=/storage',
    'PATH=/system/bin:/system/xbin:/usr/local/bin:/usr/bin:/bin',
    'LD_LIBRARY_PATH=unset',
    'LD_PRELOAD=unset',
  ]) {
    if (!env.includes(required)) throw new Error('Android shim environment missing: ' + required);
  }
  const log = join(home, '.gemini', 'antigravity-cli', 'log', 'dsh-android-browser-handoff.log');
  const firstLog = await readFile(log, 'utf8');
  if (!firstLog.includes('event=invoked') || !firstLog.includes('event=handoff_ok')) {
    throw new Error('successful handoff events were not persisted');
  }
  if (firstLog.includes('DO_NOT_LOG') || firstLog.includes('example.invalid')) {
    throw new Error('browser URL leaked into the diagnostic log');
  }

  const failure = run(23);
  if (failure.error || failure.status !== 23) throw new Error('Android am failure exit status was not preserved');
  const fullLog = await readFile(log, 'utf8');
  if (!fullLog.includes('event=handoff_failed exitCode=23')) {
    throw new Error('failed handoff status was not persisted');
  }
  console.log('ANDROID_BROWSER_SHIM_SMOKE_OK env=complete path=android-system-bin exit=preserved url=redacted');
} finally {
  await rm(home, { recursive: true, force: true });
}
