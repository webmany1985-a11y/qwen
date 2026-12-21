// SPDX-License-Identifier: MIT
// Evidence-bounded transport primitives for the ChatGPT consumer adapter.
// This module deliberately does not implement login, challenge solving, or
// conversation generation until their remaining request contracts are proven.

export const CHATGPT_CONSUMER_ORIGIN = 'https://android.chat.openai.com'
const USAGE_PATH = '/backend-api/wham/usage'

function fail(message, code, details = {}) {
  return Object.assign(new Error(message), { code, ...details })
}

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function accountGrant(grant) {
  if (!record(grant) ||
      typeof grant.accessToken !== 'string' || !grant.accessToken ||
      /\s/.test(grant.accessToken) || grant.accessToken.startsWith('sk-') ||
      typeof grant.accountId !== 'string' || !grant.accountId.trim() ||
      grant.accountId.length > 1024) {
    throw fail('A ChatGPT consumer account is not signed in.', 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  }
  return grant
}

function safeUrl(path) {
  let url
  try {
    url = new URL(path, CHATGPT_CONSUMER_ORIGIN)
  } catch {
    throw fail('Invalid ChatGPT consumer request path.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (url.origin !== CHATGPT_CONSUMER_ORIGIN ||
      !url.pathname.startsWith('/backend-api/') ||
      url.username || url.password || url.hash) {
    throw fail('ChatGPT consumer request escaped the Android API origin.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  return url
}

function responseError(response) {
  const status = response.status
  const code = status === 401 ? 'CHATGPT_CONSUMER_AUTH_REQUIRED'
    : status === 429 ? 'CHATGPT_CONSUMER_RATE_LIMITED'
    : 'CHATGPT_CONSUMER_UPSTREAM_ERROR'
  return fail(
    status === 401 ? 'The ChatGPT consumer session is no longer authorized.'
      : status === 429 ? 'The ChatGPT consumer account is rate limited.'
      : 'The ChatGPT consumer request failed.',
    code,
    { status },
  )
}

export function createChatGptConsumerTransport({
  fetchImpl = globalThis.fetch,
  store,
  clock = () => Date.now(),
  createId = () => globalThis.crypto.randomUUID(),
} = {}) {
  if (typeof fetchImpl !== 'function') throw new TypeError('fetchImpl must be a function')

  async function requestJson(path, { grant: rawGrant, method = 'GET', body, signal, headers: extraHeaders = {} } = {}) {
    const grant = accountGrant(rawGrant)
    const url = safeUrl(path)
    const verb = method.toUpperCase()
    if (!['GET', 'POST', 'PATCH', 'DELETE'].includes(verb)) {
      throw fail('Unsupported ChatGPT consumer HTTP method.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
    }
    const headers = {
      Accept: 'application/json',
      Authorization: 'Bearer ' + grant.accessToken,
      ...extraHeaders,
    }
    const init = {
      method: verb,
      headers,
      redirect: 'error',
      credentials: 'omit',
      cache: 'no-store',
      ...(signal ? { signal } : {}),
    }
    if (body !== undefined) {
      headers['Content-Type'] = 'application/json'
      init.body = JSON.stringify(body)
    }

    // The APK uses DPoP only for DPoP-bound grants. Exact endpoint-specific
    // ath policy is still unproven, so this builder intentionally omits ath.
    if (typeof grant.tokenType === 'string' && grant.tokenType.toLowerCase() === 'dpop') {
      const accountId = grant.userId ?? grant.accountId
      if (!store?.dpop || typeof store.dpop.createProof !== 'function') {
        throw fail('The DPoP signing key is unavailable.', 'CHATGPT_CONSUMER_DPOP_UNAVAILABLE')
      }
      const proof = await store.dpop.createProof({
        accountId,
        htm: verb,
        htu: url.origin + url.pathname,
        iat: Math.floor(clock() / 1000),
        jti: createId(),
      })
      if (typeof proof !== 'string' || !proof) {
        throw fail('The DPoP signer returned an invalid proof.', 'CHATGPT_CONSUMER_DPOP_UNAVAILABLE')
      }
      headers.DPoP = proof
    }

    let response
    try {
      response = await fetchImpl(url.href, init)
    } catch (error) {
      if (signal?.aborted) throw signal.reason ?? error
      throw fail('The ChatGPT consumer service could not be reached.', 'CHATGPT_CONSUMER_TRANSPORT')
    }
    if (!response?.ok) throw responseError(response)
    try {
      return await response.json()
    } catch {
      throw fail('The ChatGPT consumer service returned invalid JSON.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
    }
  }

  return Object.freeze({
    // The Android consumer usage route and OAI-App-Brand header are source-
    // confirmed. Return the raw DTO: nested window semantics and Free limits
    // are not yet exported, so callers must not infer them here.
    async getUsage(grant, { signal } = {}) {
      const payload = await requestJson(USAGE_PATH, {
        grant,
        signal,
        headers: { 'OAI-App-Brand': 'chatgpt' },
      })
      if (!record(payload)) {
        throw fail('The ChatGPT consumer usage response has an unsupported shape.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
      }
      return payload
    },
  })
}
