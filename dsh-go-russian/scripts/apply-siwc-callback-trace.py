from pathlib import Path
import re

root = Path("upstream")
oauth = root / "app/assets/engine/auth/siwc/oauth.mjs"
bridge = root / "app/assets/engine/auth/bridge.mjs"
bridge_tests = root / "app/tool/engine_auth/bridge.test.mjs"

def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

replace_once(
    oauth,
    """  const report = (event) => {
    try { diagnostic?.(event) } catch {}
  }
  const deadline = AbortSignal.timeout(5 * 60_000)""",
    """  const report = (event) => {
    try { diagnostic?.(event) } catch {}
  }
  report('callback_listener_starting')
  const deadline = AbortSignal.timeout(5 * 60_000)""",
    "trace callback listener startup",
)
replace_once(
    oauth,
    """        redirect = new URL('http://' + LOOPBACK + ':' + server.address().port + CALLBACK)
        resolve()""",
    """        redirect = new URL('http://' + LOOPBACK + ':' + server.address().port + CALLBACK)
        report('callback_listener_ready')
        resolve()""",
    "trace callback listener readiness",
)
replace_once(
    oauth,
    """    pending = undefined
    const code = params.get('code')""",
    """    pending = undefined
    report('callback_state_accepted')
    const code = params.get('code')""",
    "trace accepted callback state",
)
replace_once(
    oauth,
    """    } else {
      report('automatic_accepted')
      // Hold the response through token exchange""",
    """    } else {
      report('callback_code_accepted')
      report('automatic_accepted')
      // Hold the response through token exchange""",
    "trace accepted callback code",
)
replace_once(
    oauth,
    """      report('malformed_parameters')
      reply(res, 400""",
    """      report('callback_rejected_malformed')
      report('malformed_parameters')
      reply(res, 400""",
    "trace malformed callback",
)
replace_once(
    oauth,
    """    } else if (providerError) {
      report(providerError === 'access_denied' ? 'provider_access_denied' : 'provider_error')""",
    """    } else if (providerError) {
      report(providerError === 'access_denied' ? 'callback_provider_access_denied' : 'callback_provider_rejected')
      report(providerError === 'access_denied' ? 'provider_access_denied' : 'provider_error')""",
    "trace provider callback rejection",
)
replace_once(
    oauth,
    """    } else if (!nonEmpty(code)) {
      report('missing_code')""",
    """    } else if (!nonEmpty(code)) {
      report('callback_rejected_code_or_client')
      report('missing_code')""",
    "trace callback without code",
)
replace_once(
    oauth,
    """    } else if (current.selected ? params.has('client_id') && client !== current.selected.clientId : !issuedClient(client)) {
      report('invalid_client')""",
    """    } else if (current.selected ? params.has('client_id') && client !== current.selected.clientId : !issuedClient(client)) {
      report('callback_rejected_code_or_client')
      report('invalid_client')""",
    "trace callback client mismatch",
)
replace_once(
    oauth,
    """      server.on('error', () => {
        const cause = error('callback_unavailable'""",
    """      server.on('error', () => {
        report('callback_listener_failed')
        const cause = error('callback_unavailable'""",
    "trace callback listener failure",
)
replace_once(
    oauth,
    """        return await waitFor(Promise.race([callback.promise, manual]), attempt, failure)""",
    """        const result = await waitFor(Promise.race([callback.promise, manual]), attempt, failure)
        report('browser_callback_received')
        return result""",
    "trace callback received",
)
replace_once(
    oauth,
    """        await waitFor(notified, attempt, failure)
      } else {""",
    """        await waitFor(notified, attempt, failure)
        report('notification_delivered')
      } else {""",
    "trace browser notification delivery",
)
replace_once(
    oauth,
    """          body = await exchange({
            grant_type: 'authorization_code', client_id: clientId, code, code_verifier: verifier, redirect_uri: redirectUri,
          }, signal, diagnostic)""",
    """          report('token_exchange_started')
          body = await exchange({
            grant_type: 'authorization_code', client_id: clientId, code, code_verifier: verifier, redirect_uri: redirectUri,
          }, signal, diagnostic)""",
    "trace authorization code exchange",
)
replace_once(
    oauth,
    """          verified = await identity(body.id_token, { clientId, nonce, previous: selected, accessToken: tokens.accessToken, signal })""",
    """          report('identity_verification_started')
          verified = await identity(body.id_token, { clientId, nonce, previous: selected, accessToken: tokens.accessToken, signal })""",
    "trace identity verification",
)

tick = chr(96)
bridge = root / "app/assets/engine/auth/bridge.mjs"
bridge_source = bridge.read_text(encoding="utf-8")
bridge_pattern = r"(?ms)^  async #runSiwc\(attempt, siwc, newAccount\) \{\n.*?(?=^  #finishWithdrawn\()"
bridge_replacement = """  async #runSiwc(attempt, siwc, newAccount) {
    this.#log('openai-siwc: attempt_started id=' + attempt.id + ' new_account=' + (newAccount === true))
    try {
      await siwc.oauth.signIn({
        newAccount,
        signal: attempt.controller.signal,
        notify: (url) => this.#onNotice(attempt, { url }),
        prompt: (prompt) => this.#onPrompt(attempt, prompt),
        diagnostic: (event) => this.#log('openai-siwc: attempt=' + attempt.id + ' event=' + event),
      })
      this.#log('openai-siwc: attempt_authorized id=' + attempt.id)
      siwc.invalidate()
      this.#finish(attempt, 'done')
    } catch (error) {
      const safeCode = typeof error?.code === 'string' && /^siwc_[a-z0-9_]+$/.test(error.code)
        ? error.code.slice(5) : 'unknown'
      this.#log('openai-siwc: attempt_failed id=' + attempt.id + ' code=' + safeCode + ' aborted=' + attempt.controller.signal.aborted)
      if (attempt.controller.signal.aborted) this.#finishWithdrawn(attempt)
      else this.#finish(attempt, 'failed', describeFailure(error))
    }
  }

"""
bridge_source, count = re.subn(bridge_pattern, lambda _: bridge_replacement, bridge_source, count=1)
if count != 1:
    raise SystemExit(f"replace SIWC bridge runner: expected one match, found {count}")
bridge.write_text(bridge_source, encoding="utf-8")

old_notice = "      this.#log(" + tick + "$" + "{attempt.provider}: authorize page at $" + "{hostOf(url)}$" + "{attempt.callbackLikely ? '' : ' (paste only)'}" + tick + ")"
new_notice = "      if (attempt.provider === SIWC_PROVIDER) this.#log('openai-siwc: browser_authorize_notice id=' + attempt.id + ' host=' + hostOf(url))\n" + old_notice
replace_once(
    bridge,
    "    if (url !== undefined) {\n" + old_notice,
    "    if (url !== undefined) {\n" + new_notice,
    "correlate SIWC browser navigation",
)
old_method = "      this.#log(" + tick + "$" + "{attempt.provider}: login method " + '"' + "$" + "{choice.id}" + '"' + tick + ")"
new_method = "      if (attempt.provider === SIWC_PROVIDER) this.#log('openai-siwc: login_method id=' + attempt.id + ' method=' + String(choice.id).replace(/[^a-z0-9_-]/gi, '_').slice(0, 32))\n" + old_method
replace_once(bridge, old_method, new_method, "log SIWC login method")

replace_once(
    bridge_tests,
    """      signIn: async ({ notify }) => {
        notify('https://auth.openai.com/authorize?state=private-test-state')""",
    """      signIn: async ({ notify, prompt }) => {
        assert.equal(typeof prompt, 'function')
        assert.equal(await prompt({ kind: 'select', options: [{ id: 'browser' }] }), 'browser')
        notify('https://auth.openai.com/authorize?state=private-test-state&id_token_hint=private-id-token-hint&login_hint=private-login%40example.invalid')""",
    "verify SIWC manual prompt bridge wiring",
)

replace_once(
    bridge_tests,
    "  assert.doesNotMatch(logs.join(' '), /private-test-state|private-subject|private-upstream-error/)",
    "  assert.doesNotMatch(logs.join(' '), /private-test-state|private-id-token-hint|private-login@example\\.invalid|private-subject|private-upstream-error/)",
    "ensure SIWC authorization hints never enter logs",
)
print("SIWC_CALLBACK_TRACE_OK; same-tab 303 retry implementation left unchanged.")
