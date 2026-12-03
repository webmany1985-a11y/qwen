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

old = """      if (!opened) {
        opened = true
        const notified = (async () => {
          try { await notify(url) } catch {
            throw error('notification_failed', 'The OpenAI sign-in URL could not be delivered.')
          }
        })()
        await waitFor(notified, attempt, failure)
      } else {
        const response = heldResponse
        if (!response || manualUsed) {
          pending = undefined
          throw error('callback_unavailable', 'The previous browser response cannot be redirected.')
        }
        heldResponse = undefined
        report('callback_retry_redirect')
        redirectReply(response, url)
      }
"""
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
        // Finish the old loopback response, then ask the app to open a fresh
        // authorization URL. Custom Tabs may replay a 303 callback instead of
        // following it reliably; a new tab gives the retry its own navigation.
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
replace_once(oauth, old, new, "reopen SIWC retry in a fresh browser tab")

replace_once(
    oauth,
    "if (!selected) url.searchParams.set('agent_name_hint', 'dsh-Go')",
    "if (!selected) url.searchParams.set('agent_name_hint', 'DSH Go')",
    "use the app's documented display name for dynamic registration",
)

source = tests.read_text(encoding="utf-8")
pattern = r"test\('invalid_grant retries through a redirect in the same browser tab', async \(\) => \{.*?\n\}\)\n(?=test\('incomplete or denied registration)"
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

print("SIWC retry now requests a fresh browser navigation; regression tests updated.")
