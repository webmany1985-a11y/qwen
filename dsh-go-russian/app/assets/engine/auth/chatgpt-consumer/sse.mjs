// SPDX-License-Identifier: MIT
// Minimal SSE framing for the ChatGPT consumer transport. This parses only
// the event envelope; message delta semantics and WebSocket handoff are kept
// separate until their complete wire contracts are verified.

function streamError(message, code = 'CHATGPT_CONSUMER_STREAM_MALFORMED') {
  return Object.assign(new Error(message), { code })
}

export async function* readSseEvents(body, { signal, maxFrameBytes = 1024 * 1024 } = {}) {
  if (!body || typeof body.getReader !== 'function') {
    throw streamError('The ChatGPT consumer response has no readable stream.')
  }
  if (!Number.isSafeInteger(maxFrameBytes) || maxFrameBytes < 1 || maxFrameBytes > 8 * 1024 * 1024) {
    throw new TypeError('maxFrameBytes must be an integer from 1 through 8388608')
  }

  const reader = body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let streamFinished = false
  let eventName = ''
  let dataLines = []
  let dataBytes = 0

  const dispatch = () => {
    if (!dataLines.length) {
      eventName = ''
      dataBytes = 0
      return null
    }
    const result = { event: eventName || 'message', data: dataLines.join('\n') }
    eventName = ''
    dataLines = []
    dataBytes = 0
    return result
  }

  const consumeLine = (rawLine) => {
    const line = rawLine.endsWith('\r') ? rawLine.slice(0, -1) : rawLine
    if (line === '') return dispatch()
    if (line.startsWith(':')) return null
    const separator = line.indexOf(':')
    const field = separator < 0 ? line : line.slice(0, separator)
    let value = separator < 0 ? '' : line.slice(separator + 1)
    if (value.startsWith(' ')) value = value.slice(1)
    if (field === 'event') {
      eventName = value
    } else if (field === 'data') {
      const bytes = Buffer.byteLength(value, 'utf8') + (dataLines.length ? 1 : 0)
      dataBytes += bytes
      if (dataBytes > maxFrameBytes) throw streamError('The ChatGPT consumer SSE event is too large.')
      dataLines.push(value)
    }
    return null
  }

  const onAbort = () => { void reader.cancel(signal.reason).catch(() => {}) }
  signal?.addEventListener('abort', onAbort, { once: true })
  try {
    while (true) {
      signal?.throwIfAborted()
      const { value, done } = await reader.read()
      signal?.throwIfAborted()
      if (done) { streamFinished = true; break }
      buffer += decoder.decode(value, { stream: true })
      let newline
      while ((newline = buffer.indexOf('\n')) !== -1) {
        const line = buffer.slice(0, newline)
        buffer = buffer.slice(newline + 1)
        const event = consumeLine(line)
        if (event) yield event
      }
      if (Buffer.byteLength(buffer, 'utf8') + dataBytes > maxFrameBytes) {
        throw streamError('The ChatGPT consumer SSE event is too large.')
      }
    }
    buffer += decoder.decode()
    if (buffer.length) {
      const event = consumeLine(buffer)
      if (event) yield event
    }
    const finalEvent = dispatch()
    if (finalEvent) yield finalEvent
    signal?.throwIfAborted()
  } catch (error) {
    if (signal?.aborted) throw signal.reason ?? error
    throw error
  } finally {
    signal?.removeEventListener('abort', onAbort)
    if (!streamFinished) {
      try { await reader.cancel() } catch { /* cancellation is best-effort */ }
    }
    try { reader.releaseLock() } catch { /* the stream may already be cancelled */ }
  }
}
