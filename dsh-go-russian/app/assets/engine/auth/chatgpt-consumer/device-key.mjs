// SPDX-License-Identifier: MIT
// Exact first-party DEVICE_KEY response DTO, kept separate from native signing.
// Mirror the native handler's nonblank inner-purpose check before serialization.

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function invalidChallenge() {
  return Object.assign(new Error('The ChatGPT device-key challenge or proof is malformed.'), {
    code: 'CHATGPT_CONSUMER_INVALID_DEVICE_KEY_CHALLENGE',
  })
}

function canonicalBase64Url(value, expectedBytes) {
  if (typeof value !== 'string' ||
      value.length !== Math.ceil(expectedBytes * 4 / 3) ||
      !/^[A-Za-z0-9_-]+$/.test(value)) return false
  const bytes = Buffer.from(value, 'base64url')
  try {
    return bytes.length === expectedBytes && bytes.toString('base64url') === value
  } finally {
    bytes.fill(0)
  }
}

/**
 * Build the verified Android DEVICE_KEY response DTO.
 *
 * `envelope` is the outer {type,purpose,data} challenge object. The response
 * carries only its inner signed `data` object, alongside the native proof.
 * `proof` is returned by the AndroidKeyStore bridge as {jwk, signature}.
 */
export function buildDeviceKeyChallengeResponse(envelope, proof) {
  if (!record(envelope) || envelope.type !== 'DEVICE_KEY' ||
      typeof envelope.purpose !== 'string' ||
      !record(envelope.data) || !record(proof) || !record(proof.jwk)) {
    throw invalidChallenge()
  }

  const challenge = envelope.data
  const { challengeId, challenge: nonce, purpose, issuedAt, expiresAt, signature: challengeSignature } = challenge
  const { kty, crv, x, y } = proof.jwk
  if (typeof challengeId !== 'string' || !challengeId.trim() ||
      !canonicalBase64Url(nonce, 32) ||
      typeof purpose !== 'string' || !purpose.trim() ||
      !Number.isSafeInteger(issuedAt) || issuedAt <= 0 ||
      !Number.isSafeInteger(expiresAt) || expiresAt <= issuedAt ||
      typeof challengeSignature !== 'string' || !challengeSignature.trim() ||
      kty !== 'EC' || crv !== 'P-256' ||
      !canonicalBase64Url(x, 32) || !canonicalBase64Url(y, 32) ||
      !canonicalBase64Url(proof.signature, 64)) {
    throw invalidChallenge()
  }

  return {
    publicKey: { kty: 'EC', crv: 'P-256', x, y },
    challenge: { challengeId, challenge: nonce, purpose, issuedAt, expiresAt, signature: challengeSignature },
    deviceSignature: proof.signature,
  }
}