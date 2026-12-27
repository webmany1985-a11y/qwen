// SPDX-License-Identifier: MIT
// Provider-neutral LlmAdapter core. The host-specific registration module
// injects LlmAdapter/LlmError and the active-account selector.

import { createHash } from 'node:crypto'
import { createChatGptConsumerTransport } from './transport.mjs'

export const CHATGPT_CONSUMER_PROVIDER_ID = 'openai-chatgpt-consumer'

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function failure(LlmError, message, code, details = {}) {
  const snapshot = { message, code, ...details }
  if (typeof LlmError?.fromFailure === 'function') return LlmError.fromFailure(snapshot)
  return new LlmError(message, code, details)
}

function mapFailure(LlmError, error) {
  if (error instanceof LlmError) return error
  const code = error?.code
  const status = Number.isInteger(error?.status) ? error.status : undefined
  const details = status === undefined ? {} : { status }
  const map = {
    CHATGPT_CONSUMER_AUTH_REQUIRED: 'AUTH',
    CHATGPT_CONSUMER_RATE_LIMITED: 'RATE_LIMIT',
    CHATGPT_CONSUMER_MALFORMED_RESPONSE: 'MALFORMED_RESPONSE',
    CHATGPT_CONSUMER_STREAM_MALFORMED: 'MALFORMED_RESPONSE',
    CHATGPT_CONSUMER_STREAM_INCOMPLETE: 'STREAM_CLOSED',
    CHATGPT_CONSUMER_STREAM_HANDOFF_LIMIT: 'STREAM_CLOSED',
    CHATGPT_CONSUMER_INVALID_REPLAY_STATE: 'INVALID_REPLAY_STATE',
    CHATGPT_CONSUMER_TRANSPORT: 'TRANSPORT',
    CHATGPT_CONSUMER_MODEL_UNAVAILABLE: 'MODEL_UNSUPPORTED',
    CHATGPT_CONSUMER_INVALID_REQUEST: 'INVALID_REQUEST',
    CHATGPT_CONSUMER_ATTACHMENTS_UNSUPPORTED: 'UNSUPPORTED_CONTENT',
    CHATGPT_CONSUMER_USAGE_MALFORMED: 'MALFORMED_RESPONSE',
  }
  if (code === 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED' || code === 'CHATGPT_CONSUMER_INTEGRITY_REQUIRED') {
    return failure(LlmError, error.message, 'CHATGPT_INTEGRITY_REQUIRED', details)
  }
  if (code === 'chatgptConsumerStoreFailed') {
    return failure(LlmError, error.message, 'NO_CREDENTIAL_STORE')
  }
  if (map[code]) return failure(LlmError, error.message || 'ChatGPT consumer request failed', map[code], details)
  if (status !== undefined && status >= 500) {
    return failure(LlmError, error.message || 'ChatGPT consumer service failed', 'SERVER', details)
  }
  return failure(LlmError, error?.message || 'ChatGPT consumer adapter failed', 'UNKNOWN', details)
}

function textBlocks(content, role) {
  if (!Array.isArray(content)) {
    throw Object.assign(new Error('The DSH message content is not a block array.'), { code: 'CHATGPT_CONSUMER_INVALID_REQUEST' })
  }
  const parts = []
  for (const block of content) {
    if (!record(block) || block.type !== 'text' || typeof block.text !== 'string') {
      throw Object.assign(new Error('ChatGPT Consumer currently supports text blocks only.'), {
        code: 'CHATGPT_CONSUMER_ATTACHMENTS_UNSUPPORTED',
      })
    }
    parts.push(block.text)
  }
  return parts.join('\n')
}

function systemPromptFrom(options) {
  if (typeof options.system === 'string' && options.system.length) return options.system
  const prompts = []
  for (const message of options.messages) {
    if (message?.role === 'system') prompts.push(textBlocks(message.content, 'system'))
  }
  return prompts.filter(Boolean).join('\n\n')
}

function promptHash(prompt) {
  return createHash('sha256').update(prompt, 'utf8').digest('hex')
}

function unsupportedOptions(options) {
  if (Array.isArray(options.tools) && options.tools.length) return 'ChatGPT Consumer does not support DSH tool schemas yet.'
  if (options.toolHistory?.tools?.length || options.toolHistory?.updates?.length) {
    return 'ChatGPT Consumer does not support DSH tool history yet.'
  }
  if (options.reasoningEffort !== undefined) return 'ChatGPT Consumer reasoning-effort selection is not implemented.'
  if (options.temperature !== undefined) return 'ChatGPT Consumer temperature overrides are not implemented.'
  if (options.maxTokens !== undefined) return 'ChatGPT Consumer output-token overrides are not implemented.'
  if ((Array.isArray(options.stop) && options.stop.length) || (typeof options.stop === 'string' && options.stop.length)) return 'ChatGPT Consumer stop sequences are not implemented.'
  if (options.purpose !== undefined) return 'ChatGPT Consumer auxiliary request purposes are not implemented.'
  return undefined
}

function requestContext(options, providerId) {
  if (!Array.isArray(options.messages) || options.messages.length === 0) {
    throw Object.assign(new Error('The DSH request contains no conversation messages.'), { code: 'CHATGPT_CONSUMER_INVALID_REQUEST' })
  }
  const lastUserIndex = options.messages.map((message) => message?.role).lastIndexOf('user')
  if (lastUserIndex < 0) {
    throw Object.assign(new Error('The DSH request contains no user message.'), { code: 'CHATGPT_CONSUMER_INVALID_REQUEST' })
  }
  const lastUser = options.messages[lastUserIndex]
  const userText = textBlocks(lastUser.content, 'user').trim()
  if (!userText) {
    throw Object.assign(new Error('The DSH user message contains no text.'), { code: 'CHATGPT_CONSUMER_INVALID_REQUEST' })
  }

  const assistantIndexes = []
  for (let i = 0; i < lastUserIndex; i++) {
    const message = options.messages[i]
    if (message?.role === 'assistant') assistantIndexes.push(i)
    if (message?.source?.kind === 'tool' || message?.content?.some?.((block) => block?.type === 'tool-call' || block?.type === 'tool-result')) {
      throw Object.assign(new Error('ChatGPT Consumer cannot continue a DSH tool exchange.'), {
        code: 'CHATGPT_CONSUMER_ATTACHMENTS_UNSUPPORTED',
      })
    }
  }

  const systemPrompt = systemPromptFrom(options)
  const systemPromptHash = promptHash(systemPrompt)
  let previousState
  if (assistantIndexes.length) {
    const lastAssistant = options.messages[assistantIndexes[assistantIndexes.length - 1]]
    if (lastAssistant?.source?.provider !== providerId) {
      throw Object.assign(new Error('ChatGPT Consumer cannot continue a transcript generated by another provider.'), {
        code: 'CHATGPT_CONSUMER_INVALID_REQUEST',
      })
    }
    if (assistantIndexes.some((index) => options.messages[index]?.source?.provider !== providerId)) {
      throw Object.assign(new Error('The DSH transcript contains messages from multiple model providers.'), {
        code: 'CHATGPT_CONSUMER_INVALID_REQUEST',
      })
    }
    const response = lastAssistant?.source?.replayState?.response
    if (!record(response) ||
        typeof response.conversationId !== 'string' || !response.conversationId ||
        typeof response.parentMessageId !== 'string' || !response.parentMessageId ||
        typeof response.systemPromptHash !== 'string') {
      throw Object.assign(new Error('The prior ChatGPT Consumer message has no valid replay state.'), {
        code: 'CHATGPT_CONSUMER_INVALID_REPLAY_STATE',
      })
    }
    if (response.systemPromptHash !== systemPromptHash) {
      throw Object.assign(new Error('The system prompt changed during a ChatGPT Consumer conversation.'), {
        code: 'CHATGPT_CONSUMER_INVALID_REPLAY_STATE',
      })
    }
    previousState = response
  } else {
    const earlierUser = options.messages.slice(0, lastUserIndex).some((message) => message?.role === 'user')
    if (earlierUser) {
      throw Object.assign(new Error('ChatGPT Consumer cannot import earlier turns without a matching replay state.'), {
        code: 'CHATGPT_CONSUMER_INVALID_REPLAY_STATE',
      })
    }
  }

  const text = previousState || !systemPrompt
    ? userText
    : 'System instructions:\n' + systemPrompt + '\n\nUser message:\n' + userText

  return {
    text,
    systemPromptHash,
    ...(previousState ? {
      conversationId: previousState.conversationId,
      parentMessageId: previousState.parentMessageId,
    } : {}),
  }
}

function modelName(catalog, id) {
  const row = catalog.models.find((model) => model.slug === id)
  const name = typeof row?.title === 'string' && row.title.trim()
    ? row.title.trim()
    : typeof row?.display_name === 'string' && row.display_name.trim()
      ? row.display_name.trim() : id
  return name
}

export function createChatGptConsumerAdapter({
  LlmAdapter,
  LlmError,
  store,
  getActiveAccountId,
  transport,
  fetchImpl,
  attributionHeaders = () => ({}),
  createId,
} = {}) {
  if (typeof LlmAdapter !== 'function') throw new TypeError('LlmAdapter class is required')
  if (typeof LlmError !== 'function') throw new TypeError('LlmError class is required')
  if (typeof getActiveAccountId !== 'function') throw new TypeError('getActiveAccountId callback is required')

  const http = transport ?? createChatGptConsumerTransport({ fetchImpl, attributionHeaders, ...(createId ? { createId } : {}) })
  const providerId = CHATGPT_CONSUMER_PROVIDER_ID

  async function activeGrant() {
    if (!store?.store || typeof store.store.load !== 'function') {
      throw failure(LlmError, 'Android-backed ChatGPT Consumer storage is unavailable.', 'NO_CREDENTIAL_STORE')
    }
    const accountId = await getActiveAccountId()
    if (typeof accountId !== 'string' || !accountId.trim()) {
      throw failure(LlmError, 'Sign in to a ChatGPT account before using this provider.', 'MISSING_CREDENTIAL')
    }
    const grant = await store.store.load(accountId)
    if (!grant) throw failure(LlmError, 'Sign in to a ChatGPT account before using this provider.', 'MISSING_CREDENTIAL')
    return grant
  }

  function ensureProvider(provider) {
    if (provider !== providerId) {
      throw failure(LlmError, 'The ChatGPT Consumer adapter received a different provider route.', 'INVALID_ADAPTER')
    }
  }

  return new class extends LlmAdapter {
    providerInfo(provider) {
      ensureProvider(provider)
      return { id: provider, name: 'ChatGPT Consumer' }
    }

    async listModels(provider) {
      ensureProvider(provider)
      try {
        const grant = await activeGrant()
        const catalog = await http.listModels(grant)
        return catalog.modelSlugs.map((id) => ({
          provider,
          id,
          name: modelName(catalog, id),
          inputModalities: ['text'],
        }))
      } catch (error) {
        const mapped = mapFailure(LlmError, error)
        // A signed-out route must still be listable: the app shows the provider
        // group with an explicit sign-in state instead of hiding the catalog.
        if (mapped?.code === 'MISSING_CREDENTIAL' || mapped?.code === 'NO_CREDENTIAL_STORE' || mapped?.code === 'AUTH') return []
        throw mapped
      }
    }

    async resolveModel(provider, model, signal) {
      ensureProvider(provider)
      try {
        const grant = await activeGrant()
        const resolved = await http.resolveModel(grant, model, { signal })
        const catalog = await http.listModels(grant, { signal })
        return {
          provider,
          id: resolved,
          name: modelName(catalog, resolved),
          inputModalities: ['text'],
        }
      } catch (error) {
        throw mapFailure(LlmError, error)
      }
    }

    async *stream(options) {
      try {
        ensureProvider(options.provider)
        const unsupported = unsupportedOptions(options)
        if (unsupported) throw failure(LlmError, unsupported, 'UNSUPPORTED_OPTION')
        const context = requestContext(options, providerId)
        const grant = await activeGrant()
// Resolve aliases and defaults before sending or persisting replay state.
        const model = await http.resolveModel(grant, options.model, { signal: options.signal })
        let conversationState = context.conversationId ? {
          conversationId: context.conversationId,
          parentMessageId: context.parentMessageId,
        } : undefined
        let fullText = ''
        let blockStarted = false

        for await (const event of http.streamConversation(grant, {
          model,
          text: context.text,
          ...(context.conversationId ? { conversationId: context.conversationId } : {}),
          ...(context.parentMessageId ? { parentMessageId: context.parentMessageId } : {}),
        }, { signal: options.signal })) {
          if (event.type === 'conversation-state') {
            conversationState = {
              conversationId: event.conversationId,
              parentMessageId: event.parentMessageId,
            }
          } else if (event.type === 'text-delta' && typeof event.delta === 'string' && event.delta.length) {
            if (!blockStarted) {
              blockStarted = true
              yield { type: 'block-start', index: 0, blockType: 'text' }
            }
            fullText += event.delta
            yield { type: 'text-delta', index: 0, text: event.delta }
          }
        }

        if (!fullText) throw failure(LlmError, 'ChatGPT returned no visible text.', 'EMPTY_RESPONSE')
        if (!record(conversationState) ||
            typeof conversationState.conversationId !== 'string' ||
            typeof conversationState.parentMessageId !== 'string') {
          throw failure(LlmError, 'ChatGPT did not return a durable conversation cursor.', 'INVALID_REPLAY_STATE')
        }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: fullText } }
        yield {
          type: 'finish',
          reason: { kind: 'stop' },
          replayState: {
            response: {
              ...conversationState,
              systemPromptHash: context.systemPromptHash,
              model,
            },
          },
        }
      } catch (error) {
        if (options.signal?.aborted) {
          throw failure(LlmError, 'The ChatGPT Consumer request was aborted.', 'ABORTED')
        }
        throw mapFailure(LlmError, error)
      }
    }
  }()
}
