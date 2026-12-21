// SPDX-License-Identifier: MIT
// Android-backed ChatGPT consumer credential and DPoP bridge. This namespace is
// deliberately separate from the legacy SIWC vault and its key/file names.
import { createHmac, randomBytes, timingSafeEqual } from 'node:crypto'
import { createConnection } from 'node:net'

const MAX_GRANT_BYTES = 64 * 1024
const MAX_REQUEST_BYTES = 64 * 1024
const UUID = '[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}'
const ENDPOINT = new RegExp('^(dsh-app\\.chatgpt-consumer\\.' + UUID + '):([0-9a-f]{64})$')
const HOST_ID = new RegExp('^' + UUID + '$')
const [IDENTIFY, LOAD, SAVE, CLEAR, DPOP_PROOF, DPOP_DELETE, DPOP_JWK, DEVICE_KEY_PROOF] = [1, 2, 3, 4, 5, 6, 7, 8]
const SAVE_UNCONFIRMED = Symbol('save confirmation lost')

// Retain the launch descriptor only in this module, not in the environment of
// later children. This is not an isolation boundary against same-UID code.
const launchEndpoint = (() => {
  const value = process.env.DSH_APP_CHATGPT_CONSUMER_SOCKET_SECRET
  delete process.env.DSH_APP_CHATGPT_CONSUMER_SOCKET_SECRET
  const match = ENDPOINT.exec(value ?? '')
  return match && { address: match[1], secret: Buffer.from(match[2], 'hex') }
})()

function storeError() {
  return Object.assign(new Error('Android ChatGPT consumer secure storage failed'), {
    code: 'chatgptConsumerStoreFailed',
  })
}

// challenge[32] -> HMAC-SHA256[32] -> op[1] (+ length[4] BE + payload)
// -> status[1] + response bytes; the native peer closes after one request.
function request(address, secret, op, payload) {
  const challenge = randomBytes(32)
  const expected = createHmac('sha256', secret).update(challenge).digest()
  const proof = Buffer.alloc(expected.length)
  let proofSize = 0
  let responseSize = 0
  const response = []
  return new Promise((resolve, reject) => {
    const socket = createConnection({ path: '\0' + address })
    let saveSent = false
    let settled = false
    const timeout = setTimeout(disconnected, 5000)

    function finish() {
      settled = true
      clearTimeout(timeout)
      challenge.fill(0)
      expected.fill(0)
      proof.fill(0)
      for (const chunk of response) chunk.fill(0)
    }
    function fail(unconfirmed = false) {
      if (settled) return
      finish()
      socket.destroy()
      const error = storeError()
      if (unconfirmed) error[SAVE_UNCONFIRMED] = true
      reject(error)
    }
    function disconnected() { fail(saveSent) }

    socket.once('connect', () => socket.write(challenge))
    socket.once('error', disconnected)
    socket.once('close', disconnected)
    socket.on('data', (chunk) => {
      if (proofSize < proof.length) {
        if (chunk.length > proof.length - proofSize) return fail()
        chunk.copy(proof, proofSize)
        proofSize += chunk.length
        if (proofSize !== proof.length) return
        if (!timingSafeEqual(proof, expected)) return fail()
        const header = Buffer.alloc(payload ? 5 : 1)
        header[0] = op
        if (payload) header.writeUInt32BE(payload.length, 1)
        socket.write(header)
        if (payload) {
          socket.write(payload)
          saveSent = op === SAVE
        }
        return
      }
      response.push(chunk)
      if (responseSize === 0 && chunk[0] !== 0) return fail()
      responseSize += chunk.length
      if (responseSize > MAX_GRANT_BYTES + 1) return fail()
    })
    socket.once('end', () => {
      if (settled) return
      if (!responseSize) return disconnected()
      const result = Buffer.concat(response, responseSize)
      finish()
      resolve(result.subarray(1))
    })
  })
}

const isRecord = (value) => value !== null && typeof value === 'object' && !Array.isArray(value)

function isCanonicalBase64Url(value, expectedBytes) {
  if (typeof value !== 'string' || value.length !== Math.ceil(expectedBytes * 4 / 3) ||
      !/^[A-Za-z0-9_-]+$/.test(value)) return false
  const bytes = Buffer.from(value, 'base64url')
  try {
    return bytes.length === expectedBytes && bytes.toString('base64url') === value
  } finally {
    bytes.fill(0)
  }
}

export async function openChatGptConsumerStore() {
  if (process.platform !== 'linux' && process.platform !== 'android') return null
  if (!launchEndpoint) return null
  const { address, secret } = launchEndpoint
  const call = (op, payload) => request(address, secret, op, payload)
  let hostId
  try {
    hostId = (await call(IDENTIFY)).toString('ascii')
    if (!HOST_ID.test(hostId)) return null
  } catch {
    return null
  }

  return {
    getHostId: async () => 'urn:uuid:' + hostId,
    store: {
      async load(accountId) {
        if (typeof accountId !== 'string' || !accountId.trim() || accountId.length > 1024) throw storeError()
        const selector = Buffer.from(JSON.stringify({ accountId }), 'utf8')
        let bytes
        try { bytes = await call(LOAD, selector) } finally { selector.fill(0) }
        if (!bytes.length) return null
        try {
          const grant = JSON.parse(bytes.toString('utf8'))
          if (!isRecord(grant) || grant.accountId !== accountId) throw storeError()
          return grant
        } catch {
          throw storeError()
        } finally {
          bytes.fill(0)
        }
      },
      async save(grant) {
        if (!isRecord(grant) || typeof grant.accountId !== 'string' ||
            !grant.accountId.trim() || grant.accountId.length > 1024) throw storeError()
        let bytes
        try {
          bytes = Buffer.from(JSON.stringify(grant), 'utf8')
        } catch {
          throw storeError()
        }
        try {
          if (bytes.length > MAX_GRANT_BYTES) throw storeError()
          await call(SAVE, bytes)
        } catch (error) {
          if (!error?.[SAVE_UNCONFIRMED]) throw error
          // Read back this account once after a lost ACK; never replay SAVE
          // because a rotating refresh token is single-use.
          const selector = Buffer.from(JSON.stringify({ accountId: grant.accountId }), 'utf8')
          let saved
          try { saved = await call(LOAD, selector) } catch { throw error } finally { selector.fill(0) }
          try {
            if (!saved.equals(bytes)) throw error
          } finally {
            saved.fill(0)
          }
        } finally {
          bytes.fill(0)
        }
      },
      async clear(accountId) {
        if (typeof accountId !== 'string' || !accountId.trim() || accountId.length > 1024) throw storeError()
        const selector = Buffer.from(JSON.stringify({ accountId }), 'utf8')
        try { await call(CLEAR, selector) } finally { selector.fill(0) }
      },
    },
    dpop: {
      async createProof(input) {
        if (!isRecord(input)) throw storeError()
        let payload
        try { payload = Buffer.from(JSON.stringify(input), 'utf8') } catch { throw storeError() }
        try {
          if (payload.length > MAX_REQUEST_BYTES) throw storeError()
          const bytes = await call(DPOP_PROOF, payload)
          try {
            const proof = bytes.toString('ascii')
            if (!/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(proof)) throw storeError()
            return proof
          } finally {
            bytes.fill(0)
          }
        } finally {
          payload.fill(0)
        }
      },
      async signDeviceChallenge(accountId, challenge) {
        if (typeof accountId !== 'string' || !accountId.trim() || accountId.length > 1024 ||
            !isCanonicalBase64Url(challenge, 32)) throw storeError()
        const payload = Buffer.from(JSON.stringify({ accountId, challenge }), 'utf8')
        try {
          const bytes = await call(DEVICE_KEY_PROOF, payload)
          try {
            const result = JSON.parse(bytes.toString('utf8'))
            const jwk = result?.jwk
            const signature = result?.signature
            if (jwk?.kty !== 'EC' || jwk?.crv !== 'P-256' ||
                !isCanonicalBase64Url(jwk?.x, 32) ||
                !isCanonicalBase64Url(jwk?.y, 32) ||
                !isCanonicalBase64Url(signature, 64)) throw storeError()
            return { jwk, signature }
          } catch {
            throw storeError()
          } finally {
            bytes.fill(0)
          }
        } finally {
          payload.fill(0)
        }
      },
      async publicJwk(accountId) {
        if (typeof accountId !== 'string' || !accountId.trim() || accountId.length > 1024) throw storeError()
        const payload = Buffer.from(JSON.stringify({ accountId }), 'utf8')
        try {
          const bytes = await call(DPOP_JWK, payload)
          try {
            const jwk = JSON.parse(bytes.toString('utf8'))
            if (jwk?.kty !== 'EC' || jwk?.crv !== 'P-256' ||
                !isCanonicalBase64Url(jwk?.x, 32) || !isCanonicalBase64Url(jwk?.y, 32)) throw storeError()
            return jwk
          } catch {
            throw storeError()
          } finally {
            bytes.fill(0)
          }
        } finally { payload.fill(0) }
      },
      async deleteKey(accountId) {
        if (typeof accountId !== 'string' || !accountId.trim() || accountId.length > 1024) throw storeError()
        const payload = Buffer.from(JSON.stringify({ accountId }), 'utf8')
        try { await call(DPOP_DELETE, payload) } finally { payload.fill(0) }
      },
    },
  }
}
