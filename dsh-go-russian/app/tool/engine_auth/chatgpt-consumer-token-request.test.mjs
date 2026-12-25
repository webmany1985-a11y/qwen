import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildAuthorizationCodeTokenRequest,
  buildRefreshTokenRequest,
  buildRevokeTokenRequest,
} from '../../assets/engine/auth/chatgpt-consumer/token-request.mjs'

const codeVerifier = 'a'.repeat(43)

test('builds the exact authorization-code token DTO with optional logging id', () => {
  assert.deepEqual(buildAuthorizationCodeTokenRequest({
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
    authSessionLoggingId: 'auth-session-1',
    ignored: 'not serialized',
  }), {
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
    authSessionLoggingId: 'auth-session-1',
    grantType: 'authorization_code',
  })
})

test('omits a null optional auth-session logging id', () => {
  assert.deepEqual(buildAuthorizationCodeTokenRequest({
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
    authSessionLoggingId: null,
  }), {
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
    grantType: 'authorization_code',
  })
})

test('builds the exact refresh-token DTO', () => {
  assert.deepEqual(buildRefreshTokenRequest({
    clientId: 'dsh-client',
    refreshToken: 'refresh-token',
    ignored: true,
  }), {
    clientId: 'dsh-client',
    refreshToken: 'refresh-token',
    grantType: 'refresh_token',
  })
})

test('builds the exact revoke DTO', () => {
  assert.deepEqual(buildRevokeTokenRequest({
    clientId: 'dsh-client',
    token: 'token-to-revoke',
    ignored: true,
  }), {
    clientId: 'dsh-client',
    token: 'token-to-revoke',
  })
})

test('rejects missing required fields and malformed PKCE verifiers', () => {
  assert.throws(() => buildAuthorizationCodeTokenRequest({}), {
    code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
  })
  assert.throws(() => buildAuthorizationCodeTokenRequest({
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier: 'too-short',
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
  }), { code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST' })
  assert.throws(() => buildRefreshTokenRequest({ clientId: 'dsh-client', refreshToken: '' }), {
    code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
  })
  assert.throws(() => buildRevokeTokenRequest({ clientId: 'dsh-client' }), {
    code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
  })
})

test('rejects non-string optional logging id', () => {
  assert.throws(() => buildAuthorizationCodeTokenRequest({
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
    authSessionLoggingId: 7,
  }), { code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST' })
})


test('accepts the maximum RFC 7636 verifier length', () => {
  const verifier = 'z'.repeat(128)
  assert.equal(buildAuthorizationCodeTokenRequest({
    clientId: 'dsh-client',
    code: 'authorization-code',
    codeVerifier: verifier,
    redirectUri: 'http://127.0.0.1:3080/auth/callback',
  }).codeVerifier, verifier)
})

test('rejects PKCE verifier values outside the permitted alphabet or length', () => {
  for (const verifier of ['a'.repeat(42), 'a'.repeat(129), 'a'.repeat(42) + '+']) {
    assert.throws(() => buildAuthorizationCodeTokenRequest({
      clientId: 'dsh-client',
      code: 'authorization-code',
      codeVerifier: verifier,
      redirectUri: 'http://127.0.0.1:3080/auth/callback',
    }), { code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST' })
  }
})

test('rejects non-record top-level token request inputs', () => {
  for (const input of [null, undefined, [], 'not-an-object']) {
    assert.throws(() => buildAuthorizationCodeTokenRequest(input), {
      code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
    })
    assert.throws(() => buildRefreshTokenRequest(input), {
      code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
    })
    assert.throws(() => buildRevokeTokenRequest(input), {
      code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
    })
  }
})
