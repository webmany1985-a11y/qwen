// SPDX-License-Identifier: MIT
// Public Valdi conversation body and delta-event contract. Tool execution,
// DIL rendering, attachments and reasoning extraction remain intentionally out
// of scope for this first text-only transport slice.

const MAX_DELTA_PATH = 2048
const MAX_DELTA_SEGMENTS = 64
const RESUME_OPTION = 'resume_sse_endpoint'

function conversationError(message, code = 'CHATGPT_CONSUMER_STREAM_MALFORMED') {
  return Object.assign(new Error(message), { code })
}

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function pointerSegments(path) {
  if (typeof path !== 'string' || path.length > MAX_DELTA_PATH) {
    throw conversationError('ChatGPT returned an invalid conversation delta path.')
  }
  if (!path) return ['value']
  const parts = ['value']
  for (const raw of (path.startsWith('/') ? path.slice(1) : path).split('/')) {
    const segment = raw.replace(/~1/g, '/').replace(/~0/g, '~')
    if (segment === '__proto__' || segment === 'constructor' || segment === 'prototype') {
      throw conversationError('ChatGPT returned an unsafe conversation delta path.')
    }
    parts.push(/^(?:0|[1-9]\d*)$/.test(segment) ? Number(segment) : segment)
  }
  if (parts.length > MAX_DELTA_SEGMENTS) {
    throw conversationError('ChatGPT returned an invalid conversation delta path.')
  }
  return parts
}

function applyOperation(root, delta, nested = false) {
  const segments = pointerSegments(delta.path)
  let current = root
  for (let i = 0; i < segments.length - 1; i++) {
    const key = String(segments[i])
    const next = current[key]
    if (!record(next) && !Array.isArray(next)) {
      current[key] = typeof segments[i + 1] === 'number' ? [] : {}
    }
    current = current[key]
  }
  const key = segments[segments.length - 1]
  const property = String(key)
  switch (delta.operation) {
    case 'add':
      if (Array.isArray(current) && typeof key === 'number') current.splice(key, 0, delta.value)
      else current[property] = delta.value
      return
    case 'append': {
      const previous = current[property]
      if (typeof previous === 'string') current[property] = previous + String(delta.value)
      else if (Array.isArray(previous)) previous.push(...(Array.isArray(delta.value) ? delta.value : [delta.value]))
      else if (record(previous) && record(delta.value)) Object.assign(previous, delta.value)
      else current[property] = delta.value
      return
    }
    case 'patch': {
      if (!Array.isArray(delta.value)) throw conversationError('ChatGPT returned an invalid nested conversation delta.')
      const nestedRoot = { value: current[property] }
      for (const operation of delta.value) {
        if (!record(operation) || typeof operation.o !== 'string' || typeof operation.p !== 'string') {
          throw conversationError('ChatGPT returned an invalid nested conversation delta.')
        }
        applyOperation(nestedRoot, {
          channel: delta.channel,
          operation: normalizeOperation(operation.o),
          path: operation.p,
          value: operation.v,
        }, true)
      }
      current[property] = nestedRoot.value
      return
    }
    case 'remove':
      if (Array.isArray(current) && typeof key === 'number') current.splice(key, 1)
      else delete current[property]
      return
    case 'replace':
      current[property] = delta.value
      return
    case 'truncate': {
      if (typeof delta.value !== 'number' || !Number.isInteger(delta.value) || delta.value < 0) {
        throw conversationError('ChatGPT returned an invalid conversation truncation.')
      }
      const previous = current[property]
      if (typeof previous === 'string') current[property] = previous.slice(0, delta.value)
      else if (Array.isArray(previous)) previous.length = delta.value
      return
    }
    default:
      throw conversationError('ChatGPT returned an unsupported conversation delta.')
  }
}

function normalizeOperation(operation) {
  if (['add', 'append', 'patch', 'remove', 'replace', 'truncate'].includes(operation)) return operation
  throw conversationError('ChatGPT returned an unsupported conversation delta.')
}

function messageFrom(payload) {
  if (record(payload?.message)) {
    return {
      conversationId: typeof payload.conversation_id === 'string' ? payload.conversation_id : undefined,
      message: payload.message,
    }
  }
  if (record(payload?.v?.message)) {
    const conversationId = typeof payload.v.conversation_id === 'string'
      ? payload.v.conversation_id
      : typeof payload.conversation_id === 'string' ? payload.conversation_id : undefined
    return { conversationId, message: payload.v.message }
  }
  return undefined
}

function messageText(content) {
  if (!record(content)) return ''
  if (typeof content.text === 'string') return content.text
  if (Array.isArray(content.parts)) return content.parts.filter((part) => typeof part === 'string').join('\n')
  return ''
}

export function buildChatGptConversationBody({
  conversationId,
  parentMessageId,
  model,
  text,
  messageId,
  timezoneOffsetMin = new Date().getTimezoneOffset(),
}) {
  if (typeof model !== 'string' || !model.trim() || model.length > 256) {
    throw conversationError('A valid ChatGPT model slug is required.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (typeof parentMessageId !== 'string' || !parentMessageId.trim() || parentMessageId.length > 256) {
    throw conversationError('A valid ChatGPT parent message ID is required.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (typeof messageId !== 'string' || !messageId.trim() || messageId.length > 256) {
    throw conversationError('A valid ChatGPT message ID is required.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (typeof text !== 'string' || !text.trim()) {
    throw conversationError('Enter a message before starting a ChatGPT conversation.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (conversationId !== undefined &&
      (typeof conversationId !== 'string' || !conversationId.trim() || conversationId.length > 256)) {
    throw conversationError('Invalid ChatGPT conversation identifier.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }
  if (!Number.isSafeInteger(timezoneOffsetMin)) {
    throw conversationError('Invalid local timezone offset.', 'CHATGPT_CONSUMER_INVALID_REQUEST')
  }

  return {
    action: 'next',
    ...(conversationId === undefined ? {} : { conversation_id: conversationId }),
    conversation_mode: {
      kind: 'primary_assistant',
      history_and_training_disabled: false,
    },
    messages: [{
      author: { role: 'user' },
      content: { content_type: 'text', parts: [text] },
      id: messageId,
      metadata: {},
    }],
    model,
    parent_message_id: parentMessageId,
    stream: true,
    timezone_offset_min: timezoneOffsetMin,
  }
}

export class ChatGptConversationEventDecoder {
  constructor() {
    this.previousByChannel = new Map()
    this.previousDelta = { channel: 0, operation: 'add', path: '', value: undefined }
    this.assistantTextById = new Map()
    this.eventOffset = 0
    this.resumeToken = undefined
    this.resumeConversationId = undefined
  }

  consume(event) {
    if (!record(event) || typeof event.event !== 'string' || typeof event.data !== 'string') {
      throw conversationError('ChatGPT returned an invalid SSE event.')
    }
    if (event.data === '[DONE]') return { complete: true }
    this.eventOffset += 1
    if (event.event === 'delta_encoding') return { complete: false }

    let payload
    try { payload = JSON.parse(event.data) } catch {
      throw conversationError('ChatGPT returned an invalid conversation event.')
    }

    if (event.event === 'delta') {
      if (!record(payload)) throw conversationError('ChatGPT returned an invalid delta event.')
      const channel = typeof payload.c === 'number' ? payload.c : this.previousDelta.channel
      const path = typeof payload.p === 'string' ? payload.p : this.previousDelta.path
      const operation = typeof payload.o === 'string' ? normalizeOperation(payload.o) : this.previousDelta.operation
      const delta = { channel, operation, path, value: payload.v }
      this.previousDelta = delta
      const root = { value: this.previousByChannel.get(channel) }
      applyOperation(root, delta)
      this.previousByChannel.set(channel, root.value)
      payload = root.value
    }

    if (!record(payload)) return { complete: false }
    if (payload.type === 'resume_conversation_token') {
      if (typeof payload.token === 'string' && payload.token.length > 0 &&
          typeof payload.conversation_id === 'string' && payload.conversation_id.length > 0) {
        this.resumeToken = payload.token
        this.resumeConversationId = payload.conversation_id
      }
      return { complete: false }
    }

    if (payload.type === 'stream_handoff') {
      const options = Array.isArray(payload.options) ? payload.options : []
      if (!options.some((option) => record(option) && option.type === RESUME_OPTION)) {
        return { complete: false }
      }
      if (!this.resumeToken || !this.resumeConversationId) {
        throw conversationError('ChatGPT requested a stream handoff without a valid resume token.')
      }
      if (typeof payload.conversation_id === 'string' &&
          payload.conversation_id !== this.resumeConversationId) {
        throw conversationError('ChatGPT requested a stream handoff for a different conversation.')
      }
      return {
        complete: false,
        continuation: {
          conversationId: this.resumeConversationId,
          eventOffset: this.eventOffset,
          token: this.resumeToken,
        },
      }
    }

    if (event.event === 'message_stream_complete' || payload.type === 'message_stream_complete') {
      return { complete: true }
    }

    const envelope = messageFrom(payload)
    if (!envelope) return { complete: false }
    const { message, conversationId } = envelope
    if (!record(message.author) ||
        (message.author.role !== 'assistant' && message.author.role !== 'tool') ||
        typeof message.id !== 'string' || !message.id) return { complete: false }
    const metadata = record(message.metadata) ? message.metadata : undefined
    if (metadata?.is_visually_hidden_from_conversation === true) return { complete: false }
    const content = record(message.content) ? message.content : undefined
    if (message.author.role === 'tool' ||
        content?.content_type === 'thoughts' ||
        content?.content_type === 'reasoning_recap') return { complete: false }

    const fullText = messageText(content)
    const previous = this.assistantTextById.get(message.id) ?? ''
    const delta = fullText.startsWith(previous) ? fullText.slice(previous.length) : ''
    if (fullText.length >= previous.length && fullText.startsWith(previous)) {
      this.assistantTextById.set(message.id, fullText)
    }
    return {
      complete: false,
      ...(conversationId ? {
        conversationState: { conversationId, parentMessageId: message.id },
      } : {}),
      ...(delta ? { delta } : {}),
    }
  }
}
