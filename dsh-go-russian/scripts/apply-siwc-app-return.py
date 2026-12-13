from pathlib import Path
import re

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


return_helper = """  res.end(text)
}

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
replace_once(
    oauth,
    "  res.end(text)\n}",
    return_helper,
    "add fixed Android app-return response",
)

replace_once(
    oauth,
    "      reply(res, 400, 'Authorization was not completed. Return to the app.')",
    "      returnToAppReply(res)",
    "return to Android after a state-valid provider denial",
)

replace_once(
    oauth,
    "      reply(res, 200, 'Authorization response received. Return to the app.')",
    "      returnToAppReply(res)",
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


def replace_text_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)


source = replace_text_once(
    source,
    "  assert.equal(initialCallbackResponse.status, 200)",
    "  assert.equal(initialCallbackResponse.status, 302)\n  assert.equal(initialCallbackResponse.headers.location, 'dshauth://return')",
    "assert immediate Android return after callback",
)

source, dynamic_reply_count = re.subn(
    r"(?m)^(\s*)assert\.equal\(reply\.status, 200\)$",
    lambda match: match.group(1) + "assert.equal(reply.status, 302)\n" + match.group(1) + "assert.equal(reply.headers.location, 'dshauth://return')",
    source,
    count=1,
)
if dynamic_reply_count != 1:
    raise SystemExit(f"dynamic registration callback assertion: expected one match, found {dynamic_reply_count}")

old_callback_assert = "  assert.equal((await callbackReply).status, 200)"
new_callback_assert = """  const callbackResponse = await callbackReply
  assert.equal(callbackResponse.status, 302)
  assert.equal(callbackResponse.headers.location, 'dshauth://return')"""
count = source.count(old_callback_assert)
if count != 5:
    raise SystemExit(f"update invalid_grant callback assertions: expected 5 matches, found {count}")
source = source.replace(old_callback_assert, new_callback_assert)

source = replace_text_once(
    source,
    "  assert.equal((await callbackRequest).status, 200)",
    "  const callbackResponse = await callbackRequest\n  assert.equal(callbackResponse.status, 302)\n  assert.equal(callbackResponse.headers.location, 'dshauth://return')",
    "assert Android return after region-rejection token exchange callback",
)

source, accepted_reply_count = re.subn(
    r"(?m)^(\s*)assert\.equal\(acceptedReply\.status, 200\)$",
    lambda match: match.group(1) + "assert.equal(acceptedReply.status, 302)\n" + match.group(1) + "assert.equal(acceptedReply.headers.location, 'dshauth://return')",
    source,
    count=1,
)
if accepted_reply_count != 1:
    raise SystemExit(f"accepted callback assertion: expected one match, found {accepted_reply_count}")
tests.write_text(source, encoding="utf-8")

oauth_source = oauth.read_text(encoding="utf-8")
manifest_source = manifest.read_text(encoding="utf-8")
test_source = tests.read_text(encoding="utf-8")
if oauth_source.count("returnToAppReply(res)") != 3:
    raise SystemExit("success and provider-denial callbacks must return to the Android host")
if "Location: 'dshauth://return'" not in oauth_source:
    raise SystemExit("fixed app-return Location is missing")
if 'android:scheme="dshauth" android:host="return"' not in manifest_source:
    raise SystemExit("Android MainActivity does not declare dshauth://return")
if test_source.count("callbackResponse.headers.location, 'dshauth://return'") != 6:
    raise SystemExit("SIWC callbackReply and region tests do not assert the Android return target")
if "initialCallbackResponse.headers.location, 'dshauth://return'" not in test_source:
    raise SystemExit("first fresh-authorization callback does not assert the Android return target")
if "acceptedReply.headers.location, 'dshauth://return'" not in test_source:
    raise SystemExit("stale-state regression does not assert app return for accepted callback")
if "reply.headers.location, 'dshauth://return'" not in test_source:
    raise SystemExit("dynamic-registration regression does not assert Android app return")
if "reply(res, 200, 'Authorization response received. Return to the app.')" in oauth_source:
    raise SystemExit("plain-text callback response still leaves the browser in front")
print("SIWC_APP_RETURN_OK; success and provider-denial callbacks redirect to the exported Android host without carrying OAuth data.")
