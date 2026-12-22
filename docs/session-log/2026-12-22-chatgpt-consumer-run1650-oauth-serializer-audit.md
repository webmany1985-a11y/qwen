# ChatGPT Consumer — Run #1650 and OAuth serializer audit

Date: 2026-12-22T04:09:19.157Z

## DSH integration branch validation

Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`  
Run: [#1650](https://github.com/webmany1985-a11y/qwen/actions/runs/50917200248)  
Run ID: `50917200248`  
Job ID: `157176550916`  
Source commit: `16e6f52dbd941cd458f5b48422ebeb7e2ba2495d`

Run #1650 completed SUCCESS. All 133 ordered patches applied. Android Kotlin source compilation and ChatGPT DPoP keystore/proof-builder self-check passed. Node 22 OAuth/SIWC/Consumer regression output was 122 tests, 121 passed, 0 failed, 1 skipped. Node 24.22.1 regression step passed. DSH subscription API, browser-attempt retention, ChatGPT secret-prompt UI, provider diagnostics, Russian localization, same-session provider switching, provider-capability contract and real DSH runtime AuthBridge smoke steps passed.

### Important qualifications

- The full subscription UI diagnostic printed **36 passed / 6 failed**. The workflow step is diagnostic/continue-on-error and therefore concluded success; this is not a clean UI suite.
- The real DSH runtime smoke concluded success but emitted the generic `[dsh-app auth] OpenAI channel initialization failed` log line. The underlying exception remains unresolved. Do not attribute it to the new Consumer provider or treat it as proof of Consumer registration.
- The commit message contained `[siwc-tests]`. Workflow conditions explicitly skip ARM64 runtime build, release APK packaging, APK verification/hash, and upload/release. Run #1650 has no artifacts. No APK was built.

## Public ChatGPT token-response serializer — source-verified

Evidence artifact: `telefon-kanal` artifact ID `17038290516`; ZIP SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`. The archive passed `unzip -t` independently.

Source: `auth-sources/classes4/defpackage/mb8.java`, serializer for `ob8`. Its generated descriptor contains these 12 serialized fields:

| Field | Requirement / note |
|---|---|
| `accessToken` | Required |
| `expires_at` | Optional |
| `idToken` | Optional |
| `refreshToken` | Optional |
| `scope` | Optional |
| `type` | Optional; JSON aliases `tokenType`, `token_type` |
| `cachedErrorCode` | Optional |
| `cachedErrorDescription` | Optional |
| `cachedRefreshFlowId` | Optional |
| `cachedRefreshAttemptId` | Optional |
| `lastSuccessfulRefreshTimestamp` | Optional |
| `earliestRefreshAtMs` | Optional |

The associated `ob8` constructor decodes the ID-token payload to require `user_id` and derives an expiry deadline from `exp`. This is claim extraction/validation evidence, not proof of JWT signature verification. Signature/JWKS validation remains a separate gate.

## Request DTOs and missing generated serializers

The same artifact contains:

- `sn8`: authorization-code request DTO; semantic constructor fields are client ID, authorization code, PKCE verifier, redirect URI, optional auth-session logging ID; default grant type is `authorization_code`.
- `zvz0`: refresh request DTO; client ID and refresh token; default grant type is `refresh_token`.
- `aic1`: revoke request DTO; client ID and token.

The generated serializers `qn8`, `xvz0`, and `yhc1` were absent from the source-export artifact. Therefore exact request JSON property names are still **not confirmed**. DTO field order/names must not be used as a substitute for serializer descriptors.

## Targeted evidence workflow attempt

Updated `webmany1985-a11y/telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` to add exact targets `defpackage.qn8`, `defpackage.rn8`, `defpackage.xvz0`, `defpackage.yvz0`, `defpackage.yhc1`, and `defpackage.zhc1` while retaining the existing token-response and auth classes. Commit: `7ad7d603db98c2fcb80892ba8200118ec9de0c8f`.

Workflow Run #56: `50969220447`. First attempt and rerun attempt 2 both failed before runner allocation. GitHub job metadata reports `runner_id=0`, no steps, and no artifacts; the log endpoint returned Azure BlobNotFound. This is a runner provisioning/observability failure, not a JADX/decompilation failure. Do not infer anything about the target classes from it.

## Current implementation boundary

The qwen branch has a 133-patch Consumer foundation and adapter-core regression tests, but no production Consumer provider registration/auth coordinator. The official app's package-derived redirect is not proven accepted for DSH's truthful package; DSH must not impersonate the official package or copy its callback. No live auth/token/inference request was made.

## Next actions

1. Retry exact-class static decompilation when the private evidence repo can allocate a runner; inspect serializer descriptors and callsites for `qn8`, `xvz0`, and `yhc1`.
2. Close JWT signature/JWKS validation and the supported DSH redirect/callback acceptance path with evidence.
3. Only then implement the independent `openai-chatgpt-consumer` auth coordinator/provider registration and account lifecycle. Preserve the existing account-scoped vault and adapter-core tests.
4. Do not build/install an APK or send live account requests until the static contract and explicit test gate are ready.


## Addendum — ID-token verification call-path review (2026-12-22T04:10:09.732Z)

The downloaded source artifact also contains `pc91.p(String)`, which requires a three-segment JWT and Base64URL-decodes/parses the header and payload into `jbg0`; it does not verify the JWT signature. The normal browser-login path in `k5j1` then calls `v6j1.a(...)` to check issuer, subject, audience, authorized party, expiry and issued-at, and separately compares the nonce. The account/session restoration path in `y22` checks expiry, subject, issuer, audience, the onboarding claim and `at_hash` when present. No JWKS retrieval or ID-token signature verification was found in these audited callsites or the exported source set. The `Signature.getInstance` code found in `b9m1` is Android APK signing-certificate verification; `jan1` is DPoP proof signing, neither is ID-token signature verification.

This is a bounded negative finding: it does not prove that no verifier exists in a non-exported class or a native/server layer. For DSH, do not treat decoded ID-token claims as cryptographically verified identity. The exact official-app trust model remains unresolved and requires a complete verifier/callgraph audit or authoritative protocol evidence before production credential acceptance.


## Addendum — Run #1650 legacy SIWC diagnostics and evidence retry (2026-12-22T07:49:01.726Z)

### Correct attribution of the DSH runtime log

The line `[dsh-app auth] OpenAI channel initialization failed` is emitted by the pinned DSH source's legacy `app/assets/engine/auth/index.mjs` catch around `openSiwcStore()`, `createSiwcOAuth()` and `registerSiwcProvider()`. It is therefore a legacy **SIWC** initialization diagnostic, not a ChatGPT Consumer provider initialization message. The smoke script exercises `openai-codex` and Anthropic AuthBridge routes; it does not register or authenticate the new `openai-chatgpt-consumer` adapter. The exact SIWC exception remains hidden by the upstream catch, and its cause was not established. Do not use this log as evidence that Consumer registration failed or succeeded.

### Exact six diagnostic Flutter failures

The `subscriptions_test.dart` diagnostic step emitted six failures, all in the old `group('official OpenAI')` fixtures:

1. Android SIWC sheet expected text `登录 ChatGPT`; current provider label/route contract no longer presents that as a direct ChatGPT route.
2–4. Three `previous official registration` dialog cases likewise expected an AlertDialog under `登录 ChatGPT`.
5. The old SIWC detail fixture expected `2 个渠道 · 2 个可用`.
6. The disabled-plan/revocation fixture expected `2 个渠道 · 1 个可用`.

The current CI route-scope guard explicitly requires `openai-codex` to be labelled Codex, keeps SIWC as non-inference/unsupported, and rejects a direct `openai` ChatGPT route. These six old SIWC/official-OpenAI UI fixtures are therefore stale against the current intentional route contract; they do not represent six failing ChatGPT Consumer adapter tests. The diagnostic remains non-blocking/continue-on-error. Do not simply suppress or rewrite them to claim Consumer UI readiness; they should be replaced by explicit Codex-vs-SIWC-vs-Consumer UI contract tests when the Consumer auth coordinator and registration are implemented.

### Exact account-vault implementation review

Re-read patches `0125` and `0128` plus `store.mjs`. Patch `0125` initially used one grant file/key and an account-agnostic CLEAR. Patch `0128` supersedes it: LOAD/SAVE/CLEAR all carry an accountId selector; native storage derives a SHA-256 filename and distinct AndroidKeyStore AES-GCM alias per account; accountId is GCM AAD and is also checked inside the decrypted grant; clear deletes only the selected account's grant and key. Node store tests explicitly cover two coexisting account grants and clearing one without affecting the other. The code review confirms the apparent account-agnostic implementation in patch 0125 is superseded by patch 0128; do not report it as a current defect.

### Serializer workflow retry

Evidence repository `webmany1985-a11y/telefon-kanal`, targeted serializer run `50969220447`, was retried a third time. Attempt 3 is now **queued** (new job `157463260998`, runner not yet allocated at the time of this note). Attempts 1 and 2 failed before any step/runner; no serializer result has yet been produced.


### Serializer workflow attempt 3 result (2026-12-22T07:49:43.999Z)

Run `50969220447`, attempt 3, completed failure in seven seconds. New job `157463260998` has `runner_id=0`, no executed steps and no log blob (the log endpoint returns BlobNotFound). Check-run output is empty. This confirms a GitHub Actions runner allocation/service failure before the workflow script starts; it is not a class-export, JADX, Kotlin or serializer test failure. Do not retry repeatedly without a change in runner availability. Exact request serializer JSON names remain unconfirmed.


## Addendum — DPoP is not yet wired into the Consumer HTTP transport (2026-12-22T07:51:21.421Z)

A further code-to-source comparison found a material integration gap:

- In the verified public APK source, `com.openai.feature.auth.impl.a.G(ob8)` constructs the official `AccessToken` object `zp` with an `nve1` DPoP signer when the token type is `DPoP`. `zp.toString()` explicitly reports whether it has a DPoP signer. The signer `nve1` constructs proofs using the DPoP key/proof path. This establishes that the official credential/session model is DPoP-aware; exact per-endpoint proof attachment still needs callsite tracing.
- DSH patch `0125`/ `0126` expose native Keystore-backed DPoP proof and DEVICE_KEY challenge operations through `store.mjs`; patch `0128` adds per-account keys.
- However, current `chatgpt-consumer/transport.mjs` `requestHeaders()` only adds `Authorization: Bearer <accessToken>` and `ChatGPT-Account-Id`; `createChatGptConsumerTransport()` accepts no DPoP signer/store parameter and does not emit a `DPoP` header. `adapter-core.mjs` loads the grant but does not pass `store.dpop` into transport. There are no transport tests asserting DPoP header creation.
- Therefore the current code is only an adapter/transport foundation and cannot yet be described as implementing the official authenticated request path. Do not patch in guessed DPoP behavior: first trace the public app's request builder/interceptor and determine which endpoints require a proof, the exact htm/htu/iat/jti/ath inputs, nonce/challenge handling, and refresh-vs-resource token behavior. Then wire the native signer and add mock tests before any live request.

This is a newly identified implementation blocker and supersedes any broad implication that DPoP primitives alone complete authenticated transport.


## Correction — all three generated request serializers were already recovered in verified Run #22 (2026-12-22T07:53:15.801Z)

The earlier note that exact request JSON keys remained unknown is superseded. I downloaded and inspected existing evidence artifact `telefon-kanal` artifact `17042277095` (Run #22). Its ZIP SHA-256 is `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; `base-verification.txt` records expected and actual public APK base SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; callgraph exit is 0. Targeted source file hashes match `targeted-source-index.txt` exactly:

- `qn8.java`: `57a307ad10a84b1054eabe1e6a1f28b2b3ad7fb8843f8db5348f5e19a5d14e66`; descriptor is the serializer for `sn8`; fields `clientId` (required), `code` (required), `codeVerifier` (required), `redirectUri` (required), `authSessionLoggingId` (optional), `grantType` (optional; DTO default `authorization_code`). Serializer emits default `grantType` when encoder requests default encoding, otherwise omits it; emits `authSessionLoggingId` when non-null or defaults are enabled.
- `xvz0.java`: `a415ca4f37a03d99662b457e49e43d31b62dc6e8e0432cc46063a3a2378b6d62`; serializer for `zvz0`; fields `clientId` (required), `refreshToken` (required), `grantType` (optional; DTO default `refresh_token`). Default emission follows the same encoder setting.
- `yhc1.java`: `4f362cea6f5336a985b3f4d985db3aa672ff308a02c808683d6fb85ad2332f95`; serializer for `aic1`; fields `clientId` and `token`, both required.

The matching DTO constructors/defaults were independently inspected in Run #14 artifact `17038290516`: `sn8(String clientId, String code, String codeVerifier, String redirectUri, String authSessionLoggingId)`, `zvz0(String clientId, String refreshToken)`, and `aic1(String clientId, String token)`. This closes the serializer-key question; Run #56's extra serializer export is redundant for these three classes and need not be retried. The DSH production auth coordinator and DPoP request integration remain separate unfinished work.


### DPoP scope qualification (2026-12-22T07:54:02.145Z)

The DPoP gap above must be scoped carefully: the public source proves the official access-token object can carry a DPoP signer and the workspace-token exchange path receives that signer. It does **not yet prove** that every `android.chat.openai.com/backend-api/*` resource request requires a DPoP header. The current DSH `transport.mjs` Bearer header is therefore not independently proven wrong for resource calls. The definite missing piece is the Consumer OAuth/session coordinator: it does not yet invoke the native DPoP signer for the official token-exchange/refresh path, nor has the signer-vs-resource request boundary been fully traced. Next audit must distinguish token endpoint, workspace-token exchange and ordinary resource requests before changing transport headers.


## Addendum — official Android first-party login is a multi-step state machine (2026-12-22T07:56:50.724Z)

Inspected existing successful evidence artifact `telefon-kanal` Run #23, artifact `17046997135`. ZIP SHA-256 `e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8`; base verification expected/actual both match public APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; callgraph generation succeeded.

- `gcp0` builds the configured auth-origin URL for `api/first_party_authorize/next` and uses it as the native login HTTP client route.
- `rg8` enumerates first-party login states, including `lookup_key_authentication`, `login_or_signup_start`, `login_start`, `create_account_start`, `create_account_password`, `email_otp_verification`, `contact_verification`, `identity_verification`, `about_you`, `login_password`, `workspace`, `push_auth_verification`, `mfa_challenge`, `mfa_enroll`, `external_url`, `continue_to_social`, `social_token_exchange`, `token_exchange`, `token_response`, `login_passkey`, reset-password and terminal/error states.
- `rcp0` is a coroutine coordinator that obtains login context and repeatedly submits the next state through `xep0.d.g("api/first_party_authorize/next", ...)`, then processes the result and continues onboarding/session progression. `gcp0.a` parses a structured `eaz` response object from the returned payload when present.
- This confirms the official Android login path is a stateful first-party auth protocol, not merely an OAuth callback followed by a single code-to-token POST. The DSH Consumer implementation currently has no coordinator for these steps.

This does not prove that a third-party DSH integration is authorized or required to reproduce every native onboarding state; a supported public OAuth/OSS flow may differ. It does mean we must not infer the complete DSH login contract from token serializers alone. Before implementing, distinguish the documented third-party OAuth route from the official Android first-party state machine and establish which one DSH is legitimately permitted to use.

### Usage response schema evidence

The same Run #23 artifact contains the generated `qoe1` serializer for the root usage response. Its fields are `rateLimit`, `codeReviewRateLimit`, `additionalRateLimits`, `credits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown`, and `showUnifiedUsageInSettings` (all optional in the descriptor). `soe1` is the corresponding DTO. `bpe1` nests two optional `zme1` values for rate-limit windows; the nested `zme1` descriptor itself was not included in this artifact, so exact window child keys remain open. The DSH transport currently returns raw usage JSON rather than normalizing it, which is safe at this foundation stage.


## Addendum — DEVICE_KEY challenge wire contract recovered and DSH builder added (2026-12-22T08:14:32.582Z)

### Verified public APK evidence

Three existing targeted artifacts were downloaded and inspected; each `base-verification.txt` reports expected and actual base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`:

- Run #40 artifact `17447931537`, ZIP SHA-256 `124f56aa9560ca5a64af568b646efd6d7f3c8937e5d9197f8196416cc935fa59` — `axk0`, `daz`, `baz`, `ywk0`, `gaz`, `fxk0` source.
- Run #45 artifact `17451214115`, ZIP SHA-256 `04f445cec3c627ecb16d0f84c346c328e9a1946eb8d4ffd6d35fb89d65756f06` — `eaz` source.
- Run #46 artifact `17459204689`, ZIP SHA-256 `0c66bbd58fb1ad3310f44bd9ab4bca3378c5483805a82bfd45cfd1867679860e` — `g150` public-key data class.

Exact protocol path:

1. Outer challenge envelope `eaz` serializes required fields `type`, `purpose`, `data`. `eaz.a()` accepts only `type == "DEVICE_KEY"`, requires non-empty `challengeId` and server `signature`, requires `issuedAt < expiresAt`, and accepts only a 43-character Base64URL challenge.
2. Inner `daz` challenge data has six required fields: `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`.
3. `gaz.a(eaz, oy2)` obtains the inner challenge string, calls `oy2.c`, then creates `axk0(publicKey, originalDazChallenge, deviceSignature)`.
4. `oy2.c` decodes the nonce as canonical unpadded Base64URL, requires exactly 32 bytes, creates the P-256 public JWK and signs the raw 32-byte nonce. The signing coroutine `iy2` calls `jan1.n`, which uses SHA256withECDSA and converts DER ECDSA to JOSE raw R||S; `oy2.c` Base64URL-encodes the 64-byte signature.
5. The generated `ywk0` serializer confirms the exact response body keys: `publicKey`, `challenge` (the inner `daz`, not outer `eaz`), `deviceSignature`. The `g150` data class fixes `kty="EC"`, `crv="P-256"` and supplies public coordinates x/y. The nested `e150` serializer file was not part of this artifact, so exact nested JWK serializer descriptor names remain a minor source-export gap; the data semantics are confirmed.

### Comparison with DSH and implementation

- Existing DSH patch `0126` already validates the same canonical 32-byte Base64URL nonce, signs the raw challenge with AndroidKeyStore P-256/SHA256withECDSA, converts DER to 64-byte JOSE R||S, and returns a canonical public JWK plus signature. This is a strong primitive-level match to the public APK.
- New patch `0134-chatgpt-consumer-device-key-response-contract.patch` adds `device-key.mjs` to validate the outer `DEVICE_KEY` envelope and build the exact `{publicKey, challenge, deviceSignature}` DTO. It rejects wrong challenge type, malformed/noncanonical nonce, invalid challenge time window, non-P-256 JWK and wrong signature width. A dedicated Node test file covers exact body shape and fail-closed cases. The workflow now includes this test on Node 22 and Node 24.
- Run #1655 (`51007081009`) and Run #1657 (`51007985092`) both successfully applied all 134 ordered patches; Run #1657 is the final envelope-aware helper revision. At this note's timestamp its compile/test steps are still running; no Node test pass is claimed yet.

### Remaining key-scope question

Official `oy2` obtains its `KeyPair` through the `py2` manager using a string identifier. The official DPoP signer `nve1` also depends on `py2`/the shared `jy2` signing service. The actual identifier passed to `py2.b(String)` is not yet resolved; its observed callers include `dik0.a`, `bi8` and `wh8`, whose source was not included in the targeted artifacts. DSH currently scopes the signing key by account ID. Do not claim exact official key-lifecycle equivalence until the key identifier and lifecycle are traced; the cryptographic primitive and response DTO shape are now source-confirmed.


### Key identifier callsite narrowed — likely not account ID (2026-12-22T08:17:49.921Z)

The callgraph edge for `dik0.a() -> py2.b(String)` resolves the string source to `ix61.g()`. The exported `ix61.g()` implementation generates a random UUID v4. `py2.b(uuid)` then looks up a KeyPair in `g73.f(uuid)`, or creates/persists one with `g73.d(uuid)`, and wraps it in `oy2(uuid, keyPair, jy2)`. This is evidence that the DEVICE_KEY key identifier is a generated UUID, not directly the account ID. It likely represents a login/device-signing key handle, but the `dik0` cache/lifecycle and exact caller timing still need source.

The DPoP signer `nve1` also depends on `py2`, so the official DEVICE_KEY and DPoP paths share the key manager/service; whether they share the same UUID/keypair in a given auth flow is not yet proven. DSH patch 0126 currently signs DEVICE_KEY challenges with the account-scoped DPoP key alias. Treat this as a potential key-scope mismatch: the DTO builder in 0134 is correct, but do not claim the current native key alias lifecycle matches the official app until `dik0`, `bi8`, `wh8`, `g73` and the `nve1` request caller chain are inspected. The next targeted export should prioritize those classes and not alter the current store until the lifecycle is clear.


## Addendum — Run #46 recovered the lookup-key DEVICE_KEY proof DTO (2026-12-22T08:21:11.895Z)

Inspected successful targeted-analysis artifact `telefon-kanal` Run #46 / artifact `17459204689`. Downloaded ZIP SHA-256: `0c66bbd58fb1ad3310f44bd9ab4bca3378c5483805a82bfd45cfd1867679860e`. Its `base-verification.txt` confirms expected and actual public APK SHA-256 both equal `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Targeted repository decompile completed for 18 targets (the primary onboarding repository auto-decompile had exit 3, but the fallback source was emitted and its callgraph target edges were captured).

The important new DTO evidence:

- `ywk0` is the generated serializer for `axk0`, the lookup-key authentication payload. It has exactly three fields: `publicKey` (required nested JWK), `challenge` (required nested challenge object), and `deviceSignature` (required string).
- The nested public-key DTO `g150` has `kty` default `EC`, `crv` default `P-256`, and required `x` and `y` strings. This is a P-256 public JWK.
- The nested challenge DTO `daz` has six required fields: `challengeId`, `challenge`, `purpose`, `issuedAt` (integer/long), `expiresAt` (integer/long), and `signature`. This is a signed/expiring challenge envelope, not just a bare nonce.
- The generic AuthStepData serializer `fg8` dispatches concrete step data through the polymorphic serializer. `wg8` maps `lookup_key_authentication` to `xwk0`, whose serializer is `ywk0`. `mo8` confirms the outer response envelope has `page` and `data`.
- The onboarding repository submits `api/first_party_authorize/next` through the DSH HTTP client, with the current `rg8` state and the polymorphic `gg8` step-data object. The coroutine coordinator `rcp0` repeatedly fetches the next step, runs the state handler, and continues. The repository catches Cloudflare challenge responses on `/api/accounts/authorize` separately and raises `AuthorizeChallengeException`.

### Gap against the current DSH bridge

Current patch `0126`/ `store.mjs` exposes `signDeviceChallenge(accountId, challengeString)` and returns `{ jwk, signature }`. The native DTO evidence now shows the wire body needs `{ publicKey: { kty, crv, x, y }, challenge: { challengeId, challenge, purpose, issuedAt, expiresAt, signature }, deviceSignature }`. The existing bridge's JWK and signature outputs appear to supply two of those three top-level fields, but the current API does not accept or preserve the signed challenge envelope and does not assemble/validate the exact `axk0` payload. It is not yet a complete first-party lookup-key handler. Do not silently flatten the challenge envelope or replace its signature; preserve the server-provided envelope verbatim and use the exact challenge string as the device-key signing input only if the public signing callsite confirms that input. The Run #46 repository/callgraph source is sufficient to prove the DTO shape, but not yet sufficient to prove the exact signing preimage or request nesting beyond the serializer model.

Next targeted source work should recover the concrete `axk0` constructor/callsite and the `xwk0` state handler to establish whether `publicKey` and `deviceSignature` are submitted directly in the polymorphic `data` field, whether the signature input is exactly `daz.challenge`, and whether any canonicalization/prefix is applied. Then adjust the native bridge interface to accept the challenge envelope, return the public JWK + signature, and add tests asserting the complete DTO mapping. Do not attempt live auth until this is source-grounded.


### Follow-up callgraph and Run #57 runner status (2026-12-22T08:23:08.324Z)

Run #57 (`51009679740`, job `157482516385`) failed in seven seconds before any step: GitHub job payload reports `runner_id=0`, `steps=[]`, and the log endpoint returns BlobNotFound. This is the same runner-allocation failure class as Run #56, not a decompilation failure. No further retries of this exact target set.

The existing Run #46 callgraph nevertheless provides a useful new pointer: `gaz.a(eaz, oy2, oms)` is a concrete caller of the `axk0(g150, daz, String)` constructor. The graph shows callers `N166597` and `N3488` invoking `gaz.a`; the method reaches the `axk0` constructor, while `jan1.r(ECPublicKey)` returns a `g150` JWK. This identifies `gaz` as a high-value target for exact request construction and `jan1` for JWK derivation. It does not by itself prove the signed byte preimage or exact HTTP body placement.

A second targeted run #58 was queued with additional targets `gaz`, `eaz`, `oy2`, and `jan1`, along with the prior DTO classes. Run ID `51009861813`, commit `df27ac87aa7e2860712f46f9b76ba0fd1bab9c1c`. Await this result before implementing the lookup-key handler.


### Run #58 result — evidence runner still unavailable (2026-12-22T08:23:54.332Z)

Run #58 (`51009861813`, commit `df27ac87aa7e2860712f46f9b76ba0fd1bab9c1c`) completed failure in seven seconds. Job `157483128376` has `runner_id=0`, `steps=[]`, and no log blob. This is again a GitHub runner allocation/service failure before checkout/JADX. No new source was produced. Pause additional evidence workflow commits/reruns until the runner service recovers; repeated runs with the same runner-allocation signature are not useful.

The callgraph from Run #46 names the two direct coroutine callers of `gaz.a(eaz, oy2, oms)`: `faz.invokeSuspend` and `xod0.invokeSuspend`. It also shows `eaz.a()` and `oy2.c(String, Continuation)` as dependencies. This narrows the source reconstruction target but does not establish exact request/signature semantics. Keep the current DSH bridge unchanged until these classes can be inspected.


### Follow-up key-scope evidence run could not start (2026-12-22T08:25:13.643Z)

A targeted read-only export was prepared for `dik0`, `bi8`, `wh8`, `g73`, `py2`, `kcp0`, `xwk0`, `uhc1`, `e150`, `fbd`, `nve1`, `k68`, `ix61`, and related serializer companions. Evidence repository run #59 (`51010130772`) failed before runner allocation: job `157484047170`, `runner_id=0`, zero steps, no log/artifact. Runs #56–#59 now show repeated pre-runner failures. Stop retrying until Actions runner availability changes; no decompilation ran and no conclusions can be drawn from those failures.


### Final DEVICE_KEY builder regression result (2026-12-22T08:28:56.515Z)

Run #1658 (`51009170396`), job `157480822465`, applied all 134 patches and completed Android Kotlin source compilation successfully. The Android DPoP/device-key self-check passed. The new DEVICE_KEY DTO regression file was included in both Node 22 and Node 24 OAuth regression command lists; both steps concluded SUCCESS. The full subscription UI diagnostic is still running at this timestamp and is separate from the new helper test.

The preceding Run #1657 failed only because the negative test fixture `'A'.repeat(43)` is actually a canonical encoding of 32 zero bytes. The implementation correctly accepted it; the test was wrong. The fixture was corrected to `'A'.repeat(42) + 'B'`, which decodes but is noncanonical; Run #1658 passed the updated tests. No production code change was required for that failure.


### Run #1658 final result (2026-12-22T08:31:11.151Z)

Run #1658 (`51009170396`), job `157480822465`, completed **SUCCESS** on the final 134-patch commit. All 134 patches applied; Android Kotlin source compilation passed; Android DPoP/device-key self-check passed; OAuth/SIWC regression steps passed on Node 22 and Node 24; subscription API, browser retention, secret-prompt UI, provider diagnostics, localization, same-session provider switching and provider-capability checks passed; real DSH AuthBridge smoke passed. The six new DEVICE_KEY DTO subtests (exact body, field allowlist, type/nonce rejection, challenge metadata rejection, P-256/signature-width rejection, malformed proof rejection) passed in the Node 22 output; Node 24 regression step also concluded success.

The full legacy subscription UI diagnostic again emitted six old `official OpenAI`/SIWC fixture failures: four expected the retired `登录 ChatGPT` dialog and two expected old channel-count strings. The step is diagnostic/continue-on-error and concluded success; it is not a clean UI suite. The real runtime smoke also logged the legacy `[dsh-app auth] OpenAI channel initialization failed` line from the SIWC registration catch; it remains unrelated to Consumer registration and its underlying exception is not exposed.

Because the trigger contains `[siwc-tests]`, all runtime/APK packaging, APK SHA-256 verification, upload and release steps were **skipped**. Run #1658 is a successful 134-patch regression validation, not an APK build or Consumer end-to-end login/inference proof.


### Follow-up source check — inner purpose validation (2026-12-22)

Re-opened the retained Run #45 source for `eaz` and `gaz`. `eaz.a()` returns the challenge nonce only when the outer type is `DEVICE_KEY`, the inner `daz.challengeId` and `daz.signature` are non-empty, `issuedAt < expiresAt`, and the nonce matches the 43-character base64url pattern. `gaz.a()` then calls `oy2.c(nonce)` and constructs `axk0(fxk0.publicJwk, originalDaz, fxk0.deviceSignature)`. This confirms the inner challenge purpose is part of the signed challenge envelope and must not be blank; the outer envelope purpose is not used by this handler after deserialization.

Updated patch `0134-chatgpt-consumer-device-key-response-contract.patch` so `buildDeviceKeyChallengeResponse` rejects an empty/whitespace inner purpose, and added a negative test. Corrected the new test-file hunk count after the assertion was added; a subsequent CI check exposed the count as 82 vs 81, and it is now corrected to 81. No Android key alias or lifecycle change was made: DSH's account-derived alias still differs from the official callgraph's generated UUID handle, and source for the official key-manager caller/cache lifecycle remains unavailable.

Run #1659 (`51012062042`) was triggered by the first patch commit before the final hunk-count correction. Its result cannot validate the corrected patch. A new tests-only run is required against the corrected commit; no APK packaging is intended.


### Correction — key scope is per persisted auth credential; same key backs DEVICE_KEY and DPoP (2026-12-22T08:36:33.992Z)

The full public-perdex source artifact (`17038290516`, SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`) resolves the earlier uncertainty:

- `wh8` loads the auth credential record `yt91` for the account. If `yt91.r` (the signing-key handle) is absent, it generates a UUID v4 via `ix61.g()`, persists it into the credential record through `vh8`, then calls `ci8.e.b(keyHandle)` to obtain the `oy2` signer.
- `bi8` independently reads the same `yt91.r` and warms the key through `py2.b(keyHandle)` for the DPoP path. `py2` is the shared KeyPair manager; it loads or creates the key under that handle.
- `p68.d/f` accepts the same `oy2` signer and creates DPoP proofs for `https://auth.openai.com/oauth/token`; `k68` attaches the resulting `DPoP` header and the separate `ChatGPT-Account-ID` header. `gaz.a` uses that `oy2` signer for the DEVICE_KEY challenge.

Therefore the official key is stable per persisted auth credential/account, with a random UUID as its local keystore handle, and the same P-256 keypair is used for DEVICE_KEY and DPoP. The previous wording that key scope might be per-login is superseded. DSH patch 0126 already uses one stable account-scoped AndroidKeyStore key for both operations, so its key-sharing scope is conceptually aligned. The local alias string differs (DSH derives a stable alias from account ID instead of persisting an opaque UUID); that alias is not sent on the wire. Remaining parity check is key rotation/credential replacement semantics, not a reason to split DPoP and DEVICE_KEY into separate stores.


### Final key-lifecycle confirmation from public-perdex source (2026-12-22T08:38:13.590Z)

The full `chatgpt-public-perdex-source.zip` (`17038290516`, SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`) contains the caller code that closes the question left open above:

- `wh8` reads `yt91.r` from the account credential. If absent, it generates a UUID v4, persists it via `vh8`, then resolves the signer through `ci8.e.b(keyHandle)`.
- `bi8` reads the same `yt91.r` and warms the key through `py2.b(keyHandle)` for the DPoP path.
- `p68.d/f` accepts the same `oy2` signer; `p68.f` sends the authorization-code request to `https://auth.openai.com/oauth/token` through the DPoP-aware request builder. `p68.g` sends refresh-token DTOs through the same builder, and `p68.b` also passes the same signer for token exchange. The request builder attaches a `DPoP` header and separate `ChatGPT-Account-ID` header.
- `gaz.a` uses that `oy2` signer for the DEVICE_KEY challenge. Therefore the same persisted account signing key is used for DEVICE_KEY and DPoP. The key handle is a random UUID stored in the credential record; DSH's deterministic per-account alias is an internal naming difference, not a separate-key requirement.

This supersedes the earlier uncertainty: no separate DEVICE_KEY keystore is needed. DSH patch 0126's shared account-scoped key design is aligned at the cryptographic/key-sharing level. Remaining parity item is only rotation/replacement when a stored credential is replaced or cleared.


### Patch-format correction and clean rerun (2026-12-22)

Run #1661 (`51012380948`) failed at the ordered patch-application step before compilation or tests. The log identified a corrupt patch at line 155. Recounting the two new-file hunks showed the implementation hunk was 61 added lines and the test hunk was 81; the test header had incorrectly declared 82. Corrected the test hunk header to 81 and programmatically verified both declared and actual added-line counts (61/61 and 81/81). No source logic was changed in this correction.

Run #1662 (`51012682295`) was started against corrected commit `3e2e68f254102f0c44c3fd3af1da15ff7ada59d9` with the tests-only marker. Its result is pending. Do not treat Run #1659 or #1661 as validation of the corrected patch.


## Addendum — official OAuth redirect is package/signing-certificate bound (2026-12-22T08:41:47.000Z)

The full public-perdex source artifact also resolves the official Android callback construction:

- `z68` constructs the redirect URI as `{application.packageName}://auth.openai.com/android/{application.packageName}/callback`. The client ID and redirect are read from the official app configuration object `ib8`; the default scopes include `openid`, `email`, `profile`, `offline_access`, `model.request`, `model.read`, `organization.read`, and `organization.write`.
- `zsq0.b` constructs the PKCE authorization request: `response_type=code`, `code_challenge_method=S256`, client ID, redirect URI, state, nonce, audience `https://api.openai.com/v1`, issuer `https://auth.openai.com`, app version, locale, Android device ID, and optional workspace/capability values.
- For the native first-party flow, `zsq0` computes `app_hash` from the Android package name plus the signing-certificate material and includes it in the request. `gcp0` submits the resulting authorization state to `api/first_party_authorize/next`.

This confirms the official callback and first-party request are app-identity-bound. DSH must not copy the official client ID, impersonate the package/signing certificate, or claim the official redirect URI. The native flow is not a transferable third-party OAuth contract. DSH needs a separately supported OAuth/OSS registration and callback route; DSH's current public partner eligibility remains unconfirmed. This also reinforces the earlier decision not to bypass integrity or package-binding checks.


## Addendum — OAuth token request DTO builders added (2026-12-22T08:49:32.066Z)

Run #22's generated serializers `qn8`, `xvz0`, `yhc1` confirm the wire property names and defaults:

- Authorization code: `clientId`, `code`, `codeVerifier`, `redirectUri`, optional nullable `authSessionLoggingId`, optional-default `grantType=authorization_code`.
- Refresh: `clientId`, `refreshToken`, optional-default `grantType=refresh_token`.
- Revoke: `clientId`, `token`.

New patch `0135-chatgpt-consumer-token-request-contract.patch` adds pure builders for these DTOs and Node tests for exact property sets, optional logging ID, explicit standard grantType values, PKCE verifier shape and fail-closed missing fields. The redirect URI is supplied by the separately authorized DSH registration; no official app client ID or package-bound callback is hardcoded. The workflow now includes the new test file on Node 22 and Node 24. Run #1664 (`51014341781`) is currently validating all 135 patches; no pass is claimed until its Node steps finish.


### 2026-12-22 — Run #1662 completed successfully

- Run #1662: `51012682295`, job `157492656701`, commit `3e2e68f254102f0c44c3fd3af1da15ff7ada59d9`. Final workflow conclusion: `success`.
- All 134 active patches applied; Android Kotlin source compilation passed. DPoP keystore self-check and proof-builder unit tests passed. OAuth bridge/SIWC suites passed on Node 22 and Node 24.22.1. The DEVICE_KEY DTO tests ran on both Node versions, including exact DTO shape, preservation of the inner signed challenge, blank-purpose rejection, malformed nonce rejection, P-256 JWK validation and JOSE signature-width checks.
- DSH subscription API contract passed. The dedicated retry-after-Host-failure UI regression passed. ChatGPT secret-prompt UI tests passed. Unified provider diagnostics, Russian localization, same-session provider switching and DSH client provider-capability tests passed. The real DSH runtime auth-bridge smoke passed.
- The full subscription UI diagnostic is explicitly non-blocking/continue-on-error and reported 36 passed / 6 failed. All six failures are stale legacy official-OpenAI UI fixtures: OpenAI under DeepSeek/shared sheet; three old official-registration dialog variants; old catalog count; old disabled-plan/revocation count. They assert the superseded official OpenAI route/UI and do not indicate failures in the targeted DEVICE_KEY/OAuth tests. The dedicated current retry and secret-prompt tests passed separately.
- Build/runtime packaging and release steps were skipped by the `[siwc-tests]` marker: no APK was built, hashed, uploaded or published. This run validates source/tests only, not a release artifact.


### Token request DTO and official key-scope follow-up (2026-12-22)

Run #1664 (`51014341781`) completed SUCCESS on commit `92a1ee0623177f6106e369be81315ef4b3ef027a` with 135 ordered patches applied. Kotlin source compilation, DPoP keystore self-check, OAuth/SIWC tests on Node 22 and Node 24, subscription API contract, focused UI regressions, diagnostics, localization, provider switching and real DSH AuthBridge smoke passed. The new token-request tests passed on both Node versions: authorization-code body (`clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, default `grantType=authorization_code`), refresh body (`clientId`, `refreshToken`, default `grantType=refresh_token`) and revoke body (`clientId`, `token`). Combined Node result: 134 tests, 133 passed, 0 failed, 1 skipped. This validates pure DTO construction only, not a live token exchange.

Corrected a prior stale uncertainty about key scope. Full public-perdex artifact #50 source confirms `wh8` reads the persisted account credential's `yt91.r` key handle, creates UUIDv4 only when missing, persists it via `vh8`, and loads/warms the same `oy2` signer through `py2`. `bi8`/ `p68` use that signer for DPoP token requests; `gaz` uses it for DEVICE_KEY. The UUID is a persistent local AndroidKeyStore handle scoped to the persisted account credential, not a per-login key. DSH's stable account-scoped key is conceptually aligned; only key replacement/rotation semantics remain. No store split or alias change is warranted.

### Patch 0136 — official UI fixture live-connection authority

The six full subscription UI diagnostic failures were investigated against the pinned source. `officialChatGptStatusProvider` intentionally returns null unless `readListLiveConnectionProvider` proves a live host connection. The test helper `providerOverrides` only overrode `activeConnectionProvider`; the fake DSH mux was not a live read-list source. This caused the official OpenAI row/dialog tests to resolve a different row or no official status. Patch 0136 updates the fixture to inject the same fake HostConnection into both providers. This is test-only and does not loosen runtime checks. Workflow patch count is now 136. Run #1667 (`51018094693`) is pending; only its actual test output can confirm the repair.


### 2026-12-22 — DPoP token transport details recovered from full source

- `p68.f` sends token DTOs to `POST https://auth.openai.com/oauth/token`. Its request builder `k68` adds `oai-uit: True` on token requests; adds `DPoP` when a proof is supplied; and adds `ChatGPT-Account-ID` only when the account ID is available. These headers are separate from the JSON body DTOs in patch 0135.
- `p68.d/i` implements a refresh-only bounded DPoP clock correction: only the refresh DTO (`zvz0`) is eligible; HTTP statuses are constrained to 400/401/403; it reads the response `Date` and retries once when server time is >30 seconds ahead or local time is >300 seconds ahead, and only for the recognized DPoP/refresh error set (with the explicit HTTP 400 `invalid_grant` branch). It updates the DPoP clock offset and retries the refresh request once. A bare `invalid_grant` without the Date skew condition is not sufficient evidence to retry.
- DSH currently has the P-256 signer/proof primitives and pure token body builders, but not the production token request coordinator/header assembly or this refresh-specific Date-offset retry. Keep it separate from ordinary resource request DPoP assumptions; the source establishes this behavior for the OAuth token request path.


### 2026-12-22 — UI fixture patch retry status

- Run #1667 `51018094693` failed at patch 0136 application because the first version targeted `app/test/providers/support.dart`; its expected helper context did not match the transformed checkout. No compilation or tests ran.
- Reworked patch 0136 to target `app/test/providers/subscriptions_test.dart` directly: added the explicit `readListLiveConnectionProvider` override helper and applied it to all five official OpenAI fixture setups (the reconnect test loop covers three dialog variants). The shared support helper remains unchanged.
- Run #1668 `51018910181` successfully applied all 136 patches, validated resources, resolved Flutter dependencies and reached Android Kotlin compilation. It has not yet reached the Node/UI test steps; six UI cases remain unconfirmed until the full subscription UI diagnostic completes.


### 2026-12-22 — Run #1668 interim checkpoint

- Run #1668 `51018910181`, job `157513613736`, commit under test includes patch 0136. All 136 patches applied in order; ARB/XML validation, Flutter dependency resolution and localization generation passed; Android Kotlin source compilation completed SUCCESS.
- DPoP keystore/proof-builder self-check is currently running. Node OAuth/SIWC and full subscription UI diagnostics have not yet executed in this checkpoint. The patch-0136 fixture repair therefore remains unconfirmed until the UI diagnostic step finishes.
- This is still a tests-only `[siwc-tests]` run: no APK build/package/release step is expected.


### 2026-12-22 — Run #1668 core gates passed; UI diagnostic in progress

- Run #1668 has now passed Android Kotlin compilation, ChatGPT DPoP keystore self-check/proof-builder unit tests, OpenAI route-scope guard, OAuth bridge/SIWC tests on Node 22 and Node 24.22.1, and DSH subscription API contract tests.
- The full `subscriptions_test.dart` UI diagnostic is currently running with patch 0136's explicit read-list live-connection fixture. Its result is not yet available; this is the decisive check for the six legacy UI failures.
- Later focused browser-retry, secret-prompt, provider diagnostics, localization, same-session switching and capability tests are still pending. No APK packaging is part of this run.


### 2026-12-22 — Patch 0136 UI fixture repair confirmed by CI

- Run #1668 step 27 `Run full subscription UI suite` completed with SUCCESS after applying patch 0136. This is the first green full subscription UI suite after the six legacy official-OpenAI fixture failures observed in Run #1662. The previously missing `readListLiveConnectionProvider` fixture override is therefore confirmed as the root cause and the test-only repair is validated.
- The dedicated retained-browser retry regression (step 28), ChatGPT secret-prompt UI regression (step 29), and unified provider diagnostics regression (step 30) also completed SUCCESS.
- Russian localization (step 32) is currently running; same-session model switching and provider capability contract steps remain pending. Final workflow conclusion is not yet available.


### 2026-12-22 — Run #1668 final result: SUCCESS

- Run #1668 `51018910181`, job `157513613736`, final conclusion SUCCESS. All 136 ordered patches applied successfully.
- Passed: Android Kotlin source compilation; DPoP keystore self-check and proof-builder unit tests; OpenAI route-scope guard; OAuth/SIWC regression suites on Node 22 and Node 24.22.1; DSH subscription API contract; full subscription UI suite; retained browser retry after Host failure; ChatGPT secret-prompt UI; unified provider diagnostics; Russian localization; same-session cross-provider model switching; DSH client provider capability contract.
- Patch 0136's test-only injection of `readListLiveConnectionProvider` fixed the full subscription UI suite. The six legacy official-OpenAI UI fixture failures seen in Run #1662 are no longer present in the suite result. No production authorization gate was weakened.
- Skipped by the `[siwc-tests]` tests-only marker: Android runtime packaging, APK build/hash/verification, packaged checks and all APK upload/release steps. No APK was created.
- Remaining production blockers are unchanged: no DSH-owned Consumer auth/session coordinator wired to the verified token DTO and shared DPoP/DEVICE_KEY signer; no confirmed authorized DSH OAuth client registration/callback; no live ChatGPT account login or inference. Do not equate this successful CI with a working provider.


### 2026-12-22 — Run #50 token-response serializer audit and Run #60 runner outage

- Downloaded and inspected `telefon-kanal` Run #50 artifact `17467043951` (8.3 MB; artifact digest `sha256:85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`). Original base APK hash remains verified as `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Recovered additional native onboarding wire structure: polymorphic step envelope serializer has `type`, `payload`, optional `errors`. `token_exchange` maps to `nhc1` whose required payload object `mhc1` contains one required string `code`. `token_response` maps to `xhc1` whose required payload wrapper `thc1` contains nested `whc1` token-response data.
- The nested `whc1` DTO has seven serialized properties: two required strings, then optional string, optional integer, two optional strings, and optional long. The serializer companion `uhc1` (which defines their exact wire names and field-to-type mapping) was not included in the Run #50 artifact, so token/expiry field semantics and names remain unknown. Do not interpret these fields as access/refresh tokens or implement a guessed response parser.
- This confirms the Android app's internal first-party onboarding state machine, not a supported DSH third-party OAuth contract. DSH must not copy official package-bound client identity or assume that replaying these first-party steps is authorized.
- Targeted evidence Run #60 (`51025623283`) was triggered with the serializer/handler target list but failed before runner allocation; no steps/log blob were produced. This is the same infrastructure failure pattern as Runs #57–#59, not a source/decompilation failure. Stop automatic retries until runner allocation recovers.
- Run #1669 (`51018967950`) also completed SUCCESS with all 136 patches and the same tests-only gates as #1668; it is a repeat validation, not an APK build or a new production integration milestone.


### 2026-12-22 — DSH host registration boundary recovered

- Audited the pinned DSH source at `ccch1mneyyy/dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029`. `app/assets/engine/auth/index.mjs` constructs the existing `AuthBridge` and independently initializes only the SIWC OAuth/store/provider path. It does not open the new ChatGPT Consumer store or register `openai-chatgpt-consumer`.
- The existing `AuthBridge` `PROVIDERS` allowlist is specifically `openai-codex` and `anthropic`; those flows delegate to `ctx.authorization.begin` and the `llm-pi-ai` credential namespace. SIWC is a separate special case. Adding Consumer to this allowlist would incorrectly route it through a missing `llm-pi-ai/openai-chatgpt-consumer` flow and store, so do not do that.
- Patch 0125's native Consumer socket is intentionally mounted only when `chatgpt-consumer/provider.mjs` exists. Patch 0131's `adapter-core.mjs` already provides the LlmAdapter behavior but explicitly expects a host-specific registration module to inject `LlmAdapter`, `LlmError`, account selection and the native store. The missing integration point is therefore a distinct Consumer auth/registration path, not another Codex route.
- A valid implementation needs a separately authorized DSH OAuth client and redirect URI, a confirmed authorization URL/parameter contract, token response serializer field names/semantics, and an account selection/sign-out lifecycle. Official Android package-bound client identity and callbacks must not be copied. Without those inputs, wiring a guessed OAuth flow would be unsafe and likely fail at `invalid_grant`.
- Current source evidence is sufficient to specify the host registration seam, but not to implement or claim live Consumer login. Keep provider disabled/absent until the OAuth client registration and response contract are grounded.


### Route-decision precedence correction — do not revive DCR/browser OAuth

The host-registration audit above identifies the missing DSH seam; it does **not** authorize a new Dynamic Client Registration or generic browser-OAuth solution. The owner-approved decision in `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` explicitly excludes SIWC/DCR/browser OAuth as the active solution. The next research task is to finish the official public-app auth/client-identity and callback analysis, then establish whether there is a legitimate non-impersonating route for DSH. Do not reuse the official Android client ID, package-derived callback, signing identity or app-hash. If no supported route exists, record the exact blocker and proceed only with the reserved client/protocol compatibility investigation; do not silently substitute DCR. Token DTO builders remain isolated, tested building blocks and are not permission to send requests with an unapproved client identity.
