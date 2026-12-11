from pathlib import Path

# The tested token-endpoint diagnostics preserve safe HTTP 403/request-ID evidence before region mapping.

root = Path("upstream")
oauth = root / "app/assets/engine/auth/siwc/oauth.mjs"
tests = root / "app/tool/engine_auth/siwc-oauth.test.mjs"

def replace_once(path, old, new, label):
    source = path.read_text()
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    path.write_text(source.replace(old, new, 1))

# Correlate callback attempts using one-way fingerprints; never emit raw OAuth state.
# The retry shares one loopback listener; correlate against its current pending state.
replace_once(
    oauth,
    "const sha256 = (value) => createHash('sha256').update(value).digest()",
    "const sha256 = (value) => createHash('sha256').update(value).digest()\nconst stateFingerprint = (value) => sha256(value).toString('hex')",
    "add one-way SIWC state fingerprint helper",
)
replace_once(
    oauth,
    "      pending = { state: input.state, selected: input.selected, resolve: callback.resolve, reject: callback.reject }",
    "      report('authorization_state_fingerprint_' + stateFingerprint(input.state))\n      pending = { state: input.state, selected: input.selected, resolve: callback.resolve, reject: callback.reject }",
    "log expected authorization state fingerprint",
)
replace_once(
    oauth,
    "    if (!sameString(params.get('state'), current.state)) {\n      report('state_mismatch')",
    "    if (!sameString(params.get('state'), current.state)) {\n      report('callback_state_mismatch_expected_' + stateFingerprint(current.state) + '_received_' + stateFingerprint(params.get('state')))\n      report('state_mismatch')",
    "log expected and received callback state fingerprints",
)
replace_once(
    oauth,
    "      current.resolve({\n        code,\n        clientId: current.selected ? current.selected.clientId : client,\n        redirectUri: redirect.href,\n      })",
    "      current.resolve({\n        code,\n        clientId: current.selected ? current.selected.clientId : client,\n        redirectUri: redirect.href,\n      })\n      report('callback_state_accepted_expected_' + stateFingerprint(current.state) + '_received_' + stateFingerprint(params.get('state')))",
    "log accepted callback state fingerprints",
)

replace_once(
    oauth,
    "  async function http(url, { form, signal, revocation = false, tokenGrant } = {}) {",
    """  function reportTokenEndpointFailure(diagnostic, response, body, fallbackShape) {
    if (typeof diagnostic !== 'function') return
    const value = body?.error
    const shape = fallbackShape ?? (typeof value === 'string' ? 'string' : isObject(value) ? 'object' :
      isObject(body) && Object.hasOwn(body, 'detail') ? 'detail' : 'unknown')
    const rawCode = typeof value === 'string' ? value : isObject(value) ? value.code : undefined
    const code = typeof rawCode === 'string' && /^[a-z0-9_]{1,48}$/i.test(rawCode) ? rawCode.toLowerCase() : 'unknown'
    const rawDescription = typeof body?.error_description === 'string' ? body.error_description
      : typeof body?.error?.description === 'string' ? body.error.description
        : typeof body?.error?.message === 'string' ? body.error.message
          : typeof body?.message === 'string' ? body.message : ''
    const description = rawDescription.toLowerCase()
    const reason = /code[_ -]?verifier|pkce|proof.?key/.test(description) ? 'pkce'
      : /redirect[_ -]?uri|redirect url/.test(description) ? 'redirect_uri'
        : /client[_ -]?id|client identifier/.test(description) ? 'client_id'
          : /already[_ -]?used|replay|redeemed/.test(description) ? 'code_reused'
            : /expired|expiry|expiration/.test(description) ? 'code_expired'
              : /authorization[_ -]?code|auth code/.test(description) ? 'authorization_code'
                : 'unclassified'
    const rawRequestId = response.headers.get('openai-request-id') ?? response.headers.get('x-request-id')
    const requestId = typeof rawRequestId === 'string' && /^[A-Za-z0-9._:-]{1,80}$/.test(rawRequestId)
      ? '_request_' + rawRequestId : ''
    try { diagnostic('token_endpoint_failure_status_' + response.status + '_shape_' + shape + '_code_' + code + '_reason_' + reason + requestId) } catch {}
  }

  async function http(url, { form, signal, revocation = false, tokenGrant, diagnostic } = {}) {""",
    "insert token endpoint diagnostic helper",
)

replace_once(
    oauth,
    "    if (response.status >= 500) {",
    "    if (response.status >= 500) {\n      if (tokenGrant) reportTokenEndpointFailure(diagnostic, response, undefined, 'server_error')",
    "diagnose token endpoint server errors",
)
replace_once(
    oauth,
    """    const providerError = typeof body?.error === 'string'
      ? body.error
      : [body?.error?.code, body?.error?.message, body?.error_description].filter((value) => typeof value === 'string').join(' ')
    if (response.status === 403 && /country, region, or territory not supported/i.test(providerError)) {
      throw error('region_not_supported', 'OpenAI does not support authorization from this region.')
    }
    if (tokenGrant && body?.error === 'invalid_client') {
      throw error('invalid_client', 'OpenAI rejected the registered client.')
    }
    if (tokenGrant === 'refresh_token' && UNUSABLE_REFRESH.has(body?.error)) throw sessionExpired()
    if (tokenGrant === 'authorization_code' && body?.error === 'invalid_grant') {""",
    """    if (tokenGrant) reportTokenEndpointFailure(diagnostic, response, body)
    const providerError = typeof body?.error === 'string'
      ? body.error
      : [body?.error?.code, body?.error?.message, body?.error_description].filter((value) => typeof value === 'string').join(' ')
    if (response.status === 403 && /country, region, or territory not supported/i.test(providerError)) {
      throw error('region_not_supported', 'OpenAI does not support authorization from this region.')
    }
    const oauthError = typeof body?.error === 'string' ? body.error : isObject(body?.error) ? body.error.code : undefined
    if (tokenGrant && oauthError === 'invalid_client') {
      throw error('invalid_client', 'OpenAI rejected the registered client.')
    }
    if (tokenGrant === 'refresh_token' && UNUSABLE_REFRESH.has(oauthError)) throw sessionExpired()
    if (tokenGrant === 'authorization_code' && oauthError === 'invalid_grant') {""",
    "retain safe token endpoint error code and diagnose region rejections",
)
replace_once(
    oauth,
    """  function exchange(form, signal) {
    return http(TOKEN, { form: { ...form, resource: RESOURCE }, signal, tokenGrant: form.grant_type })
  }""",
    """  function exchange(form, signal, diagnostic) {
    return http(TOKEN, { form: { ...form, resource: RESOURCE }, signal, tokenGrant: form.grant_type, diagnostic })
  }""",
    "pass diagnostic callback to token exchange",
)
import re
source = oauth.read_text()
pattern = r"(body = await exchange\(\{\s*grant_type: 'authorization_code', client_id: clientId, code, code_verifier: verifier, redirect_uri: redirectUri,\s*\}, signal\))"
source, count = re.subn(pattern, lambda m: m.group(1).replace("}, signal)", "}, signal, diagnostic)"), source, count=1)
if count != 1:
    raise SystemExit(f"connect token exchange diagnostics: expected exactly one call, found {count}")
oauth.write_text(source)

replace_once(
    oauth,
    "const registrationOf = ({ clientId, subject, email }) => ({ clientId, subject, email })",
    """const registrationOf = ({ clientId, subject, email, idToken, pendingIdentity, previousIdToken }) => {
  const hint = pendingIdentity ? previousIdToken : idToken
  return { clientId, subject, email, ...(nonEmpty(hint) && { idToken: hint }) }
}""",
    "retain only verified ID token for reauthorization hints",
)
replace_once(
    oauth,
    "const hasTokens = stored.accessToken !== undefined || stored.refreshToken !== undefined || stored.idToken !== undefined",
    "const hasTokens = stored.accessToken !== undefined || stored.refreshToken !== undefined || stored.expiresAt !== undefined || stored.pendingIdentity === true || stored.previousIdToken !== undefined",
    "allow metadata-only ID-token account hints",
)
replace_once(
    oauth,
    """if (hasTokens && (!nonEmpty(stored.accessToken) || !nonEmpty(stored.idToken) || !Number.isFinite(stored.expiresAt) ||
            (stored.refreshToken !== null && !nonEmpty(stored.refreshToken)))) throw storeFailed()""",
    """if (hasTokens && (!nonEmpty(stored.accessToken) || !nonEmpty(stored.idToken) || !Number.isFinite(stored.expiresAt) ||
            (stored.refreshToken !== null && !nonEmpty(stored.refreshToken)))) throw storeFailed()""",
    "validate pending rotation account hint",
)
replace_once(
    oauth,
    "grant = { ...previous, ...next, idToken: body.id_token ?? previous.idToken, ...(body.id_token && { pendingIdentity: true }) }",
    "grant = { ...previous, ...next, idToken: body.id_token ?? previous.idToken, ...(body.id_token && { pendingIdentity: true, previousIdToken: previous.idToken }) }",
    "preserve previous verified ID token during rotation",
)
replace_once(
    oauth,
    "const { pendingIdentity, ...verifiedGrant } = grant",
    "const { pendingIdentity, previousIdToken, ...verifiedGrant } = grant",
    "discard previous ID token after successful verification",
)
replace_once(
    oauth,
    "    if (!selected) url.searchParams.set('agent_name_hint', 'dsh-Go')\n    if (reconsent) url.searchParams.set('prompt', 'consent')",
    """    if (!selected) {
      url.searchParams.set('agent_name_hint', 'DSH Go')
    } else {
      if (nonEmpty(selected.idToken)) url.searchParams.set('id_token_hint', selected.idToken)
      if (nonEmpty(selected.email)) url.searchParams.set('login_hint', selected.email)
    }
    if (reconsent) url.searchParams.set('prompt', 'consent')""",
    "send retained identity hints on reauthorization",
)
replace_once(
    oauth,
    """      if (registration) {
        try {
          // Atomically drop every token but preserve the verified client binding.
          await storage(() => store.save({ ...registration, scopes: [] }))
          return""",
    """      if (registration) {
        try {
          // A normal reconnect keeps the ID token as an account hint; explicit sign-out removes it.
          if (signedOut) registration = registrationOf({ ...registration, idToken: undefined })
          await storage(() => store.save({ ...registration, scopes: [] }))
          return""",
    "clear retained ID token on explicit sign-out",
)
replace_once(
    oauth,
    """function redirectReply(res, url) {
  // Keep this as a renderable 200 HTML response; a 303 body is not executed.
  const target = url.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;')
  const scriptTarget = JSON.stringify(url).replace(/</g, '\\\\u003c')
  const page = '<!doctype html><html><head><meta charset="utf-8">' +
    '<meta name="referrer" content="no-referrer">' +
    '<meta http-equiv="refresh" content="0;url=' + target + '">' +
    '<title>Continue ChatGPT authorization</title></head><body>' +
    '<p>Continuing ChatGPT authorization.</p><p><a href="' + target + '">Continue</a></p>' +
    '<script>window.location.replace(' + scriptTarget + ')</script></body></html>'
  reply(res, 200, page, { 'Content-Type': 'text/html; charset=utf-8' })
}""",
    """function redirectReply(res, url) {
  const target = url.replace(/[&"<>]/g, (character) => ({
    '&': '&amp;', '"': '&quot;', '<': '&lt;', '>': '&gt;',
  })[character])
  const scriptTarget = JSON.stringify(url).replace(/</g, '\\\\u003c')
  const page = '<!doctype html><html><head><meta charset="utf-8">' +
    '<meta name="referrer" content="no-referrer">' +
    '<meta http-equiv="refresh" content="0;url=' + target + '">' +
    '<title>Continue ChatGPT authorization</title></head><body>' +
    '<p>Continuing ChatGPT authorization.</p><p><a href="' + target + '">Continue</a></p>' +
    '<script>window.location.replace(' + scriptTarget + ')</script></body></html>'
  reply(res, 200, page, { 'Content-Type': 'text/html; charset=utf-8' })
}""",
    "provide HTML fallback for same-tab OAuth retry",
)

replace_once(
    tests,
    "    assert.equal(q.get('agent_name_hint'), 'dsh-Go')",
    "    assert.equal(q.get('agent_name_hint'), 'DSH Go')",
    "expect canonical DSH Go registration display name",
)

test = """test('token endpoint diagnostics retain only status, error shape, code, and safe request ID', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: { code: 'invalid_grant', message: 'private response detail must not be logged' },
    error_description: 'The code_verifier does not match the authorization request.',
  }), { status: 400, headers: { 'x-request-id': 'req_safe-123' } }) })
  let browserFlow
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const first = new URL(url)
      auths.push(first)
      browserFlow = (async () => {
        const firstReply = await hit(callbackOf(first, { client_id: CLIENT }))
        assert.equal(firstReply.status, 200)
        assert.ok(firstReply.headers['content-type'].startsWith('text/html'))
        assert.equal(firstReply.headers.location, undefined)
        assert.ok(firstReply.text.includes('http-equiv=\"refresh\"'))
        assert.ok(firstReply.text.includes('<a href='))
        const navigation = firstReply.text.match(/window\\.location\\.replace\\((.+?)\\)<\\/script>/)
        assert.ok(navigation, 'retry page must include a script navigation fallback')
        const retry = new URL(JSON.parse(navigation[1]))
        auths.push(retry)
        await hit(callbackOf(retry, {}))
      })()
    },
  }), { code: 'siwc_invalid_grant' })
  await browserFlow
  assert.equal(auths.length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_object_code_invalid_grant_reason_pkce_request_req_safe-123'))
  assert.ok(diagnostics.includes('callback_retry_redirect'))
  assert.doesNotMatch(diagnostics.join(' '), /private response detail|does not match|mock-code|code_verifier|access_token/)
  assert.equal(f.calls.length, 2)
})

"""
test += """test('string invalid_grant diagnostics verify the same-tab retry redirect', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: 'invalid_grant',
    error_description: 'The authorization code has expired.',
  }), { status: 400, headers: { 'openai-request-id': 'req_safe-456' } }) })
  let browserFlow
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const first = new URL(url)
      auths.push(first)
      browserFlow = (async () => {
        const firstReply = await hit(callbackOf(first, { client_id: CLIENT }))
        assert.equal(firstReply.status, 200)
        assert.ok(firstReply.headers['content-type'].startsWith('text/html'))
        assert.equal(firstReply.headers.location, undefined)
        assert.ok(firstReply.text.includes('http-equiv=\"refresh\"'))
        assert.ok(firstReply.text.includes('<a href='))
        const navigation = firstReply.text.match(/window\\.location\\.replace\\((.+?)\\)<\\/script>/)
        assert.ok(navigation, 'retry page must include a script navigation fallback')
        const retry = new URL(JSON.parse(navigation[1]))
        auths.push(retry)
        const secondReply = await hit(callbackOf(retry, {}))
        assert.equal(secondReply.status, 200)
      })()
    },
  }), { code: 'siwc_invalid_grant' })
  await browserFlow
  assert.equal(auths.length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_string_code_invalid_grant_reason_code_expired_request_req_safe-456'))
  assert.ok(diagnostics.includes('callback_retry_redirect'))
  assert.doesNotMatch(diagnostics.join(' '), /authorization code has expired|mock-code|code_verifier|access_token/)
})

"""

test += "test('callback state fingerprints distinguish a stale first-attempt callback from the retry callback in the same browser session', async () => {\n  const diagnostics = []\n  const auths = []\n  const f = fixture({ exchange: () => Response.json({ error: 'invalid_grant' }, { status: 400 }) })\n  let browserFlow\n  await assert.rejects(f.oauth.signIn({\n    diagnostic: (event) => diagnostics.push(event),\n    notify: async (url) => {\n      const first = new URL(url)\n      auths.push(first)\n      browserFlow = (async () => {\n        const firstReply = await hit(callbackOf(first, { client_id: CLIENT }))\n        assert.equal(firstReply.status, 200)\n        assert.ok(firstReply.headers['content-type'].startsWith('text/html'))\n        assert.equal(firstReply.headers.location, undefined)\n        const navigationStart = firstReply.text.indexOf('window.location.replace(')\n        assert.notEqual(navigationStart, -1, 'retry response must navigate the same browser tab')\n        const targetStart = navigationStart + 'window.location.replace('.length\n        const navigationEnd = firstReply.text.indexOf(')</script>', targetStart)\n        assert.notEqual(navigationEnd, -1, 'retry response must contain a complete navigation target')\n        const retry = new URL(JSON.parse(firstReply.text.slice(targetStart, navigationEnd)))\n        auths.push(retry)\n        assert.equal(retry.searchParams.get('redirect_uri'), first.searchParams.get('redirect_uri'))\n        const staleState = first.searchParams.get('state')\n        const staleReply = await hit(callbackOf(retry, { state: staleState, client_id: CLIENT }))\n        assert.equal(staleReply.status, 400, 'stale first-attempt state must not consume the retry listener')\n        const acceptedReply = await hit(callbackOf(retry, {}))\n        assert.equal(acceptedReply.status, 200, 'the current retry state must be accepted')\n      })()\n    },\n  }), { code: 'siwc_invalid_grant' })\n  await browserFlow\n  assert.equal(auths.length, 2)\n  const fingerprint = (auth) => createHash('sha256').update(auth.searchParams.get('state')).digest('hex')\n  const first = fingerprint(auths[0])\n  const retry = fingerprint(auths[1])\n  assert.notEqual(first, retry)\n  assert.ok(diagnostics.includes('authorization_state_fingerprint_' + first))\n  assert.ok(diagnostics.includes('authorization_state_fingerprint_' + retry))\n  assert.ok(diagnostics.includes('callback_state_mismatch_expected_' + retry + '_received_' + first))\n  assert.ok(diagnostics.includes('callback_state_accepted_expected_' + first + '_received_' + first))\n  assert.ok(diagnostics.includes('callback_state_accepted_expected_' + retry + '_received_' + retry))\n  assert.ok(diagnostics.includes('callback_retry_redirect'))\n  assert.equal(f.calls.length, 2)\n})\n\n"
test += """test('region rejection diagnostics retain safe HTTP status and request ID', async () => {
  const diagnostics = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: 'Country, region, or territory not supported',
  }), { status: 403, headers: { 'openai-request-id': 'req_region-403' } }) })
  let callbackRequest
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      callbackRequest = hit(callbackOf(new URL(url), { client_id: CLIENT }))
    },
  }), { code: 'siwc_region_not_supported' })
  assert.equal((await callbackRequest).status, 200)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_403_shape_string_code_unknown_reason_unclassified_request_req_region-403'))
  assert.doesNotMatch(diagnostics.join(' '), /Country, region, or territory not supported|mock-code|code_verifier|access_token/)
})
"""

needle = "test('incomplete or denied registration never exchanges a code or echoes provider data', async (t) => {"
replace_once(tests, needle, test + needle, "add safe token endpoint diagnostics regression tests")

replace_once(
    tests,
    """const expired = () => ({
  ...ACCOUNT, clientId: CLIENT, accessToken: 'old-access', refreshToken: 'old-refresh',
  idToken: tokens('old-nonce').id_token, nonce: 'old-nonce', scopes: SCOPE.split(' '), expiresAt: Date.now() - 1,
})""",
    """const OLD_ID_TOKEN = tokens('old-nonce').id_token
const META_WITH_ID_TOKEN = { ...META, idToken: OLD_ID_TOKEN }
const expired = () => ({
  ...ACCOUNT, clientId: CLIENT, accessToken: 'old-access', refreshToken: 'old-refresh',
  idToken: OLD_ID_TOKEN, nonce: 'old-nonce', scopes: SCOPE.split(' '), expiresAt: Date.now() - 1,
})""",
    "retain ID token in reconnect test fixture",
)
replace_once(
    tests,
    """await assert.rejects(f.oauth.token(), { code: 'siwc_session_expired' })
  assert.deepEqual(f.record(), META)
})

test('one refresh for concurrent readers; one cancellation does not cancel rotation', async () => {""",
    """await assert.rejects(f.oauth.token(), { code: 'siwc_session_expired' })
  assert.deepEqual(f.record(), META_WITH_ID_TOKEN)
})

test('one refresh for concurrent readers; one cancellation does not cancel rotation', async () => {""",
    "expect ID-token hint metadata after terminal refresh",
)
replace_once(
    tests,
    """      } else {
        await assert.rejects(restarted.token(), { code: 'siwc_invalid_identity' })
        assert.deepEqual(f.record(), META)
      }""",
    """      } else {
        await assert.rejects(restarted.token(), { code: 'siwc_invalid_identity' })
        assert.deepEqual(f.record(), META_WITH_ID_TOKEN)
      }""",
    "expect ID-token hint metadata after identity rejection",
)
replace_once(
    tests,
    """  assert.equal(lost, 1)
  assert.equal(calls, 2)
  assert.deepEqual(f.record(), META)""",
    """  assert.equal(lost, 1)
  assert.equal(calls, 2)
  assert.deepEqual(f.record(), META_WITH_ID_TOKEN)""",
    "expect ID-token hint metadata after terminal refresh",
)

source = tests.read_text()
old_hint = "    assert.equal(auth.searchParams.has('id_token_hint'), false)"
if source.count(old_hint) != 2:
    raise SystemExit(f"reauthorization ID-token hint test: expected 2 anchors, found {source.count(old_hint)}")
source = source.replace(
    old_hint,
    "    assert.equal(auth.searchParams.get('id_token_hint'), f.record().idToken)\n"+
    "    assert.equal(auth.searchParams.get('login_hint'), ACCOUNT.email)",
    1,
)
tests.write_text(source)

for marker in ("id_token_hint", "login_hint", 'http-equiv="refresh"', "window.location.replace(", '<a href="'):
    if marker not in oauth.read_text():
        raise SystemExit(f"missing SIWC reauthorization/retry marker: {marker}")
print("SIWC safe token endpoint diagnostics applied and source/test anchors verified.")


# Journal a new binding when no prior signed-out registration would be overwritten.
# Regression coverage also asserts that an existing signed-out binding remains intact.
# This is a separate, non-authenticated state: it must never look like an account.
replace_once(
    oauth,
    "  let grant, registration, loading, pendingSave = false, pendingPlanLoss = false",
    "  let grant, registration, pendingRegistration, loading, pendingSave = false, pendingPlanLoss = false",
    "track pending dynamic client registration separately",
)
replace_once(
    oauth,
    """        if (stored === null) {
          grant = null
          return
        }
        if (!isObject(stored) || !issuedClient(stored.clientId) || !nonEmpty(stored.subject) ||
            (stored.email !== null && !nonEmpty(stored.email)) || !Array.isArray(stored.scopes)) throw storeFailed()""",
    """        if (stored === null) {
          grant = null
          registration = undefined
          pendingRegistration = undefined
          return
        }
        if (isObject(stored) && stored.pendingRegistration === true) {
          if (Object.keys(stored).length !== 2 || !issuedClient(stored.clientId)) throw storeFailed()
          grant = null
          registration = undefined
          pendingRegistration = { clientId: stored.clientId }
          return
        }
        if (!isObject(stored) || !issuedClient(stored.clientId) || !nonEmpty(stored.subject) ||
            (stored.email !== null && !nonEmpty(stored.email)) || !Array.isArray(stored.scopes)) throw storeFailed()""",
    "load minimal pending registration without elevating it to an account",
)
replace_once(
    oauth,
    """        registration = registrationOf(stored)
        grant = hasTokens ? stored : null""",
    """        registration = registrationOf(stored)
        pendingRegistration = undefined
        grant = hasTokens ? stored : null""",
    "separate verified registration from pending registration on load",
)
replace_once(
    oauth,
    """    if (newAccount && grant) throw error('sign_out_required', 'Sign out before connecting another ChatGPT account.')
    const hostId = await waitFor(storage(getHostId), signal)""",
    """    if (newAccount && grant) throw error('sign_out_required', 'Sign out before connecting another ChatGPT account.')
    if (newAccount && pendingRegistration) {
      await storage(() => store.clear())
      pendingRegistration = undefined
    }
    const hostId = await waitFor(storage(getHostId), signal)""",
    "clear an abandoned pending binding before explicit account switch",
)
replace_once(
    oauth,
    "    let selected = newAccount ? undefined : registration",
    "    let selected = newAccount ? undefined : (registration ?? pendingRegistration)",
    "resume an interrupted first registration with its issued client ID",
)
replace_once(
    oauth,
    """        let body
        try {
          body = await exchange({""",
    """        if (!selected && (!newAccount || !registration)) {
          const pending = { clientId, pendingRegistration: true }
          await storage(() => store.save(pending))
          pendingRegistration = { clientId }
        }
        let body
        try {
          body = await exchange({""",
    "persist issued client ID before the first token exchange",
)
replace_once(
    oauth,
    """        registration = registrationOf(next)
        consentRetry = pendingSave = pendingPlanLoss = false""",
    """        registration = registrationOf(next)
        pendingRegistration = undefined
        consentRetry = pendingSave = pendingPlanLoss = false""",
    "promote pending registration only after verified identity is saved",
)
replace_once(
    oauth,
    """    grant = null
    rejectedAccess = undefined
    pendingSave = pendingPlanLoss = false""",
    """    grant = null
    pendingRegistration = undefined
    rejectedAccess = undefined
    pendingSave = pendingPlanLoss = false""",
    "clear pending registration during sign-out",
)


replace_once(
    tests,
    "  const saves = [], calls = []",
    "  const saves = [], calls = [], bodies = []",
    "capture serialized request bodies separately from stable call snapshots",
)
replace_once(
    tests,
    "    calls.push({ url, form })",
    "    calls.push({ url, form }); bodies.push(options.body?.toString())",
    "capture exact serialized OAuth request body for byte-preservation regression",
)
replace_once(
    tests,
    "  return { oauth: open(), open, calls, saves, record: () => record }",
    "  return { oauth: open(), open, calls, bodies, saves, record: () => record }",
    "expose serialized request bodies separately",
)

pending_tests = r"""
test('one accepted callback cannot be replayed and concurrent sign-in cannot exchange a second code', async () => {
  let nonce, auth, releaseExchange, exchangeStartedResolve
  const exchangeStarted = new Promise((resolve) => { exchangeStartedResolve = resolve })
  const f = fixture({ exchange: () => {
    exchangeStartedResolve()
    return new Promise((resolve) => {
      releaseExchange = () => resolve(Response.json(tokens(nonce)))
    })
  } })
  let callbackReply
  const first = f.oauth.signIn({ notify: async (url) => {
    auth = new URL(url)
    nonce = auth.searchParams.get('nonce')
    callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
  } })
  await exchangeStarted
  const duplicate = await hit(callbackOf(auth, { client_id: CLIENT }))
  assert.equal(duplicate.status, 400)
  await assert.rejects(f.oauth.signIn({ notify: () => assert.fail('a second sign-in must not start') }), { code: 'siwc_busy' })
  releaseExchange()
  assert.deepEqual(await first, IN)
  assert.equal((await callbackReply).status, 200)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 1)
})

test('authorization code is preserved byte-for-byte through callback parsing and form serialization', async () => {
  const opaqueCode = 'opaque+slash/equals=percent%amp&tail';
  let nonce;
  const f = fixture({ exchange: (form) => {
    assert.equal(form.code, opaqueCode);
    return Response.json(tokens(nonce));
  } });
  assert.deepEqual(await signInAs(f.oauth, (auth) => {
    nonce = auth.searchParams.get('nonce');
  }, { client_id: CLIENT, code: opaqueCode }), IN);
  const tokenIndex = f.calls.findIndex(({ url }) => url === TOKEN);
  const tokenCall = f.calls[tokenIndex];
  const wireBody = f.bodies[tokenIndex];
  assert.equal(tokenCall.form.code, opaqueCode);
  assert.equal(wireBody, new URLSearchParams({
    grant_type: 'authorization_code',
    client_id: CLIENT,
    code: opaqueCode,
    code_verifier: tokenCall.form.code_verifier,
    redirect_uri: tokenCall.form.redirect_uri,
    resource: RESOURCE,
  }).toString());
  assert.match(wireBody, /code=opaque%2Bslash%2Fequals%3Dpercent%25amp%26tail/);
  const nativeRequest = new Request(TOKEN, {
    method: 'POST',
    headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ code: opaqueCode }),
  });
  assert.equal(await nativeRequest.text(), 'code=opaque%2Bslash%2Fequals%3Dpercent%25amp%26tail');
});

test('first registration is durably journaled before token exchange', async () => {
  let nonce
  const pending = { clientId: CLIENT, pendingRegistration: true }
  const f = fixture({ exchange: () => {
    assert.deepEqual(f.record(), pending)
    assert.deepEqual(f.saves, [pending])
    return Response.json(tokens(nonce))
  } })
  assert.deepEqual(await signInAs(f.oauth, (auth) => { nonce = auth.searchParams.get('nonce') }), IN)
  assert.deepEqual(f.saves[0], pending)
  assert.equal(f.record().subject, ACCOUNT.subject)
  assert.equal(f.record().pendingRegistration, undefined)
})

test('explicit new-account registration persists the issued client before token exchange', async () => {
  const pending = { clientId: CLIENT, pendingRegistration: true }
  let f
  f = fixture({ exchange: () => {
    assert.deepEqual(f.record(), pending)
    assert.deepEqual(f.saves, [pending])
    throw new Error('mock network failure')
  } })
  await assert.rejects(signInAs(f.oauth, (auth) => {
    assert.equal(auth.searchParams.get('client_id'), 'dynamic_agent_client')
    assert.equal(auth.searchParams.get('agent_name_hint'), 'DSH Go')
  }, { client_id: CLIENT }, true), { code: 'siwc_network' })
  assert.deepEqual(f.record(), pending)
  assert.deepEqual(f.saves, [pending])
})

test('pending registration survives process restart and resumes with the issued client ID', async () => {
  let nonce, unavailable = true
  const auths = []
  const f = fixture({ exchange: () => {
    if (unavailable) throw new Error('mock network failure')
    return Response.json(tokens(nonce))
  } })
  const inspect = (auth) => {
    auths.push(auth)
    nonce = auth.searchParams.get('nonce')
    if (auths.length === 1) {
      assert.equal(auth.searchParams.get('client_id'), 'dynamic_agent_client')
      assert.equal(auth.searchParams.has('agent_name_hint'), true)
    } else {
      assert.equal(auth.searchParams.get('client_id'), CLIENT)
      assert.equal(auth.searchParams.has('agent_name_hint'), false)
      assert.equal(auth.searchParams.has('id_token_hint'), false)
      assert.equal(auth.searchParams.has('login_hint'), false)
    }
  }
  await assert.rejects(signInAs(f.oauth, inspect), { code: 'siwc_network' })
  assert.deepEqual(f.record(), { clientId: CLIENT, pendingRegistration: true })
  const restarted = f.open()
  assert.deepEqual(await restarted.status(), OUT)
  await assert.rejects(restarted.token(), { code: 'siwc_sign_in_required' })
  unavailable = false
  assert.deepEqual(await signInAs(restarted, inspect, {}), IN)
  assert.equal(auths.length, 2)
  assert.deepEqual(auths.map((auth) => auth.searchParams.get('client_id')), ['dynamic_agent_client', CLIENT])
  assert.equal(f.record().subject, ACCOUNT.subject)
})

test('explicit sign-out clears pending registration and the next attempt starts dynamic registration', async () => {
  let nonce, unavailable = true
  const f = fixture({ exchange: () => {
    if (unavailable) throw new Error('mock network failure')
    return Response.json(tokens(nonce))
  } })
  const inspect = (auth) => { nonce = auth.searchParams.get('nonce') }
  await assert.rejects(signInAs(f.oauth, inspect), { code: 'siwc_network' })
  assert.deepEqual(f.record(), { clientId: CLIENT, pendingRegistration: true })
  await f.oauth.signOut()
  assert.equal(f.record(), null)
  assert.deepEqual(await f.oauth.status(), OUT)
  unavailable = false
  assert.deepEqual(await signInAs(f.open(), (auth) => {
    assert.equal(auth.searchParams.get('client_id'), 'dynamic_agent_client')
    assert.equal(auth.searchParams.get('agent_name_hint'), 'DSH Go')
    inspect(auth)
  }), IN)
})

test('pending registration storage failure aborts before token exchange', async () => {
  const f = fixture({ save: () => { throw new Error('mock storage failure') } })
  await assert.rejects(signInAs(f.oauth, () => {}), { code: 'siwc_store_failed' })
  assert.equal(f.calls.length, 0)
  assert.equal(f.saves.length, 0)
  assert.equal(f.record(), null)
  assert.deepEqual(await f.oauth.status(), OUT)
})

test('sign-out racing pending registration persistence clears it before any token exchange', async () => {
  let beginSave, finishSave
  const saveStarted = new Promise((resolve) => { beginSave = resolve })
  const saveGate = new Promise((resolve) => { finishSave = resolve })
  const f = fixture({
    save: async (value) => {
      if (value.pendingRegistration === true) {
        beginSave()
        await saveGate
      }
    },
    exchange: () => { throw new Error('token exchange must not run after sign-out') },
  })
  const flow = signInAs(f.oauth, () => {})
  await saveStarted
  const signingOut = f.oauth.signOut()
  finishSave()
  await assert.rejects(flow, { code: 'siwc_cancelled' })
  await signingOut
  assert.equal(f.calls.length, 0)
  assert.equal(f.record(), null)
  assert.deepEqual(await f.oauth.status(), OUT)
})

test('malformed pending registration fails closed', async () => {
  const f = fixture({ initial: { clientId: CLIENT, pendingRegistration: true, subject: ACCOUNT.subject } })
  await assert.rejects(f.oauth.status(), { code: 'siwc_store_failed' })
})

"""
replace_once(
    tests,
    "test('incomplete or denied registration never exchanges a code or echoes provider data', async (t) => {",
    pending_tests + "test('incomplete or denied registration never exchanges a code or echoes provider data', async (t) => {",
    "add pending registration persistence and recovery regressions",
)
source = tests.read_text()
invalid_grant_marker = "test('invalid_grant retries through a redirect in the same browser tab'"
start = source.find(invalid_grant_marker)
if start < 0:
    raise SystemExit("pending registration test: invalid_grant retry test not found")
end = source.find("\ntest(", start + len(invalid_grant_marker))
if end < 0:
    end = len(source)
block = source[start:end]
old_saves = "  assert.equal(f.saves.length, 0)"
if block.count(old_saves) != 1:
    raise SystemExit(f"pending registration test: expected one invalid_grant save assertion, found {block.count(old_saves)}")
block = block.replace(
    old_saves,
    "  assert.equal(f.saves.length, 1)\n  assert.deepEqual(f.record(), { clientId: CLIENT, pendingRegistration: true })",
    1,
)
source = source[:start] + block + source[end:]
tests.write_text(source)
replace_once(
    tests,
    """    assert.deepEqual(await f.oauth.status(), OUT)
    assert.equal(f.saves.length, 0)
  })
})

test('missing plan scope retains the identity but never supplies an inference token', async () => {""",
    """    assert.deepEqual(await f.oauth.status(), OUT)
    assert.deepEqual(f.record(), { clientId: CLIENT, pendingRegistration: true })
    assert.equal(f.saves.length, 1)
  })
})

test('missing plan scope retains the identity but never supplies an inference token', async () => {""",
    "retain only pending client binding after untrusted ID token",
)

# SIWC regression-only validation: explicit account switches retain the prior verified binding.

# [siwc-tests] Browser-disconnect and pending-store sign-out race regressions.
replace_once(
    oauth,
    """      heldResponse = res
      current.resolve({""",
    """      heldResponse = res
      res.once('close', () => {
        if (!res.writableEnded && heldResponse === res) {
          heldResponse = undefined
          report('callback_response_disconnected')
        }
      })
      current.resolve({""",
    "invalidate a disconnected browser callback response",
)
replace_once(
    oauth,
    "    canRedirect() { return heldResponse !== undefined && !manualUsed },",
    "    canRedirect() { return heldResponse !== undefined && !heldResponse.destroyed && !heldResponse.writableEnded && !manualUsed },",
    "require a live browser response before retry redirect",
)

disconnect_test = r"""test('a disconnected browser callback cannot receive a same-tab invalid_grant retry', async () => {
  const diagnostics = []
  const auths = []
  let callbackRequest, releaseExchange, exchangeStartedResolve, disconnectedResolve
  const exchangeStarted = new Promise((resolve) => { exchangeStartedResolve = resolve })
  const disconnected = new Promise((resolve) => { disconnectedResolve = resolve })
  const f = fixture({ exchange: () => {
    exchangeStartedResolve()
    return new Promise((resolve) => { releaseExchange = resolve })
  } })
  const flow = f.oauth.signIn({
    diagnostic: (event) => {
      diagnostics.push(event)
      if (event === 'callback_response_disconnected') disconnectedResolve()
    },
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackRequest = request(callbackOf(auth, { client_id: CLIENT }), { agent: false }, (res) => res.resume())
      callbackRequest.on('error', () => {})
      callbackRequest.end()
    },
  })
  await exchangeStarted
  callbackRequest.destroy()
  await Promise.race([
    disconnected,
    new Promise((_, reject) => setTimeout(() => reject(new Error('browser disconnect was not observed')), 1_000)),
  ])
  releaseExchange(new Response(JSON.stringify({ error: 'invalid_grant' }), { status: 400 }))
  await assert.rejects(flow, { code: 'siwc_invalid_grant' })
  assert.equal(auths.length, 1)
  assert.ok(diagnostics.includes('callback_response_disconnected'))
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
})

"""
marker="test('invalid_grant retries through a redirect in the same browser tab'"
replace_once(
    tests,
    marker,
    disconnect_test + marker,
    "add disconnected browser callback regression",
)
