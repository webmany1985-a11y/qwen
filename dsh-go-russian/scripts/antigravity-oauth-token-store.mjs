import { readFile, stat } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';

const TOKEN_FILE = 'antigravity-oauth-token';

export function resolveAntigravityTokenStorePath(env = process.env) {
  const home = typeof env.GEMINI_HOME === 'string' && env.GEMINI_HOME.trim()
    ? env.GEMINI_HOME.trim()
    : join(typeof env.HOME === 'string' && env.HOME.trim() ? env.HOME : homedir(), '.gemini');
  return join(home, 'antigravity-cli', TOKEN_FILE);
}

export async function readAntigravityTokenStore(options = {}) {
  const path = options.path ?? resolveAntigravityTokenStorePath(options.env ?? process.env);
  const statImpl = options.statImpl ?? stat;
  const readFileImpl = options.readFileImpl ?? readFile;
  let metadata;
  try {
    metadata = await statImpl(path);
  } catch {
    throw Object.assign(new Error('Antigravity OAuth token store is unavailable.'), { code: 'ANTIGRAVITY_TOKEN_STORE_MISSING' });
  }
  if (typeof metadata.mode === 'number' && (metadata.mode & 0o077) !== 0) {
    throw Object.assign(new Error('Antigravity OAuth token store permissions are too broad.'), { code: 'ANTIGRAVITY_TOKEN_STORE_PERMISSIONS' });
  }
  let document;
  try {
    document = JSON.parse(await readFileImpl(path, 'utf8'));
  } catch {
    throw Object.assign(new Error('Antigravity OAuth token store is not valid JSON.'), { code: 'ANTIGRAVITY_TOKEN_STORE_INVALID' });
  }
  const token = document?.token;
  if (!token || typeof token.access_token !== 'string' || !token.access_token ||
      typeof token.refresh_token !== 'string' || !token.refresh_token ||
      typeof token.expiry !== 'string' || !Number.isFinite(Date.parse(token.expiry))) {
    throw Object.assign(new Error('Antigravity OAuth token store is missing required credential fields.'), { code: 'ANTIGRAVITY_TOKEN_STORE_INCOMPLETE' });
  }
  return {
    accessToken: token.access_token,
    refreshToken: token.refresh_token,
    expiresAt: Date.parse(token.expiry),
    tokenType: typeof token.token_type === 'string' && token.token_type ? token.token_type : 'Bearer',
  };
}

export function isAntigravityTokenFresh(credentials, now = Date.now(), skewMs = 90_000) {
  return !!credentials && Number.isFinite(credentials.expiresAt) && credentials.expiresAt > now + skewMs;
}

export async function getAntigravityAccessToken(options = {}) {
  const now = options.now ?? Date.now;
  const credentials = await readAntigravityTokenStore(options);
  if (isAntigravityTokenFresh(credentials, now(), options.refreshSkewMs ?? 90_000)) {
    return credentials;
  }
  let refreshTokenImpl = options.refreshTokenImpl;
  if (typeof refreshTokenImpl !== 'function') {
    try {
      ({ refreshAntigravityToken: refreshTokenImpl } = await import('@cortexkit/antigravity-auth-core'));
    } catch {
      throw Object.assign(new Error('Antigravity OAuth refresh support is unavailable.'), { code: 'ANTIGRAVITY_OAUTH_REFRESH_UNAVAILABLE' });
    }
  }
  let refreshed;
  try {
    refreshed = await refreshTokenImpl(credentials.refreshToken);
  } catch {
    throw Object.assign(new Error('Google OAuth token refresh failed.'), { code: 'ANTIGRAVITY_OAUTH_REFRESH_FAILED' });
  }
  if (typeof refreshed?.access !== 'string' || !refreshed.access ||
      !Number.isFinite(refreshed.expires) || refreshed.expires <= now()) {
    throw Object.assign(new Error('Google OAuth token refresh returned incomplete credentials.'), { code: 'ANTIGRAVITY_OAUTH_REFRESH_INVALID' });
  }
  return {
    accessToken: refreshed.access,
    refreshToken: typeof refreshed.refresh === 'string' && refreshed.refresh
      ? refreshed.refresh
      : credentials.refreshToken,
    expiresAt: refreshed.expires,
    tokenType: 'Bearer',
  };
}
