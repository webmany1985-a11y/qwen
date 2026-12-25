import test from 'node:test'
import assert from 'node:assert/strict'
import { buildDeviceKeyChallengeResponse } from '../../assets/engine/auth/chatgpt-consumer/device-key.mjs'

const challenge = {
  challengeId: 'challenge-1',
  challenge: Buffer.alloc(32, 0x07).toString('base64url'),
  purpose: 'lookup_key_authentication',
  issuedAt: 1_800_000_000,
  expiresAt: 1_800_000_300,
  signature: 'server-signed-challenge',
}
const envelope = { type: 'DEVICE_KEY', purpose: 'lookup_key_authentication', data: challenge }
const jwk = {
  kty: 'EC',
  crv: 'P-256',
  x: Buffer.alloc(32, 0x01).toString('base64url'),
  y: Buffer.alloc(32, 0x02).toString('base64url'),
}
const proof = { jwk, signature: Buffer.alloc(64, 0x03).toString('base64url') }

test('builds the exact publicKey/challenge/deviceSignature response DTO', () => {
  assert.deepEqual(buildDeviceKeyChallengeResponse(envelope, proof), {
    publicKey: jwk,
    challenge,
    deviceSignature: proof.signature,
  })
})

test('copies only the four public JWK fields and six signed challenge fields', () => {
  const result = buildDeviceKeyChallengeResponse(
    { ...envelope, data: { ...challenge, ignored: 'not serialized' } },
    { jwk: { ...jwk, privateKey: 'must-not-escape' }, signature: proof.signature },
  )
  assert.deepEqual(Object.keys(result), ['publicKey', 'challenge', 'deviceSignature'])
  assert.deepEqual(Object.keys(result.publicKey), ['kty', 'crv', 'x', 'y'])
  assert.deepEqual(Object.keys(result.challenge), ['challengeId', 'challenge', 'purpose', 'issuedAt', 'expiresAt', 'signature'])
})

test('rejects non-DEVICE_KEY envelopes and malformed lookup-key nonces', () => {
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, type: 'OTHER' }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, data: { ...challenge, challenge: 'A'.repeat(42) + 'B' } }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, data: { ...challenge, challenge: 'short' } }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
})

test('rejects incomplete or expired signed challenge metadata', () => {
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, data: { ...challenge, purpose: '  ' } }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
  const { signature, ...missingSignature } = challenge
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, data: missingSignature }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
  assert.throws(() => buildDeviceKeyChallengeResponse({ ...envelope, data: { ...challenge, expiresAt: challenge.issuedAt } }, proof), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
})

test('rejects non-P256 public keys and non-JOSE signature widths', () => {
  assert.throws(() => buildDeviceKeyChallengeResponse(envelope, {
    jwk: { ...jwk, crv: 'P-384' }, signature: proof.signature,
  }), { code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE' })
  assert.throws(() => buildDeviceKeyChallengeResponse(envelope, {
    jwk, signature: Buffer.alloc(63).toString('base64url'),
  }), { code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE' })
})

test('rejects malformed or missing proof objects', () => {
  assert.throws(() => buildDeviceKeyChallengeResponse(envelope, null), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
  assert.throws(() => buildDeviceKeyChallengeResponse(envelope, { jwk: {}, signature: 'x' }), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
})