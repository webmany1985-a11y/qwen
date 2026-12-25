// SPDX-License-Identifier: MIT
// Request-context adapter for the AndroidKeyStore-backed native DPoP signer.
// Endpoint code decides explicitly whether this endpoint needs DPoP and ath.

function invalid(message) {
  return Object.assign(new Error(message), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
}

function canonicalTarget(value) {
  let url
  try { url = new URL(value) } catch { throw invalid('ChatGPT DPoP requires an absolute request URL.') }
  if (url.protocol !== 'https:' || !url.hostname || url.username || url.password) {
    throw invalid('ChatGPT DPoP requires an HTTPS URL without user info.')
  }
  // RFC 9449 htu excludes query and fragment; retain the normalized origin/path.
  url.search = ''
  url.hash = ''
  return url.href
}

export async function createChatGptConsumerDpopProof({
  dpop,
  grant,
  method,
  url,
  includeAth = false,
  now = Date.now,
  createId = () => globalThis.crypto.randomUUID(),
} = {}) {
  if (!dpop || typeof dpop.createProof !== 'function') {
    throw invalid('The Android DPoP signer is unavailable.')
  }
  if (!grant || typeof grant.accountId !== 'string' || !grant.accountId.trim() || grant.accountId.length > 1024 ||
      typeof grant.accessToken !== 'string' || !grant.accessToken.trim()) {
    throw invalid('A valid ChatGPT account grant is required for DPoP.')
  }
  if (typeof method !== 'string' || !/^[!#$%&'*+.^_`|~0-9A-Za-z-]+$/.test(method)) {
    throw invalid('The ChatGPT DPoP HTTP method is invalid.')
  }
  if (typeof includeAth !== 'boolean') {
    throw invalid('The ChatGPT DPoP ath option must be boolean.')
  }
  if (typeof now !== 'function' || typeof createId !== 'function') {
    throw invalid('ChatGPT DPoP clock and identifier providers must be functions.')
  }
  const iat = Math.floor(now() / 1000)
  if (!Number.isSafeInteger(iat) || iat <= 0) throw invalid('The ChatGPT DPoP timestamp is invalid.')
  const jti = createId()
  if (typeof jti !== 'string' || !jti.trim() || jti.length > 256 || [...jti].some((char) => char.codePointAt(0) < 0x20 || char.codePointAt(0) === 0x7f)) {
    throw invalid('The ChatGPT DPoP identifier is invalid.')
  }
  const input = {
    accountId: grant.accountId,
    htm: method.toUpperCase(),
    htu: canonicalTarget(url),
    iat,
    jti,
    ...(includeAth ? { accessTokenForAth: grant.accessToken } : {}),
  }
  try {
    const proof = await dpop.createProof(input)
    if (typeof proof !== 'string' || !/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(proof)) {
      throw invalid('The Android DPoP signer returned a malformed proof.')
    }
    return proof
  } catch (error) {
    if (error?.code === 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST') throw error
    throw Object.assign(new Error('The Android DPoP signer could not create a request proof.'), {
      code: 'CHATGPT_CONSUMER_DPOP_SIGNING_FAILED',
    })
  }
}
