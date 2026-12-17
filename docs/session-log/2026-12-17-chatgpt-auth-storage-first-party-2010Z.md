# DSH ChatGPT auth, key lifecycle, revocation and first-party onboarding — 2026-12-17

## Evidence artifact and integrity

Reused the earlier full-source APK evidence artifact rather than repeating decompilation:
- Evidence repo `webmany1985-a11y/telefon-kanal`; workflow run `49880064056`, job `153712938232`, SUCCESS.
- Workflow helper commit `134e892aaee475087cbefd6c588802ea4fc9181a`.
- Artifact ID `17039468587`, 15,447,612 bytes; SHA-256 `55dec62d3a8b2f6d2f3e46f7f0c2e9f4fce5a4f15b3eaf0a9c5e1b5b6b9f3c7d` (independently computed ZIP hash matched GitHub digest).
- ZIP integrity passed. Original APK SHA-256 verified as `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX inventory.
- The artifact's source index contains 6,247 priority Java sources. All 6,247 source hashes independently matched the corresponding files in the ZIP; no missing files or hash mismatches.
- Workflow log: redaction self-test PASS 6/6; 95,818 text files redacted. Independent scan across indexed sources found zero JWT-like strings, Bearer tokens, OpenAI API-key patterns or PEM private-key headers.
- Decompilation was not perfect: 9 DEX JADX invocations exited 3 and 2 exited 0. Selected classes such as `o68` and `nf8` contain partially reconstructed coroutine bodies; where relevant, conclusions below combine readable source, exact serializers, callgraph edges and explicit route strings. Do not treat all coroutine branches as fully reconstructed.

## OAuth and first-party onboarding

1. The APK has a direct native authorization request model `un8`: `POST /api/accounts/authorize/native`, with `mte1` as its body. `mte1` represents an auth method/state; its enum `kb8` includes Password, OTP, Passkey, Google, Microsoft, Apple, SAML, OIDC, SSO and LookupKey. The exact `mte1` serializer property names are not in this artifact.
2. The onboarding repository `com.openai.feature.onboarding.impl.next.repository.a` creates the native request and routes it through `gcp0`. `gcp0` also supports the `GET /api/accounts/authorize` request model `vn8`; its step client uses `POST /api/first_party_authorize/next`. `rcp0` is the coroutine/state-machine path for the first-party step flow. `rg8` enumerates steps including CombinedStart, LookupKeyAuthentication, LoginOrSignupStart, LoginPassword, EmailOtpVerification, ContactVerification, IdentityVerification, AboutYou, Workspace, PushAuthVerification, MfaChallenge, MfaEnroll, ExternalUrl, ContinueToSocial, SocialTokenExchange, TokenExchange and TokenResponse.
3. `gcp0` uses the `ysq0` authorize-parameter builder, implemented by `zsq0`. It builds PKCE/state/nonce and Android device context. An `app_hash` is conditionally included when the onboarding state flag is true; `shk0.b()` is true only for the missing `thk0` state type. The hash is derived from the app's package identity/signing certificate. The precise state that enables it remains a targeted-export gap.
4. The separate Auth0 authorization-code configuration `ib8/z68` builds a redirect URI from `application.getPackageName()`. The project decision explicitly excludes browser OAuth as the active DSH route; this path is recorded as official-app research only, not selected for implementation. DSH's pinned Android applicationId is `io.github.ccch1mneyyy.dsh_app`; do not impersonate the official package or signing certificate. Server-side validation of DSH's own app hash is unknown and no live authorization probe was performed.
5. The token request models are now mapped: `sn8` serializes authorization-code fields `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, and default `grantType=authorization_code`; `hg81` serializes `clientId`, `scope`, `subjectToken`, `subjectTokenType`, `connection`, `audience`, optional `authSessionLoggingId`, and default token-exchange grant type. `vdp0` uses the Google ID-token exchange variant. These are not a decision to activate browser OAuth.
6. `p68.a` handles authorization-code exchange; `p68.b` handles Google token exchange; `p68.g` handles refresh. `p68.c` is **workspace-token switching**, not token revocation: it posts to `accounts/switch-workspace-token` with an `AccessToken` model (`zp`) and workspace data. This corrects the earlier callgraph-only revoke hypothesis.

## DPoP key lifecycle — source-confirmed

- `gax.d(alias)` creates an AndroidKeyStore EC keypair using `secp256r1`, SHA-256 digest and sign/verify purposes. `gax.f(alias)` loads an existing keypair; `gax.e(alias)` deletes the alias. `gax.c` is a separate AES key helper with user-authentication settings; it is not the DPoP EC key path.
- `py2.b(alias)` loads the existing keypair or generates one, then self-checks with `jan1.u`; on generation/validation failure it deletes the alias before returning the error. `py2.c` loads without generating; `py2.a` deletes.
- `ci8` persists per-account credential records and the `key_pair_alias` association. Credential removal/migration computes which aliases remain referenced and calls the key manager to delete unused aliases. The cleanup path preserves aliases with the special `openai.login.dpop.` prefix.
- `nve1` wraps the account key provider and DPoP signer, caches signer state, supports cache invalidation/close, and delegates proof generation through `jy2`/`oy2`. `jan1.n` signs with ECDSA and converts the AndroidKeyStore DER signature to the 64-byte raw ES256 `R || S` representation; `jan1.r` converts the EC public key to JWK; `jan1.u` is the key self-check.
- The DPoP protected header model `qby0` defaults to `typ=dpop+jwt`, `alg=ES256`, and a JWK. Payload model `tby0` is five fields. Exact `oby0`/`rby0` JSON property names still need export.
- `p68.i` can adjust the DPoP clock offset and retry when HTTP Date skew exceeds 30 seconds server-ahead or 300 seconds client-ahead. HTTP 400 `invalid_grant` is allowed into this retry branch when the Date threshold is crossed; that is a retry rule, not proof of root cause for any particular error.

## Refresh-token revocation and logout — source-confirmed

- The actual revoke route is `POST https://auth.openai.com/oauth/revoke`, implemented in `o68` case 0 and reached through `p68.h(clientId, token)`.
- Request DTO `aic1` has `clientId` and `token`; serializer `yhc1` writes exactly those JSON properties. This corrects the earlier tentative assignment of `yhc1` as a response serializer: it serializes the revoke request body.
- The callgraph links `de.invokeSuspend` to `p68.h(String,String)`; `nf8.p(List)` creates `de` for queued `oh8` entries. `oh8` carries a client-id value and token; the queue code rejects blank tokens and falls back to the configured default client ID when the record does not provide one.
- `nf8` includes a durable refresh-token-revocation queue. `nf8.c` is the logout persistence path; it records pending credential deletion and has a fallback if persistence fails. `nf8.l` processes pending revocations; `nf8.p` dispatches revoke operations. This is the app's cleanup/retry architecture, although some coroutine bodies are partially decompiled.
- `ci8` stores access/refresh/id-token records and key aliases. The Auth0 storage implementation `bg8/zf8` uses SharedPreferences file `com.auth0.authentication.storage` with mode 0 (app-private, but no encryption wrapper in this code path). DSH should **not** copy this token-storage choice.

## Quota, integrity and conversation transport

- `yrp` issues `GET /backend-api/wham/usage` and sets `OAI-App-Brand: chatgpt`. Response model `soe1` has nested quota/window types, but `roe1` and nested model serializers (`bpe1`, `nle1`, `jne1`) are still missing; exact Free-plan field semantics are not yet established.
- `u7y` issues `POST /backend-api/wham/rate-limit-reset-credits/consume`; request/response semantics are not yet established. No `/backend-api/models` route string was found in the 6,247-source export; do not invent a model-list endpoint.
- Public app code includes a Play Integrity Standard API provider (`com.openai.integrity.impl.g`). `dgt` uses a `kk11` request model; `p8e` uses `b5e`; `ptg1/zxl` wraps an integrity token into a structured `X-Sentinel-Payload` for a room-creation path. The exact serializer for `kk11` and the mapping of the integrity token to the main conversation request remain open.
- Main conversation request construction `vav.b` receives an `X-Sentinel-Payload` string and `lnb` attaches it together with `x-conduit-token`, no-cache/keep-alive and echo-log headers. The main route is `POST /backend-api/f/conversation`. The `x-conduit-token` value is the extracted single-use `conduit_uuid`, not the complete JWT.
- The route `/backend-api/sentinel/chat-requirements` appears in the internal `com.openai.chatgpt.internal` DeviceIntegrityService path; it is not evidence that the public ChatGPT app uses that endpoint. Do not adopt it as a public route.
- `c2b` emits `oai-android-play-integrity-token-failed` for an invite-link acceptance path. Do not fabricate this marker or assume it is a valid fallback for main conversation requests.
- The exact callers of `vav.b` (`fav`, `jav`, `qav`) and the mapping from Play Integrity result to its sentinel string still require direct export. SSE event mapping remains open.

## DSH architecture findings

Pinned DSH source commit: `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Android applicationId: `io.github.ccch1mneyyy.dsh_app`; side-build suffix `.test`.
- The Host seam is `LlmAdapter` plus `llm.registerAdapter`; the SIWC adapter demonstrates `providerInfo/listModels/resolveModel/prepareCall/stream` and DSH event mapping. SIWC's `/v1/responses` route, OAuth grants and vault are excluded; only the generic adapter seam is a reference.
- `AppSecureStorage`/FlutterSecureStorage exists on Android. `SecureSecretStore` uses the `remote.*` namespace; the generic Dart `SecretStore` contract supports read/write/delete and atomic per-key writes, but it is not directly exposed to the JS Host.
- `SiwcStoreBridge` is SIWC-specific: separate AES-GCM alias, file, HMAC-authenticated same-UID local socket and `openai-siwc` scope. Do not reuse its alias, namespace or grant format.
- DSH needs a distinct consumer provider and credential bridge. Recommended boundary: encrypted, single-record-per-account grant storage; per-account AndroidKeyStore P-256 DPoP key; native sign operation that never exports the private key; atomic refresh-token rotation; persistent revoke queue; account-bound cleanup. Keep Codex, SIWC, custom API-key backup and consumer ChatGPT stores separate.

## Remaining source gaps and execution status

A follow-up evidence workflow is prepared for 31 missing/partial classes, including `o68/nf8/de/kzl`, first-party response/serializer classes, `vav/fav/jav/qav/zbt`, integrity serializers, quota serializers and DPoP serializers. It is scoped to run only when its own workflow file changes. No run is claimed: the connected GitHub integration exposes no workflow-dispatch action, and commits made through it have not produced a workflow run. Continue with the verified artifacts and callgraph; do not treat the prepared workflow as executed.

No DSH source code, build, runtime, device, app, account, network, region, timezone, VPN or settings changed. No live ChatGPT authorization or inference was performed.
