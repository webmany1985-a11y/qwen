# 2026-12-21 — ChatGPT Consumer integration contract review

## Scope and decision

The owner-approved direction remains a separate `openai-chatgpt-consumer` provider. SIWC is excluded. Do not reuse the `openai-siwc` route, SIWC OAuth/store, or `openai-codex` credentials/entitlements as a substitute.

## Source state independently checked

Repository `ccch1mneyyy/dsh-Go`, ref `main`, source commit `9e3c1e2ef990824d5272cf49e04a2ae84faefa9b`:

- `app/assets/engine/auth/index.mjs` imports `./siwc/store.mjs`, calls `openSiwcStore()`, constructs `createSiwcOAuth()`, imports `./siwc/provider.mjs`, then calls `registerSiwcProvider()`. This is the only OpenAI adapter initialization path in this file.
- The same `index.mjs` injects `credentials` and `authorization` into `AppAuth`; the owner-specific `llm` injection only wires the SIWC adapter.
- `app/assets/engine/auth/bridge.mjs` has ordinary `PROVIDERS` entries for `openai-codex` and `anthropic`. A separate special-case `openai-siwc` path uses `#runSiwc()`. There is no `openai-chatgpt-consumer` provider spec.
- `#ensureRoute()` declares `llm-pi-ai.providers.<id>` using `PROVIDERS[provider].displayName`; this cannot be reused blindly for a direct custom `LlmAdapter` route.
- The current source tree does not contain `app/assets/engine/auth/chatgpt-consumer/store.mjs`, `provider.mjs`, or corresponding store tests (404 on exact paths).
- Existing `siwc/provider.mjs` is a substantial direct `LlmAdapter` implementation, but it uses the SIWC OAuth token interface, SIWC-specific route ID, Responses API path, and SIWC-specific error handling. It is an interface reference only, not a base to copy wholesale.

Research patch state in `webmany1985-a11y/qwen`:

- Patch 0125 introduces a native AndroidKeyStore-backed consumer store bridge and a JS `store.mjs` client.
- Patch 0126 extends that client with `signDeviceChallenge(accountId, challenge)` and native DEVICE_KEY signing.
- Patch 0126 changes only the consumer store/client and native proof bridge; it does not add `provider.mjs`, wire a login flow, or modify `auth/index.mjs`.
- The store bridge persists one grant blob. DPoP keys are account-keyed, but the grant store itself is not a multi-account vault.
- The patches are not present in the inspected `dsh-Go` source tree and must not be described as installed or active.

## Confirmed integration requirements

1. A direct `LlmAdapter` with provider ID `openai-chatgpt-consumer`, independent of SIWC and Codex.
2. A dedicated consumer auth state machine that owns login, challenge progression, token exchange, grant persistence, refresh, sign-out, and cancellation. It must not call the legacy SIWC initializer or borrow Codex grants.
3. Integration with the existing Android store bridge, including grant load/save/clear, DPoP proof/JWK, and DEVICE_KEY challenge signing.
4. Explicit adapter lifecycle wiring in `auth/index.mjs`: registration against the active `llm` owner, cleanup on owner replacement, invalidation on auth state changes, and no stale catalog or in-flight requests.
5. A separate route/catalog declaration and sign-in status exposed to the app. Do not register it as `llm-pi-ai.providers.*` unless the actual direct-adapter runtime contract requires that route.
6. Mock-injected transport/store tests before any live account action: auth step transitions, invalid/expired challenge, token refresh rotation, DPoP header/claims, model catalog validation, inference SSE parsing, cancellation, sign-out, and grant-loss races.

## Protocol gaps — do not guess

The APK audit establishes the DEVICE_KEY challenge DTO fields (`challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`) and response fields (`publicKey`, `challenge`, `deviceSignature`). It does not establish the complete server-accepted transition sequence, signed-message canonicalization, token exchange request/response, refresh behavior, or entitlement rules.

The DPoP serializers establish a JWK header and claims `htm`, `htu`, `iat`, `jti`, optional `ath`; they do not prove which exact requests require DPoP or that a generated proof is accepted.

The APK audit identifies SSE resume and WebSocket handoff markers, but not a complete transport, terminal-event contract, or remote cancellation protocol.

The usage serializers establish nested rate-window fields, not actual Free-account limits, reset values, or attribution rules.

## Next implementation gate

Do not write a speculative provider or send live requests yet. First complete a focused evidence pass on the remaining APK auth/request callsites and DTO serializers, then encode only verified request/response shapes as fixtures. Once the login progression and inference transport have a defensible contract, implement the separate auth module and direct adapter with mocked dependencies. Keep phone operations read-only until code and offline tests are reviewed.

## Implementation progress — 2026-12-21

- Added a mirror of the isolated consumer store client at `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/store.mjs`.
- Added store protocol tests at `dsh-go-russian/app/tool/engine_auth/chatgpt-consumer-store.test.mjs`.
- The client covers isolated host identity, authenticated local-socket handshake, encrypted grant load/save/clear operations, safe handling of a lost SAVE acknowledgement (read-back, never replay a rotating refresh-token write), account-scoped DPoP proof/key operations, and DEVICE_KEY challenge signing through the native keystore bridge.
- Tightened public P-256 JWK coordinate validation to canonical base64url encodings; test fixtures now use canonical 32-byte coordinates.
- Added `.github/workflows/chatgpt-consumer-store-tests.yml`. Run 50810421770 completed successfully: 8 tests passed, 0 failed.
- These files are currently committed to this research/integration branch only. The connected GitHub integration cannot create a branch in `ccch1mneyyy/dsh-Go` (403, resource not accessible), so the production source tree and phone installation remain unchanged.
- This is not a completed ChatGPT login/provider. The next code unit is the consumer auth coordinator and direct LlmAdapter, but it must be driven by verified request/response contracts; no endpoint or OAuth exchange schema is to be guessed.


## 2026-12-21T22:30Z — Reconciled current Consumer implementation state against live branch tree

Re-read the live branch ref and recursive Git tree rather than relying on the older inventory checkpoint. Current branch HEAD at this audit is `921edcdae050c2f1697ef4fff75faa9d37705eda`; recursive tree is complete (585 paths, not truncated). The earlier inventory note against `01d89f...` is historical and its conclusion needs a more precise scope:

- Consumer source tree contains `adapter-core.mjs`, `conversation.mjs`, `sse.mjs`, `store.mjs`, `transport.mjs`, `usage.mjs`, and focused tests. It does **not** contain `provider.mjs`, a first-party auth coordinator, or a module registering `openai-chatgpt-consumer` in the active Host `auth/index.mjs`. Patch 0131 is a host-injected adapter core, not production registration.
- The ordered patch chain includes 0125 (initial native bridge), 0127 (transport), 0128 (superseding account-scoped vault), 0129 (usage decoder), 0130 (conversation/SSE), and 0131 (LlmAdapter core). Do not describe the current vault as the initial single-record 0125 design: patch 0128 replaces it with account-scoped encrypted records and per-account key material. Native implementation is in the patch series, not yet installed in the inaccessible pinned upstream source tree.
- Patch 0125 native bridge explicitly uses AndroidKeyStore AES-GCM for the grant blob, AtomicFile persistence, same-UID LocalSocket plus HMAC peer proof, and AndroidKeyStore DPoP keys; patch 0128 changes this to account-scoped grant/key isolation. This establishes the **proposed DSH patch implementation**, not a claim that the official ChatGPT app encrypts its own SharedPreferences credentials.
- `adapter-core.mjs` implements the injected `LlmAdapter` methods and text-only stream/replay behavior, but explicitly rejects tools, attachments, reasoning controls and other unsupported options. It loads a grant for the active account. There is still no registration/lifecycle wiring or auth flow.
- The canonical active task's newer status is more current than the older transport-foundation note: mock Consumer Run #33 reports 50/0; runtime-only Run #1632 is the 131-patch validation referenced there. Neither result proves live ChatGPT login or inference.
- Inspected the targeted APK workflow on `telefon-kanal/main`: it is active, read-only and accepts manual `target_classes`; current default targets include auth repository/refresh and credential classes. Its workflow definition is present, but no new run/artifact was launched or claimed in this audit. Run #54 remains unexplained and was not retried.

No live request, credentials, device, phone settings, upstream source or APK were touched. Next: obtain class bodies for `com.openai.feature.auth.impl.a/b`, `ob8/mb8`, `bg8/di8/ci8/kh8`, `yt91/pt91`, then map exact refresh and revoke lifecycle; only then implement auth coordinator and Host registration.


## 2026-12-21 — APK credential/storage audit Run #55 queued

- Updated only the read-only audit workflow in `webmany1985-a11y/telefon-kanal` to include serializer/storage targets `mb8`, `yt91`, `rt91`, `pt91`, plus `bg8`, `di8`, `ci8`, alongside auth repository/refresh classes. Workflow commit: `ea67c098d91061308018c5f921bf52d256edaf4c`.
- Push triggered Run #55, ID `50881299824`, job `157053308710`. GitHub currently reports job status **queued**, with no steps/logs/artifact yet. Do not interpret as success or failure; no manual rerun was issued.
- The workflow remains static/read-only: original APK hash and 11 DEX validation, JADX decompilation, callgraph, redaction, artifact upload. No live authentication or device/account actions.
- This run is intended to resolve exact serializer descriptors and SharedPreferences key/value mapping. Until the artifact is available and inspected, token field names, refresh endpoint/schema, expiry/rotation and revoke semantics remain unknown.


### Run #55 final status correction

A follow-up poll after the prior queued checkpoint shows Run #55 (`50881299824`), job `157053308710`, completed with conclusion **failure** after approximately 10 seconds. The job endpoint returned no steps, logs_url was null, the job-log download returned Azure `BlobNotFound`, and the run has zero artifacts. Therefore this run yielded no decompiled evidence. The cause is still unknown; do not attribute it to the newly added class names, billing, runner availability, or permissions without logs. No retry was issued.
