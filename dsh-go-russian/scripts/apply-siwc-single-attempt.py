from pathlib import Path
import re

root = Path("upstream")
oauth = root / "app/assets/engine/auth/siwc/oauth.mjs"
tests = root / "app/tool/engine_auth/siwc-oauth.test.mjs"


def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Keep the original callback -> one token exchange path while diagnosing the
# first invalid_grant. Do not silently start a second authorization attempt.
replace_once(
    oauth,
    "for (let attempt = 0; ; attempt++) {",
    "for (let attempt = 0; attempt < 1; attempt++) {",
    "limit SIWC sign-in to one authorization attempt",
)
replace_once(
    oauth,
    """          if (cause.code !== 'siwc_invalid_grant' || attempt !== 0 || !browser.canRedirect()) {
            const code = typeof cause?.code === 'string' && /^siwc_[a-z0-9_]+$/.test(cause.code)
              ? cause.code.slice(5) : 'unknown'
            report('token_exchange_failed_' + code)
            throw cause
          }
          report('token_exchange_invalid_grant_retry')
          selected ??= { clientId }
          continue""",
    """          const code = typeof cause?.code === 'string' && /^siwc_[a-z0-9_]+$/.test(cause.code)
            ? cause.code.slice(5) : 'unknown'
          report('token_exchange_failed_' + code)
          throw cause""",
    "fail the initial token exchange without automatic reauthorization",
)


def replace_test(source, old_name, replacement):
    pattern = r"(?ms)^test\('" + re.escape(old_name) + r"', async \(\) => \{\n.*?^\}\)\n"
    updated, count = re.subn(pattern, replacement.rstrip() + "\n", source, count=1)
    if count != 1:
        raise SystemExit(f"replace test {old_name!r}: expected one test, found {count}")
    return updated


source = tests.read_text(encoding="utf-8")

source = replace_test(
    source,
    "invalid_grant retries through a redirect in the same browser tab",
    r"""test('invalid_grant fails the initial exchange without starting another authorization', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => Response.json({ error: 'invalid_grant' }, { status: 400 }) })
  let callbackReply
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  }), { code: 'siwc_invalid_grant' })
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 1)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 1)
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
  assert.ok(!diagnostics.includes('token_exchange_invalid_grant_retry'))
})""",
)

source = replace_test(
    source,
    "token endpoint diagnostics retain only status, error shape, code, and safe request ID",
    r"""test('token endpoint diagnostics retain safe request evidence for one invalid_grant exchange', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: { code: 'invalid_grant', message: 'private response detail must not be logged' },
    error_description: 'The code_verifier does not match the authorization request.',
  }), { status: 400, headers: { 'x-request-id': 'req_safe-123' } }) })
  let callbackReply
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  }), { code: 'siwc_invalid_grant' })
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 1)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 1)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_object_code_invalid_grant_reason_pkce_request_req_safe-123'))
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
  assert.ok(!diagnostics.includes('token_exchange_invalid_grant_retry'))
  assert.doesNotMatch(diagnostics.join(' '), /private response detail|does not match|mock-code|code_verifier|access_token/)
})""",
)

source = replace_test(
    source,
    "string invalid_grant diagnostics verify the same-tab retry redirect",
    r"""test('string invalid_grant diagnostics retain safe evidence without a second authorization', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: 'invalid_grant',
    error_description: 'The authorization code has expired.',
  }), { status: 400, headers: { 'openai-request-id': 'req_safe-456' } }) })
  let callbackReply
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  }), { code: 'siwc_invalid_grant' })
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 1)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 1)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_string_code_invalid_grant_reason_code_expired_request_req_safe-456'))
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
  assert.ok(!diagnostics.includes('token_exchange_invalid_grant_retry'))
  assert.doesNotMatch(diagnostics.join(' '), /authorization code has expired|mock-code|code_verifier|access_token/)
})""",
)

source = replace_test(
    source,
    "callback state fingerprints distinguish a stale first-attempt callback from the retry callback in the same browser session",
    r"""test('callback state fingerprints reject a stale callback and accept the current initial callback', async () => {
  const diagnostics = []
  const auths = []
  let nonce, browserFlow
  const f = fixture({ exchange: () => Response.json(tokens(nonce)) })
  const resultPromise = f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      nonce = auth.searchParams.get('nonce')
      browserFlow = (async () => {
        const staleReply = await hit(callbackOf(auth, { state: 'stale-state', client_id: CLIENT }))
        assert.equal(staleReply.status, 400, 'a stale state must not consume the pending callback')
        const acceptedReply = await hit(callbackOf(auth, { client_id: CLIENT }))
        assert.equal(acceptedReply.status, 200)
      })()
    },
  })
  assert.deepEqual(await resultPromise, IN)
  await browserFlow
  assert.equal(auths.length, 1)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 1)
  const fingerprint = (auth) => createHash('sha256').update(auth.searchParams.get('state')).digest('hex')
  const current = fingerprint(auths[0])
  const stale = createHash('sha256').update('stale-state').digest('hex')
  assert.ok(diagnostics.includes('authorization_state_fingerprint_' + current))
  assert.ok(diagnostics.includes('callback_state_mismatch_expected_' + current + '_received_' + stale))
  assert.ok(diagnostics.includes('callback_state_accepted_expected_' + current + '_received_' + current))
  assert.ok(!diagnostics.includes('token_exchange_invalid_grant_retry'))
  assert.doesNotMatch(diagnostics.join(' '), /stale-state|mock-code|code_verifier|access_token/)
})""",
)

tests.write_text(source, encoding="utf-8")

# Fail closed if a later patch or transform reintroduces automatic retry.
oauth_source = oauth.read_text(encoding="utf-8")
if oauth_source.count("for (let attempt = 0; attempt < 1; attempt++) {") != 1:
    raise SystemExit("SIWC must contain exactly one bounded authorization attempt")
if "for (let attempt = 0; ; attempt++) {" in oauth_source:
    raise SystemExit("unbounded SIWC authorization retry loop remains")
if "report('token_exchange_invalid_grant_retry')" in oauth_source:
    raise SystemExit("automatic invalid_grant retry diagnostic remains")
if "selected ??= { clientId }" in oauth_source:
    raise SystemExit("automatic retry still reuses the issued client ID")
if "report('token_exchange_failed_' + code)" not in oauth_source:
    raise SystemExit("initial token exchange failure is not surfaced")
print("SIWC_SINGLE_ATTEMPT_OK; initial callback is exchanged once and invalid_grant is surfaced.")
