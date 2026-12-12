from pathlib import Path

root = Path("upstream")
oauth = root / "app/assets/engine/auth/siwc/oauth.mjs"
tests = root / "app/tool/engine_auth/siwc-oauth.test.mjs"
manifest = root / "app/android/app/src/main/AndroidManifest.xml"


def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


reply_block = """function reply(res, status, text) {
  res.writeHead(status, {
    'Content-Type': 'text/plain; charset=utf-8',
    'Cache-Control': 'no-store',
    'Referrer-Policy': 'no-referrer',
    'X-Content-Type-Options': 'nosniff',
    Connection: 'close',
  })
  res.end(text)
}"""

return_helper = reply_block + """

// A validated loopback callback must bring the Android host back to foreground.
// This fixed URI carries no OAuth code, state, token, or account data.
function returnToAppReply(res) {
  res.writeHead(302, {
    Location: 'dshauth://return',
    'Cache-Control': 'no-store',
    'Referrer-Policy': 'no-referrer',
    'X-Content-Type-Options': 'nosniff',
    Connection: 'close',
  })
  res.end()
}"""

replace_once(oauth, reply_block, return_helper, "add fixed Android app-return response")

replace_once(
    oauth,
    """    if (params.getAll('error').length > 1 || params.getAll('code').length > 1 || params.getAll('client_id').length > 1 ||
        (params.has('error') && (!providerError || params.has('code')))) {
      reply(res, 400, 'Invalid authorization callback.')
      failed(error('invalid_callback', 'OpenAI returned a malformed authorization callback.'))
    } else if (providerError) {""",
    """    if (params.getAll('error').length > 1 || params.getAll('code').length > 1 || params.getAll('client_id').length > 1 ||
        (params.has('error') && (!providerError || params.has('code')))) {
      returnToAppReply(res)
      failed(error('invalid_callback', 'OpenAI returned a malformed authorization callback.'))
    } else if (providerError) {""",
    "return to Android after a state-valid malformed callback",
)

replace_once(
    oauth,
    """    } else if (providerError) {
      reply(res, 400, 'Authorization was not completed. Return to the app.')
      failed(providerError === 'access_denied'""",
    """    } else if (providerError) {
      returnToAppReply(res)
      failed(providerError === 'access_denied'""",
    "return to Android after a state-valid provider denial",
)

replace_once(
    oauth,
    """    } else if (!nonEmpty(code) || (selected
      ? params.has('client_id') && client !== selected.clientId
      : !issuedClient(client))) {
      reply(res, 400, 'Invalid authorization callback.')
      failed(error('invalid_callback', 'OpenAI returned a malformed authorization callback.'))
    } else {
      reply(res, 200, 'Authorization response received. Return to the app.')
      received({""",
    """    } else if (!nonEmpty(code) || (selected
      ? params.has('client_id') && client !== selected.clientId
      : !issuedClient(client))) {
      returnToAppReply(res)
      failed(error('invalid_callback', 'OpenAI returned a malformed authorization callback.'))
    } else {
      returnToAppReply(res)
      received({""",
    "return to Android after the validated authorization callback",
)

manifest_marker = '            <meta-data android:name="flutter_deeplinking_enabled" android:value="false" />'
manifest_filter = manifest_marker + """
            <!-- SIWC loopback callback returns through this fixed, data-free URI. -->
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="dshauth" android:host="return" />
            </intent-filter>"""
replace_once(manifest, manifest_marker, manifest_filter, "register SIWC app-return URI on MainActivity")

source = tests.read_text(encoding="utf-8")

replace_once(
    tests,
    "  assert.equal(callbackResponse.status, 200)",
    "  assert.equal(callbackResponse.status, 302)\n  assert.equal(callbackResponse.headers.location, 'dshauth://return')",
    "assert immediate Android return after callback",
)

old_callback_assert = "  assert.equal((await callbackReply).status, 200)"
new_callback_assert = """  const callbackResponse = await callbackReply
  assert.equal(callbackResponse.status, 302)
  assert.equal(callbackResponse.headers.location, 'dshauth://return')"""
count = source.count(old_callback_assert)
if count != 3:
    raise SystemExit(f"update invalid_grant callback assertions: expected 3 matches, found {count}")
source = source.replace(old_callback_assert, new_callback_assert)

replace_once(
    tests,
    "        assert.equal(acceptedReply.status, 200)",
    "        assert.equal(acceptedReply.status, 302)\n        assert.equal(acceptedReply.headers.location, 'dshauth://return')",
    "assert Android return for accepted initial callback after stale callback",
)

tests.write_text(source, encoding="utf-8")

oauth_source = oauth.read_text(encoding="utf-8")
manifest_source = manifest.read_text(encoding="utf-8")
test_source = tests.read_text(encoding="utf-8")
if oauth_source.count("returnToAppReply(res)") != 4:
    raise SystemExit("all four state-valid callback outcomes must return to the Android host")
if "Location: 'dshauth://return'" not in oauth_source:
    raise SystemExit("fixed app-return Location is missing")
if 'android:scheme="dshauth" android:host="return"' not in manifest_source:
    raise SystemExit("Android MainActivity does not declare dshauth://return")
if "callbackResponse.headers.location, 'dshauth://return'" not in test_source:
    raise SystemExit("SIWC callback tests do not assert the Android return target")
if "reply(res, 200, 'Authorization response received. Return to the app.')" in oauth_source:
    raise SystemExit("plain-text callback response still leaves the browser in front")
print("SIWC_APP_RETURN_OK; every state-valid callback redirects to the exported Android host without carrying OAuth data.")
