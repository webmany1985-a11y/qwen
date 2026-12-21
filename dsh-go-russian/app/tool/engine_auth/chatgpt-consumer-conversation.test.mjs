import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildChatGptConversationBody,
  ChatGptConversationEventDecoder,
} from '../../assets/engine/auth/chatgpt-consumer/conversation.mjs'

test('builds the verified text-only primary assistant request body', () => {
  assert.deepEqual(buildChatGptConversationBody({
    conversationId: 'conversation-1',
    parentMessageId: 'parent-1',
    model: 'gpt-6',
    text: 'Hello',
    messageId: 'message-1',
    timezoneOffsetMin: -120,
  }), {
    action: 'next',
    conversation_id: 'conversation-1',
    conversation_mode: {
      kind: 'primary_assistant',
      history_and_training_disabled: false,
    },
    messages: [{
      author: { role: 'user' },
      content: { content_type: 'text', parts: ['Hello'] },
      id: 'message-1',
      metadata: {},
    }],
    model: 'gpt-6',
    parent_message_id: 'parent-1',
    stream: true,
    timezone_offset_min: -120,
  })
})

test('builds a new conversation body without a conversation_id', () => {
  const body = buildChatGptConversationBody({
    parentMessageId: 'root-parent',
    model: 'gpt-6',
    text: 'Start',
    messageId: 'new-message',
    timezoneOffsetMin: 0,
  })
  assert.equal(Object.hasOwn(body, 'conversation_id'), false)
  assert.equal(body.parent_message_id, 'root-parent')
})

test('decodes assistant message deltas and suppresses duplicate prefixes', () => {
  const decoder = new ChatGptConversationEventDecoder()
  const first = decoder.consume({
    event: 'delta',
    data: JSON.stringify({
      c: 0, o: 'add', p: '',
      v: {
        conversation_id: 'conversation-1',
        message: {
          author: { role: 'assistant' },
          id: 'assistant-message-1',
          content: { content_type: 'text', text: 'Hello' },
        },
      },
    }),
  })
  assert.equal(first.delta, 'Hello')
  assert.deepEqual(first.conversationState, {
    conversationId: 'conversation-1',
    parentMessageId: 'assistant-message-1',
  })

  const second = decoder.consume({
    event: 'delta',
    data: JSON.stringify({ c: 0, o: 'append', p: '/message/content/text', v: ' world' }),
  })
  assert.equal(second.delta, ' world')
  assert.equal(second.conversationState.parentMessageId, 'assistant-message-1')
})

test('ignores delta-encoding metadata and filters tool or hidden messages', () => {
  const decoder = new ChatGptConversationEventDecoder()
  assert.deepEqual(decoder.consume({ event: 'delta_encoding', data: 'v1' }), { complete: false })
  assert.deepEqual(decoder.consume({
    event: 'message',
    data: JSON.stringify({ message: { author: { role: 'tool' }, id: 'tool-1', content: { text: 'hidden' } } }),
  }), { complete: false })
  assert.deepEqual(decoder.consume({
    event: 'message',
    data: JSON.stringify({
      message: {
        author: { role: 'assistant' }, id: 'hidden-1',
        metadata: { is_visually_hidden_from_conversation: true },
        content: { text: 'hidden' },
      },
    }),
  }), { complete: false })
})

test('tracks resume token and emits bounded stream-handoff continuation', () => {
  const decoder = new ChatGptConversationEventDecoder()
  assert.deepEqual(decoder.consume({
    event: 'message',
    data: JSON.stringify({
      type: 'resume_conversation_token',
      token: 'resume-secret',
      conversation_id: 'conversation-1',
    }),
  }), { complete: false })
  const handoff = decoder.consume({
    event: 'message',
    data: JSON.stringify({
      type: 'stream_handoff',
      conversation_id: 'conversation-1',
      options: [{ type: 'resume_sse_endpoint' }],
    }),
  })
  assert.deepEqual(handoff, {
    complete: false,
    continuation: {
      conversationId: 'conversation-1',
      eventOffset: 2,
      token: 'resume-secret',
    },
  })
})

test('rejects unsafe delta paths and unsupported operations', () => {
  const decoder = new ChatGptConversationEventDecoder()
  assert.throws(() => decoder.consume({
    event: 'delta',
    data: JSON.stringify({ c: 0, o: 'add', p: '/__proto__/polluted', v: true }),
  }), { code: 'CHATGPT_CONSUMER_STREAM_MALFORMED' })
  assert.throws(() => decoder.consume({
    event: 'delta',
    data: JSON.stringify({ c: 0, o: 'copy', p: '/message', v: {} }),
  }), { code: 'CHATGPT_CONSUMER_STREAM_MALFORMED' })
})

test('recognizes both terminal event and [DONE] sentinel', () => {
  const decoder = new ChatGptConversationEventDecoder()
  assert.deepEqual(decoder.consume({ event: 'message_stream_complete', data: '{}' }), { complete: true })
  assert.deepEqual(decoder.consume({ event: 'message', data: '[DONE]' }), { complete: true })
})
