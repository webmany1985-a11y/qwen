import test from 'node:test'
import assert from 'node:assert/strict'
import { readSseEvents } from '../../assets/engine/auth/chatgpt-consumer/sse.mjs'

function streamOf(chunks) {
  let index = 0
  return new ReadableStream({
    pull(controller) {
      if (index >= chunks.length) return controller.close()
      controller.enqueue(new TextEncoder().encode(chunks[index++]))
    },
  })
}

test('reads SSE frames across chunk boundaries and joins data lines', async () => {
  const events = []
  for await (const event of readSseEvents(streamOf([
    ': keep-alive\nevent: delta\nda',
    'ta: {"text":\ndata: "hello"}\n\nevent: message_stream_complete\ndata: [DONE]\n\n',
  ]))) events.push(event)
  assert.deepEqual(events, [
    { event: 'delta', data: '{"text":\n"hello"}' },
    { event: 'message_stream_complete', data: '[DONE]' },
  ])
})

test('ignores comments and unknown SSE fields', async () => {
  const events = []
  for await (const event of readSseEvents(streamOf([
    ': comment\nretry: 500\nid: ignored\ndata: plain text\n\n',
  ]))) events.push(event)
  assert.deepEqual(events, [{ event: 'message', data: 'plain text' }])
})

test('dispatches the final event when the stream ends without a blank line', async () => {
  const events = []
  for await (const event of readSseEvents(streamOf(['data: final-frame']))) events.push(event)
  assert.deepEqual(events, [{ event: 'message', data: 'final-frame' }])
})

test('rejects oversized frames before yielding them', async () => {
  await assert.rejects(async () => {
    for await (const _event of readSseEvents(streamOf(['data: 123456789\n\n']), { maxFrameBytes: 4 })) {
      // No frame should be yielded.
    }
  }, (error) => error.code === 'CHATGPT_CONSUMER_STREAM_MALFORMED')
})

test('honors an already-aborted request signal', async () => {
  const controller = new AbortController()
  controller.abort(new Error('cancelled'))
  await assert.rejects(async () => {
    for await (const _event of readSseEvents(streamOf(['data: ignored\n\n']), { signal: controller.signal })) {
      // The aborted stream must not emit.
    }
  }, /cancelled/)
})
