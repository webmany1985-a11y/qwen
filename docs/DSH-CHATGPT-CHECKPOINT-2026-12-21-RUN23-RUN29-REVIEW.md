# DSH continuation checkpoint — 2026-12-21 — Run #23 and #29 evidence review

## Scope and governing decisions

Continue the owner-approved ChatGPT consumer-provider work in the ordinary DSH chat, while preserving the separate product-delivery requirement to replace the official ChatGPT Android app by repackaging the original APK with the DSH package ID. These are two related but distinct tracks. The provider adapter must not be mistaken for the final APK-substitution mechanism.

Canonical provider route: read-only official Android APK/auth/session/network research, then a distinct DSH ChatGPT consumer adapter. SIWC/browser OAuth, Anonymous/guest/WebView, Codex and API-key billing are not active substitutes. Do not spoof OpenAI package/signing identity, fabricate Play Integrity/Sentinel data, bypass challenges, or perform package/signing/install/data/account/device changes without explicit approval.

The product-delivery direction was explicitly recorded in the ledger: repackage the original ChatGPT APK and assign the DSH package ID; a separate final app identity was rejected. However, signing/update/install/data-migration mechanics and backend acceptance of DSH identity remain unproven. Do not infer them.

## Current repository state

- Primary repo: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Branch HEAD before this checkpoint: `bd517fd23079fd746127842806f21201bebd498c`
- That HEAD adds only the preceding APK-audit recovery checkpoint; no application/provider source paths changed.
- Current patch series: 0126. Patch 0125 provides dormant AndroidKeyStore-backed consumer grant storage/DPoP bridge primitives; patch 0126 adds a device-key challenge proof operation. These are primitives, not a finished ChatGPT provider.
- The latest corrected runtime CI run #1606 completed SUCCESS on its own source SHA, but its workflow step 19 did not execute `ChatGptDeviceKeyProofTest`; do not claim that test passed. The subscription UI diagnostic remains 36/42, with six official OpenAI UI cases failing. Runtime-only build; no APK packaging or device test.
- No current clean CI run validates the documentation-only HEAD `bd517...`.

## Official APK Run #23 — independently verified

Evidence repo: `webmany1985-a11y/telefon-kanal`; run `49892544896`; job `153757087883`; source SHA `54fb5b9249743724d5c387100587edb8306fea96`; artifact `17046997135`.

- Artifact ZIP SHA-256: `e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8`; local digest matches GitHub.
- ZIP integrity passed.
- Original APK SHA-256 expected=actual: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 46 indexed Java source entries: 46/46 SHA-256 hashes independently verified; no missing/mismatched sources.
- DEX callgraph exit 0.
- Redaction self-test passed 6/6; 100 text files were redacted.
- Independent conservative scan of 46 Java files found zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals. This is a pattern scan, not proof that no sensitive value exists.

### Confirmed findings from Run #23

1. `qoe1` is the serializer for the top-level `soe1` usage response. Its exact serialized fields are:
   - `rateLimit`
   - `codeReviewRateLimit`
   - `additionalRateLimits`
   - `credits`
   - `rateLimitUpsell`
   - `premiumExhaustedAt`
   - `premiumExhaustionStateKnown`
   - `showUnifiedUsageInSettings`

   `bpe1` contains two optional `zme1` values; `nle1` is a credits object with a required boolean and optional string; `jne1` is an upsell object with required strings/list and optional metadata. Nested serializer/field semantics and the mapping to actual Free remaining/reset quota are still incomplete.

2. `vav.j` is an origin/path guard: HTTPS, port 443, host `android.chat.openai.com`, and path prefixes `/backend-api` or `/backend-anon`. It is not proof that any DSH request is accepted.

3. `u4t` is the conversation coordinator and exposes a `streamConversation` path. Its source includes local cancellation/state reconciliation and `CancellationException` handling. This does not establish a remote-cancel endpoint or complete event/resume schema.

4. `k1t` is the stream coroutine coordinating submission and starts `ConversationStreamingService` under a feature/configuration condition. `ConversationStreamingService` itself is a lightweight Android service with a 20-minute delayed handler callback; it is a keepalive/watchdog, not the stream transport or remote cancellation protocol.

5. `gcp0` is the native first-party authorization-next client for `api/first_party_authorize/next`. It uses the authorization builder and a request executor, parses a typed step response and optional `DEVICE_KEY` challenge. Exact DTO serializers and all transitions remain incomplete.

## Official APK Run #29 — independently verified

Evidence repo: `webmany1985-a11y/telefon-kanal`; run `50673756148`; job `156363491176`; source SHA `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; artifact `17386542102`.

- Artifact ZIP SHA-256: `7352276863d1131f847bf17195dd072272c1c5850690b5d5df6f3431a86cb100`; local digest matches GitHub.
- ZIP integrity passed; original APK hash remains `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 31 indexed Java source entries: 31/31 hashes independently verified.
- 21 target classes emitted Java; 10 JADX auto exits were nonzero but each produced a source file and a fallback output with exit 0.
- Callgraph exit 0; redaction self-test 6/6; 77 text files redacted (as recorded by the run log); independent scan of the 31 Java files found zero conservative JWT/Bearer/token-assignment pattern hits.

### Important correction to earlier class labels

The names `ey`, `osb0` and `n10` are obfuscated synthetic coroutine/lambda classes with multiple unrelated branches. In the inspected outputs:
- `osb0` is a multi-case `Function1`, not a dedicated HTTP interceptor.
- `n10` is a multi-case coroutine helper; its `gcp0` branch closes a client resource, not proof of client registration.
- `ey` is a multi-case coroutine class; one branch participates in the `gcp0` request execution, but the class as a whole is not a dedicated request builder.

Therefore Run #29 does not close the native request/interceptor/client-registration gap merely because those three class names were decompiled. Follow the callsites and concrete request types, not the obfuscated class labels.

## Remaining gaps — do not claim complete integration

- First-party request/response and DEVICE_KEY challenge serializers: `eaz`, `fxk0`, `axk0`, `dw`, `fg8/eg8`, `ywk0/zwk0`.
- Usage nested serializers and semantics: `zme1`, `ine1`, `ape1`, `lle1`, `bne1`, plus caller/cache/UI mapping.
- DPoP serializer/key wrapper details: `pby0/oby0/sby0/rby0`, `p171`, plus exact per-endpoint claims/header attachment.
- Conversation: exact authenticated request DTO and event schema, SSE resume/handoff, Conduit token flow, WebSocket relationship, attachment flow, remote cancellation and terminal/error semantics.
- Model catalog callsite and actual account/plan identity.
- Legitimate backend acceptance of the DSH package/signing identity and any DSH-owned integrity enrollment path.
- Secure persistent multi-account grant lifecycle, refresh/rotation/revoke/logout and quota attribution.
- Physical AndroidKeyStore behavior and real-device tests.
- Final APK-substitution path: package/signing compatibility, install/update, app-data/history/attachment/settings migration and backend identity acceptance.

No real consumer login/token exchange, Free entitlement attribution, model catalog, prompt generation, streaming, remote cancellation, quota attribution or device validation has been proven. No live OpenAI request was made in these audits.

## Next ordered work

1. Export only still-missing first-party DTO/challenge serializers, quota nested serializers and DPoP serializers; avoid repeating verified source classes.
2. Trace the concrete `gcp0` request executor and the `u4t` → `hpd1`/transport conversation request path from callsites, including stream handoff and remote cancellation.
3. Close the usage/quota mapping and model catalog callsite with source evidence.
4. Update the official-app → DSH gap matrix, keeping product APK substitution separate from the provider adapter.
5. Build mock-only protocol and secure-storage tests. Keep live account tests gated and explicit.
6. Only after static gaps are closed or individually classified as concrete blockers, implement/finish the independent consumer adapter in ordinary DSH chat.
7. Do not package, install, replace, sign or migrate the APK/device without explicit approval and a verified plan.

## Recovery

Read this checkpoint, then `DSH-CHATGPT-ACTIVE-TASK.md`, the canonical integration and multi-model decisions, and the latest append-only ledger entry. Verify current branch HEAD before any further source edit.


## Subsequent work — 2026-12-21

- Evidence Run #30 has been started in `webmany1985-a11y/telefon-kanal`: run `50783685320`, job `156716223050`, workflow commit `9e16989ab2c0265b7984792e87942ac788022196`. At last poll, base APK reconstruction/hash, package manifest/signing metadata extraction, Java 17 and pinned JADX verification all passed; targeted single-class decompilation is IN_PROGRESS; callgraph, redaction and artifact upload are pending. It targets 31 previously unexported/missing classes across first-party challenge DTOs, quota nested serializers, DPoP serializer wrappers, concrete first-party HTTP executor/client types and conversation request/stream callsites. Do not start an overlapping audit.
- DSH CI coverage correction: workflow `.github/workflows/dsh-go-russian-apply.yml` now includes `ChatGptDeviceKeyProofTest` alongside the DPoP key/proof tests. Commit `7d4df643e57813098091fecfcbd5a2ca7c5379dd` has the `[runtime-only]` marker. No associated workflow run was visible at the last poll; therefore the test has not yet been executed by CI. This changes test selection only, not provider implementation.
- No APK package/build/install or device operation was started. No live OpenAI requests or account changes.


## CI #1607 terminal result — 2026-12-21

DSH workflow run `50783763673` / job `156716500521`, source SHA `7d4df643e57813098091fecfcbd5a2ca7c5379dd`, completed SUCCESS.

- All 126 patches applied and Android Kotlin source compilation passed.
- DPoP keystore self-check and proof-builder JVM tests passed, including the newly selected `ChatGptDeviceKeyProofTest`.
- Node 22/24 OAuth/SIWC regressions and provider/runtime regression gates passed. The 48 passing Node tests are from the existing OpenAI subscription/SIWC Responses-adapter regression suite (`openai-subscription.test.mjs` is run alongside `siwc-provider.test.mjs`). They exercise the legacy `openai-siwc` route, which the current owner-approved decision excludes as the Free-account solution. They do not validate the Android ChatGPT consumer endpoint or a separate consumer adapter.
- ARM64 runtime build, upgrade contract and host auth-bridge smoke passed.
- Scope correction: the host smoke used a seeded fake grant and exercised Codex/Anthropic authorization lifecycle and route wiring. Its logs explicitly report `OpenAI channel initialization failed`. It did not validate the ChatGPT consumer authorization path, a real user grant, model entitlement from OpenAI, or live inference. No OpenAI inference request was sent.
- The full subscription UI diagnostic is continue-on-error and reported 36/42. The six failures are legacy `chatgptOfficial`/`openai-siwc` fixture tests (sign-in sheet, previous-registration dialog, detail/override controls, and disabled-plan/revocation); the fixture explicitly defines `_officialProfile.route = 'openai-siwc'`. This route is inactive under the current owner-approved decision. These failures are stale SIWC fixture coverage, not regressions in a live ChatGPT consumer adapter; the active consumer UI still has no end-to-end implementation test.
- APK/release steps 43–55 were skipped. This was runtime-only: no APK artifact/build, signing, install, device operation or account change.
- CI tested source SHA `7d4df...`; current branch HEAD is `ad4bd30cf7a1e3965a46e29e2a2d176222f8aec1`, with later documentation-only commits. No provider implementation source changed.
- Official APK Run #30 `50783685320` remains IN_PROGRESS at targeted decompilation step 7; callgraph, redaction and artifact upload are pending. Do not start an overlapping audit.

### Updated immediate priorities

1. Complete Run #30 and independently verify its artifact, source-index hashes, callgraph and redaction before relying on its findings.
2. Investigate why the runtime smoke logs `OpenAI channel initialization failed`; current Codex smoke success is not evidence that the separate consumer provider is initialized.
3. Resolve the six known OpenAI subscription UI diagnostic failures (36/42) with a pinned host/provider fixture before treating UI integration as complete.
4. Only after first-party protocol details are mapped, complete the independent consumer adapter and mock-only tests. Keep live account/inference, package identity, signing, APK replacement and device actions gated.


## 2026-12-21 — Run #30 independently verified; new protocol facts and remaining targets

- Official APK audit Run #30 in `webmany1985-a11y/telefon-kanal`: run `50783685320`, job `156716223050`, workflow/source SHA `9e16989ab2c0265b7984792e87942ac788022196`, terminal SUCCESS. Artifact `17430828988`, size 8,390,610 bytes, SHA-256 `4009f65ed76610178ca43f8da5f592b28fcd53a43a6013eeadf475910095071d`; downloaded locally and independently matched digest; ZIP integrity passed.
- Original APK SHA-256 expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; DEX inventory is 11 entries. The targeted source index contains 43 auto/fallback Java outputs; all 43 SHA-256 entries independently matched. DEX callgraph exit 0. APK redaction self-test 6/6; 101 text files redacted. Independent conservative scan of 43 Java files: zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals (pattern scan only).
- DEVICE_KEY: `eaz` is an AuthStepData subtype with step type check `DEVICE_KEY`; its helper returns the nested challenge string only when nested challenge fields pass validity checks. The response subtype `axk0` serializer `ywk0` has required fields `publicKey`, `challenge`, `deviceSignature`. The `AuthStepData` serializer `fg8` is polymorphic/write-only in this implementation (deserialize throws UnsupportedOperationException); subtype registration/step transition details remain to be mapped. Nested challenge serializer `baz` and AuthStepData serializer `z9z` were referenced but not exported in Run #30.
- DPoP: `oby0` serializes JWK header fields `typ` (optional; default emitted value is `dpop+jwt`), `alg` (optional; default `ES256`) and required `jwk`. `rby0` serializes proof claims `htm`, `htu`, `iat`, `jti` (required) and `ath` (optional). This clarifies JSON structure, but not exact per-endpoint header attachment or server acceptance.
- Usage: `lle1` is the credits serializer for `nle1`, with required `unlimited` boolean and optional `balance` string. `bne1` is not a quota-limit serializer: it serializes the upsell/banner object `jne1` with `bannerType`, `title`, `description`, `ctas`, optional markdown/new-chat label/resetAt/presentation/modelSlug/dismissalPolicy/requestUrl. `ine1` is the string-valued dismissalPolicy. `zme1` has nullable Double plus two integer fields; its serializer `xme1` was not exported, so field names/semantics and Free remaining/reset mapping remain open.
- Streaming: `com.openai.feature.conversations.impl.conversation.stream.a` recognizes event metadata `resume_sse_endpoint` and `subscribe_ws_topic`; it captures resume/websocket handoff values and throws `StreamHandoffException` when handoff conditions are met. This proves an SSE-to-resume/WebSocket handoff signal exists, not the complete transport protocol, remote cancellation endpoint or terminal-event semantics. `rgc0` is a generic Ktor HttpClient and `rjc0` a generic Ktor request builder; neither alone identifies the concrete OpenAI request executor. Synthetic coroutine/lambda targets must not be mistaken for dedicated endpoint builders.
- Remaining next targets: challenge serializers `baz/caz/z9z`; usage-rate-limit serializer `xme1` and companion `yme1`; credits serializer companion `zoe1`; dismissal-policy serializer `gne1/hne1`; concrete conversation callsite/request/event classes `j5n0`, `kvu`, `pdd0`, `b0x0`, `mwu`, `jwu`, `ciu`. Some names may be reclassified after callsite inspection. Do not repeat Run #30 targets.
- No DSH provider source implementation, live OpenAI request, consumer login, real grant, device operation or APK package/install occurred. The CI and APK audit are static/offline evidence only.
