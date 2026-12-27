import test from 'node:test'
import assert from 'node:assert/strict'
import {
  createChatGptConsumerAdapter,
  CHATGPT_CONSUMER_PROVIDER_ID,
} from '../../assets/engine/auth/chatgpt-consumer/adapter-core.mjs'

class MockLlmAdapter {}
class MockLlmError extends Error {
  constructor(message, code, details = {}) {
    super(message)
    this.code = code
    Object.assign(this, details)
  }
  static fromFailure(failure) {
    return new MockLlmError(failure.message, failure.code, failure)
  }
}

const grant = { accessToken: 'consumer-token', accountId: 'account-1' }
const catalog = {
  models: [{ slug: 'gpt-6', title: 'GPT-6' }],
  versions: [{ intelligence_presets: [{ model_slug: 'gpt-6-reasoning' }] }],
  defaultModelSlug: 'gpt-6',
  modelSlugs: ['gpt-6', 'gpt-6-reasoning'],
}

function makeAdapter({ transport, activeAccountId = 'account-1', storedGrant = grant } = {}) {
  const calls = []
  const mockTransport = transport ?? {
    listModels: async () => catalog,
    resolveModel: async (_grant, model) => model ?? 'gpt-6',
    async *streamConversation(_grant, request) {
      calls.push(request)
      yield { type: 'conversation-state', conversationId: 'conversation-1', parentMessageId: 'assistant-1' }
      yield { type: 'text-delta', delta: 'Hello' }
      yield { type: 'complete' }
    },
  }
  const adapter = createChatGptConsumerAdapter({
    LlmAdapter: MockLlmAdapter,
    LlmError: MockLlmError,
    store: { store: { load: async (accountId) => accountId === 'account-1' ? storedGrant : null } },
    getActiveAccountId: async () => activeAccountId,
    transport: mockTransport,
  })
  return { adapter, calls, transport: mockTransport }
}

test('exposes ChatGPT Consumer model catalog through the direct LlmAdapter seam', async () => {
  const { adapter } = makeAdapter()
  assert.deepEqual(adapter.providerInfo(CHATGPT_CONSUMER_PROVIDER_ID), {
    id: CHATGPT_CONSUMER_PROVIDER_ID,
    name: 'ChatGPT Consumer',
  })
  assert.deepEqual(await adapter.listModels(CHATGPT_CONSUMER_PROVIDER_ID), [
    { provider: CHATGPT_CONSUMER_PROVIDER_ID, id: 'gpt-6', name: 'GPT-6', inputModalities: ['text'] },
    { provider: CHATGPT_CONSUMER_PROVIDER_ID, id: 'gpt-6-reasoning', name: 'gpt-6-reasoning', inputModalities: ['text'] },
  ])
  assert.deepEqual(await adapter.resolveModel(CHATGPT_CONSUMER_PROVIDER_ID, 'gpt-6'), {
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    id: 'gpt-6',
    name: 'GPT-6',
    inputModalities: ['text'],
  })
})

test('streams text and persists ChatGPT conversation cursor in ReplayEnvelope', async () => {
  const { adapter, calls } = makeAdapter()
  const chunks = []
  for await (const chunk of adapter.stream({
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    model: 'gpt-6',
    messages: [
      { role: 'system', content: [{ type: 'text', text: 'Be concise.' }] },
      { role: 'user', content: [{ type: 'text', text: 'Hello' }] },
    ],
  })) chunks.push(chunk)

  assert.deepEqual(calls[0], {
    model: 'gpt-6',
    text: 'System instructions:\nBe concise.\n\nUser message:\nHello',
  })
  assert.deepEqual(chunks.slice(0, 3), [
    { type: 'block-start', index: 0, blockType: 'text' },
    { type: 'text-delta', index: 0, text: 'Hello' },
    { type: 'block-end', index: 0, block: { type: 'text', text: 'Hello' } },
  ])
  const finish = chunks.at(-1)
  assert.equal(finish.type, 'finish')
  assert.deepEqual(finish.reason, { kind: 'stop' })
  assert.deepEqual(finish.replayState.response, {
    conversationId: 'conversation-1',
    parentMessageId: 'assistant-1',
    systemPromptHash: finish.replayState.response.systemPromptHash,
    model: 'gpt-6',
  })
  assert.match(finish.replayState.response.systemPromptHash, /^[a-f0-9]{64}$/)
})

test('replays conversation ID and parent message ID on the next DSH turn', async () => {
  const { adapter, calls } = makeAdapter()
  const system = { role: 'system', content: [{ type: 'text', text: 'Be concise.' }] }
  const firstChunks = []
  for await (const chunk of adapter.stream({
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    model: 'gpt-6',
    messages: [system, { role: 'user', content: [{ type: 'text', text: 'First' }] }],
  })) firstChunks.push(chunk)
  const replayState = firstChunks.at(-1).replayState

  for await (const _chunk of adapter.stream({
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    model: 'gpt-6',
    messages: [
      system,
      { role: 'user', content: [{ type: 'text', text: 'First' }] },
      {
        role: 'assistant',
        content: [{ type: 'text', text: 'Hello' }],
        source: { kind: 'model', provider: CHATGPT_CONSUMER_PROVIDER_ID, model: 'gpt-6', replayState },
      },
      { role: 'user', content: [{ type: 'text', text: 'Second' }] },
    ],
  })) {}

  assert.deepEqual(calls[1], {
    model: 'gpt-6',
    text: 'Second',
    conversationId: 'conversation-1',
    parentMessageId: 'assistant-1',
  })
})

test('fails closed on cross-provider history, tools and unsupported generation options', async (t) => {
  const { adapter } = makeAdapter()
  const base = {
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    model: 'gpt-6',
    messages: [{ role: 'user', content: [{ type: 'text', text: 'Hello' }] }],
  }
  await t.test('cross-provider transcript', async () => {
    await assert.rejects(async () => {
      for await (const _chunk of adapter.stream({
        ...base,
        messages: [
          { role: 'assistant', content: [{ type: 'text', text: 'Earlier' }], source: { provider: 'anthropic' } },
          { role: 'user', content: [{ type: 'text', text: 'Continue' }] },
        ],
      })) {}
    }, (error) => error.code === 'INVALID_REQUEST')
  })
  await t.test('tool schemas', async () => {
    await assert.rejects(async () => {
      for await (const _chunk of adapter.stream({ ...base, tools: [{ name: 'search' }] })) {}
    }, (error) => error.code === 'UNSUPPORTED_OPTION')
  })
  await t.test('temperature override', async () => {
    await assert.rejects(async () => {
      for await (const _chunk of adapter.stream({ ...base, temperature: 0.2 })) {}
    }, (error) => error.code === 'UNSUPPORTED_OPTION')
  })
  await t.test('image block', async () => {
    await assert.rejects(async () => {
      for await (const _chunk of adapter.stream({
        ...base,
        messages: [{ role: 'user', content: [{ type: 'image', url: 'https://example.invalid/image' }] }],
      })) {}
    }, (error) => error.code === 'UNSUPPORTED_CONTENT')
  })
})

test('rejects a changed system prompt during a replayed conversation', async () => {
  const { adapter } = makeAdapter()
  const first = []
  for await (const chunk of adapter.stream({
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    model: 'gpt-6',
    messages: [
      { role: 'system', content: [{ type: 'text', text: 'System A' }] },
      { role: 'user', content: [{ type: 'text', text: 'Hello' }] },
    ],
  })) first.push(chunk)
  const replayState = first.at(-1).replayState
  await assert.rejects(async () => {
    for await (const _chunk of adapter.stream({
      provider: CHATGPT_CONSUMER_PROVIDER_ID,
      model: 'gpt-6',
      messages: [
        { role: 'system', content: [{ type: 'text', text: 'System B' }] },
        { role: 'user', content: [{ type: 'text', text: 'Hello' }] },
        {
          role: 'assistant',
          content: [{ type: 'text', text: 'Hello' }],
          source: { provider: CHATGPT_CONSUMER_PROVIDER_ID, replayState },
        },
        { role: 'user', content: [{ type: 'text', text: 'Continue' }] },
      ],
    })) {}
  }, (error) => error.code === 'INVALID_REPLAY_STATE')
})

test('lists no models while the account is absent, still refusing requests', async () => {
  const { adapter } = makeAdapter({ storedGrant: null })
  // The app must be able to list the provider group before sign-in; the
  // catalog simply has no entries, and a real request is still refused.
  assert.deepEqual(await adapter.listModels(CHATGPT_CONSUMER_PROVIDER_ID), [])
  await assert.rejects(
    adapter.resolveModel(CHATGPT_CONSUMER_PROVIDER_ID, 'gpt-6'),
    (error) => error.code === 'MISSING_CREDENTIAL',
  )
})

test('maps first-party integrity challenge to a stable provider-specific error', async () => {
  const { adapter } = makeAdapter({
    transport: {
      listModels: async () => catalog,
      resolveModel: async (_grant, model) => model,
      async *streamConversation() {
        throw Object.assign(new Error('interactive challenge required'), {
          code: 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
          status: 403,
        })
      },
    },
  })
  await assert.rejects(async () => {
    for await (const _chunk of adapter.stream({
      provider: CHATGPT_CONSUMER_PROVIDER_ID,
      model: 'gpt-6',
      messages: [{ role: 'user', content: [{ type: 'text', text: 'Hello' }] }],
    })) {}
  }, (error) => error.code === 'CHATGPT_INTEGRITY_REQUIRED' && error.status === 403)
})

// A missing model must resolve once and that exact slug must be used for both request and replay.
test('uses the resolved default model for generation and replay state', async () => {
  const { adapter, calls } = makeAdapter()
  const chunks = []
  for await (const chunk of adapter.stream({
    provider: CHATGPT_CONSUMER_PROVIDER_ID,
    messages: [{ role: 'user', content: [{ type: 'text', text: 'Use the default model' }] }],
  })) chunks.push(chunk)

  assert.equal(calls[0].model, 'gpt-6')
  assert.equal(chunks.at(-1).replayState.response.model, 'gpt-6')
})
