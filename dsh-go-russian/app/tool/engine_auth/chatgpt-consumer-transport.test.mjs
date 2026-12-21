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

test('usage request uses the verified Android consumer route and app-brand header', async () => {
  let observed
  const rawUsage = {
    plan_type: 'free',
    primary_window: { used_percent: 37, limit_window_seconds: 18000 },
    secondary_window: null,
  }
  const transport = createChatGptConsumerTransport({
    fetchImpl: async (url, init) => {
      observed = { url, init }
      return jsonResponse(rawUsage)
    },
  })

  assert.deepEqual(await transport.getUsage(grant), rawUsage)
  assert.equal(observed.url, CHATGPT_CONSUMER_ORIGIN + '/backend-api/wham/usage')
  assert.equal(observed.init.method, 'GET')
  assert.equal(observed.init.redirect, 'error')
  assert.equal(observed.init.credentials, 'omit')
  assert.equal(observed.init.headers.Authorization, 'Bearer consumer-access-token')
  assert.equal(observed.init.headers['OAI-App-Brand'], 'chatgpt')
  assert.equal(observed.init.headers['ChatGPT-Account-Id'], undefined)
  assert.equal(observed.init.headers.DPoP, undefined)
})

test('DPoP-bound grants use the native signer and omit unverified ath', async () => {
  const proofs = []
  let headers
  const transport = createChatGptConsumerTransport({
    clock: () => 1_800_000_000_000,
    createId: () => 'proof-id',
    store: { dpop: { createProof: async (input) => { proofs.push(input); return 'header.payload.signature' } } },
    fetchImpl: async (_url, init) => { headers = init.headers; return jsonResponse({ plan_type: 'free' }) },
  })

  await transport.getUsage({ ...grant, tokenType: 'DPoP', userId: 'user-123' })
  assert.equal(headers.DPoP, 'header.payload.signature')
  assert.deepEqual(proofs, [{
    accountId: 'user-123',
    htm: 'GET',
    htu: CHATGPT_CONSUMER_ORIGIN + '/backend-api/wham/usage',
    iat: 1_800_000_000,
    jti: 'proof-id',
  }])
  assert.equal(Object.hasOwn(proofs[0], 'ath'), false)
})

test('rejects missing grants, whitespace tokens and malformed usage responses', async () => {
  const transport = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse([]),
  })
  await assert.rejects(transport.getUsage(null), (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.getUsage({ ...grant, accessToken: 'token with spaces' }),
    (error) => error.code === 'CHATGPT_CONSUMER_AUTH_REQUIRED')
  await assert.rejects(transport.getUsage(grant), (error) => error.code === 'CHATGPT_CONSUMER_MALFORMED_RESPONSE')
})

test('does not forward upstream error text', async () => {
  const transport = createChatGptConsumerTransport({
    fetchImpl: async () => jsonResponse({ error: 'secret-bearing upstream detail' }, 401),
  })
  await assert.rejects(transport.getUsage(grant), (error) => {
    assert.equal(error.code, 'CHATGPT_CONSUMER_AUTH_REQUIRED')
    assert.equal(error.message.includes('secret-bearing'), false)
    return true
  })
})
