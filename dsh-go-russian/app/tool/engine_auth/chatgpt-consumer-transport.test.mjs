import test from 'node:test'
import assert from 'node:assert/strict'
import { createChatGptConsumerTransport, CHATGPT_CONSUMER_ORIGIN } from '../../assets/engine/auth/chatgpt-consumer/transport.mjs'

const grant = {
  accessToken: 'consumer-access-token',
  accountId: 'account-123',
  tokenType: 'Bearer',
}

function jsonResponse(value, status = 200, headers = {}) {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: { get: (name) => headers[name.toLowerCase()] ?? null },
    json: async () => value,
  }
}

function assertAccountHeaders(init) {
  assert.equal(init.headers.Authorization, 'Bearer consumer-access-token')
  assert.equal(init.headers['ChatGPT-Account-Id'], 'account-123')
}

test('model discovery uses the Valdi-confirmed Android route and validates the default slug', async () => {
  let observed
  const catalog = {
    default_model_slug: 'gpt-6',
    models: [
      { slug: 'gpt-6', title: 'GPT-6', intelligence_presets: [] },
      { slug: 'gpt-6-mini', title: 'GPT-6 mini' },
      { slug: 'gpt-6', title: 'duplicate' },
      { title: 'missing slug' },
    ],
    versions: [{ intelligence_presets: [{ model_slug: 'gpt-6-reasoning' }] }],
  }
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => { observed = { url, init }; return jsonResponse(catalog) },
  })

  assert.deepEqual(await transport.listModels(grant), {
    models: catalog.models,
    versions: catalog.versions,
    defaultModelSlug: 'gpt-6',
    modelSlugs: ['gpt-6', 'gpt-6-mini', 'gpt-6-reasoning'],
  })
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true')
  assert.equal(observed.init.method, 'GET')
  assert.equal(observed.init.redirect, 'error')
  assert.equal(observed.init.credentials, 'omit')
  assertAccountHeaders(observed.init)
})

test('conversation parent lookup encodes the ID and returns current_node only', async () => {
  let observed
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => {
      observed = { url, init }
      return jsonResponse({ current_node: 'parent-node', messages: [{ content: 'not copied' }] })
    },
  })
  assert.deepEqual(await transport.getConversation(grant, 'conversation/id'), { currentNode: 'parent-node' })
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/conversation/conversation%2Fid')
  assertAccountHeaders(observed.init)
})

test('requirements request proceeds only when the server returns a token without a challenge', async () => {
  let observed
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => {
      observed = { url, init }
      return jsonResponse({ token: 'sentinel-token' })
    },
  })
  assert.deepEqual(await transport.checkRequirements(grant), {
    token: 'sentinel-token',
    headerName: 'OpenAI-Sentinel-Chat-Requirements-Token',
  })
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/sentinel/chat-requirements')
  assert.equal(observed.init.method, 'POST')
  assert.equal(observed.init.body, '{}')
  assert.equal(observed.init.headers['Content-Type'], 'application/json')
  assertAccountHeaders(observed.init)
})

test('requirements challenges fail closed without attempting to solve them', async (t) => {
  for (const challenge of [
    { turnstile: { required: true } },
    { proofofwork: { required: true } },
    { so: { required: true } },
  ]) {
    await t.test(JSON.stringify(challenge), async () => {
      let requested = false
      const transport = createChatGptConsumerTransport({
        fetchImpl: async () => {
          requested = true
          return jsonResponse({ token: 'sentinel-token', ...challenge })
        },
      })
      await assert.rejects(
        transport.checkRequirements(grant),
        (error) => error.code === 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
      )
      assert.equal(requested, true)
    })
  }
})

test('requirements challenge descriptors with required=false do not block the public fallback', async () => {
  const transport = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({
      token: 'sentinel-token',
      turnstile: { required: false },
      proofofwork: { required: false },
      so: { required: false },
    }),
  })
  assert.equal((await transport.checkRequirements(grant)).token, 'sentinel-token')
})

test('usage request uses the confirmed Android route and app-brand header without interpreting the DTO', async () => {
  let observed
  const rawUsage = {
    rateLimit: {
      primaryWindow: { usedPercent: 37, limitWindowSeconds: 18000, resetAfterSeconds: 1200 },
      secondaryWindow: null,
    },
    credits: { unlimited: false, balance: '12' },
  }
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => { observed = { url, init }; return jsonResponse(rawUsage) },
  })
  assert.deepEqual(await transport.getUsage(grant), rawUsage)
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/wham/usage')
  assert.equal(observed.init.headers['OAI-App-Brand'], 'chatgpt')
  assertAccountHeaders(observed.init)
})

test('rejects missing grants, whitespace tokens and malformed responses', async () => {
  const transport = createChatGptConsumerTransport({ fetchImpl: async () => jsonResponse([]) })
  await assert.rejects(transport.listModels(null), (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.listModels({ ...grant, accessToken: 'token with spaces' }),
    (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.listModels(grant), (error) => error.code === 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
})

test('does not forward upstream error text and fails on Cloudflare challenge headers', async () => {
  const failing = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({ error: 'secret-bearing upstream detail' }, 401),
  })
  await assert.rejects(failing.listModels(grant), (error) => {
    assert.equal(error.code, 'CHATGPT_CONSUMER_AUTH_REQUIRED')
    assert.equal(error.message.includes('secret-bearing'), false)
    return true
  })

  const challenged = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({}, 200, { 'cf-mitigated': 'challenge' }),
  })
  await assert.rejects(challenged.listModels(grant),
    (error) => error.code === 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED')
})

test('streams a text turn and resumes a Valdi stream_handoff with its Conduit token', async () => {
  const calls = []
  let attributionCalls = 0
  const ids = ['parent-message-id', 'user-message-id']
  const encoder = new TextEncoder()
  const firstStream = new ReadableStream({
    start(controller) {
      controller.enqueue(encoder.encode(
        'event: message\ndata: {"type":"resume_conversation_token","token":"resume-secret","conversation_id":"conversation-1"}\n\n' +
        'event: message\ndata: {"type":"stream_handoff","conversation_id":"conversation-1","options":[{"type":"resume_sse_endpoint"}]}\n\n',
      ))
      controller.close()
    },
  })
  const resumedStream = new ReadableStream({
    start(controller) {
      controller.enqueue(encoder.encode(
        'event: message\ndata: {"conversation_id":"conversation-1","message":{"author":{"role":"assistant"},"id":"assistant-message-id","content":{"content_type":"text","text":"Hello from ChatGPT"}}}\n\n' +
        'event: message_stream_complete\ndata: {}\n\n',
      ))
      controller.close()
    },
  })
  const catalog = {
    default_model_slug: 'gpt-6',
    models: [{ slug: 'gpt-6' }],
    versions: [],
  }
  const transport = createChatGptConsumerTransport({
    createId: () => ids.shift(),
    attributionHeaders: () => { attributionCalls += 1; return { 'X-DSH-Attribution': 'dsh-test' } },
    fetchImpl: async (url, init) => {
      calls.push({ url, init })
      if (calls.length === 1) return jsonResponse(catalog)
      if (calls.length === 2) return jsonResponse({ token: 'requirements-token' })
      if (calls.length === 3) return {
        ok: true, status: 200, headers: { get: () => null }, body: firstStream,
      }
      if (calls.length === 4) return {
        ok: true, status: 200, headers: { get: () => null }, body: resumedStream,
      }
      throw new Error('unexpected request')
    },
  })

  const events = []
  for await (const event of transport.streamConversation(grant, { model: 'gpt-6', text: 'Hello' })) {
    events.push(event)
  }
  assert.deepEqual(events, [
    { type: 'conversation-state', conversationId: 'conversation-1', parentMessageId: 'assistant-message-id' },
    { type: 'text-delta', delta: 'Hello from ChatGPT' },
    { type: 'complete' },
  ])
  assert.equal(calls.length, 4)
  assert.equal(attributionCalls, 4)
  for (const call of calls) assert.equal(call.init.headers['X-DSH-Attribution'], 'dsh-test')
  assert.equal(calls[3].url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/f/conversation/resume')
  assert.deepEqual(JSON.parse(calls[2].init.body), {
    action: 'next',
    conversation_mode: { kind: 'primary_assistant', history_and_training_disabled: false },
    messages: [{
      author: { role: 'user' },
      content: { content_type: 'text', parts: ['Hello'] },
      id: 'user-message-id',
      metadata: {},
    }],
    model: 'gpt-6',
    parent_message_id: 'parent-message-id',
    stream: true,
    timezone_offset_min: new Date().getTimezoneOffset(),
  })
  assert.deepEqual(JSON.parse(calls[3].init.body), {
    conversation_id: 'conversation-1',
    model: 'gpt-6',
    offset: 2,
    stream: true,
  })
  assert.equal(calls[2].init.headers['OpenAI-Sentinel-Chat-Requirements-Token'], 'requirements-token')
  assert.equal(calls[2].init.headers['X-Sentinel-Payload'], undefined)
  assert.equal(calls[2].init.headers['x-conduit-token'], undefined)
  assert.equal(calls[3].init.headers['x-conduit-token'], 'resume-secret')
})
