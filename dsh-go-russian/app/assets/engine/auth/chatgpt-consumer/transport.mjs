// SPDX-License-Identifier: MIT
// Android ChatGPT consumer HTTP routes verified from the public Valdi bundle.
// Integrity challenges are surfaced, never solved or bypassed here.

export const CHATGPT_CONSUMER_ORIGIN = 'https://android.chat.openai.com'
const MODEL_PATH = '/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true'
const REQUIREMENTS_PATH = '/backend-api/sentinel/chat-requirements'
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

function normalizeModels(payload) {
  if (!record(payload) || !Array.isArray(payload.models)) {
    throw fail('The ChatGPT consumer model catalog has an unsupported shape.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  const seen = new Set()
  const models = []
  for (const model of payload.models) {
    if (!record(model) || typeof model.slug !== 'string' ||
        !/^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/.test(model.slug) ||
        seen.has(model.slug)) continue
    seen.add(model.slug)
    models.push(model)
  }
  if (!models.length) {
    throw fail('The ChatGPT consumer model catalog contains no usable models.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  const defaultModelSlug = typeof payload.default_model_slug === 'string'
    ? payload.default_model_slug : undefined
  if (defaultModelSlug && !seen.has(defaultModelSlug)) {
    throw fail('The ChatGPT consumer default model is not in the active account catalog.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  return { models, ...(defaultModelSlug ? { defaultModelSlug } : {}) }
}

function hasFirstPartyChallenge(payload) {
  return payload.turnstile != null || payload.proofofwork != null || payload.so != null
}

export function createChatGptConsumerTransport({ fetchImpl = globalThis.fetch } = {}) {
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
      'ChatGPT-Account-Id': grant.accountId,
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

    let response
    try {
      response = await fetchImpl(url.href, init)
    } catch (error) {
      if (signal?.aborted) throw signal.reason ?? error
      throw fail('The ChatGPT consumer service could not be reached.', 'CHATGPT_CONSUMER_TRANSPORT')
    }
    if (response?.headers?.get?.('cf-mitigated')?.toLowerCase() === 'challenge') {
      throw fail(
        'ChatGPT requires an interactive first-party integrity challenge; DSH will not bypass it.',
        'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
      )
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
      return normalizeModels(await requestJson(MODEL_PATH, { grant, signal }))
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
      if (!record(payload) || typeof payload.token !== 'string' || !payload.token) {
        throw fail('The ChatGPT requirements response has no usable token.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
      }
      if (hasFirstPartyChallenge(payload)) {
        throw fail(
          'ChatGPT requires a first-party integrity challenge that DSH cannot complete.',
          'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
          { challengeKinds: ['turnstile', 'proofofwork', 'so'].filter((key) => payload[key] != null) },
        )
      }
      return { token: payload.token }
    },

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
