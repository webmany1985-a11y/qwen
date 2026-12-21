import test from 'node:test'
import assert from 'node:assert/strict'
import { createChatGptConsumerTransport, CHATGPT_CONSUMER_ORIGIN } from '../../assets/engine/auth/chatgpt-consumer/transport.mjs'

const grant = {
  accessToken: 'consumer-access-token',
  accountId: 'account-123',
  tokenType: 'Bearer',
}

function jsonResponse(value, status = 200) {
  return { ok: status >= 200 && status < 300, status, json: async () => value }
}

test('model catalog uses the verified Android consumer route and account headers', async () => {
  let observed
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => {
      observed = { url, init }
      return jsonResponse({
        default_model_slug: 'gpt-6',
        models: [
          { slug: 'gpt-6', title: 'GPT-6' },
          { slug: 'gpt-6-mini' },
          { slug: 'gpt-6', title: 'duplicate' },
          { title: 'missing slug' },
        ],
      })
    },
  })

  const result = await transport.listModels(grant)
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true')
  assert.equal(observed.init.method, 'GET')
  assert.equal(observed.init.redirect, 'error')
  assert.equal(observed.init.credentials, 'omit')
  assert.equal(observed.init.headers.Authorization, 'Bearer consumer-access-token')
  assert.equal(observed.init.headers['ChatGPT-Account-Id'], 'account-123')
  assert.equal(observed.init.headers.DPoP, undefined)
  assert.deepEqual(result, {
    models: [
      { id: 'gpt-6', name: 'GPT-6', input: ['text'], output: ['text'] },
      { id: 'gpt-6-mini', name: 'gpt-6-mini', input: ['text'], output: ['text'] },
    ],
    defaultModel: 'gpt-6',
  })
})

test('DPoP proof is attached only for a DPoP-bound grant and excludes unverified ath', async () => {
  const proofs = []
  let headers
  const transport = createChatGptConsumerTransport({
    clock: () => 1_800_000_000_000,
    createId: () => 'proof-id',
    store: { dpop: { createProof: async (input) => { proofs.push(input); return 'header.payload.signature' } } },
    fetchImpl: async (_url, init) => { headers = init.headers; return jsonResponse({ token: 'sentinel-token' }) },
  })

  await transport.checkRequirements({ ...grant, tokenType: 'DPoP', userId: 'user-123' })
  assert.equal(headers.DPoP, 'header.payload.signature')
  assert.deepEqual(proofs, [{
    accountId: 'user-123',
    htm: 'POST',
    htu: CHATGPT_CONSUMER_ORIGIN + '/backend-api/sentinel/chat-requirements',
    iat: 1_800_000_000,
    jti: 'proof-id',
  }])
  assert.equal(Object.hasOwn(proofs[0], 'ath'), false)
})

test('requirements gate fails closed when any first-party challenge is required', async (t) => {
  for (const challenge of [
    { turnstile: { required: true } },
    { proofofwork: { required: true } },
    { so: { required: true } },
    { force_login: true },
  ]) {
    await t.test(JSON.stringify(challenge), async () => {
      const transport = createChatGptConsumerTransport({
        fetchImpl: async (_url, init) => {
          assert.equal(init.method, 'POST')
          assert.equal(init.body, '{}')
          return jsonResponse({ token: 'sentinel-token', ...challenge })
        },
      })
      await assert.rejects(
        transport.checkRequirements(grant),
        (error) => error.code === 'CHATGPT_CONSUMER_CHALLENGE_REQUIRED',
      )
    })
  }
})

test('conversation lookup returns only the verified current_node field', async () => {
  let requested
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url) => {
      requested = url
      return jsonResponse({ current_node: 'parent-node', messages: [{ content: 'not copied' }] })
    },
  })
  assert.deepEqual(await transport.getConversation(grant, 'conversation/id'), { currentNode: 'parent-node' })
  assert.equal(requested, CHATGPT_CONSUMER_ORIGIN + '/backend-api/conversation/conversation%2Fid')
})

test('rejects missing grants, whitespace tokens and malformed model responses', async () => {
  const transport = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({ models: [] }),
  })
  await assert.rejects(transport.listModels(null), (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.listModels({ ...grant, accessToken: 'token with spaces' }),
    (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.listModels(grant), (error) => error.code === 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
})

test('does not forward upstream error text or accept a foreign origin', async () => {
  const failing = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({ error: 'secret-bearing upstream detail' }, 401),
  })
  await assert.rejects(failing.listModels(grant), (error) => {
    assert.equal(error.code, 'CHATGPT_CONSUMER_AUTH_REQUIRED')
    assert.equal(error.message.includes('secret-bearing'), false)
    return true
  })

  let requested
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url) => { requested = url; return jsonResponse({ current_node: 'safe-node' }) },
  })
  await transport.getConversation(grant, 'https://evil.example/x')
  assert.equal(new URL(requested).origin, CHATGPT_CONSUMER_ORIGIN)
  assert.equal(new URL(requested).pathname, '/backend-api/conversation/https%3A%2F%2Fevil.example%2Fx')
})
