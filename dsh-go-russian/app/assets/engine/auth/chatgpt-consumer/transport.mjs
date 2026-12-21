// SPDX-License-Identifier: MIT
// Android ChatGPT consumer HTTP routes verified from the public Valdi bundle.
// Integrity challenges are surfaced, never solved or bypassed here.

import { readSseEvents } from './sse.mjs'
import { buildChatGptConversationBody, ChatGptConversationEventDecoder } from './conversation.mjs'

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
    : status === 403 ? 'CHATGPT_CONSUMER_INTEGRITY_REQUIRED'
    : status === 429 ? 'CHATGPT_CONSUMER_RATE_LIMITED'
    : 'CHATGPT_CONSUMER_UPSTREAM_ERROR'
  return fail(
    status === 401 ? 'The ChatGPT consumer session is no longer authorized.'
      : status === 403 ? 'This ChatGPT account or device cannot complete the required integrity check.'
      : status === 429 ? 'The ChatGPT consumer account is rate limited.'
      : 'The ChatGPT consumer request failed.',
    code,
    { status },
  )
}

function normalizeModels(payload) {
  if (!record(payload) || typeof payload.default_model_slug !== 'string' ||
      !payload.default_model_slug.trim()) {
    throw fail('ChatGPT did not return an available default model.', 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
  }
  const modelSlugs = new Set([payload.default_model_slug])
  const models = Array.isArray(payload.models) ? payload.models.filter((model) => record(model)) : []
  for (const model of models) {
    if (typeof model.slug === 'string' && model.slug.trim()) modelSlugs.add(model.slug)
  }
  const versions = Array.isArray(payload.versions) ? payload.versions : []
  for (const version of versions) {
    if (!record(version) || !Array.isArray(version.intelligence_presets)) continue
    for (const preset of version.intelligence_presets) {
      if (record(preset) && typeof preset.model_slug === 'string' && preset.model_slug.trim()) {
        modelSlugs.add(preset.model_slug)
      }
    }
  }
  return {
    models,
    versions,
    defaultModelSlug: payload.default_model_slug,
    modelSlugs: [...modelSlugs],
  }
}

function hasFirstPartyChallenge(payload) {
  return [payload.turnstile, payload.proofofwork, payload.so]
    .some((challenge) => record(challenge) && challenge.required === true)
}

export function createChatGptConsumerTransport({
  fetchImpl = globalThis.fetch,
  createId = () => globalThis.crypto.randomUUID(),
  attributionHeaders = () => ({}),
} = {}) {
  if (typeof fetchImpl !== 'function') throw new TypeError('fetchImpl must be a function')
  if (typeof createId !== 'function') throw new TypeError('createId must be a function')
  if (typeof attributionHeaders !== 'function') throw new TypeError('attributionHeaders must be a function')
  const modelCatalogByAccount = new Map()

  function requestHeaders(grant, extraHeaders = {}) {
    const attribution = attributionHeaders()
    if (!record(attribution)) throw fail('The DSH attribution header provider returned an invalid value.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
    return {
      Accept: 'application/json',
      ...attribution,
      Authorization: 'Bearer ' + grant.accessToken,
      'ChatGPT-Account-Id': grant.accountId,
      ...extraHeaders,
    }
  }

  async function requestJson(path, { grant: rawGrant, method = 'GET', body, signal, headers: extraHeaders = {} } = {}) {
    const grant = accountGrant(rawGrant)
    const url = safeUrl(path)
    const verb = method.toUpperCase()
    if (!['GET', 'POST', 'PATCH', 'DELETE'].includes(verb)) {
      throw fail('Unsupported ChatGPT consumer HTTP method.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
    }
    const headers = requestHeaders(grant, extraHeaders)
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
    async listModels(grant, { signal, refresh = false } = {}) {
      const account = accountGrant(grant)
      if (!refresh && modelCatalogByAccount.has(account.accountId)) return modelCatalogByAccount.get(account.accountId)
      const catalog = normalizeModels(await requestJson(MODEL_PATH, { grant: account, signal }))
      modelCatalogByAccount.set(account.accountId, catalog)
      return catalog
    },

    async resolveModel(grant, requestedModel, { signal } = {}) {
      const catalog = await this.listModels(grant, { signal })
      const model = typeof requestedModel === 'string' && requestedModel.trim()
        ? requestedModel : catalog.defaultModelSlug
      if (!catalog.modelSlugs.includes(model)) {
        throw fail('The selected ChatGPT model is not available to this account.', 'CHATGPT_CONSUMER_MODEL_UNAVAILABLE')
      }
      return model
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
      return { token: payload.token, headerName: 'OpenAI-Sentinel-Chat-Requirements-Token' }
    },

    async *streamConversation(grant, request, { signal } = {}) {
      const account = accountGrant(grant)
      if (!record(request)) throw fail('Invalid ChatGPT conversation request.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
      if (Array.isArray(request.attachments) && request.attachments.length > 0) {
        throw fail('ChatGPT attachments are not supported by this transport slice yet.', 'CHATGPT_CONSUMER_ATTACHMENTS_UNSUPPORTED')
      }
      const model = await this.resolveModel(account, request.model, { signal })
      const parentMessageId = request.parentMessageId ??
        (request.conversationId
          ? (await this.getConversation(account, request.conversationId, { signal })).currentNode
          : createId())
      const body = buildChatGptConversationBody({
        conversationId: request.conversationId,
        parentMessageId,
        model,
        text: request.text,
        messageId: createId(),
      })
      const requirements = await this.checkRequirements(account, { signal })
      let headers = requestHeaders(account, {
        'Content-Type': 'application/json',
        [requirements.headerName]: requirements.token,
      })
      let path = '/backend-api/f/conversation'
      let currentBody = body
      const decoder = new ChatGptConversationEventDecoder()
      let handoffs = 0
      let emittedText = false

      while (true) {
        const url = safeUrl(path)
        let response
        try {
          response = await fetchImpl(url.href, {
            method: 'POST',
            headers,
            body: JSON.stringify(currentBody),
            redirect: 'error',
            credentials: 'omit',
            cache: 'no-store',
            ...(signal ? { signal } : {}),
          })
        } catch (error) {
          if (signal?.aborted) throw signal.reason ?? error
          throw fail('The ChatGPT conversation stream could not be reached.', 'CHATGPT_CONSUMER_TRANSPORT')
        }
        if (response?.headers?.get?.('cf-mitigated')?.toLowerCase() === 'challenge') {
          throw fail('ChatGPT requires a first-party integrity challenge; DSH will not bypass it.', 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED')
        }
        if (!response?.ok) throw responseError(response)
        if (!response.body || typeof response.body.getReader !== 'function') {
          throw fail('The ChatGPT response did not contain a readable event stream.', 'CHATGPT_CONSUMER_STREAM_MALFORMED')
        }

        let continuation
        for await (const event of readSseEvents(response.body, { signal })) {
          const decoded = decoder.consume(event)
          if (decoded.conversationState) {
            yield { type: 'conversation-state', ...decoded.conversationState }
          }
          if (decoded.delta) {
            emittedText = true
            yield { type: 'text-delta', delta: decoded.delta }
          }
          if (decoded.continuation) {
            continuation = decoded.continuation
            break
          }
          if (decoded.complete) {
            yield { type: 'complete' }
            return
          }
        }

        if (continuation) {
          handoffs += 1
          if (handoffs > 3) {
            throw fail('ChatGPT exceeded the supported number of stream handoffs.', 'CHATGPT_CONSUMER_STREAM_HANDOFF_LIMIT')
          }
          path = path.replace(/\/+$/, '') + '/resume'
          currentBody = {
            conversation_id: continuation.conversationId,
            model,
            offset: continuation.eventOffset,
            stream: true,
          }
          headers = requestHeaders(account, {
            'Content-Type': 'application/json',
            [requirements.headerName]: requirements.token,
            'x-conduit-token': continuation.token,
          })
          continue
        }
        if (emittedText) {
          yield { type: 'complete' }
          return
        }
        throw fail('The ChatGPT conversation stream ended before returning a response.', 'CHATGPT_CONSUMER_STREAM_INCOMPLETE')
      }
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
