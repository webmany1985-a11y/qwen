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

pattern = r"(?ms)^      if \(!opened\) \{\n.*?(?=^      report\('manual_prompt_pending'\))"
new = """      const retrying = opened
      if (!opened) {
        opened = true
      } else {
        const response = heldResponse
        if (!response || manualUsed) {
          pending = undefined
          throw error('callback_unavailable', 'The previous browser response cannot be completed.')
        }
        heldResponse = undefined
        // Complete the old loopback response and request a new browser navigation.
        reply(response, 200, 'Return to the app to continue authorization.')
      }
      const notified = (async () => {
        try { await notify(url) } catch {
          throw error('notification_failed', 'The OpenAI sign-in URL could not be delivered.')
        }
      })()
      await waitFor(notified, attempt, failure)
      if (retrying) report('callback_retry_reopened')
"""
source = oauth.read_text(encoding="utf-8")
source, count = re.subn(pattern, new, source, count=1)
if count != 1:
    raise SystemExit(f"reopen SIWC retry in a fresh browser tab: expected one match, found {count}")
oauth.write_text(source, encoding="utf-8")
replace_once(
    oauth,
    "if (!selected) url.searchParams.set('agent_name_hint', 'dsh-Go')",
    "if (!selected) url.searchParams.set('agent_name_hint', 'DSH Go')",
    "use the app's documented display name for dynamic registration",
)

source = tests.read_text(encoding="utf-8")
dynamic_pattern = r"test\('dynamic signup sends exact callback/PKCE and rejects unrelated callbacks', async \(\) => \{.*?\n\}\)\s*(?=test\('validated existing client)"
dynamic_replacement = """test('dynamic signup sends exact callback/PKCE and rejects unrelated callbacks', async () => {
  let auth, callbackReply, callbackFlow
  const diagnostics = []
  const f = fixture({ exchange: (form) => {
    assert.deepEqual(form, {
      client_id: CLIENT, code: 'mock-code', code_verifier: form.code_verifier,
      grant_type: 'authorization_code', redirect_uri: auth.searchParams.get('redirect_uri'), resource: RESOURCE,
    })
    assert.match(form.code_verifier, /^[A-Za-z0-9_-]{43}$/)
    assert.equal(digest(form.code_verifier), auth.searchParams.get('code_challenge'))
    return Response.json(tokens(auth.searchParams.get('nonce')))
  } })
  assert.deepEqual(await f.oauth.status(), OUT)
  const result = await f.oauth.signIn({ notify: (url) => {
    auth = new URL(url)
    // Run the browser callback independently: notify must return before signIn
    // can finish waiting for both notification and the callback response.
    callbackFlow = (async () => {
      const q = auth.searchParams
      assert.equal(auth.origin + auth.pathname, AUTHORIZE)
      assert.equal(q.get('client_id'), 'dynamic_agent_client')
      assert.equal(q.get('agent_name_hint'), 'DSH Go')
      assert.equal(q.get('ext_agent_host_id'), HOST)
      assert.equal(q.get('scope'), SCOPE)
      assert.equal(q.get('resource'), RESOURCE)
      assert.equal(q.get('response_type'), 'code')
      assert.equal(q.get('code_challenge_method'), 'S256')
      assert.match(q.get('state'), /^[A-Za-z0-9_-]{43}$/)
      assert.match(q.get('nonce'), /^[A-Za-z0-9_-]{43}$/)
      assert.notEqual(q.get('state'), q.get('nonce'))
      assert.match(q.get('redirect_uri'), /^http:\/\/127\.0\.0\.1:[1-9][0-9]*\/auth\/callback$/)
      const callback = callbackOf(auth, { client_id: CLIENT, scope: 'openid' })
      assert.equal((await hit(callback, { headers: { Host: 'other.invalid' } })).status, 404)
      assert.equal((await hit(callback, { method: 'POST' })).status, 404)
      const wrongPath = new URL(callback)
      wrongPath.pathname = '/callback'
      assert.equal((await hit(wrongPath)).status, 404)
      assert.equal((await hit(callbackOf(auth, { state: 'wrong', error: 'access_denied', code: null }))).status, 400)
      const duplicate = new URL(callback)
      duplicate.searchParams.append('state', q.get('state'))
      assert.equal((await hit(duplicate)).status, 400)
      assert.equal(f.calls.length, 0)
      callbackReply = await hit(callback)
    })()
  }, diagnostic: (event) => diagnostics.push(event) })
  const q = auth.searchParams
  assert.equal(auth.origin + auth.pathname, AUTHORIZE)
  assert.equal(q.get('client_id'), 'dynamic_agent_client')
  assert.equal(q.get('agent_name_hint'), 'DSH Go')
  assert.equal(q.get('ext_agent_host_id'), HOST)
  assert.equal(q.get('scope'), SCOPE)
  assert.equal(q.get('resource'), RESOURCE)
  assert.equal(q.get('response_type'), 'code')
  assert.equal(q.get('code_challenge_method'), 'S256')
  assert.match(q.get('state'), /^[A-Za-z0-9_-]{43}$/)
  assert.match(q.get('nonce'), /^[A-Za-z0-9_-]{43}$/)
  assert.notEqual(q.get('state'), q.get('nonce'))
  assert.match(q.get('redirect_uri'), /^http:\\/\\/127\\.0\\.0\\.1:[1-9][0-9]*\\/auth\\/callback$/)
  const reply = await callbackReply
  assert.equal(reply.status, 200)
  assert.equal(reply.headers['cache-control'], 'no-store')
  assert.equal(reply.headers['referrer-policy'], 'no-referrer')
  assert.doesNotMatch(reply.text, /mock-code|mock-refresh/)
  assert.deepEqual(result, IN)
  assert.deepEqual(await f.open().status(), IN)
  assert.equal(await f.oauth.token(), 'mock-access')
  assert.deepEqual(f.record().scopes, SCOPE.split(' '))
  assert.deepEqual(f.calls.map(({ url }) => url), [TOKEN, JWKS])
  assert.ok(diagnostics.includes('automatic_accepted'))
})

"""
source, count = re.subn(dynamic_pattern, dynamic_replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit(f"replace dynamic signup test: expected one match, found {count}")

source = tests.read_text(encoding="utf-8")
pattern = r"test\('invalid_grant[^']*', async \(\) => \{.*?\n\}\)\s*(?=test\()"
replacement = """test('invalid_grant retries with a fresh browser authorization and the issued client', async () => {
  const auths = []
  const browserFlows = []
  let notifyCount = 0
  const f = fixture({ exchange: () => Response.json({ error: 'invalid_grant' }, { status: 400 }) })
  await assert.rejects(f.oauth.signIn({ notify: async (url) => {
    notifyCount++
    const auth = new URL(url)
    auths.push(auth)
    browserFlows.push((async () => {
      const fields = notifyCount === 1 ? { client_id: CLIENT } : {}
      const response = await hit(callbackOf(auth, fields))
      assert.equal(response.status, 200)
    })())
  } }), { code: 'siwc_invalid_grant' })
  await Promise.all(browserFlows)
  assert.equal(notifyCount, 2)
  assert.equal(auths.length, 2)
  assert.deepEqual(auths.map((url) => url.searchParams.get('client_id')), ['dynamic_agent_client', CLIENT])
  const exchanges = f.calls.map(({ form }) => form)
  assert.equal(exchanges.length, 2)
  assert.notEqual(exchanges[0].code_verifier, exchanges[1].code_verifier)
  assert.deepEqual(exchanges.map((form) => form.client_id), [CLIENT, CLIENT])
  for (const key of ['state', 'nonce', 'code_challenge']) {
    assert.notEqual(auths[0].searchParams.get(key), auths[1].searchParams.get(key))
  }
  assert.equal(f.saves.length, 0)
})

"""
source, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit(f"replace retry regression test: expected one match, found {count}")

replace_once(
    tests,
    "assert.equal(q.get('agent_name_hint'), 'dsh-Go')",
    "assert.equal(q.get('agent_name_hint'), 'DSH Go')",
    "assert app name matches the registration hint",
)

old_diag = """      browserFlow = (async () => {
        const firstReply = await hit(callbackOf(first, { client_id: CLIENT }))
        assert.equal(firstReply.status, 303)
        const retry = new URL(firstReply.headers.location)
        auths.push(retry)
        await hit(callbackOf(retry, {}))
      })()
"""
new_diag = """      browserFlow = (async () => {
        const firstReply = await hit(callbackOf(first, { client_id: CLIENT }))
        assert.equal(firstReply.status, 200)
      })()
    },
  }), { code: 'siwc_invalid_grant' })
  await browserFlow
  assert.equal(auths.length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_object_code_invalid_grant_request_req_safe-123'))
  assert.ok(diagnostics.includes('callback_retry_reopened'))
  assert.doesNotMatch(diagnostics.join(' '), /private response detail|mock-code|code_verifier|access_token/)
  assert.equal(f.calls.length, 2)
})

"""
# Replace the entire diagnostics test to match the two-notification retry behavior.
diag_pattern = r"test\('token endpoint diagnostics retain only status, error shape, code, and safe request ID', async \(\) => \{.*?\n\}\)\n\n"
diag_replacement = """test('token endpoint diagnostics retain safe error metadata and reopen retry authorization', async () => {
  const diagnostics = []
  const auths = []
  const f = fixture({ exchange: () => new Response(JSON.stringify({
    error: { code: 'invalid_grant', message: 'private response detail must not be logged' },
  }), { status: 400, headers: { 'x-request-id': 'req_safe-123' } }) })
  const browserFlows = []
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      browserFlows.push((async () => {
        const fields = auths.length === 1 ? { client_id: CLIENT } : {}
        const response = await hit(callbackOf(auth, fields))
        assert.equal(response.status, 200)
      })())
    },
  }), { code: 'siwc_invalid_grant' })
  await Promise.all(browserFlows)
  assert.equal(auths.length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_object_code_invalid_grant_request_req_safe-123'))
  assert.ok(diagnostics.includes('callback_retry_reopened'))
  assert.doesNotMatch(diagnostics.join(' '), /private response detail|mock-code|code_verifier|access_token/)
  assert.equal(f.calls.length, 2)
})

"""
source, count = re.subn(diag_pattern, diag_replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit(f"replace token diagnostic regression test: expected one match, found {count}")
tests.write_text(source, encoding="utf-8")

# Correlate one SIWC attempt across the browser, callback, token exchange and
# final grant commit. Only the random attempt ID and safe categorical values
# are logged; URLs, callback parameters, codes and tokens are never recorded.
bridge = root / "app/assets/engine/auth/bridge.mjs"
replace_once(
    bridge,
    """  async #runSiwc(attempt, siwc, newAccount) {
    try {
      await siwc.oauth.signIn({""",
    """  async #runSiwc(attempt, siwc, newAccount) {
    this.#log(`openai-siwc: attempt_started id=${attempt.id} new_account=${newAccount === true}`)
    try {
      await siwc.oauth.signIn({""",
    "log SIWC attempt start",
)
replace_once(
    bridge,
    """      })
      siwc.invalidate()
      // A returned authorization has already committed. Late cancellation did not undo it.""",
    """      })
      this.#log(`openai-siwc: attempt_authorized id=${attempt.id}`)
      siwc.invalidate()
      // A returned authorization has already committed. Late cancellation did not undo it.""",
    "log SIWC authorization completion",
)
replace_once(
    bridge,
    """    } catch (error) {
      if (attempt.controller.signal.aborted) this.#finishWithdrawn(attempt)
      else this.#finish(attempt, 'failed', error?.code === 'siwc_access_denied' ? ERRORS.denied""",
    """    } catch (error) {
      const safeCode = typeof error?.code === 'string' && /^siwc_[a-z0-9_]+$/.test(error.code)
        ? error.code.slice(5) : 'unknown'
      this.#log(`openai-siwc: attempt_failed id=${attempt.id} code=${safeCode} aborted=${attempt.controller.signal.aborted}`)
      if (attempt.controller.signal.aborted) this.#finishWithdrawn(attempt)
      else this.#finish(attempt, 'failed', error?.code === 'siwc_access_denied' ? ERRORS.denied""",
    "log SIWC terminal failure",
)
replace_once(
    bridge,
    """    if (url !== undefined) {
      this.#log(`${attempt.provider}: authorize page at ${hostOf(url)}${attempt.callbackLikely ? '' : ' (paste only)'}`)""",
    """    if (url !== undefined) {
      if (attempt.provider === SIWC_PROVIDER) this.#log(`openai-siwc: browser_authorize_notice id=${attempt.id} host=${hostOf(url)}`)
      this.#log(`${attempt.provider}: authorize page at ${hostOf(url)}${attempt.callbackLikely ? '' : ' (paste only)'}`)""",
    "correlate SIWC browser navigation",
)
replace_once(
    bridge,
    """      this.#log(`${attempt.provider}: login method "${choice.id}"`)""",
    """      if (attempt.provider === SIWC_PROVIDER) this.#log(`openai-siwc: login_method id=${attempt.id} method=${String(choice.id).replace(/[^a-z0-9_-]/gi, '_').slice(0, 32)}`)
      this.#log(`${attempt.provider}: login method "${choice.id}"`)""",
    "log SIWC login method",
)
print("SIWC retry and correlated safe diagnostic logging applied.")
