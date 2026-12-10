#!/usr/bin/env node
import assert from 'node:assert/strict';
import { chmod, mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-oauth-token-store.mjs /path/to/oauth-token-store.mjs');
const { resolveAntigravityTokenStorePath, readAntigravityTokenStore, isAntigravityTokenFresh } =
  await import(pathToFileURL(entry).href);

const root = await mkdtemp(join(tmpdir(), 'dsh-antigravity-oauth-store-'));
try {
  const geminiHome = join(root, '.gemini');
  const storeDir = join(geminiHome, 'antigravity-cli');
  const storePath = join(storeDir, 'antigravity-oauth-token');
  await mkdir(storeDir, { recursive: true, mode: 0o700 });
  const expiry = new Date(Date.now() + 10 * 60_000).toISOString();
  await writeFile(storePath, JSON.stringify({
    auth_method: 'consumer',
    token: {
      access_token: 'fixture-access-token',
      refresh_token: 'fixture-refresh-token',
      token_type: 'Bearer',
      expiry,
    },
  }), { mode: 0o600 });
  await chmod(storePath, 0o600);

  assert.equal(resolveAntigravityTokenStorePath({ GEMINI_HOME: geminiHome }), storePath);
  assert.equal(
    resolveAntigravityTokenStorePath({ HOME: root }),
    join(root, '.gemini', 'antigravity-cli', 'antigravity-oauth-token'),
  );

  const credentials = await readAntigravityTokenStore({ path: storePath });
  assert.equal(credentials.accessToken, 'fixture-access-token');
  assert.equal(credentials.refreshToken, 'fixture-refresh-token');
  assert.equal(credentials.tokenType, 'Bearer');
  assert.equal(credentials.expiresAt, Date.parse(expiry));
  assert.equal(isAntigravityTokenFresh(credentials), true);
  assert.equal(isAntigravityTokenFresh(credentials, credentials.expiresAt, 0), false);

  const staleExpiry = new Date(Date.now() - 60_000).toISOString();
  await writeFile(storePath, JSON.stringify({
    auth_method: 'consumer',
    token: {
      access_token: 'expired-access-token',
      refresh_token: 'fixture-refresh-token',
      token_type: 'Bearer',
      expiry: staleExpiry,
    },
  }), { mode: 0o600 });
  await chmod(storePath, 0o600);
  const { getAntigravityAccessToken } = await import(pathToFileURL(entry).href);
  let refreshCalls = 0;
  const refreshed = await getAntigravityAccessToken({
    path: storePath,
    now: () => Date.now(),
    refreshTokenImpl: async (refreshToken) => {
      refreshCalls++;
      assert.equal(refreshToken, 'fixture-refresh-token');
      return {
        access: 'refreshed-access-token',
        refresh: 'fixture-refresh-token',
        expires: Date.now() + 60 * 60_000,
      };
    },
  });
  assert.equal(refreshCalls, 1);
  assert.equal(refreshed.accessToken, 'refreshed-access-token');
  assert.equal(refreshed.refreshToken, 'fixture-refresh-token');
  assert.equal(isAntigravityTokenFresh(refreshed), true);

  await chmod(storePath, 0o644);
  await assert.rejects(
    readAntigravityTokenStore({ path: storePath }),
    (error) => error?.code === 'ANTIGRAVITY_TOKEN_STORE_PERMISSIONS',
  );
  console.log('ANTIGRAVITY_OAUTH_TOKEN_STORE_READER_OK');
} finally {
  await rm(root, { recursive: true, force: true });
}
