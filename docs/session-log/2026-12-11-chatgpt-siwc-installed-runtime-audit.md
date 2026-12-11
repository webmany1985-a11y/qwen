# ChatGPT SIWC — installed retry source audit and R35 build gate

UTC: 2026-12-11T07:16:02.396Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Current HEAD before this log update: `c4acbfb4eda166f3a4d2d3e610240905daa23123`

## Read-only phone evidence

Phone channel repository: `webmany1985-a11y/telefon-kanal`, branch `main`.
Read-only task: `dsh-siwc-installed-retry-source-audit-20261211-0714`.
Queue commit: `0ff1bee57e71a0eb2b4285b746cb1273fc8b510b`.
Result: `gotovo/dsh-siwc-installed-retry-source-audit-20261211-0714.json`, result commit `ff61ec160e1c8eebda224d8fe16591f6c5f8b71c`, completed `2026-12-11T07:13:39.090450Z`, `itog=ok`.

Installed package is still versionCode `12101931`, versionName `1.4.1`. The installed `/opt/dsh-app/auth/siwc/oauth.mjs` contains:
- `redirectReply(res, url)` returns HTTP 303.
- It includes a `Location: url` response header.
- Its body contains a meta-refresh page only; no JavaScript `window.location.replace` and no manual Continue link.
- Installed oauth.mjs SHA-256: `ed6f2f9816e103985f53614ea30da76c708af3ff51b0202dcd75e3bea91d8524`.
- Installed bridge.mjs SHA-256: `28abf328ff447cd6dcd1fb66b88112c89b7cbda13025ce07b4d57f1303ff588d`.

This confirms the phone is still running the old retry handler. A browser follows the 303 Location redirect rather than rendering/executing the HTML body; this explains why the retry callback is not observed. It does NOT explain the first token endpoint HTTP 400 `invalid_grant`.

The earlier read-only audit `gotovo/dsh-siwc-current-safe-log-audit-202612102035.json` reports 10 `token_endpoint_failure_status_400` events among 44 token-exchange events. Its sampled sequences show accepted first callback → token exchange → HTTP 400 invalid_grant → retry page sent/response finished, without a second accepted callback. Those logs predate the current source correction and must not be used to judge the corrected handler.

## Source and CI verification

Pinned upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
The Android auth plugin explicitly passes `globalThis.fetch` to `createSiwcOAuth`. The token request uses POST, `application/x-www-form-urlencoded`, `URLSearchParams`, and `redirect: 'error'`; the Android app launch clears inherited environment variables before adding only manifest and guest environment. The Android store bridge is local encrypted storage, not the token HTTP transport. No Android-specific fetch wrapper was found in the audited SIWC path.

Important correction to the earlier 2026-12-10 retry log: commit `6e7b540234e61b6572030c8a8ca37cd54c7a10c1` actually changed the 0109 patch from a 200 HTML response to HTTP 303 with Location; it did NOT preserve the HTML response as the previous log states. Commit `14a90e40778569afbb1f426f684bcd129c652021` then changed the final transform to a renderable 200 HTML page with meta refresh, JavaScript navigation, visible Continue link and no Location header. Commit `8dde9e2af30fbdb43d6de014dbc80a1813627f1a` aligned the transform anchor and regression expectations with that implementation.

CI run #771: `48642829089`, head `8dde9e2af30fbdb43d6de014dbc80a1813627f1a`, completed SUCCESS at `2026-12-10T20:43:37Z`. The patch application, SIWC/OAuth tests under Node 22 and Node 24.22.1, unified provider diagnostics tests, and Russian localization tests all passed. APK/runtime build and upload steps were skipped by the `[siwc-tests]` marker.

Current branch HEAD `c4acbfb4eda166f3a4d2d3e610240905daa23123` is 18 commits ahead of code-bearing commit `6a7c8b94b8e7f0b14a0776bc6784ab703207d4d1`; comparison showed documentation-only changes. Thus the tested source and workflow are unchanged since the successful #771 run, although the run SHA is not the current HEAD.

## Status and next action

- Confirmed: installed R34 handler is HTTP 303 + Location; current tested source is HTTP 200 HTML with JS and manual-link fallback.
- Confirmed: CI #771 passed all applicable source/regression tests.
- Unknown: the server-side cause of the first `invalid_grant`; no source evidence yet proves whether the authorization code, client binding, PKCE verifier, redirect URI or upstream policy is responsible.
- Not done: no APK build or install in this audit; no sign-in, model prompt, account, network, region, timezone or device settings were changed.

Next: add an APK-content guard to the workflow that requires the 200 HTML retry handler, JavaScript navigation and manual link, and rejects 303/Location; then build a side-by-side R35 candidate through the normal workflow. Upload the artifact only; do not publish a direct release or install it. The R35 device check must confirm the second callback, then token exchange success, then an actual ChatGPT response. Keep the initial `invalid_grant` diagnosis open until that succeeds.
