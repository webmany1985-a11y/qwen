// SPDX-License-Identifier: MIT
// Source-confirmed ChatGPT Consumer OAuth token request DTO builders.

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function requiredText(value, field) {
  if (typeof value !== 'string' || !value.trim()) {
    throw Object.assign(new Error(`ChatGPT token request requires ${field}.`), {
      code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
    })
  }
  return value
}

function invalidRequest() {
  return Object.assign(new Error('The ChatGPT token request is malformed.'), {
    code: 'CHATGPT_CONSUMER_INVALID_TOKEN_REQUEST',
  })
}

/**
 * DTO fields mirror the public Android authorization-code serializer:
 * clientId, code, codeVerifier, redirectUri, optional authSessionLoggingId,
 * and grantType=authorization_code. The redirect URI is supplied by the
 * separately authorized DSH OAuth registration; never substitute the
 * package-bound official Android callback.
 */
export function buildAuthorizationCodeTokenRequest(input) {
  if (!record(input)) throw invalidRequest()
  const clientId = requiredText(input.clientId, 'clientId')
  const code = requiredText(input.code, 'code')
  const codeVerifier = requiredText(input.codeVerifier, 'codeVerifier')
  const redirectUri = requiredText(input.redirectUri, 'redirectUri')
  if (!/^[A-Za-z0-9._~-]{43,128}$/.test(codeVerifier)) throw invalidRequest()

  const body = { clientId, code, codeVerifier, redirectUri }
  if (input.authSessionLoggingId !== undefined && input.authSessionLoggingId !== null) {
    if (typeof input.authSessionLoggingId !== 'string') throw invalidRequest()
    body.authSessionLoggingId = input.authSessionLoggingId
  }
  body.grantType = 'authorization_code'
  return body
}

export function buildRefreshTokenRequest(input) {
  if (!record(input)) throw invalidRequest()
  return {
    clientId: requiredText(input.clientId, 'clientId'),
    refreshToken: requiredText(input.refreshToken, 'refreshToken'),
    grantType: 'refresh_token',
  }
}

export function buildRevokeTokenRequest(input) {
  if (!record(input)) throw invalidRequest()
  return {
    clientId: requiredText(input.clientId, 'clientId'),
    token: requiredText(input.token, 'token'),
  }
}
