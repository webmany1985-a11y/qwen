# SIWC invalid_grant recovery — fresh authorization retry

Timestamp: 2026-12-13T00:00:00Z (work-session start; exact commit time is recorded in GitHub).
Repository: webmany1985-a11y/qwen
Branch: dsh-go-russian-integration
Base HEAD: ad6aeb1a6d861b6b802ce496b1b36ebfee0c7c97

## Evidence and diagnosis

- Official OpenAI SIWC registration/sign-in documentation states that after an authorization-code token exchange returns invalid_grant, the client must discard that one-time code and start a fresh authorization using the issued client_id retained from the first dynamic-registration callback.
- The DSH pipeline was deliberately transformed to one authorization attempt while diagnosing the original device HTTP 400 invalid_grant. The transform removed the retry loop and the same-tab redirect/held-response machinery. This was safe for isolating the first exchange but left the official one-time recovery path disabled.
- Existing same-tab retry machinery had fragile callback-response behavior. The revised approach retains the upstream bounded single retry, creates a new loopback listener and fresh state/nonce/PKCE verifier on the second attempt, retains only the issued client_id, and sends a new authorization URL through the existing notify bridge. It does not hold or redirect the previous browser callback response.
- The first callback is acknowledged immediately; the later app-return transform continues to return the browser to DSH through dshauth://return. Token exchange uses the exact redirect URI for that attempt.

## Changes in this commit

- dsh-go-russian/scripts/apply-siwc-single-attempt.py: replace one-shot suppression with one bounded fresh-authorization retry; replace same-tab retry tests with coverage for callback acknowledgement, client-id retention, fresh state/nonce/PKCE, exactly two exchanges maximum, and safe diagnostics.
- .github/workflows/dsh-go-russian-apply.yml: update source and packaged-APK guards to require the bounded retry and reject the obsolete same-tab held-response machinery.
- No anonymous generation POST, account login, APK installation, device/network/region/timezone change, or Codex action was performed.

## Validation

- Pending: tests-only GitHub Actions run on the new commit. No live SIWC browser/token exchange is claimed by mock tests.
- The original device invalid_grant root cause remains unknown; this change restores the documented recovery path, not a proven correction to the first token exchange.

## Next step

Inspect the tests-only workflow on the exact new HEAD. If it passes, determine whether the user wants/needs a controlled interactive browser retry; do not launch an OAuth flow or install an APK autonomously.


## CI attempt 1 — failed transform, corrective action

Workflow `49090581230` on `701eeeaa85dd8dd3710d78c3220dffa13b7286e0` failed in the patch-application step. The fresh-retry transform itself completed and printed `SIWC_FRESH_AUTH_RETRY_OK`; the subsequent Android app-return transform failed because its existing test rewrite expected one named `callbackResponse.status` assertion that the newly rewritten first test no longer contained. This was a test-transform compatibility failure, not a Node regression or live OAuth failure.

Corrected the first fresh-retry test to retain the named callbackResponse assertion while preserving all four callbackReply assertions needed by the app-return transform. The corrective source commit is recorded in GitHub; the next tests-only run is authoritative.


## CI attempt 2 — app-return assertion count corrected

Workflow `49090632763` on `7ec0031c0102f05ce319df616637ffe389642c0f` failed in the same patch-application step, now later in `apply-siwc-app-return.py`: it found five callbackReply assertions while the transform expected four. This is a stale test-transform cardinality, not a production source or live OAuth failure. The transform now expects and rewrites five callbackReply assertions and checks seven total app-return Location assertions.


## CI attempt 3 — variable collision prevention

Workflow `49090717110` on SHA `47b5e9c34985c8fd9048acdde7074931b8073f7b` failed at the app-return transform count check (`expected 4 matches, found 5`). The transform count was updated to five callbackReply assertions and seven resulting app-return location assertions. Before the next CI, review found that a first-test variable named `callbackResponse` could collide with the variable injected by the callbackReply rewrite; it is now renamed to `initialCallbackResponse`, with the app-return transform updated to preserve that variable.


## CI attempt 4 — stale-state test app-return assertion restored

Run `49090796344` on `9e04889809a77cae40707351ac43ac99bbf16198` failed at `assert Android return for accepted initial callback after stale callback: expected exactly one match, found 0`. The test rewrite had removed the named acceptedReply assertion required by the app-return transform. The stale-state test now awaits callbackReply into acceptedReply and asserts the callback status explicitly; the transform can then replace that assertion with HTTP 302 plus the fixed app-return URI.


## CI attempt 5 — indentation-safe acceptedReply rewrite

Run `49090917884` on SHA `0592717338d679ec91f375f6b52b572cbb49f0c0` failed at `assert Android return for accepted initial callback after stale callback: expected exactly one match, found 0`. The named assertion exists but has six-space indentation, not the eight spaces hard-coded in the app-return transform. The transform now uses a single-match indentation-aware regular expression, preserving the status and fixed return-URI assertions.


## CI attempt 6 — acceptedReply regex escaping correction

Run `49090996033` on SHA `0512ab211fd726e3f4e998072b0579312f0fd1f7` was in progress when code review found the Python raw regex used doubled backslashes and the replacement string encoded a literal backslash-n. The app-return transform now uses a correctly escaped raw regex and a real newline escape; this is required for the acceptedReply matcher to work.


## CI attempt 7 — pre-exchange app-return assertion correction

While run `49091054304` on SHA `f7c187aafd8bfd88f082081db26503e5871955bf` was in progress, code review found that the five assertions executed inside mocked token exchange callbacks still expected status 200. Since the app-return transform redirects accepted callbacks with status 302 and `Location: dshauth://return`, these pre-exchange assertions now validate the actual final callback response instead.


## CI attempt 7 — callback return count guard corrected

Run `49091054304` on SHA `f7c187aafd8bfd88f082081db26503e5871955bf` failed at `SIWC success and invalid_grant tests do not assert the Android return target`. The guard counted lowercase `callbackResponse` occurrences, while the first test uses `initialCallbackResponse` (capital C). It therefore correctly counted six other assertions, not seven. The guard now expects six and separately checks the initialCallbackResponse return location.


## CI attempt 9 — workflow source marker updated

Run `49091203669` on SHA `1a35435d6c1770cd5f904d504e075c8207a9a044` failed because the workflow's earlier SIWC source-marker list still required `for (let attempt = 0; attempt < 1; attempt++) {`. The generated source and later guards had already moved to a bounded fresh authorization retry. Updated the earlier marker and the stale packaged-step/trigger wording.


## Packaged runtime guard audit

After updating the workflow source marker and packaged-step label, a second scan found the release-APK diagnostics guard still required the old one-shot loop. This is not executed in tests-only mode, but would block a later APK build. It now requires the bounded retry loop, retry diagnostic marker, and retained issued client ID. No APK was built or installed.


## Tests-only validation — SUCCESS

Exact source: `bfe7f99405d4e63d284d59399f11ead7f542ef40`.
Workflow: `49091361446`, workflow `433099624`, tests-only, SUCCESS.

- 114 ordered patches applied; SIWC diagnostics guard passed.
- Node 22 OAuth bridge/SIWC tests: 89 total, 88 pass, 0 fail, 1 skipped.
- Node 24.22.1 OAuth bridge/SIWC tests: 89 total, 88 pass, 0 fail, 1 skipped.
- Provider diagnostics: 24 passed.
- ChatGPT anonymous bridge protocol/runtime compile tests: 21 passed.
- Russian localization tests: 131 passed.
- Host DSH auth smoke: 48 passed.
- Anonymous live catalogue/generation probes, Qwen tests, APK build/package checks and device install were skipped. No live ChatGPT OAuth/inference occurred.

The transformed SIWC code persists `pendingRegistration` with issued client ID before the first token exchange, and the fresh retry path is bounded to one new authorization with fresh state/nonce/PKCE and the retained client ID. Tests prove the source behavior only. Device `invalid_grant` root cause remains unknown; Free inference remains ineligible; paid inference and the rest of the live lifecycle remain unverified.

Next step: diagnostic APK build from tested source; verify packaged retry and deep-link manifest; upload artifact only. No installation.


## Diagnostic APK trigger

The documentation-only commit `56328e6d42fcf73c95f02e30ff5819344d06ddfd` did not trigger the workflow because `on.push.paths` excludes docs-only changes. Added a narrow workflow comment so the next `[diagnostic-apk]` commit triggers the full build and packaged checks. The intended output is an artifact only; no installation or direct release.
