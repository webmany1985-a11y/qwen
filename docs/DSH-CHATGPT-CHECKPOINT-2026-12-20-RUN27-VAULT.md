# DSH ChatGPT continuation checkpoint — 2026-12-20

## Goal

Implement a genuine ChatGPT consumer integration in the ordinary DSH chat for the user's ChatGPT Free account. Do not substitute Codex, SIWC or the anonymous bridge. Preserve the existing DSH Host tool registry/event contract. The provider must be grounded in official Android ChatGPT static evidence and tested before it is called working.

## Repository and current state

- Main working repository: `webmany1985-a11y/qwen`.
- Branch: `dsh-go-russian-integration`.
- Current branch HEAD at checkpoint creation: `cf6fc13a37cc3d24f19538dbb0590d5ff78c594c`.
- Pinned DSH Go 1.4.1 upstream source: `ccch1mneyyy/dsh-Go`, commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Ordered patch series: 125 patches, `0001`–`0125`.
- Current DSH source/CI validation commit: `28f3fe65c5b98319e392ec4301059f6bda5fbd13` (Run #1598). Documentation commits after that do not alter source patches.
- Last known integrated source artifact before patch 0125: Run #1592 source SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`, artifact `17363194801`, SHA-256 `d8d5bb1f07e4abb49cb928a53e21f97679bb0844849c87f0529e0d46848eecf4`. It is a source/runtime artifact, not an APK.

## Latest CI and evidence

### DSH runtime-only CI

- Run #1598: `50670026885`, source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`.
- Confirmed at last poll: all 125 patches applied SUCCESS; resource validation, Flutter setup/dependencies, Russian L10n, Gradle setup and Maven mirror setup SUCCESS.
- Android Kotlin compile step 18 was IN_PROGRESS at last poll. DPoP tests, Node 22/24 tests, runtime build, upgrade contract and runtime smoke are pending.
- This is runtime-only; APK packaging/signing/publishing is skipped. Do not claim APK validation from this run.
- Previous Run #1592: `50618756904`, source SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`, terminal SUCCESS. It passed 124 patches, Kotlin compile, DPoP tests, OAuth/SIWC tests, API contracts, focused retained-browser regression, diagnostics, localization, model switching, capability tests, ARM64 runtime build and Host auth smoke. Full UI diagnostic: 35 passed / 7 legacy inactive-route failures, continue-on-error. Runtime smoke covered Codex and Anthropic, not the consumer ChatGPT provider.

### Official ChatGPT APK static evidence

- Run #27: `webmany1985-a11y/telefon-kanal`, run `50662254071`, job `156327458871`, source SHA `d47ee7741e25aacbea8dc183a6bff07b5747c911`, terminal SUCCESS.
- Artifact `17382053270`, size 7,897,446 bytes, ZIP SHA-256 `bab237abbb10b78d55514c4fa63be37f5d8b99aaf605f8223d32b9d66a95daf0`.
- Original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; ZIP integrity passed; 11 DEX files.
- 42 unique requested classes produced source; 46 source-index entries verified 46/46. JADX auto exit 3 for `mg8`, `jnb0`, `mte1`, `ik11`; fallback exit 0 for all four.
- Callgraph exit 0. Redaction self-test 6/6; workflow redacted 107 text files; independent scan of 100 text/log/Java/DOT/JSON files found zero JWT-shaped strings, bearer-token literals or quoted access/refresh/id-token assignments.
- `jnb0` dispatches through `gcp0` using the current `rg8` stage and `gg8` auth method; `np`/`dw` are coroutine wrappers. `ik11` is a four-field conversation-integrity DTO. Do not infer field semantics from obfuscated classes without serializers/callsites.
- Run #28: `50667613971`, 78 auth/quota targets, IN_PROGRESS at targeted decompilation step 7 at last poll. Steps 1–6 passed. No artifact yet. Target set includes `gcp0`, `np`, `dw`, `td8`, `rg8`, `gg8`, `ki8`, `axk0`, `g150`, `gaz` and challenge/serializer helpers. Poll it; do not duplicate its target set.

## Patch 0125 — isolated consumer vault bridge

- File: `dsh-go-russian/patches/0125-chatgpt-consumer-keystore-bridge.patch`.
- Blob SHA-1: `6649031dba58fbc64b48f3712a7a1b15608ebaf7`.
- Adds `ChatGptConsumerStoreBridge.kt`, `app/assets/engine/auth/chatgpt-consumer/store.mjs`, and `app/tool/engine_auth/chatgpt-consumer-store.test.mjs`; updates `pubspec.yaml`, `AppAuthGuest.kt`, and `RuntimeController.kt`.
- Separate AndroidKeyStore AES-GCM alias/file, stable host ID, same-UID abstract local socket + HMAC, grant load/save/clear, DPoP public JWK/proof/key-delete operations. It does not share SIWC socket, key alias, file or environment variable.
- The Node client removes the launch secret from `process.env`, validates endpoint/HMAC, bounds messages and zeroizes buffers where possible. If a SAVE acknowledgement is lost, it performs one read-back rather than replaying a potentially rotating refresh token.
- Startup is gated on `chatgpt-consumer/provider.mjs`. That provider file does not exist yet, so the bridge is intentionally dormant. Patch 0125 alone does not provide ChatGPT login or a working consumer adapter.
- Local checks: Node 22 protocol tests 6/6 PASS; Kotlin syntax compile with Android stubs PASS; patch apply-check against minimal exact-context fixtures PASS. These do not replace Android Gradle compile, real AndroidKeyStore tests, APK packaging or device testing.
- Workflow and README were updated to 125 patches; workflow adds the Node test to Node 22 and 24 and checks the asset in release APK packaging.

## Confirmed architecture distinctions

- Default email/OTP path is separate from Google social-token exchange. `POST /api/accounts/authorize/native` is used only after `rg8.SocialTokenExchange`; do not treat it as default password/OTP.
- `POST /api/first_party_authorize/next` advances the `rg8/gg8` first-party step machine.
- `tn8` carries polymorphic `ug8` auth-step state and optional `eaz` challenge metadata. `DEVICE_KEY` challenge handling uses P-256/DPoP; no bypass or fabricated proof.
- Patches 0122–0124 provide DPoP key/JWK/proof primitives; production callsite, exact htm/htu/iat/jti/ath rules and first-party request serializer remain open.
- SIWC Free consent denial is not proof that the independent native consumer route is unavailable. Conversely, Free entitlement for this route is not yet verified.
- Consumer model catalogue, quota/plan mapping, conversation send body, SSE/stream events, tool-call event map, cancellation and retry behavior remain open.
- The reported general DSH chat freeze root cause remains UNKNOWN. Run #1592 did not exercise the consumer ChatGPT provider, and there is no physical-device reproduction yet.

## Documentation updated

- `DSH-SESSION-LEDGER.md` — append-only entry for Run #27, patch 0125 and Run #1598 pending state.
- `DSH-CHATGPT-ACTIVE-TASK.md` — current task/status and immediate next steps.
- `providers/chatgpt/PROGRESS.md` — evidence and implementation status.
- `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md` — gap statuses.
- `docs/DSH-CHATGPT-CONSUMER-IMPLEMENTATION-DESIGN-2026-12-17.md` — correction that DPoP proof builder and isolated vault bridge now exist, while provider remains absent.
- Detailed patch review: `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`.

## Next actions

1. Poll Run #1598 to terminal completion. If Kotlin compile or new Node 22/24 tests fail, inspect exact logs, fix only the proven defect and rerun against the new HEAD.
2. Poll Run #28 to completion; download and verify artifact digest, original APK hash, 11 DEX, source-index hashes, redaction and callgraph.
3. Inspect Run #28 serializers/callsites to close `gcp0` request envelope, response step mapping, challenge handling and the distinction between email/OTP and social-token exchange.
4. Update the gap matrix and implementation design with verified field-level evidence.
5. Implement `chatgpt-consumer/provider.mjs` as a separate consumer adapter only after the request/response, token/refresh, challenge, entitlement, model catalogue and conversation transport contracts are sufficiently grounded. Then activate and test the gated native vault bridge.
6. Do not install APK, change account/device/network/region/time/VPN settings, or perform live login without an explicit user instruction. No device/account changes were made in this stage.

## First message for a new continuation chat

“Продолжай DSH по checkpoint `DSH-CHATGPT-CHECKPOINT-2026-12-20-RUN27-VAULT.md`. Сначала проверь текущий HEAD и статус Run #1598 в qwen, затем Run #28 в telefon-kanal. Не повторяй уже подтверждённые исследования. Продолжай с точных логов/артефактов и закрытия first-party auth serializers; после этого реализуй отдельный consumer provider, не Codex и не SIWC.”


## CI correction after checkpoint creation

- Run #1598 `50670026885` failed only at Node 22 step 23 because the new test's relative import path was wrong. Kotlin compile and DPoP tests passed; 88 tests passed and the six new tests failed with module-not-found. Node 24 and later steps were skipped.
- Corrected import: `../../assets/engine/auth/chatgpt-consumer/store.mjs`. Local Node 22 tests in mirrored app layout: 6/6 PASS. Corrected patch blob SHA `4d54f9284aa6431962d3260a5b3763daf5dd0770`.
- Run #1599 `50671184652`, commit `45da042b15d49109ce8cfbb1a322abd8d2e127ae`: all 125 patches applied and resource validation passed; Flutter setup was IN_PROGRESS at last poll. Poll to terminal status before declaring patch 0125 CI-validated.


## Additional canonical public-APK transport and product-delivery context

The current canonical decision `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` records these previously verified public-app findings; retain them when implementing the provider:

- Native ChatGPT API base: `https://android.chat.openai.com`; OAuth/token host: `https://auth.openai.com`. Do not substitute `chatgpt.com` Codex/web endpoints.
- Native consumer routes include `GET /backend-api/models`, `POST /backend-api/sentinel/chat-requirements`, `POST /backend-api/f/conversation`, and parent resolution `GET /backend-api/conversation/{id}`.
- Generation uses SSE with reconnect disabled; `stream_handoff` resumes at the supplied path plus `/resume` using conversation ID, model, offset, stream flag and conduit token, with at most three handoffs. The decoder applies JSON-patch-like deltas and filters tool-role/internal recipient-directed assistant messages; it does not expose generic external tool-call events. DSH-controlled orchestration through the shared Host tool registry is the owner-approved candidate, not native function calling. Validate tool names/schemas/permissions and preserve canonical history/provenance.
- The public app sends its configured `User-Agent` and `OAI-Package-Name`; DSH must identify its own package truthfully. Never fabricate `X-Sentinel-Payload` or `oai-android-play-integrity-token-failed` markers.
- The bundled native DeviceIntegrity implementation is internal-only (package `com.openai.chatgpt.internal`, official debug signature); it is not a DSH implementation target. Public-package runtime integrity availability remains unproven. Do not copy internal package identity, signing identity or attestation.
- The separate owner-directed product-delivery track is to repackage the original ChatGPT APK with the DSH package ID as the final replacement, not ship a separate package as the final product. Signing/update/install/data migration are not established. This is distinct from the current consumer-provider implementation; no package/device action has been performed. Use the DSH package identity truthfully and do not assume server acceptance.

## DSH Host integration seam discovered after initial checkpoint

Pinned upstream supports `ctx.authorization.registerFlow({key,label,methods,run(session)})` and direct adapters via `ctx.llm.registerAdapter([providerId], adapter extends LlmAdapter)`. The generic DSH stream contract and event mapping are known from the existing SIWC adapter, inspected only as a Host interface reference. Current AuthBridge route management assumes `llm-pi-ai` settings and credentials records; a direct consumer adapter needs explicit direct-adapter handling and a distinct client Subscription enum/UI. A candidate wire ID is `openai-chatgpt-consumer`; not yet committed. Keep access/refresh tokens only in the native vault, not default YAML credentials.

## Corrected CI status

Run #1598 failed at Node 22 step 23 due the six new test imports pointing beside the test file. Kotlin compile and DPoP tests passed; 88 tests passed and 6 failed with module-not-found. Corrected import is `../../assets/engine/auth/chatgpt-consumer/store.mjs`; local Node 22 tests in mirrored app layout pass 6/6. Corrected patch blob SHA `4d54f9284aa6431962d3260a5b3763daf5dd0770`. Run #1599 `50671184652`, commit `45da042b15d49109ce8cfbb1a322abd8d2e127ae`, has applied all 125 patches and passed resource validation; Flutter setup was in progress at last poll. Poll it to terminal completion.


## Build infrastructure correction after Run #1599

Run #1599 50671184652 failed at Kotlin compile step 18 before source compilation: Gradle Kotlin DSL marker 6.4.2 was not found on Google Storage/Aliyun Central and repo.maven.apache.org returned HTTP 429. The effective repository list omitted Gradle Plugin Portal. The workflow now explicitly adds https://plugins.gradle.org/m2, Aliyun public and repo1.maven.org to pluginManagement/buildscript/Flutter settings. Workflow commit a576901c247d063faa34a83b1193931da19bf001, blob f44b210258317561efe8b82b20b7acd5d1fd2a26. Run #1601 50671731285 is validating this change; at last poll it was at checkout step 3. Wait for Kotlin compile and Node 22/24 tests before marking resolved.


## Source precedence and active project scope

The user-provided 2026-12-10 approved provider roadmap sets the overall five-family order (ChatGPT → Gemini → Qwen Chat → Claude → DeepSeek → shared Account Runtime Gateway) and requires plan-by-plan evidence for login, credentials, entitlement, models, real inference, streaming, cancellation, sessions and quota. The 2026-12-11 ChatGPT execution plan says ChatGPT is the only active provider until a clear result or documented blocker; do not start the other provider families in parallel. The 2026-12-16 owner-approved ChatGPT integration decision supersedes historical SIWC, Anonymous/guest and Codex routes as active solutions and selects official Android consumer-app research followed by a separate DSH consumer adapter. This work remains the ChatGPT task, not a switch to another provider. Do not use Codex, SIWC, Anonymous, API-key billing or another provider as a substitute.

The separate owner-directed product-delivery track is recorded in the ledger: repackage the original ChatGPT APK with DSH package ID as the final replacement. This does not change the current provider implementation priority. The exact signing/update/install/data-migration mechanism and server acceptance are still unproven; no package or device changes have been performed.


## Run #1601 poll update

Run #1601 50671731285 / job 156357092556 passed all steps through Gradle mirror configuration; Kotlin compile step 18 remains IN_PROGRESS. Active job log retrieval at 2026-12-20T19:52:54Z returned Azure BlobNotFound 404, RequestId 735aa31b-401e-001b-10bb-90cc6c000000. Do not retry the same log endpoint until the step advances or job terminates. The explicit Plugin Portal correction is not yet verified.


## Current repository pointer at this checkpoint update

At the time of this update, qwen branch dsh-go-russian-integration HEAD was c2e13a1960e6b56e49be184a83723f87b9587228 (documentation-only ledger append after the source/CI commits). The source validation target for Run #1601 remains a576901c247d063faa34a83b1193931da19bf001. Latest known statuses: Run #1601 50671731285 Kotlin compile step 18 IN_PROGRESS; Run #28 50667613971 targeted decompilation step 7 IN_PROGRESS. No final artifacts for either run yet.


## Historical Free-plan and SIWC screenshot evidence

The three user-provided Chrome screenshots from 2026-12-11 were rechecked. They show ChatGPT web loaded with the account marked Free; a separate DSH Go → ChatGPT consent screen states the selected plan/workspace permission is unavailable and disables Continue; the web pricing page lists Free as available. This supports that the SIWC/consent route was blocked for that selected Free plan/workspace, but it does not prove the independent native Android consumer route is unavailable or that DSH consumer login works. The account email shown in the screenshot is intentionally not recorded.


## Run #1600 corrected-patch regression progress

Run #1600 50671598249 / job 156356676315 / source commit 4e3e5bb7e4ad764b36b2674101655c5811e35b21 includes the corrected patch 0125 test import and the first Gradle Plugin Portal ordering change. Confirmed step results: all 125 patches applied; resource/Flutter/L10n/Gradle setup passed; Kotlin compile step 18 SUCCESS (the log reports the compile task UP-TO-DATE in this run; Run #1598 had the actual Kotlin compile pass); DPoP step 19 SUCCESS; exact model metadata step 20 SUCCESS; Node 22 setup, route-scope check and Node 22 regression step 23 SUCCESS; Node 24 setup and regression step 25 SUCCESS; DSH subscription API contract step 26 SUCCESS; retained-browser step 28 SUCCESS; secret-prompt UI step 29 SUCCESS; diagnostics step 30 SUCCESS. Both Node 22 and 24 suites now validate the corrected consumer-store import.

Step 27 full subscription UI suite is marked SUCCESS, but the workflow declares continue-on-error; its test-level summary has not been independently recovered, so do not claim all UI assertions passed until the job log/result is verified. Step 31 anonymous session-header seam tests were IN_PROGRESS at last poll; live anonymous probes remain gated off by commit markers. Runtime build and smoke remain pending. This run is runtime-only and does not build an APK or test a physical device.


## Run #1600 latest continuation

Run #1600 50671598249 / job 156356676315 has now passed steps 31–33 (anonymous session-header seam, bridge protocol/integration compile, and source analysis); all four live anonymous probes at steps 34–37 were SKIPPED by their explicit commit-marker gates. Qwen-specific tests at steps 38 and 42 were SKIPPED because the feature flag is off. Russian localization, same-session model switching and DSH provider capability contract steps 39–41 passed. Step 43 integrated source-tree upload is IN_PROGRESS; runtime build and Host smoke remain pending. Step 27 full subscription UI test conclusion is SUCCESS but has continue-on-error; test-level assertion summary remains unverified. Run #1600 is runtime-only and does not package or publish an APK.
