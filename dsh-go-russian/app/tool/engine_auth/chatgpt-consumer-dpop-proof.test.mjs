import test from 'node:test'
import assert from 'node:assert/strict'
import { createChatGptConsumerDpopProof } from '../../assets/engine/auth/chatgpt-consumer/dpop-proof.mjs'

const grant = { accountId: 'account-1', accessToken: 'access-token' }
const proof = 'header.payload.signature'

function signer(returned = proof) {
  const calls = []
  return {
    calls,
    dpop: { createProof: async (input) => { calls.push(input); return returned } },
  }
}

test('builds a request-bound native proof input with normalized htu', async () => {
  const mock = signer()
  const result = await createChatGptConsumerDpopProof({
    dpop: mock.dpop,
    grant,
    method: 'post',
    url: 'https://android.chat.openai.com/backend-api/conversation?x=1#fragment',
    now: () => 1_800_000_123_456,
    createId: () => 'jti-1',
  })
  assert.equal(result, proof)
  assert.deepEqual(mock.calls[0], {
    accountId: 'account-1',
    htm: 'POST',
    htu: 'https://android.chat.openai.com/backend-api/conversation',
    iat: 1_800_000_123,
    jti: 'jti-1',
  })
})

test('includes ath only when the endpoint caller explicitly requests it', async () => {
  const mock = signer()
  await createChatGptConsumerDpopProof({
    dpop: mock.dpop, grant, method: 'GET',
    url: 'https://android.chat.openai.com/backend-api/wham/usage',
    includeAth: true, now: () => 1_800_000_000_000, createId: () => 'jti-2',
  })
  assert.deepEqual(mock.calls[0], {
    accountId: 'account-1', htm: 'GET',
    htu: 'https://android.chat.openai.com/backend-api/wham/usage',
    iat: 1_800_000_000, jti: 'jti-2', accessTokenForAth: 'access-token',
  })
})

test('omits ath by default and uppercases the method', async () => {
  const mock = signer()
  await createChatGptConsumerDpopProof({
    dpop: mock.dpop, grant, method: 'patch',
    url: 'https://android.chat.openai.com/backend-api/models',
    now: () => 1_800_000_000_000, createId: () => 'jti-3',
  })
  assert.equal(mock.calls[0].htm, 'PATCH')
  assert.equal(Object.hasOwn(mock.calls[0], 'accessTokenForAth'), false)
})

test('rejects invalid URLs, methods, grants and clock values', async () => {
  const mock = signer()
  const call = (overrides = {}) => createChatGptConsumerDpopProof({
    dpop: mock.dpop, grant, method: 'GET',
    url: 'https://android.chat.openai.com/backend-api/models',
    now: () => 1_800_000_000_000, createId: () => 'jti', ...overrides,
  })
  await assert.rejects(call({ url: 'http://android.chat.openai.com/path' }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ url: 'https://user:pass@android.chat.openai.com/path' }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ method: 'bad method' }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ grant: { accountId: ' ', accessToken: 'x' } }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ now: () => Number.NaN }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
})

test('rejects invalid native identifier and account bounds before signing', async () => {
  const mock = signer()
  const call = (overrides = {}) => createChatGptConsumerDpopProof({
    dpop: mock.dpop, grant, method: 'GET',
    url: 'https://android.chat.openai.com/backend-api/models',
    now: () => 1_800_000_000_000, createId: () => 'jti', ...overrides,
  })
  await assert.rejects(call({ createId: () => 'bad\\u0000jti' }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ grant: { accountId: 'a'.repeat(1025), accessToken: 'token' } }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  await assert.rejects(call({ includeAth: 'yes' }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  assert.equal(mock.calls.length, 0)
})

test('fails closed on malformed native proofs and signer errors', async () => {
  const malformed = signer('not-a-jwt')
  await assert.rejects(createChatGptConsumerDpopProof({
    dpop: malformed.dpop, grant, method: 'GET',
    url: 'https://android.chat.openai.com/path',
    now: () => 1_800_000_000_000, createId: () => 'jti',
  }), { code: 'CHATGPT_CONSUMER_INVALID_DPOP_REQUEST' })
  const broken = { createProof: async () => { throw new Error('native failure') } }
  await assert.rejects(createChatGptConsumerDpopProof({
    dpop: broken, grant, method: 'GET',
    url: 'https://android.chat.openai.com/path',
    now: () => 1_800_000_000_000, createId: () => 'jti',
  }), { code: 'CHATGPT_CONSUMER_DPOP_SIGNING_FAILED' })
})
