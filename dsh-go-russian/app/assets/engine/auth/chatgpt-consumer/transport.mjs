// SPDX-License-Identifier: MIT
// Evidence-bounded transport primitives for the ChatGPT consumer adapter.
// This module deliberately does not implement login, challenge solving, or
// conversation generation until their remaining request contracts are proven.

export const CHATGPT_CONSUMER_ORIGIN = 'https://android.chat.openai.com'
const MODEL_PATH = '/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true'
const REQUIREMENTS_PATH = '/backend-api/sentinel/chat-requirements'

function fail(message, code, details = {}) {
  return Object.assign(new Error(message), { code, ...details })
}

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function accountGrant(grant) {
  if (!record(grant) ||
      typeof grant.accessToken !== 'string' || !grant.accessToken ||
      /\\s/.test(grant.accessToken) || grant.accessToken.startsWith('sk-') ||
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

function hasFirstPartyChallenge(value) {
  return value?.force_login === true ||
    value?.turnstile != null ||
    value?.proofofwork != null ||
    value?.so != null
}

function normalizeModels(payload) {
  if (!record(payload) || !Array.isArray(payload.models)) {
    throw fail('The ChatGPT consumer model catalog has an unsupported shape.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  const seen = new Set()
  const models = []
  for (const row of payload.models) {
    if (!record(row) || typeof row.slug !== 'string' ||
        !/^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/.test(row.slug) ||
        seen.has(row.slug)) continue
    seen.add(row.slug)
    const name = typeof row.title === 'string' && row.title.trim()
      ? row.title.trim()
      : typeof row.display_name === 'string' && row.display_name.trim()
        ? row.display_name.trim() : row.slug
    models.push({ id: row.slug, name, input: ['text'], output: ['text'] })
  }
  if (!models.length) {
    throw fail('The ChatGPT consumer model catalog contains no usable models.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  const defaultModel = typeof payload.default_model_slug === 'string' &&
    seen.has(payload.default_model_slug) ? payload.default_model_slug : undefined
  return { models, ...(defaultModel ? { defaultModel } : {}) }
}

export function createChatGptConsumerTransport({
  fetchImpl = globalThis.fetch,
  store,
  clock = () => Date.now(),
  createId = () => globalThis.crypto.randomUUID(),
} = {}) {
  if (typeof fetchImpl !== 'function') throw new TypeError('fetchImpl must be a function')

  async function requestJson(path, { grant: rawGrant, method = 'GET', body, signal } = {}) {
    const grant = accountGrant(rawGrant)
    const url = safeUrl(path)
    const verb = method.toUpperCase()
    if (!['GET', 'POST', 'PATCH', 'DELETE'].includes(verb)) {
      throw fail('Unsupported ChatGPT consumer HTTP method.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
    }
    const headers = {
      Accept: 'application/json',
      Authorization: 'Bearer ' + grant.accessToken,
      'ChatGPT-Account-Id': grant.accountId,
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
    async listModels(grant, { signal } = {}) {
      const payload = await requestJson(MODEL_PATH, { grant, signal })
      return normalizeModels(payload)
    },

    async getConversation(grant, conversationId, { signal } = {}) {
      if (typeof conversationId !== 'string' || !conversationId.trim() || conversationId.length > 256) {
        throw fail('Invalid ChatGPT conversation identifier.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
      }
      const payload = await requestJson('/backend-api/conversation/' + encodeURIComponent(conversationId), {
        grant, signal,
      })
      if (!record(payload) || typeof payload.current_node !== 'string' || !payload.current_node) {
        throw fail('The ChatGPT conversation response has no current node.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
      }
      return { currentNode: payload.current_node }
    },

    async checkRequirements(grant, { signal } = {}) {
      const payload = await requestJson(REQUIREMENTS_PATH, { grant, method: 'POST', body: {}, signal })
      if (!record(payload)) {
        throw fail('The ChatGPT requirements response has an unsupported shape.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
      }
      if (hasFirstPartyChallenge(payload)) {
        throw fail(
          'ChatGPT requires a first-party integrity or login challenge that DSH cannot complete.',
          'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
          { challengeKinds: ['turnstile', 'proofofwork', 'so'].filter((key) => payload[key] != null) },
        )
      }
      if (typeof payload.token !== 'string' || !payload.token) {
        throw fail('The ChatGPT requirements response has no usable token.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
      }
      return { token: payload.token }
    },
  })
}
