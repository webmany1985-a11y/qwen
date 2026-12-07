# DSH SIWC root-cause investigation — 2026-12-07

## Decision and constraints

The user explicitly chose to solve the first ChatGPT SIWC OAuth `invalid_grant` locally. Do not send anything to OpenAI Support, do not submit the prepared support message, and do not transmit Request IDs. Do not ask the user to retry sign-in yet. Do not build/install an APK until a concrete, tested fix exists. Do not recommend buying Plus/Pro, changing VPN/region, or using an API-key workaround.

## Investigation plan

1. Trace the authorization code byte-for-byte from the Android loopback callback to the URLSearchParams token request body. Check percent decoding, '+' handling, accidental second decoding, trimming, coercion, escaping, Unicode, and string mutation.
2. Audit the exact outgoing token request and runtime fetch implementation against SIWC: endpoint, method, headers, form serialization, issued client ID, exact redirect URI, PKCE verifier, resource, redirect handling, timeout and wrappers.
3. Audit duplicate/competing token exchanges, callback replay, code reuse, concurrent sign-in, retry-loop behavior and cancellation races.
4. Keep evidence separate from hypotheses. No speculative protocol edits.

## Baseline

- Repo: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- HEAD at investigation start: `8f197f12807c6ac3e970d48caa8c4c8e2f9cae84`
- Workflow pins upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`
- Last green tests-only run #586: `47835594504`, commit `88b01b0a7184db381ff997f4f3e44041e61203a0`
- CI #586: OAuth/SIWC 84 tests (83 pass, 0 fail, 1 skip); provider diagnostics 23 pass; Flutter/localization 131 pass. Runtime/APK/release steps skipped. No APK.
- Effective build is pinned upstream source + 113 patches + transforms `apply-siwc-token-diagnostics.py` and `apply-siwc-callback-trace.py`. Raw upstream source is not the final effective source.
- Free-plan eligibility remains an unproven hypothesis, not a diagnosis.
- Backend OpenAI logs are not accessible to this investigation. Request IDs remain private and unused.

## Preliminary pinned-upstream source observations (pre-transform)

File: `app/assets/engine/auth/siwc/oauth.mjs`

- Loopback callback reads query using `new URL(req.url, redirect).searchParams`, then `params.get('code')`. There is no explicit trim or extra decode in this path.
- Callback validates one state, rejects duplicate state/code/client_id/error, validates issued client ID, then sends a 200 response and resolves with `{ code, clientId, redirectUri: redirect.href }`.
- Fresh state, nonce and verifier are generated per authorize-loop iteration.
- PKCE: SHA-256(verifier), base64url, method S256.
- Token exchange call: `exchange({ grant_type: 'authorization_code', client_id: clientId, code, code_verifier: verifier, redirect_uri: redirectUri }, signal)`.
- `exchange()` appends `resource=https://api.openai.com/v1`.
- `http()` uses `POST`, `accept: application/json`, `content-type: application/x-www-form-urlencoded`, `new URLSearchParams(form)`, `redirect: 'error'`, and a 15-second deadline.
- The visible authorize loop performs one exchange per accepted callback; only the first `invalid_grant` starts one fresh authorization iteration with retained issued client ID and new state/nonce/verifier. This is preliminary, not a complete concurrency audit.

## Test coverage gap identified

The upstream happy-path test uses a simple literal `mock-code`. It validates verifier derivation and the request form fields, but does not explicitly stress codes containing URL/form-reserved characters or assert exact code preservation from callback bytes through URL parsing and form serialization. Add focused tests for opaque code round-tripping (e.g. '+' encoded as %2B, percent escapes, slash, equals, ampersand) and assert exact token endpoint form value. Test URLSearchParams semantics carefully: a raw '+' in a query means space; a correctly percent-encoded %2B must become '+' once and then be form-encoded back as %2B. Never manually decode or encode on top of URLSearchParams.

## Next technical tasks

1. Read the entire effective source transform and patches affecting `oauth.mjs`, `bridge.mjs`, loopback callbacks, token exchange and runtime fetch injection.
2. Determine how the actual runtime's `fetch` reaches OpenAI (Node fetch, wrapper, proxy, Android bridge, or patched global). Check if headers/body are rewritten.
3. Trace callback response lifetime and whether browser handoff can issue duplicate callback requests; the handler's `consumed` guard should prevent a second accepted callback for the same attempt.
4. Add tests only after the actual transform anchors and runtime call chain are understood. Run tests-only CI; never trigger APK build in this investigation phase.
5. Update this journal and `DSH-PROJECT-CONTEXT.md` with each confirmed finding and CI result.

## Important distinction

A green mocked test suite establishes internal behavior against mocks; it does not prove that the real OpenAI server accepts the request or that Android runtime's fetch transport matches the mock. The root cause is not yet known.


## 2026-12-07 investigation update — callback/code path and CI #588

Pinned upstream source plus effective patches were reviewed further:
- The effective same-tab browser session (patch 0107) sets a single `pending` callback record per authorization iteration. On the first accepted callback it clears `pending` before extracting/validating the remaining parameters and resolving the callback promise. A later callback cannot resolve the same iteration; it is classified as a duplicate. This guards duplicate callback delivery.
- The accepted callback's code is taken once from `URLSearchParams.get('code')`; no explicit trim, manual percent-decoding, or string rewrite was found between that point and `exchange()`.
- The token request body is built as `new URLSearchParams(form)`, with POST and `application/x-www-form-urlencoded`. The authorization-code form contains the issued callback client ID, code, matching PKCE verifier, and exact loopback `redirectUri`; `resource=https://api.openai.com/v1` is appended by `exchange()`.
- `createSiwcOAuth.signIn()` rejects a second concurrent sign-in while `signInController` is occupied and serializes the authorization writer. The bridge replaces/cancels a prior UI attempt, while OAuth serialization prevents simultaneous code exchanges. No obvious duplicate exchange or verifier-scope bug was found in the inspected path.
- Android auth wiring passes `globalThis.fetch` directly into `createSiwcOAuth`; no SIWC-specific Android fetch wrapper was found in the checked source. The Android process clears the inherited environment before adding manifest/guest/launch settings. This does not substitute for inspecting the exact running device environment or a real HTTP capture.
- These source checks narrow the search but do not prove the actual request bytes observed by OpenAI or explain the server rejection.

### Authorization-code encoding regression and CI

A new regression was added to the source transform to exercise an opaque authorization code containing `+`, `/`, `=`, `%`, and `&`. It asserts exact value preservation from callback query parsing into the form fields and exact URL-encoded body serialization.

- Run #587 / `47838713259` / commit `b1f8bb069dc517e0dc6351f267d9c813c03d6a86`: the new encoding regression passed, but two pre-existing revocation tests failed because the first version of the test instrumentation added a `body` property to every shared `calls` snapshot, breaking exact deep-equality assertions. This was a test-fixture instrumentation issue, not a production OAuth failure.
- Corrected the fixture to keep serialized request bodies in a separate `bodies[]` array, preserving the existing `calls[]` shape.
- Run #588 / `47839110114` / commit `e1cb030587bdb2dbe44b94cb115fdfa67eb7fb8e`: SUCCESS. Patch application and SIWC source guards passed. OAuth bridge + SIWC suite: 85 tests, 84 passed, 0 failed, 1 skipped. Unified provider diagnostics: 23 passed. Flutter/localization regression: 131 passed. Runtime/APK build, verification, upload and release steps were skipped. No APK was built.
- The new test verifies JavaScript URLSearchParams round-trip and the serialized form body in the mocked fetch seam. It is not a real Android-device capture and not a real OpenAI endpoint acceptance test.

### Current conclusion / next direction

No confirmed defect has yet been found in callback parsing, duplicate callback protection, concurrent sign-in serialization, PKCE verifier scope, or URL-encoded code preservation. Do not patch these protocol fields speculatively.

Continue by auditing the effective runtime launch path and exact Android Node 24.22.1 network/fetch behavior, then consider a safe test seam that records only non-secret request metadata (never authorization code, verifier, tokens, state, nonce, or full body) if actual-device evidence becomes available. Do not ask the user to retry sign-in yet. No support escalation; no APK build.


## 2026-12-07 follow-up — duplicate callback, concurrency, native Fetch and Node 24 parity

Additional regression coverage and runtime audit:
- Added a test proving a valid callback is consumed once: a duplicate callback while the token exchange is pending receives HTTP 400, while only one token request is made.
- The same test starts a second sign-in while the first token exchange is pending and verifies the second call fails with `siwc_busy` without starting another browser flow or token exchange.
- Extended the opaque authorization-code test to include a native `Request` with `URLSearchParams` body and assert the actual Fetch Request body text contains correctly encoded reserved characters.
- Added a second OAuth/bridge test run under Node `24.22.1`, matching the Android runtime Node version, in addition to the existing Node 22 run.

CI #591:
- Run ID `47840275495`, commit `6b864b9665cbf2f6bda89991d82cf5b2129c8e5c`, SUCCESS.
- Node 22 OAuth bridge/SIWC suite: 86 tests, 85 passed, 0 failed, 1 skipped.
- Node 24.22.1 OAuth bridge/SIWC suite: 86 tests, 85 passed, 0 failed, 1 skipped.
- The two new tests passed on both Node versions: duplicate callback/concurrent sign-in protection and opaque authorization-code round-trip/native Request serialization.
- Unified provider diagnostics: 23 passed.
- Flutter/localization: 131 passed.
- Runtime integration, Android runtime build, APK build, verification, upload and release steps skipped. No APK.

Commits #589 and #590 were cancelled when later commits superseded them; their combined test changes were included in #591 and passed. #587 remains the earlier instrumentation-only failure; it was fixed before #588.

### Updated conclusion

The following client-side hypotheses now have explicit source audits and passing regression tests: callback parsing and one-time consumption; duplicate callback rejection; no concurrent SIWC sign-in/token exchange; PKCE verifier scope; callback code preservation with URL/form reserved characters; native Node Fetch Request form serialization; Node 24.22.1 compatibility; exact client ID/redirect/resource fields. This still does not prove what the real OpenAI server received from a physical Android device, and does not establish why OpenAI returned `invalid_grant`.

No production OAuth protocol field was changed in this follow-up; only test instrumentation and the tests-only workflow were extended. No Support message was sent. No APK was built. Do not ask the user to retry sign-in yet.
