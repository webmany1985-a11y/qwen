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


# OpenAI's current OSS SIWC contract requires one fresh authorization after
# invalid_grant. Keep it bounded to exactly one retry, retaining only the
# newly issued client ID; each loop creates fresh state, nonce, PKCE and listener.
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
    """          if (cause.code !== 'siwc_invalid_grant' || attempt !== 0) {
            const code = typeof cause?.code === 'string' && /^siwc_[a-z0-9_]+$/.test(cause.code)
              ? cause.code.slice(5) : 'unknown'
            report('token_exchange_failed_' + code)
            throw cause
          }
          report('token_exchange_invalid_grant_retry')
          selected ??= { clientId }
          continue""",
    "retry invalid_grant once with a fresh authorization and retained issued client ID",
)


# The retry implementation also changed the first callback response lifecycle.
# Restore the original immediate 200 response and remove the now-unneeded
# same-tab redirect state entirely.
replace_once(
    oauth,
    """function redirectReply(res, url) {
  // Use native HTTP redirect so browser navigation does not depend on page scripts.
  reply(res, 302, 'Continuing ChatGPT authorization.', { Location: url })
}""",
    "",
    "remove same-tab retry redirect helper",
)
replace_once(
    oauth,
    "  let redirect, pending, heldResponse, opened = false, closed = false, manualUsed = false",
    "  let redirect, pending, closed = false",
    "remove retry-only browser session state",
)
replace_once(
    oauth,
    """      // Hold the response through token exchange so invalid_grant can redirect
      // the same browser tab to a new authorization request.
      heldResponse = res
      res.once('close', () => {
        if (!res.writableEnded && heldResponse === res) {
          heldResponse = undefined
          report('callback_response_disconnected')
        }
      })
      current.resolve({""",
    """      reply(res, 200, 'Authorization response received. Return to the app.')
      current.resolve({""",
    "restore immediate initial callback response",
)
replace_once(
    oauth,
    """      if (!opened) {
        opened = true
        const notified = (async () => {
          try { await notify(url) } catch {
            throw error('notification_failed', 'The OpenAI sign-in URL could not be delivered.')
          }
        })()
        await waitFor(notified, attempt, failure)
        report('notification_delivered')
      } else {
        const response = heldResponse
        if (!response || manualUsed) {
          pending = undefined
          throw error('callback_unavailable', 'The previous browser response cannot be redirected.')
        }
        heldResponse = undefined
        report('callback_retry_redirect')
        response.once('finish', () => report('callback_retry_response_finished'))
        redirectReply(response, url)
        report('callback_retry_page_sent')
      }""",
    """      const notified = (async () => {
        try { await notify(url) } catch {
          throw error('notification_failed', 'The OpenAI sign-in URL could not be delivered.')
        }
      })()
      await waitFor(notified, attempt, failure)
      report('notification_delivered')""",
    "remove second authorize navigation branch",
)
replace_once(
    oauth,
    "        manualUsed = true\n",
    "",
    "remove retry-only manual-used state",
)
replace_once(
    oauth,
    "    canRedirect() { return heldResponse !== undefined && !heldResponse.destroyed && !heldResponse.writableEnded && !manualUsed },\n",
    "",
    "remove retry-only canRedirect API",
)
replace_once(
    oauth,
    """    finish(success) {
      if (closed) return
      closed = true
      pending?.reject(cancelled())
      pending = undefined
      if (heldResponse) {
        reply(
          heldResponse,
          200,
          success ? 'Authorization completed. Return to the app.' : 'Authorization could not be completed. Return to the app.',
        )
        heldResponse = undefined
      }
      server.close()
    },""",
    """    finish() {
      if (closed) return
      closed = true
      pending?.reject(cancelled())
      pending = undefined
      server.close()
    },""",
    "simplify browser session finish after immediate callback response",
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
    "a disconnected browser callback cannot receive a same-tab invalid_grant retry",
    r"""test('invalid_grant starts one fresh authorization and acknowledges each callback immediately', async () => {
  const diagnostics = []
  const auths = []
  const exchanges = []
  let callbackReply, nonce, exchangeCount = 0
  const f = fixture({ exchange: async (form) => {
    const responseAfterCallback = await callbackReply
    assert.equal(responseAfterCallback.status, 302)
    assert.equal(responseAfterCallback.headers.location, 'dshauth://return')
    exchanges.push(form)
    if (++exchangeCount === 1) return new Response(JSON.stringify({ error: 'invalid_grant' }), { status: 400 })
    return Response.json(tokens(nonce))
  } })
  const status = await f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      nonce = auth.searchParams.get('nonce')
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  })
  assert.deepEqual(status, IN)
  const initialCallbackResponse = await callbackReply
  assert.equal(initialCallbackResponse.status, 200)
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 2)
  assert.deepEqual(auths.map((auth) => auth.searchParams.get('client_id')), ['dynamic_agent_client', CLIENT])
  assert.deepEqual(exchanges.map((form) => form.client_id), [CLIENT, CLIENT])
  for (const field of ['state', 'nonce', 'code_challenge']) {
    assert.notEqual(auths[0].searchParams.get(field), auths[1].searchParams.get(field))
  }
  assert.notEqual(exchanges[0].code_verifier, exchanges[1].code_verifier)
  assert.deepEqual(exchanges.map((form, index) => form.redirect_uri), auths.map((auth) => auth.searchParams.get('redirect_uri')))
  assert.ok(diagnostics.includes('token_exchange_invalid_grant_retry'))
})""",
)

source = replace_test(
    source,
    "invalid_grant retries through a redirect in the same browser tab",
    r"""test('invalid_grant retries at most once with the issued client in a fresh authorization', async () => {
  const diagnostics = []
  const auths = []
  let callbackReply
  const f = fixture({ exchange: async () => {
    const responseAfterCallback = await callbackReply
    assert.equal(responseAfterCallback.status, 302)
    assert.equal(responseAfterCallback.headers.location, 'dshauth://return')
    return Response.json({ error: 'invalid_grant' }, { status: 400 })
  } })
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  }), { code: 'siwc_invalid_grant' })
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 2)
  assert.deepEqual(auths.map((auth) => auth.searchParams.get('client_id')), ['dynamic_agent_client', CLIENT])
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 2)
  assert.deepEqual(f.calls.filter(({ url }) => url === TOKEN).map(({ form }) => form.client_id), [CLIENT, CLIENT])
  assert.notEqual(f.calls[0].form.code_verifier, f.calls[1].form.code_verifier)
  assert.notEqual(auths[0].searchParams.get('state'), auths[1].searchParams.get('state'))
  assert.equal(diagnostics.filter((event) => event === 'token_exchange_invalid_grant_retry').length, 1)
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
})""",
)

source = replace_test(
    source,
    "token endpoint diagnostics retain only status, error shape, code, and safe request ID",
    r"""test('token endpoint diagnostics retain safe evidence across one fresh invalid_grant authorization', async () => {
  const diagnostics = []
  const auths = []
  let nonce, callbackReply, exchangeCount = 0
  const f = fixture({ exchange: async () => {
    const responseAfterCallback = await callbackReply
    assert.equal(responseAfterCallback.status, 302)
    assert.equal(responseAfterCallback.headers.location, 'dshauth://return')
    if (++exchangeCount === 1) return new Response(JSON.stringify({
      error: { code: 'invalid_grant', message: 'private response detail must not be logged' },
      error_description: 'The code_verifier does not match the authorization request.',
    }), { status: 400, headers: { 'x-request-id': 'req_safe-123' } })
    return Response.json(tokens(nonce))
  } })
  const status = await f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      nonce = auth.searchParams.get('nonce')
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  })
  assert.deepEqual(status, IN)
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_object_code_invalid_grant_reason_pkce_request_req_safe-123'))
  assert.ok(diagnostics.includes('token_exchange_invalid_grant_retry'))
  assert.doesNotMatch(diagnostics.join(' '), /private response detail|does not match|mock-code|code_verifier|access_token/)
})""",
)

source = replace_test(
    source,
    "string invalid_grant diagnostics verify the same-tab retry redirect",
    r"""test('string invalid_grant diagnostics remain safe when the bounded fresh authorization also fails', async () => {
  const diagnostics = []
  const auths = []
  let callbackReply
  const f = fixture({ exchange: async () => {
    const responseAfterCallback = await callbackReply
    assert.equal(responseAfterCallback.status, 302)
    assert.equal(responseAfterCallback.headers.location, 'dshauth://return')
    return new Response(JSON.stringify({
      error: 'invalid_grant',
      error_description: 'The authorization code has expired.',
    }), { status: 400, headers: { 'openai-request-id': 'req_safe-456' } })
  } })
  await assert.rejects(f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
    },
  }), { code: 'siwc_invalid_grant' })
  assert.equal((await callbackReply).status, 200)
  assert.equal(auths.length, 2)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 2)
  assert.ok(diagnostics.includes('token_endpoint_failure_status_400_shape_string_code_invalid_grant_reason_code_expired_request_req_safe-456'))
  assert.ok(diagnostics.includes('token_exchange_invalid_grant_retry'))
  assert.ok(diagnostics.includes('token_exchange_failed_invalid_grant'))
  assert.doesNotMatch(diagnostics.join(' '), /authorization code has expired|mock-code|code_verifier|access_token/)
})""",
)

source = replace_test(
    source,
    "callback state fingerprints distinguish a stale first-attempt callback from the retry callback in the same browser session",
    r"""test('callback state fingerprints isolate stale callbacks across fresh invalid_grant attempts', async () => {
  const diagnostics = []
  const auths = []
  let nonce, callbackReply, exchangeCount = 0
  const f = fixture({ exchange: async () => {
    const responseAfterCallback = await callbackReply
    assert.equal(responseAfterCallback.status, 302)
    assert.equal(responseAfterCallback.headers.location, 'dshauth://return')
    if (++exchangeCount === 1) return new Response(JSON.stringify({ error: 'invalid_grant' }), { status: 400 })
    return Response.json(tokens(nonce))
  } })
  const status = await f.oauth.signIn({
    diagnostic: (event) => diagnostics.push(event),
    notify: async (url) => {
      const auth = new URL(url)
      auths.push(auth)
      nonce = auth.searchParams.get('nonce')
      const staleReply = await hit(callbackOf(auth, { state: 'stale-state', client_id: CLIENT }))
      assert.equal(staleReply.status, 400, 'a stale state must not consume the pending callback')
      callbackReply = hit(callbackOf(auth, { client_id: CLIENT }))
      const acceptedReply = await callbackReply
      assert.equal(acceptedReply.status, 200)
    },
  })
  assert.deepEqual(status, IN)
  assert.equal(auths.length, 2)
  assert.equal(f.calls.filter(({ url }) => url === TOKEN).length, 2)
  const fingerprint = (auth) => createHash('sha256').update(auth.searchParams.get('state')).digest('hex')
  const current = fingerprint(auths[1])
  const stale = createHash('sha256').update('stale-state').digest('hex')
  assert.ok(diagnostics.includes('authorization_state_fingerprint_' + fingerprint(auths[0])))
  assert.ok(diagnostics.includes('authorization_state_fingerprint_' + current))
  assert.ok(diagnostics.includes('callback_state_mismatch_expected_' + current + '_received_' + stale))
  assert.ok(diagnostics.includes('callback_state_accepted_expected_' + current + '_received_' + current))
  assert.doesNotMatch(diagnostics.join(' '), /stale-state|mock-code|code_verifier|access_token/)
})""",
)

tests.write_text(source, encoding="utf-8")

# Fail closed unless the official bounded fresh-authorization recovery is present.
oauth_source = oauth.read_text(encoding="utf-8")
for required in (
    "for (let attempt = 0; ; attempt++) {",
    "if (cause.code !== 'siwc_invalid_grant' || attempt !== 0)",
    "report('token_exchange_invalid_grant_retry')",
    "selected ??= { clientId }",
    "report('token_exchange_failed_' + code)",
    "reply(res, 200, 'Authorization response received. Return to the app.')",
):
    if required not in oauth_source:
        raise SystemExit(f"SIWC fresh-authorization recovery is missing: {required}")
for forbidden in (
    "function redirectReply(res, url)",
    "heldResponse",
    "canRedirect()",
    "callback_retry_redirect",
    "callback_retry_page_sent",
    "callback_retry_response_finished",
    "callback_response_disconnected",
):
    if forbidden in oauth_source:
        raise SystemExit(f"SIWC same-tab held-response retry must remain absent: {forbidden}")
print("SIWC_FRESH_AUTH_RETRY_OK; invalid_grant starts one new authorization with the issued client ID and fresh PKCE/state.")
