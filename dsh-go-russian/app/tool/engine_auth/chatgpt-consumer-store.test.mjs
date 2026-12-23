import assert from 'node:assert/strict'
import { createHmac, randomBytes, randomUUID } from 'node:crypto'
import { createServer } from 'node:net'
import test from 'node:test'

const [IDENTIFY, LOAD, SAVE, CLEAR, DPOP_PROOF, DPOP_DELETE, DPOP_JWK, DEVICE_KEY_PROOF] = [1, 2, 3, 4, 5, 6, 7, 8]

async function fakeBridge({ wrongMac = false, loseSaveAck = false, mismatchLoadAccount = null } = {}) {
  const address = 'dsh-app.chatgpt-consumer.' + randomUUID()
  const secret = randomBytes(32)
  const signingSecret = wrongMac ? randomBytes(32) : secret
  const state = {
    hostId: randomUUID(), grants: new Map(), operations: [], proofs: [], deleted: [], jwks: [], deviceProofs: [],
    loseSaveAck,
  }
  const server = createServer((socket) => {
    let buffer = Buffer.alloc(0)
    let stage = 'challenge'
    socket.on('data', (chunk) => {
      buffer = Buffer.concat([buffer, chunk])
      if (stage === 'challenge') {
        if (buffer.length < 32) return
        const challenge = Buffer.from(buffer.subarray(0, 32))
        buffer = buffer.subarray(32)
        socket.write(createHmac('sha256', signingSecret).update(challenge).digest())
        challenge.fill(0)
        stage = 'operation'
      }
      if (stage !== 'operation' || buffer.length < 1) return
      const op = buffer[0]
      const hasPayload = [LOAD, SAVE, CLEAR, DPOP_PROOF, DPOP_DELETE, DPOP_JWK, DEVICE_KEY_PROOF].includes(op)
      let payload = Buffer.alloc(0)
      if (hasPayload) {
        if (buffer.length < 5) return
        const length = buffer.readUInt32BE(1)
        if (length < 1 || length > 64 * 1024) {
          socket.end(Buffer.from([1]))
          stage = 'done'
          return
        }
        if (buffer.length < 5 + length) return
        payload = Buffer.from(buffer.subarray(5, 5 + length))
        buffer = buffer.subarray(5 + length)
      } else {
        buffer = buffer.subarray(1)
      }
      state.operations.push(op)
      let response = Buffer.alloc(0)
      try {
        if (op === IDENTIFY) response = Buffer.from(state.hostId, 'ascii')
        else if (op === LOAD) {
          const accountId = JSON.parse(payload.toString('utf8')).accountId
          const lookupAccountId = mismatchLoadAccount ?? accountId
          response = state.grants.has(lookupAccountId) ? Buffer.from(state.grants.get(lookupAccountId)) : Buffer.alloc(0)
        } else if (op === SAVE) {
          const accountId = JSON.parse(payload.toString('utf8')).accountId
          state.grants.set(accountId, Buffer.from(payload))
          if (state.loseSaveAck) {
            state.loseSaveAck = false
            payload.fill(0)
            socket.destroy()
            stage = 'done'
            return
          }
        } else if (op === CLEAR) {
          const accountId = JSON.parse(payload.toString('utf8')).accountId
          state.grants.delete(accountId)
        }
        else if (op === DPOP_PROOF) state.proofs.push(JSON.parse(payload.toString('utf8'))), response = Buffer.from('header.payload.signature')
        else if (op === DPOP_DELETE) state.deleted.push(JSON.parse(payload.toString('utf8')).accountId)
        else if (op === DPOP_JWK) { state.jwks.push(JSON.parse(payload.toString('utf8')).accountId); response = Buffer.from(JSON.stringify({ kty: 'EC', crv: 'P-256', x: Buffer.alloc(32, 1).toString('base64url'), y: Buffer.alloc(32, 2).toString('base64url') })) }
        else if (op === DEVICE_KEY_PROOF) { state.deviceProofs.push(JSON.parse(payload.toString('utf8'))); response = Buffer.from(JSON.stringify({ jwk: { kty: 'EC', crv: 'P-256', x: Buffer.alloc(32, 1).toString('base64url'), y: Buffer.alloc(32, 2).toString('base64url') }, signature: Buffer.alloc(64, 3).toString('base64url') })) }
        else throw new Error('unknown op')
        socket.end(Buffer.concat([Buffer.from([0]), response]))
      } catch {
        socket.end(Buffer.from([1]))
      } finally {
        payload.fill(0)
        response.fill(0)
      }
      stage = 'done'
    })
  })
  await new Promise((resolve, reject) => {
    server.once('error', reject)
    server.listen({ path: '\0' + address }, resolve)
  })
  return {
    endpoint: address + ':' + secret.toString('hex'), state,
    close: () => new Promise((resolve) => server.close(resolve)),
  }
}

async function importStore(endpoint) {
  process.env.DSH_APP_CHATGPT_CONSUMER_SOCKET_SECRET = endpoint
  return import('../../assets/engine/auth/chatgpt-consumer/store.mjs?test=' + randomUUID())
}

test('isolated endpoint, host identity and environment secret removal', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  assert.equal(process.env.DSH_APP_CHATGPT_CONSUMER_SOCKET_SECRET, undefined)
  const api = await openChatGptConsumerStore()
  assert.equal(await api.getHostId(), 'urn:uuid:' + server.state.hostId)
  assert.deepEqual(server.state.operations, [IDENTIFY])
})

test('encrypted-store protocol client saves, loads and clears a grant', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  const grant = { accountId: 'account-1', accessToken: 'synthetic-access', refreshToken: 'synthetic-refresh', expiresAt: 123 }
  await api.store.save(grant)
  assert.deepEqual(await api.store.load('account-1'), grant)
  await api.store.clear('account-1')
  assert.equal(await api.store.load('account-1'), null)
  assert.deepEqual(server.state.operations, [IDENTIFY, SAVE, LOAD, CLEAR, LOAD])
})

test('account grants are isolated and can coexist without overwriting each other', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  const first = { accountId: 'account-alpha', refreshToken: 'alpha-refresh' }
  const second = { accountId: 'account-beta', refreshToken: 'beta-refresh' }
  await api.store.save(first)
  await api.store.save(second)
  assert.deepEqual(await api.store.load('account-alpha'), first)
  assert.deepEqual(await api.store.load('account-beta'), second)
  await api.store.clear('account-alpha')
  assert.equal(await api.store.load('account-alpha'), null)
  assert.deepEqual(await api.store.load('account-beta'), second)
})

test('rejects a secure-store response bound to a different account ID', async (t) => {
  const server = await fakeBridge({ mismatchLoadAccount: 'account-beta' })
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  await api.store.save({ accountId: 'account-beta', refreshToken: 'beta-refresh' })
  await assert.rejects(
    api.store.load('account-alpha'),
    (error) => error.code === 'chatgptConsumerStoreFailed',
  )
})

test('lost SAVE acknowledgement is confirmed by one read-back, never replayed', async (t) => {
  const server = await fakeBridge({ loseSaveAck: true })
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  const grant = { accountId: 'account-2', refreshToken: 'rotated-once' }
  await api.store.save(grant)
  assert.deepEqual(await api.store.load('account-2'), grant)
  assert.equal(server.state.operations.filter((op) => op === SAVE).length, 1)
  assert.deepEqual(server.state.operations, [IDENTIFY, SAVE, LOAD, LOAD])
})

test('DPoP proof and account-key deletion are narrow native operations', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  const input = {
    accountId: 'account-3', htm: 'POST', htu: 'https://auth.openai.com/api/first_party_authorize/next',
    iat: 1800000000, jti: 'unique-jti',
  }
  assert.equal(await api.dpop.createProof(input), 'header.payload.signature')
  assert.deepEqual(await api.dpop.publicJwk('account-3'), { kty: 'EC', crv: 'P-256', x: Buffer.alloc(32, 1).toString('base64url'), y: Buffer.alloc(32, 2).toString('base64url') })
  await api.dpop.deleteKey('account-3')
  assert.deepEqual(server.state.proofs, [input])
  assert.deepEqual(server.state.jwks, ['account-3'])
  assert.deepEqual(server.state.deleted, ['account-3'])
  assert.deepEqual(server.state.operations, [IDENTIFY, DPOP_PROOF, DPOP_JWK, DPOP_DELETE])
})


test('DEVICE_KEY challenge proof is signed in the native keystore and returns public JWK', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  const challenge = Buffer.alloc(32, 7).toString('base64url')
  const result = await api.dpop.signDeviceChallenge('account-4', challenge)
  assert.equal(result.jwk.kty, 'EC')
  assert.equal(result.jwk.crv, 'P-256')
  assert.equal(Buffer.from(result.signature, 'base64url').length, 64)
  assert.deepEqual(server.state.deviceProofs, [{ accountId: 'account-4', challenge }])
  assert.deepEqual(server.state.operations, [IDENTIFY, DEVICE_KEY_PROOF])
})

test('DEVICE_KEY rejects malformed or noncanonical challenges before socket operation', async (t) => {
  const server = await fakeBridge()
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  const api = await openChatGptConsumerStore()
  await assert.rejects(api.dpop.signDeviceChallenge('account-5', 'short'))
  await assert.rejects(api.dpop.signDeviceChallenge('account-5', 'A'.repeat(42) + 'B'))
  assert.deepEqual(server.state.operations, [IDENTIFY])
})

test('a wrong HMAC peer is rejected and never exposes a store handle', async (t) => {
  const server = await fakeBridge({ wrongMac: true })
  t.after(server.close)
  const { openChatGptConsumerStore } = await importStore(server.endpoint)
  assert.equal(await openChatGptConsumerStore(), null)
  assert.deepEqual(server.state.operations, [])
})

test('malformed endpoint is ignored without exposing the secret', async () => {
  const { openChatGptConsumerStore } = await importStore('not-an-endpoint')
  assert.equal(await openChatGptConsumerStore(), null)
})
