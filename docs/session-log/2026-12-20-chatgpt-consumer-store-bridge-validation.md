# DSH ChatGPT continuation — Run 26 evidence review and consumer-store bridge gate

Date: 2026-12-20 UTC
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Verified branch HEAD before this log: `6598c414804f7e468749db03a3d202500b86c0f1`
Comparison from `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`: ahead 37, behind 0.
Latest commit `6598c414804f7e468749db03a3d202500b86c0f1` corrects missing added-line markers in patch 0125. This log is append-only and does not alter prior evidence.

## Verified official APK Run 26

Evidence repository: `webmany1985-a11y/telefon-kanal`
Workflow run `50616690504`, job `156185034841`, source SHA `fd6e6380745761dbbdf43f16e57fc6c47da47a0a`.
Artifact `17363289874`, 8,026,575 bytes; SHA-256 `64e96bcdae06efb5d537ad51a9913ae10d90044473ad7deba6a881a5da8b26a3`.

Independent local verification:
- Downloaded ZIP SHA-256 matched the artifact digest; `unzip -t` passed.
- Original APK base hash expected=actual: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files present.
- 52 requested classes emitted. 39 JADX auto-mode exits were 0; 13 auto-mode exits were 3 but each fallback-mode exit was 0.
- 65 source-index entries independently recomputed and matched.
- DEX callgraph exited 0; reported 306,823 nodes and 1,075,859 edges.
- Workflow redaction self-test 6/6; 145 files redacted.
- Independent conservative scan of 139 text/log/Java/DOT files found zero JWT-shaped strings, bearer-token literals or quoted access/refresh/ID-token assignments.

Static findings newly supported by Run 26:
- Native first-party next-step request is a step/method envelope: `td8(rg8 stage, gg8 auth method)`, sent to `POST /api/first_party_authorize/next`. Exact complete request serializer/body mapping remains open.
- Response wrapper `tn8` carries polymorphic `ug8` AuthStepData plus optional `eaz` challenge metadata.
- `eaz` recognizes `DEVICE_KEY`; `daz` contains challengeId, challenge, purpose, issuedAt, expiresAt and signature. This is a signed/expiring challenge, not a static reusable key.
- `gaz` is the client-side Device Key challenge handler and delegates to the P-256/DPoP signing component; `axk0` is an AuthStepData subtype carrying JWK/challenge-related data.
- The default email/OTP path is distinct from Google social-token exchange (`POST /api/accounts/authorize/native` after the SocialTokenExchange stage).
- Conversation integrity uses a four-field request object (accountId, conversationId, deviceId, parentMessageId) and a Play Integrity token; exact send-site forwarding still needs callsite evidence.
- Sentinel is separate: the inspected path attaches `X-Sentinel-Payload` on successful Sentinel data and a failure marker otherwise. No integrity proof was synthesized or bypassed.

## DSH runtime CI Run 1592 — terminal result

Run `50618756904`, job `156191358187`, source SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`: terminal SUCCESS.
- All 124 patches applied; Kotlin compile and DPoP keystore/proof-builder tests passed.
- OAuth bridge/SIWC regressions on Node 22/24, subscription API contract, secret-prompt tests, provider diagnostics, localization, same-session model switching and provider capability tests passed.
- ARM64 runtime build, upgrade contract, Antigravity exclusion, host DSH install and real-runtime AuthBridge smoke passed.
- Dedicated retained-browser retry regression passed.
- The full subscription UI diagnostic is not green: 35 passed / 7 failed. The seven failures are legacy/inactive route fixtures; the step is continue-on-error. They remain visible and are not represented as fixed.
- Artifact `17363194801`, SHA-256 `d8d5bb1f07e4abb49cb928a53e21f97679bb0844849c87f0529e0d46848eecf4`, is an integrated source/runtime artifact, not an APK. APK packaging/signing/device checks were skipped.
- Runtime smoke exercised Codex and Anthropic, not the planned ChatGPT consumer adapter. It does not validate ChatGPT login or inference.

## Current patch 0125 — review status

Current patch path: `dsh-go-russian/patches/0125-chatgpt-consumer-keystore-bridge.patch`, current blob `6649031dba58fbc64b48f3712a7a1b15608ebaf7`. Latest branch commit `6598c414804f7e468749db03a3d202500b86c0f1` restores missing added-line markers in the patch's DPoP-delete/JWK hunk. The current workflow declares 125 patches and includes `chatgpt-consumer-store.test.mjs` in Node 22 and Node 24 regression commands.

The patch currently introduces:
- A separate Android local-socket bridge and AES-256-GCM encrypted grant file under `noBackupFilesDir`, with an AndroidKeyStore key, AtomicFile writes/readback and a same-UID/HMAC handshake.
- Native DPoP proof/JWK/delete operations delegated to the existing AndroidKeyStore P-256 key implementation.
- A Node client that removes the launch secret from `process.env`, authenticates the native peer, saves/loads/clears synthetic grants, and confirms an ambiguous SAVE by one read-back rather than replaying a rotating refresh-token write.
- Node fake-bridge tests for endpoint authentication, save/load/clear, lost SAVE acknowledgement, DPoP operation dispatch and malformed endpoint handling.

Important gaps found by source review:
1. This is a storage/crypto bridge primitive, not a ChatGPT provider. It does not implement first-party login, token exchange, account/plan discovery, model catalog, Sentinel/Conduit, conversation inference, SSE, cancellation, history or quota.
2. `AppAuthGuest.writeChatGptConsumerFiles` returns true only when `provider.mjs` exists. Patch 0125 adds `store.mjs` and its test but no `provider.mjs`; therefore the new bridge is not mounted by this patch alone. No claim of runtime activation is justified.
3. The grant vault currently stores one grant blob at one fixed filename. It does not yet provide multi-account-per-provider storage/selection; account-scoped grant indexing and atomic rotation semantics remain to be designed.
4. The Node tests use a fake bridge. Android LocalServerSocket, peer UID enforcement, AndroidKeyStore AES-GCM, AtomicFile recovery, key invalidation and process lifecycle have not yet been exercised by a dedicated Kotlin/instrumentation test.
5. The workflow run associated with the latest patch correction, `50669383507` (#1597), concluded SKIPPED because its commit did not carry a runtime/test marker. It is not validation of patch 0125.

## Next validation gate

A new runtime-only CI run is triggered by this log commit. Verify against the exact resulting source SHA:
1. All 125 patch applications, including patch 0125.
2. Android Kotlin source compilation.
3. Node 22 and Node 24 consumer-store protocol tests.
4. Full runtime-only workflow result and all test-level diagnostic counts; preserve the seven known UI failures if unchanged.
5. Source artifact identity and terminal job status.

After that, add Android-side bridge/vault tests before depending on this storage layer, then finish the missing native auth DTO/challenge serializer export and the official-app-to-DSH gap matrix. Do not start live login or consumer inference until the protocol is grounded. Do not install an APK or alter device/account/settings as part of this step.

No live OpenAI requests, credentials, device changes, APK packaging/install, or provider inference were performed in this stage.


## Trigger correction

The preceding statement that the log-only commit itself triggers runtime CI was premature. The workflow push path filter excludes `docs/**`; commit `51782fc44c7328143daa275f42327c57b17f467a` therefore produced no run, and the associated `50669383507` result was SKIPPED. It does not validate patch 0125. A separate comment-only change to this workflow (which is included in its own push path filter) is being used to trigger the runtime-only validation.


## Run 27 official APK evidence — independently verified

Evidence repo `webmany1985-a11y/telefon-kanal`, run `50662254071` (#27), job `156327458871`, source SHA `d47ee7741e25aacbea8dc183a6bff07b5747c911`.
Artifact `17382053270`, 7,897,446 bytes, digest `sha256:bab237abbb10b78d55514c4fa63be37f5d8b99aaf605f8223d32b9d66a95daf0`.
- Downloaded artifact SHA matches provider digest; ZIP integrity passes.
- Reconfirmed base APK SHA `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files.
- 42 requested classes yielded 46 Java files (four fallback duplicates). All 46 source-index SHA-256 values independently match; zero mismatches.
- DEX callgraph exit 0; independent DOT parse confirms 306,823 nodes and 1,075,859 edges.
- Job log confirms redaction self-test 6/6 and 107 text files redacted. Independent conservative scan of exported .java/.txt/.log/.dot/.json found zero JWT-shaped values, bearer-token literals or quoted access/refresh/ID-token assignments.
- Run 27 is not the final auth-flow export: its 42-target set contains serializer companion accessors and payload models, but not the request builder trio `gcp0/np/dw/td8` or polymorphic serializer `wg8/tg8`. Those are included in Run 28's expanded 78-target list.

## Run 28 official APK follow-up — active at last poll

Evidence repo run `50667613971` (#28), job `156344186624`, source SHA `ad8adabf7121c543d51060b43ed9171e8e71e3b0`. Steps 1–6 PASS; step 7 targeted decompilation remains IN_PROGRESS; callgraph, redaction and artifact upload are pending. Its 78-target list includes `gcp0`, `np`, `dw`, `td8`, `wg8`, `tg8`, `rg8`, `gg8`, `ki8`, `axk0`, `g150`, `gaz` and the generated subtype serializers. No new artifact is claimed until steps 7–10 finish.

Run 27 source review also confirms the first-party coroutine lambda `jnb0` calls repository `gcp0` with the selected `rg8` stage, `gg8` authentication method and `oy2` signer; its branch constructs `np` and `dw` work and dispatches through the repository's `ytp0` request pipeline. This identifies the call chain, but exact serialized body and response mapping remain pending Run 28 source output.

## Patch 0125 lifecycle review

Read pinned upstream `RuntimeController.kt` at `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` and read back patch 0125. The consumer store is closed on all three observed ownership exits: process `onExit`, stale generation/no-process branch, and startup exception catch. This resolves the initial lifecycle concern; no missing normal-stop close was found. The bridge remains a single encrypted grant file and has no provider module, so it is not yet a multi-account vault or active consumer adapter.

## Runtime-only CI for patch 0125

Commit `28f3fe65c5b98319e392ec4301059f6bda5fbd13` (#1598, run `50670026885`), source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`. Step 5 confirmed all 125 patches apply; resource validation, Flutter setup/dependency resolution, font preparation, Russian L10n, Gradle setup and Maven mirror setup PASS. Android Kotlin source compilation step 18 remains IN_PROGRESS; DPoP tests and Node 22/24 consumer-store tests have not started yet.
- One active-job log retrieval returned Azure BlobNotFound HTTP 404 at `2026-12-20T19:35:14.9690699Z`, RequestId `4fbbed66-e01e-005a-34b9-908106000000`. This is log storage unavailability while compilation is active, not a workflow failure. Do not retry the same log endpoint until the step advances or the job terminates; continue using the job-steps endpoint.
- Earlier docs-only commit `51782fc44c7328143daa275f42327c57b17f467a` did not trigger CI because `docs/**` is absent from workflow push paths. This was corrected by the workflow-comment commit above; run #1597 SKIPPED is not evidence for patch 0125.


## Uploaded project-source precedence check

Read both user-supplied project documents from the current conversation:
- `DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md` (2026-12-10): says five-provider sequence and, in its ChatGPT section, SIWC as active path.
- `DSH-CHATGPT-EXECUTION-PLAN-2026-12-11.md` (2026-12-11): says SIWC/browser OAuth is the active ChatGPT path.

These are historical instructions and are superseded for the current ChatGPT task by the later owner-approved `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` and `DSH-CHATGPT-ACTIVE-TASK.md`. The 2026-12-16 decision explicitly excludes SIWC/DCR/browser OAuth, Anonymous/guest/WebView, Codex and API-key billing as active ChatGPT solutions, and selects read-only official Android app research followed by a distinct consumer provider in ordinary DSH chat. The multi-provider product architecture and provider ordering remain intact; ChatGPT is still the only active provider. No old files were rewritten.

Read the three user-supplied screenshots: they show a ChatGPT Free account view, a historical DSH Go ↔ ChatGPT subscription-consent screen with the plan/permission unavailable message and disabled Continue button, and the public Free/Go/Plus pricing page. These screenshots support only the historical SIWC consent denial and the account's Free-plan view at that time. They do not prove that the separate native first-party consumer route is unavailable, nor do they prove a successful DSH consumer login or generation. No account identifiers from the screenshots are reproduced here.

The 2026-12-20 RUN27-VAULT checkpoint additionally records the owner's explicit product-delivery direction: repackage the original ChatGPT APK with the DSH package ID, not ship a separate package as the final replacement. The exact signing/update/install/data-migration mechanism remains unestablished. This delivery track is separate from the current consumer-provider implementation track; do not infer package/signature/server acceptance or perform device changes.


## Run #1598 compile progression — 2026-12-20

Latest job-steps poll for run `50670026885`, job `156351733661`, source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`: step 18 Android Kotlin source compilation advanced from IN_PROGRESS to **SUCCESS**. Step 19, ChatGPT DPoP keystore self-check and proof-builder JVM tests, is now IN_PROGRESS. Steps 20 onward remain pending. This supersedes the earlier checkpoint's step-18 pending state. No test result for step 19 is inferred; no APK packaging or device test is part of this run.


## Run #1598 DPoP tests and metadata contract PASS — 2026-12-20

Latest job-steps poll: step 19 `Run ChatGPT DPoP keystore self-check and proof builder unit tests` SUCCESS; step 20 Antigravity exact model metadata contract regression SUCCESS; step 21 Node 22 setup IN_PROGRESS. The refreshed job log confirms `:app:testArm64DebugUnitTest --tests ChatGptDpopKeyStoreTest --tests ChatGptDpopProofTest` ended with `BUILD SUCCESSFUL in 2m 2s`. Step 18 Kotlin compile had already completed with `BUILD SUCCESSFUL in 7m 2s`.

Test-scope qualification: read the actual patch test sources. `ChatGptDpopKeyStoreTest` exercises pure JOSE helpers (DER→JOSE conversion, stable opaque aliases, unsigned coordinate formatting and malformed DER rejection); `ChatGptDpopProofTest` exercises proof serialization using test signers. The self-check tests generate ordinary JVM EC keypairs. These are JVM unit tests, not an Android device/AndroidKeyStore hardware test. They do not validate patch 0125's AES-GCM grant vault or LocalSocket bridge. The latter remains compile-only in this run until its Node 22/24 fake-bridge tests execute.


## Run #1598 terminal failure — exact cause isolated and patch corrected

Run 50670026885 / job 156351733661 / source SHA 28f3fe65c5b98319e392ec4301059f6bda5fbd13 is terminal FAILURE at step 23 (Node 22 regression). Steps 5, 18, 19 and 20 passed; Node 22 setup and route-scope verification passed. Step 23 executed 95 tests: 88 passed, 6 failed, 1 skipped. All six failures are the six new consumer-store tests, each with the same exact error:

ERR_MODULE_NOT_FOUND: Cannot find module '/home/runner/work/qwen/qwen/upstream/app/tool/engine_auth/store.mjs' imported from .../app/tool/engine_auth/chatgpt-consumer-store.test.mjs.

Cause: the test helper used import('./store.mjs?test=...'), but the production asset is located at app/assets/engine/auth/chatgpt-consumer/store.mjs, not beside the test under app/tool/engine_auth/. The rest of the 88 passing tests are unchanged existing regressions. Node 24, subscription/UI/runtime tests were skipped due to step 23 failure; no later result is inferred.

Correction committed in 45da042b15d49109ce8cfbb1a322abd8d2e127ae (patch blob 4d54f9284aa6431962d3260a5b3763daf5dd0770): changed the test import to ../../assets/engine/auth/chatgpt-consumer/store.mjs?test=.... Read back the patch and verified the corrected relative path is present exactly once. No test assertions were weakened or skipped.

Rerun #1599 50671184652 was triggered on that corrected source SHA. It is IN_PROGRESS at initial job setup (job 156355362527); poll it through patch application, Node 22/24 consumer-store tests and remaining runtime checks. Run #1598 remains a recorded failed attempt and must not be represented as passing.


## DSH Host integration seam and client UI inspection — 2026-12-20

Read pinned upstream files at ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442:
- app/assets/engine/auth/bridge.mjs and index.mjs: current AuthBridge uses authorization.describe/begin/poll/answer/cancel, but its PROVIDERS, #ensureRoute and #removeRoute assume a llm-pi-ai settings route and a credentials grant record.
- runtime/tests/app-auth-live.py: DSH supports plugin-owned flows through ctx.authorization.registerFlow({key,label,methods,run(session)}); the synthetic fixture uses session.notify, session.prompt and session.commit. It does not perform external OAuth and is not evidence for the OpenAI login flow.
- app/assets/engine/auth/siwc/provider.mjs: confirms direct ctx.llm.registerAdapter([providerId], adapter extends LlmAdapter) and the DSH stream event contract. This file was inspected only for generic Host interface/event mapping; SIWC OAuth, endpoints, credentials and token logic are not to be reused.
- packages/dsh_client/lib/src/subscriptions_api.dart, app/lib/state/subscriptions_state.dart, app/lib/ui/providers/providers_page.dart, subscription_page.dart, subscription_sheet.dart: current client enum recognizes Codex, Anthropic and SIWC. A new consumer ID (candidate openai-chatgpt-consumer) needs enum/label/letter/UI/tests; current subscription page assumes a llm-pi-ai profile. A direct adapter needs explicit AuthBridge handling that skips pi-ai route ensure/remove, uses native vault status/sign-out and does not store tokens in default YAML credentials. Candidate ID is not yet committed.

## Public consumer transport contract reconciled — 2026-12-20

Re-read docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md and the canonical integration decision. Static public-app findings: native API origin https://android.chat.openai.com; OAuth/token host https://auth.openai.com; model discovery GET /backend-api/models?iim=false&supports_model_picker_upgrade_presets=true; parent resolution GET /backend-api/conversation/{id}; requirements POST /backend-api/sentinel/chat-requirements; generation POST /backend-api/f/conversation. The body sends latest user turn plus server conversation/parent IDs, model, primary-assistant mode, stream and timezone offset; not full transcript each turn.

SSE is POST-based with reconnect disabled. Decoder recognizes delta_encoding, delta, message, stream_handoff, message_stream_complete; JSON-patch-like operations are Add/Append/Patch/Remove/Replace/Truncate. Handoff resumes at supplied path plus /resume with conversation/model/offset/stream and x-conduit-token, maximum three handoffs. It extracts text/reasoning/IDs/DIL/entity references but filters tool-role and internal recipient-directed assistant messages; no generic external tool-call events. Local request cancellation is confirmed; remote cancellation and WS/conduit relationship remain open. Attachments require strict signed-upload host allowlist. Sentinel-only fallback may proceed only if no turnstile/proof-of-work/device challenge is returned; otherwise fail explicitly. Bundled native DeviceIntegrity is internal-only and not reusable by DSH. Never fabricate attestation, package identity or sentinel headers. DSH controlled orchestration via shared Host tool registry is a candidate, not native function calling.

## Run #1599 and Run #28 current state — 2026-12-20

- Run #1598 50670026885 is terminal FAILURE only at Node 22 step 23: 95 tests, 88 pass, 6 fail, 1 skipped. All six failures were the wrong relative import path in the new consumer-store tests. Android Kotlin compile step 18 and DPoP tests step 19 passed. The import is corrected in patch blob 4d54f9284aa6431962d3260a5b3763daf5dd0770; local Node 22 tests in mirrored app layout pass 6/6.
- Corrected DSH Run #1599 50671184652 / job 156355362527 / source 45da042b15d49109ce8cfbb1a322abd8d2e127ae: all 125 patches applied SUCCESS, resource validation, Flutter, dependency/font, Russian L10n, Gradle and Maven setup passed; Android Kotlin compile step 18 was IN_PROGRESS at last poll. Later Node 22/24 and runtime results pending.
- Official APK Run #28 50667613971 / job 156344186624 / source ad8adabf7121c543d51060b43ed9171e8e71e3b0: steps 1–6 passed; 78-class decompilation step 7 IN_PROGRESS. One log retrieval failed with Azure BlobNotFound HTTP 404 at 2026-12-20T19:45:23.2403305Z (RequestId 940b15a8-f01e-0056-3bba-90bc02000000). Do not retry that active log endpoint until step 7 advances or job terminates; poll job steps instead.

## Owner-directed separate APK delivery track

The latest checkpoint records the owner's direction to repackage the original ChatGPT APK with the DSH package ID as the final replacement, rather than shipping a separate package as the final product. This is separate from the current consumer-provider implementation. Signing/update/install/data migration and backend acceptance remain unestablished. Use truthful DSH package identity; do not assume same-package update or server acceptance; no package/device action was performed.


## Run #1599 terminal failure — Maven Central 429; repository order corrected

Run 50671184652 / job 156355362527 / source SHA 45da042b15d49109ce8cfbb1a322abd8d2e127ae is terminal FAILURE at step 18 (Android Kotlin compilation). Patch application step 5 passed; resource, Flutter, dependency, fonts, L10n, Gradle and mirror-configuration steps passed. DPoP tests and Node 22/24 did not run because compilation failed.

Exact failure: Gradle could not resolve plugin marker org.gradle.kotlin.kotlin-dsl:org.gradle.kotlin.kotlin-dsl.gradle.plugin:6.4.2. The Google Storage and Aliyun Central mirrors returned Resource missing for that marker; direct Maven Central returned HTTP 429 Too Many Requests on all three compile attempts (first BUILD FAILED in 24s, then 6s, then 6s). This is a dependency-resolution/network-order failure, not a Kotlin source error. The same source compiled successfully in Run #1598 before its later Node test import failure.

External repository verification: Gradle Plugin Portal lists org.gradle.kotlin.kotlin-dsl version 6.4.2 and gives the marker coordinate; MvnRepository identifies the marker as hosted in the Gradle Plugins repository; Gradle documentation explains that plugin DSL resolution uses marker artifacts. References: https://plugins.gradle.org/plugin/org.gradle.kotlin.kotlin-dsl/6.4.2 ; https://mvnrepository.com/artifact/org.gradle.kotlin.kotlin-dsl/org.gradle.kotlin.kotlin-dsl.gradle.plugin/6.4.2 ; https://docs.gradle.org/current/userguide/plugins_intermediate.html .

Correction committed in 4e3e5bb7e4ad764b36b2674101655c5811e35b21: moved gradlePluginPortal() ahead of direct Maven Central in the injected pluginManagement repository order, and moved it first in the fallback Flutter settings pluginManagement block. Central/Google mirrors remain available for normal dependencies. This targets the observed failure: direct Central 429 must not short-circuit lookup of the plugin marker on the Plugin Portal. The workflow path filter includes this workflow file and commit marker [runtime-only]; awaiting run association/queue confirmation.

## Run #1600 — repository-order correction under validation

Run 50671598249 / job 156356676315 / source SHA 4e3e5bb7e4ad764b36b2674101655c5811e35b21. Steps 1–10 PASS; step 11 Flutter dependency resolution PASS; steps 12–13 fonts PASS; step 15 localization generation PASS; steps 16–17 Gradle setup and mirror configuration PASS. Step 18 Android Kotlin compilation is IN_PROGRESS. Step 5 confirmed all 125 patches applied. The job log endpoint returned Azure BlobNotFound HTTP 404 at 19:48:12.962Z while step 18 was active; do not retry until the step advances or job terminates. The repository-order fix is not yet validated until compilation completes.

## Run #1599 Gradle resolution failure and workflow correction — 2026-12-20

Run #1599 (50671184652, job 156355362527, source 45da042b15d49109ce8cfbb1a322abd8d2e127ae) failed at Android Kotlin compile step 18 before source compilation. Gradle could not resolve org.gradle.kotlin.kotlin-dsl:org.gradle.kotlin.kotlin-dsl.gradle.plugin:6.4.2. The log shows Google Storage and Aliyun Central returned Resource missing for the marker POM, while repo.maven.apache.org returned HTTP 429 on all three attempts. The effective plugin repository list printed by Gradle did not include Gradle Plugin Portal, despite the prior init-script intent. This is dependency-resolution/network failure, not a Kotlin source diagnostic.

Public repository metadata was checked: Gradle Kotlin DSL plugin 6.4.2 is published on Gradle Plugin Portal, and the implementation module org.gradle.kotlin:gradle-kotlin-dsl-plugins:6.4.2 is listed in the Gradle Plugins repository. Flutter stable 3.47.7's gradle build applies the kotlin-dsl plugin. Sources: https://plugins.gradle.org/plugin/org.gradle.kotlin.kotlin-dsl/6.4.2 and https://mvnrepository.com/artifact/org.gradle.kotlin/gradle-kotlin-dsl-plugins/6.4.2.

Workflow correction: commit a576901c247d063faa34a83b1193931da19bf001, workflow blob f44b210258317561efe8b82b20b7acd5d1fd2a26. It adds explicit https://plugins.gradle.org/m2, Aliyun public and repo1.maven.org mirrors to pluginManagement, buildscript and Flutter settings. Readback verified the new repositories. Existing transient-network retry remains.

Run #1601 (50671731285, job 156357092556, source a576901c247d063faa34a83b1193931da19bf001) was IN_PROGRESS at checkout step 3 at last poll. It is the validation run for the repository correction. Do not mark the Gradle issue resolved until Kotlin compile and downstream Node 22/24/runtime tests pass.


## Run #15 prior full-Dex artifact re-opened to avoid duplicate targets

Retrieved existing artifact from evidence repo run 49880064056 / source SHA 134e892aaee475087cbefd6c588802ea4fc9181a: artifact 17039468587, 14,812,479 bytes, SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf. ZIP integrity passes. Independently recomputed all 6,247 auth-source-index entries: 6,247/6,247 match, zero mismatches.

Important qualification: the old full-Dex JADX run is not equivalent to targeted debug decompilation. classes.dex through classes9.dex reported exit=3 with thousands of decompiler errors (classes10.dex and classes11.dex exit=0). Some individual files are usable, but several relevant classes contain explicit decompilation damage: gcp0 has JADX ERROR; rg8 enum visitor and ki8 enum patterns are damaged; aqf0 has duplicated/failed type inference blocks; x9e has failed switch restoration. Run #28 already targets gcp0/rg8/ki8 and related auth classes in single-class debug mode. Do not rely on the Run #15 versions for these.

Deduplication for the next targeted APK pass: Run #15 already contains files for soe1, wgf0, kqe1, vi51, aqf0, x9e, gcp0, rg8, gg8, ki8 and g150. However the relevant missing nested quota types bpe1/nle1/jne1/noe1, model-picker types y3u/e3u/d2o0/n3u, and conversation/integrity classes l9c/wt11/txq/whu/uhu/vdi1 are not in the old source export. The current Run #28 target list does not include those usage/model/transport types. After Run #28 finishes (do not change its workflow while active because concurrency cancels the prior run), prepare a non-overlapping Run #29 for only these missing or explicitly damaged classes; include aqf0/x9e and the required quota types for targeted debug decompilation, but do not re-export classes already cleanly covered by Run #26/#27/#28.

Local path /mnt/data/run15 contains the downloaded archive and extracted source; source-index verification was performed independently in the current container session.

## Re-read user-provided project priority documents — 2026-12-20

Read the full uploaded DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md and DSH-CHATGPT-EXECUTION-PLAN-2026-12-11.md from the exact mounted files. The approved roadmap defines the five-provider order and requires plan-by-plan proof of login, credentials, entitlement, models, real inference, streaming, cancellation, session and quota. The execution plan says ChatGPT is the only active provider until a clear result or documented blocker; no parallel Gemini/Qwen Chat/Claude/DeepSeek/Account Runtime Gateway work. The later owner-approved 2026-12-16 ChatGPT integration decision supersedes SIWC, Anonymous/guest and Codex as active ChatGPT solutions and directs official Android consumer-app research followed by a separate DSH consumer adapter. Current work is still ChatGPT, not a new provider family. No Codex quota, SIWC route or Anonymous route is being used as a substitute.

The later owner-directed product-delivery track to repackage the original ChatGPT APK with the DSH package ID is separate from the provider implementation. Signing/update/install/data migration and backend acceptance remain unproven. No package or device changes were made.


## Run #29 target refinement from the verified Run #15 source inventory

Further inspection of Run #15 files shows soe1 is a kotlinx-serializable usage model whose companion serializer is roe1; roe1 is absent from the 6,247-file export. jne1 companion serializer fne1 is also absent. soe1 references missing bpe1, nle1 and jne1; its credits model vi51 references missing sk51 and p3e1. kqe1 is present but its old source contains duplicated-block warnings. noe1 is absent. Thus the later targeted quota pass should include soe1, roe1, bpe1, nle1, jne1, fne1, noe1, vi51, sk51, p3e1, and kqe1 (for debug re-decompile); wgf0/cp21/em51 are already present and have no observed decompilation markers.

Model-picker pass should include aqf0 (old source has duplicated/type-inference warnings), y3u, e3u, d2o0 and n3u (not exported). Include x9e only if its failed switch restoration is needed for the mapped request path; it is damaged in the old source but not yet confirmed essential to the provider.

Conversation/integrity pass remains l9c, wt11, txq, whu, uhu and vdi1 (not exported in Run #15 or Run #28). The already mapped conversation request/SSE/Conduit route must not be re-exported wholesale; only these missing helper/callsite classes are planned. This refined target list is based on actual source-file presence and serializer references, not guesses.

## Live-probe safety gate verified for Run #1600

Read back the exact workflow step conditions in .github/workflows/dsh-go-russian-apply.yml at source SHA 4e3e5bb7e4ad764b36b2674101655c5811e35b21. Anonymous catalogue, generation, Sentinel and MWeb live probes each require a distinct explicit commit-message marker: [chatgpt-anon-live-probe], [chatgpt-anon-generation-probe], [chatgpt-anon-sentinel-probe], [chatgpt-anon-mweb-probe]. Run #1600 commit message is [runtime-only] fix: prioritize Gradle plugin portal before Maven Central and contains none of those markers. Therefore those live probes are gated off for this run; only offline tests/static checks may execute. This preserves the 2026-12-16 decision and the no-live-OpenAI-request checkpoint.


## Independent re-verification of Valdi asset artifact #16 — 2026-12-20

Downloaded artifact 17044819774 from official APK asset audit run 49898494157. Local ZIP SHA-256 matched fb3615017c05c5fe8648a1178b296238bc0ea14a6995dfcf935b0c8fb40ab57d; unzip -t passed. base-verification.txt confirms original APK SHA expected=actual 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. manifest-summary.json SHA-256 f73dddc8c0a3ef827fcfcecb45561b854a150290804d26ed3b8f1e1066662d5e; package com.openai.chatgpt, version 1.2026.342/versionCode 2634224, minSdk 32, targetSdk 37, manifest SHA 018838fc7d5ef06d72e5c64585f57d5f380cab65cc7fdd713c3700c6d77d0bdf. Valdi module string index SHA-256 66f5c918420e4186ade513c9bb65b784e5a6efabf9888e079d18a1e288723d2a; module summary SHA-256 8aa0108b9400d5ec8f0b6508b2d6f05cefe2ec2b58165a8c4435794778270969.

The ZIP contains embedded asset metadata, manifest summary, redacted Valdi module string index and module summary. It does not contain the raw assets/chatgpt_services.valdimodule binary or full source. Therefore no new source-level event decoder details can be claimed from this download; the transport/event findings remain grounded in the already verified DEX/Valdi audit and source records.


## Anonymous adapter exclusion rechecked

Read providers/chatgpt-anon/README.md and its module index. The README explicitly states this is an isolated anonymous Android protocol research adapter, not registered in DSH, not tested against the live endpoint, and missing the loopback bridge/provider registration. It is not the active ChatGPT route. The qwen runtime workflow's anonymous protocol tests are offline tests only; the four live-probe steps require separate commit-message markers, absent from Run #1600. Therefore the anonymous research code remains dormant and no anonymous request is made. Do not delete/rewrite historical research merely because the active route changed; keep it unregistered.


## Run #1601 current poll and active-log limitation — 2026-12-20

Run #1601 (50671731285, job 156357092556, source a576901c247d063faa34a83b1193931da19bf001) passed patch application, resource validation, Flutter setup/dependencies, Noto font preparation, Russian L10n, Gradle setup and mirror configuration. Android Kotlin compile step 18 remained IN_PROGRESS at last poll. A single active job-log retrieval attempt at 2026-12-20T19:52:54.0261310Z returned Azure BlobNotFound HTTP 404, RequestId 735aa31b-401e-001b-10bb-90cc6c000000. Do not retry the same log endpoint unchanged while the job remains active; poll the job-step endpoint until step 18 advances or the job terminates. The explicit Plugin Portal mirror correction is not yet validated.


## Anonymous bridge workflow gating verified — 2026-12-20

Read .github/workflows/dsh-go-russian-apply.yml around steps 796–844. The anonymous bridge protocol/unit tests and Dart analysis run as regression tests, but all four live anonymous probes are individually gated by explicit commit-message markers: [chatgpt-anon-live-probe], [chatgpt-anon-generation-probe], [chatgpt-anon-sentinel-probe], [chatgpt-anon-mweb-probe]. Current Run #1601 commit message contains none of these markers, so the live anonymous probes are skipped. This does not activate or select Anonymous as a provider; the active route remains official ChatGPT consumer integration.


## Run #16 Valdi embedded-module index independently re-opened — additional integrity detail

Retrieved and verified artifact 17044819774 from official APK evidence run 49898494157 / source SHA 134e892aaee475087cbefd6c588802ea4fc9181a. Artifact SHA-256 fb3615017c05c5fe8648a1178b296238bc0ea14a6995dfcf935b0c8fb40ab57d; ZIP test passes; 1,845 entries. Manifest summary matches the audited base APK SHA 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0 and reports package com.openai.chatgpt, version 1.2026.342, versionCode 2634224, minSdk 32, targetSdk 37, manifest SHA-256 018838fc7d5ef06d72e5c64585f57d5f380cab65cc7fdd713c3700c6d77d0bdf.

Independent module-index verification: 119 Valdi modules, 8,197,800 compressed bytes, 46,274,988 decompressed bytes, 477,543 string-index rows. chatgpt_services.valdimodule SHA-256 3e6659e2c1c5285503150e62d781e4501e8510ec3baa640eda08bd88bbc9132a; oai_authentication_session.valdimodule SHA-256 31a0923508c115d1ebad84f321523173fa6a62904f64c9d94541939109e6c995. Conservative scan of the complete string index for JWT-shaped strings, bearer-token literals and quoted access/refresh/ID-token assignments returned zero hits. The first CSV parse attempt hit Python's default field-size limit (131072); rerunning with csv.field_size_limit(20,000,000) succeeded. No artifact content was changed.

Additional static details confirmed from the string index (not live requests):
- The public ChatGPT client uses ChatGPTRequirementsIntegrityProvider by default. It calls getChatRequirements({}); if any of turnstile.required, proofofwork.required or so.required is true, it throws a first-party device-integrity-required error. Otherwise it returns the OpenAI-Sentinel-Chat-Requirements-Token header.
- When the runtime exposes OAIDeviceIntegrity, createChatGPTDeviceIntegrityProvider selects ChatGPTDeviceIntegrityProvider instead. The native service receives accessToken, active account ID, base URL and optional conversation/parent IDs. Its response may supply headerNames/headerValues and bodyPatchJson; the body patch is accepted only when it is a single-key JSON object containing a non-empty app_attest_challenge string. DSH must not synthesize this value or reuse the internal-only service.
- Conversation request errors are mapped distinctly: 401 -> session expired; 403 -> first-party integrity required; 429 -> temporarily rate limited. The integrity header allowlist includes openai-sentinel-* plus oai-android-play-integrity-token-failed, oai-client-type, oai-device-id, oai-echo-logs, oai-package-name, oai-telemetry, user-agent, x-sentinel-dc and x-sentinel-payload; the DSH client must use truthful identity and reject malformed/duplicate/newline-bearing headers.
- Resume request body is {conversation_id, optional model, offset, stream:true}; x-conduit-token is attached to the /resume request only. The initial send body includes action next, primary_assistant conversation mode, history_and_training_disabled false, one latest user message, model, parent_message_id, stream true and timezone_offset_min. The model catalog reads default_model_slug, models[].slug and versions[].intelligence_presets[].model_slug.
- Cancellation in the direct client cancels outstanding preparation/upload/request handles and closes the local SSE stream. No separate remote cancellation endpoint is identified by this Valdi index; remote cancellation remains unproven. The ChatGPTConversationEventDecoder implementation is referenced but not included as source in this artifact.
- No /backend-api/wham/usage or /backend-api/usage endpoint string was found in the 119-module index. This does not prove no usage endpoint exists elsewhere; the DEX quota DTO/caller audit remains authoritative and open.
- OAIBearerAPIService conditionally adds x-openai-use-sheep: 1 when runtime version >=117 and useSheepGateway is enabled; the enabling callsite remains unresolved.

## Run #1600 Kotlin, DPoP, metadata and Node 22 PASS — 2026-12-20

Latest job-steps poll for run 50671598249 / job 156356676315 / source SHA 4e3e5bb7e4ad764b36b2674101655c5811e35b21: step 18 Android Kotlin compilation SUCCESS; step 19 ChatGPT DPoP keystore/proof-builder JVM tests SUCCESS; step 20 Antigravity exact model metadata regression SUCCESS; step 21 Node 22 setup SUCCESS; step 22 route-scope verification SUCCESS; step 23 OAuth/SIWC regression suite SUCCESS. This confirms both the corrected store.mjs test import path and the Gradle Plugin Portal-first ordering in this run. Step 24 Node 24.22.1 setup is IN_PROGRESS; step 25 Node 24 regression is pending. No APK/device/AndroidKeyStore hardware test is part of this run.

Run #1601 / job 156357092556 / source SHA a576901... is a parallel follow-up using the additional repository mirror configuration committed by another project worker; step 18 Kotlin compile remains IN_PROGRESS. It is not a substitute for #1600's completed results and is not yet terminal. Run #28 official APK targeted decompilation remains IN_PROGRESS at step 7.


## User-provided Chrome screenshots reviewed — 2026-12-20

Reviewed the three mounted screenshots dated 2026-12-11:
- 21:17:27 shows the ChatGPT web app loaded in Chrome, a blank new chat, and the account marked Free.
- 21:16:41 shows the DSH Go → ChatGPT consent screen. The selected ChatGPT plan/workspace permission is reported unavailable; Continue is disabled and the UI offers Change plan. This is direct evidence of the SIWC/consent route failing for the selected Free plan/workspace.
- 21:17:04 shows the ChatGPT pricing page with Free available (plus Go/Plus tiers) in the web experience.

These screenshots confirm that ChatGPT web/Free was available at that historical moment and that the SIWC consent route was blocked. They do not prove that the separate official native consumer-app route is unavailable, nor do they prove that DSH consumer login works. The email/account identifier shown in the consent screenshot is intentionally not copied into project records.


## Run #1600 Node 24 and subscription API contract PASS — 2026-12-20

Latest job-steps poll: step 24 Node 24.22.1 setup SUCCESS; step 25 OAuth/SIWC regression suite on runtime Node 24 SUCCESS; step 26 DSH subscription API contract tests SUCCESS. Step 27 full subscription UI suite is IN_PROGRESS (explicitly diagnostic; legacy fixture failures are tracked separately). Steps 28–35 pending. Anonymous live probes remain gated off by the absent commit markers verified earlier. This completes both Node runtime checks for the consumer-store client in Run #1600; no AndroidKeyStore hardware/device test is implied.


## Run #1600 UI and offline anonymous seam regressions progressed — 2026-12-20

Latest job-steps poll: step 27 full subscription UI diagnostic SUCCESS; step 28 retained-browser-attempt-after-Host-failure SUCCESS; step 29 ChatGPT secret-prompt UI regression SUCCESS; step 30 unified provider diagnostics regression SUCCESS; step 31 anonymous DSH session-header seam tests SUCCESS. Step 32 anonymous bridge protocol/integration compile tests IN_PROGRESS; step 33 source analysis pending. Steps 34–37 are live probes and remain gated off by missing commit markers; no live OpenAI requests. Steps 38–49 are pending. This run continues to test legacy/offline code paths only; anonymous provider remains unregistered and excluded from the active route.


## Run #1600 host DSH smoke scope checked — no live OpenAI/Anthropic calls

Read the exact pinned upstream script app/tool/engine_auth/smoke-real-dsh.mjs at ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442 before allowing step 49. It starts a throwaway real DSH web process with isolated HOME/DSH_HOME, calls only its local 127.0.0.1 RPC API, checks appAuth/list, begins existing openai-codex and anthropic attempts only to inspect the returned authorize URLs and local callback listeners, then cancels without opening/fetching those URLs. It seeds a fake unsigned JWT grant with example.invalid email, checks the existing openai-codex route/model catalog, then signs out and verifies grant deletion. The script explicitly states no login is completed and nothing is sent to OpenAI or Anthropic. It is an offline regression of the existing Codex/SIWC bridge, not ChatGPT consumer auth and not a live consumer-provider test. No user device is touched.


## Run #1600 offline anonymous tests passed; all live probes skipped — 2026-12-20

Latest job-steps poll: step 32 anonymous bridge protocol/integration compile tests SUCCESS; step 33 source analysis SUCCESS. Steps 34–37 (anonymous catalogue, generation, Sentinel and MWeb live probes) all SKIPPED as required by absent commit markers. Step 38 Qwen Account OAuth/proxy/AuthBridge tests SKIPPED under runtime-only scope. Step 39 Russian localization regression is IN_PROGRESS; steps 40–49 pending. This confirms no live OpenAI/Anthropic request was made by Run #1600. The anonymous adapter remains unregistered and is not the selected route.

Parallel Run #1601 / job 156357092556 / source SHA a576901... has now passed step 18 Android Kotlin compilation; step 19 DPoP JVM tests are IN_PROGRESS. It is the additional mirror configuration follow-up; no later test result inferred.


## 2026-12-20T19:59:10.123Z — Active-build scope correction: Anonymous route excluded

- **Confirmed mismatch:** the active workflow previously ran `dsh-go-russian/scripts/apply-chatgpt-anon.py` twice. That script copied the Anonymous Dart provider/runtime/UI/tests/live probes into the pinned DSH tree, added the provider card and startup hook, forwarded DSH session IDs through the bridge, and patched runtime compaction policy/revision. The workflow then required those integration markers and ran Anonymous seam/protocol tests plus optional live probes. This contradicted the controlling 2026-12-16 ChatGPT decision, which explicitly excludes Anonymous/guest as an active solution.
- **Corrected:** workflow commit `bf006fee9c43af819ef7a8299bf301f926885fbb` removes the Anonymous research path trigger, duplicate path entry, both installer invocations, old integration source gate, Anonymous tests/live probes, and obsolete `anon-reference-transport-ci` conditions. It adds a negative source gate that fails if Anonymous provider/UI/test/probe files, bridge hooks or runtime compaction policy enter the active DSH build. Readback confirms no installer/test/probe/trigger/marker references remain; the negative gate is present.
- **Documentation corrected:** `dsh-go-russian/chatgpt-anon/README.md` commit `12e7a6b70fb61a69b554afbe85e59a860e9915b5` now labels the directory historical research only and preserves the existing evidence without presenting it as an active provider.
- **Validation:** runtime-only Run #1602 `50672694514`, job `156360159456`, source commit `bf006fee9c43af819ef7a8299bf301f926885fbb`: all 125 patches applied SUCCESS (step 5). The new negative gate is inside that step; step 5 success means it did not detect forbidden Anonymous files/hooks. SIWC guard step 6 was IN_PROGRESS at last poll. New run has no Anonymous test or live-probe steps. Commit marker is `[runtime-only]`; APK packaging is excluded.
- **Superseded in-flight runs:** #1600 `50671598249` and #1601 `50671731285` started before the correction and still use the old workflow. #1600 has Kotlin/DPoP/Node22/Node24/API/UI checks through step 31 SUCCESS, but step 32 is still running the obsolete Anonymous bridge tests; live probes 34–37 are gated off by absent markers. #1601 remains at Kotlin compile step 18 IN_PROGRESS. Do not use either run as proof of the corrected active build. They are runtime-only; no APK/device operation is authorized or performed.
- Official APK evidence Run #28 `50667613971`, job `156344186624`, remains at targeted decompilation step 7 IN_PROGRESS. Do not start overlapping Run #29 until #28 terminates.
- **Failed log retrieval recorded:** fetching Run #1602 job logs at 2026-12-20T19:58:12.5461872Z returned Azure `BlobNotFound` HTTP 404 (RequestId `bbd036bd-001e-0090-33bc-90947a000000`). Do not retry the same log endpoint unchanged while the job is active; use the job-steps endpoint.
- No DSH provider implementation source, Android device, account, installed app, network, region, time, VPN or settings were changed. No live OpenAI request was made.


## 2026-12-20T20:00:01.208Z — CI advancement after Anonymous scope correction

- Corrected-build Run #1602 `50672694514` / job `156360159456` / source `bf006fee9c43af819ef7a8299bf301f926885fbb`: patch application (125 patches plus the negative Anonymous-exclusion gate) SUCCESS; transformed SIWC guard SUCCESS; Qwen-only steps skipped. Kotlin source compilation step 18 is IN_PROGRESS. No Anonymous test/probe steps exist in this run. Runtime-only; APK packaging skipped.
- Pre-correction Run #1601 `50671731285` / job `156357092556`: Android Kotlin compile step 18 SUCCESS; DPoP proof/key self-check JVM unit tests step 19 IN_PROGRESS. It still uses the old workflow that integrates Anonymous; its artifact is not clean active-build evidence. No APK packaging.
- Pre-correction Run #1600 `50671598249` / job `156356676315`: Anonymous offline protocol/bridge tests steps 32–33 SUCCESS; live Anonymous probes 34–37 SKIPPED (no explicit markers). Job has progressed to step 43 Upload integrated source tree. It remains superseded for active-build proof because it includes the old Anonymous transform. No APK packaging.
- Official APK evidence Run #28 `50667613971` / job `156344186624` remains IN_PROGRESS at step 7 targeted class decompilation; Run #29 must wait for its terminal result.
- These CI results validate compilation/test seams only; no live ChatGPT account, plan, model catalog, prompt generation, streaming, cancellation, quota attribution, AndroidKeyStore hardware behavior, or physical-device behavior has been proven.


## 2026-12-20T20:00:35.672Z — Latest CI and official APK audit poll

- Corrected-build Run #1602 `50672694514` / job `156360159456`: steps 1–17 completed successfully, including all 125 patches, the negative Anonymous-exclusion gate, SIWC guard, resource validation, Flutter/L10n and Maven setup. Kotlin source compilation step 18 remains IN_PROGRESS. No Anonymous tests or live probes are present in this run; runtime-only, no APK.
- Pre-correction Run #1601 `50671731285` / job `156357092556`: Android Kotlin compile step 18 SUCCESS; DPoP key/proof JVM unit tests step 19 SUCCESS; model metadata step 20 SUCCESS; Node 22 and 24 OAuth/SIWC regression suites steps 23 and 25 SUCCESS; subscription API step 26 is IN_PROGRESS. It still uses the old Anonymous-integrating workflow and cannot prove the corrected build. DPoP tests use JVM JCA keys, not a physical AndroidKeyStore.
- Pre-correction Run #1600 `50671598249` / job `156356676315`: all offline tests through step 43 source-tree upload SUCCESS, including Anonymous research tests. Anonymous live probes 34–37 were SKIPPED. Runtime download cache step 44 is IN_PROGRESS. This is not active-route proof because the old workflow injected Anonymous; no APK packaging.
- Official APK Run #28 `50667613971` / job `156344186624`: targeted single-class decompilation step 7 SUCCESS; DEX callgraph step 8 IN_PROGRESS; redaction and artifact upload pending. Run #29 remains blocked on this workflow's completion to avoid concurrency cancellation.
- No live ChatGPT account login, model catalog, prompt generation, streaming, cancellation, quota attribution, AndroidKeyStore hardware, or physical-device behavior has been proven.


## 2026-12-20T20:09:32.059Z — Official APK Run #28 verified; native first-party auth flow mapped

### Artifact integrity and evidence
- Evidence repo `webmany1985-a11y/telefon-kanal`, Run #28 `50667613971`, job `156344186624`, source commit `ad8adabf7121c543d51060b43ed9171e8e71e3b0`; terminal conclusion SUCCESS. Artifact `17384379181`, downloaded as `chatgpt-targeted-analysis-run28.zip`; SHA-256 `89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527`; ZIP integrity passed.
- Base APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files. 78 unique targets; 50 JADX auto runs exit 0, 28 exit 3 but each fallback run exit 0 and emitted one Java file. Source index has 106 rows; independently verified 106/106 hashes, zero missing/mismatch. DEX callgraph exit 0. Job log: redaction self-test 6/6 and 227 text files redacted. Independent scan of 106 Java files: zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals.

### Confirmed native login / device-key facts
- `gcp0` is the native first-party authorization next-step client. Its path is `api/first_party_authorize/next`. It builds the request state through `ysq0`, executes through `ytp0`, parses a `ro8` response containing `ug8` step data and optional `qo8` challenge/error data, and decodes `qo8.a` as `eaz`. It returns a `tn8` carrying the next step, OAuth state/nonce data and optional device-key challenge.
- The `gcp0` allowlist includes `LookupKeyAuthentication`, `CombinedStart`, `CreateAccountPassword`, `EmailVerification`, `PhoneNumberVerification`, `AboutYou`, `Workspace` and `PushAuthVerification`. The `rg8` enum also documents login/password, contact/identity verification, MFA, passkey, external URL, social-token exchange, token exchange/response, reset and terminal/error states. These are distinct state types; do not conflate email/OTP with Google/SocialTokenExchange.
- `eaz.a()` accepts only challenge type `DEVICE_KEY`; it requires non-empty challenge ID and signature, `issuedAt < expiresAt`, and a 43-character Base64URL challenge matching `[A-Za-z0-9_-]{43}`. `gaz` rejects an invalid challenge and delegates to `oy2.c`.
- `oy2.c` decodes the lookup-key nonce, requires exactly 32 bytes and canonical unpadded Base64URL re-encoding, constructs a public EC JWK, and delegates signing. The resulting `fxk0` is wrapped into `axk0`, whose fields are JWK (`g150`), original challenge metadata (`daz`) and signature/proof string. `g150` serializes `kty=EC`, `crv=P-256`, `x`, `y`.
- The `baz` serializer shows `daz` fields: `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`. The data class itself was not emitted by Runs 15/24/27/28 and is added to Run #29.
- DPoP is separate from the lookup-key nonce proof. `vk1.L` builds a JWK-bearing header and claims; `qby0` defaults `typ=dpop+jwt`, `alg=ES256`, and carries `jwk`; `tby0` carries `htm`, `htu`, `iat`, `jti`, optional `ath`. `jan1.n` converts ECDSA DER signatures to JOSE raw R||S. `p171` is the signing input wrapper (KeyPair, bytes, context).
- The official lookup-key signing key is generated/loaded through AndroidKeyStore: `gax.d` creates an EC `secp256r1` key with SHA-256; `py2.b` creates if absent and self-checks, while `py2.c` only loads an existing key. `ci8` stores a key-pair alias with user/session metadata and pending-deletion state; `sh8` verifies user ID/session association and deletion state before loading. `bik0` manages the login-signing-key lease and has explicit reauthentication/account-selection constraints. Separately, `gax.c` defines an AES/GCM key requiring user authentication and invalidation on biometric enrollment; its caller/purpose is not yet traced, so do not equate it with the DPoP key or ChatGPT refresh-token store.
- `ysq0` builds an app-bound authorization request with audience, scope, public client ID, package-derived redirect URI, PKCE S256, state, nonce, app version, locale, Android device ID and workspace-selection flag. In its app-specific mode it additionally derives `app_hash` from package name plus signing-certificate data and adds issuer, client capabilities, `screen_hint=login_or_signup` and `hydra_flow=condense`. `gcp0` calls this builder with app-specific mode enabled. DSH package/hash acceptance by the service remains UNKNOWN; do not spoof package/signature identity or infer registration.

### Remaining gaps and Run #29
- Run #28 plus earlier verified artifacts still lack the `daz`, `xwk0`, `wwk0`, `uwk0`, `ey`, `osb0` and `n10` sources. `swk0` indicates `xwk0` carries `type`, `payload` and optional `errors`; `wwk0` is its payload. The `gcp0` constructor references the native-login HTTP client registration/interceptor, while `ey` is the next-step request lambda. These are high-value missing DTO/request/header pieces.
- Run #29 was prepared in evidence repo commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; run `50673756148`, job `156363491176`, started on main. Its 21 unique targets are `daz,xwk0,wwk0,uwk0,ey,osb0,n10,bpe1,nle1,jne1,noe1,y3u,e3u,d2o0,n3u,l9c,wt11,txq,whu,uhu,vdi1`. The 7 auth additions close the lookup-key DTO and HTTP request/interceptor gaps; the remaining 14 cover usage/quota, model picker, conversation transport and integrity. At last poll the run was at target decompilation step 7.
- Still unproven: backend acceptance of DSH package identity/app_hash, successful real login/token exchange, Free entitlement attribution, model catalog, generation, streaming, cancellation, quota/reset behavior, server-side challenge acceptance and physical-device/AndroidKeyStore behavior. No live request or login was performed.


## 2026-12-20T20:10:57.565Z — DSH CI terminal results and corrected-build continuation

- Pre-correction Run #1601 `50671731285`, source `a576901c247d063faa34a83b1193931da19bf001`, job `156357092556`: terminal SUCCESS. Android Kotlin compile, DPoP proof/key JVM tests, metadata contract, Node 22/24 OAuth/SIWC tests, subscription API/UI diagnostics, localization, provider capability, runtime build, upgrade contract and host auth-bridge smoke all completed successfully. Anonymous offline seam/protocol/source-analysis steps also passed; live Anonymous probes 34–37 were SKIPPED. This run still used the old Anonymous-integrating workflow, so it is useful for compile/runtime evidence but not clean active-build proof. Runtime-only; no APK packaging.
- Pre-correction Run #1600 `50671598249`, source `4e3e5bb7e4ad764b36b2674101655c5811e35b21`, job `156356676315`: terminal SUCCESS. Node 22/24 consumer-store regression, Kotlin/DPoP JVM checks, provider tests, runtime build and host smoke passed. It likewise used the old workflow and its source artifact contains the obsolete Anonymous transform; live probes were skipped. Runtime-only; no APK packaging.
- Corrected Run #1602 `50672694514`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`, job `156360159456`: steps 1–17 SUCCESS, including 125 patch application, negative Anonymous-exclusion gate, SIWC guard and setup. Kotlin compile step 18 remains IN_PROGRESS; DPoP, Node22/24, runtime build and host smoke are pending. The corrected workflow has no Anonymous tests/probes. Runtime-only; no APK.
- Official APK Run #29 `50673756148`, source `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`, job `156363491176`: checkout, base APK verification, package/signing metadata setup, Java 17 and pinned JADX 1.5.7 setup SUCCESS; 21-class single-class decompilation step 7 IN_PROGRESS.
- Failed log retrieval: after #1602 advanced from step 6 to step 18, a second `fetch_workflow_job_logs` attempt still returned Azure `BlobNotFound` HTTP 404. The tool result did not expose a request ID for this second attempt. Do not retry the same log endpoint while step 18 remains unchanged; continue using job-step polling and retry only after progress/termination.
- The 2026-12-20 root cause of the general chat freeze remains UNKNOWN. Run #1602 is build/test validation only; no physical-device reproduction, consumer-account login or real ChatGPT generation has occurred.


## 2026-12-20T20:12:59.393Z — Corrected DSH run passes compile and core regression gates

- Corrected Run #1602 `50672694514` / job `156360159456` / source `bf006fee9c43af819ef7a8299bf301f926885fbb` has now passed: step 18 Android Kotlin compilation; step 19 ChatGPT DPoP keystore self-check/proof-builder JVM tests; step 20 exact model metadata; step 22 route-scope verification; steps 23 and 25 Node 22/24 OAuth/SIWC regressions; step 26 subscription API contracts. Steps 1–17 (including the negative Anonymous-exclusion gate) also passed.
- Step 27 full subscription UI suite is IN_PROGRESS and explicitly diagnostic with legacy fixture failures tracked separately. Steps 28–35 remain pending. The corrected run contains no Anonymous test or live-probe steps. Runtime-only; APK packaging excluded.
- Official APK Run #29 `50673756148` / job `156363491176` remains at 21-class targeted decompilation step 7 IN_PROGRESS. No new artifact yet.
- This confirms compilation and the current JVM/Node regression seams only. It does not prove real ChatGPT login, DSH app_hash acceptance, Free entitlement, model catalog, generation, streaming, cancellation, quota, AndroidKeyStore hardware behavior or physical-device behavior.


## 2026-12-20T20:15:52.369Z — Exact caller confirmed for POST /api/accounts/authorize/native

- The earlier checkpoint statement that this endpoint follows `rg8.SocialTokenExchange` is now directly verified in the decompiled caller, not merely inferred from the endpoint allowlist.
- In `com.openai.feature.onboarding.impl.next.repository.a.d(String)`, the code first obtains `rg8.SocialTokenExchange` via `i(...)`, then constructs `new un8(str, (mte1) objI)`. `un8.getMethod()` returns POST and `un8.i()` returns `api/accounts/authorize/native`; the method then passes this request into the common `a.c(...)` path.
- In `a.a(...)`, the `un8` branch acquires the login signing-key lease through `whk0`, builds the request coroutine `kcp0`, and passes it through the common API client. `kcp0` calls `gcp0.a(..., this.p, ...)`; `gcp0` builds the URL from `wn8Var.i()`, so it sends the `un8` path rather than always using only its default `api/first_party_authorize/next` path. Its default path remains `api/first_party_authorize/next` for other next-step states.
- The actual request lambda `ey`, HTTP interceptor `osb0`, and named native-login client registration `n10` remain missing and are included in Run #29. This is why exact headers/body and server acceptance are still open.
- Separate flow warning: `rj60` also triggers `SocialTokenExchange`, but then `vdp0` proceeds through `oauth/token` with `rg8.TokenExchange`. Do not conflate that path with the `un8` native-authorize path.
- A guessed patch path `dsh-go-russian/patches/0123-chatgpt-dpop-keystore.patch` returned GitHub 404; fetching a directory path via `fetch_file` returned UNKNOWN. No source was assumed from either failed lookup; continue with exact known patch paths/artifacts.


## 2026-12-20T19:28:00Z — Run #1602 terminal success; patch 0126 device-key challenge proof added

### Corrected runtime-only build #1602 terminal result

Run 50672694514 / job 156360159456 / source SHA bf006fee9c43af819ef7a8299bf301f926885fbb completed SUCCESS. Steps 1–6 passed, including 125 active patches, the negative Anonymous-exclusion source gate and the SIWC invalid_grant mapping guard. Step 18 Kotlin compile, step 19 DPoP keystore/proof JVM tests, step 20 exact model metadata, step 22 route-scope verification, steps 23 and 25 Node 22/24 OAuth/SIWC regressions, step 26 subscription API contracts, step 27 subscription UI diagnostic, step 28 retained-browser regression, step 29 secret-prompt UI, step 30 unified diagnostics, step 32 Russian localization, step 33 cross-provider same-session model switching, step 34 client-provider capability contract, step 36 integrated source upload, step 37 runtime cache, step 38 ARM64 runtime build, step 39 upgrade-path contract, step 40 Antigravity exclusion, step 41 host DSH install and step 42 host auth-bridge smoke all completed SUCCESS. Steps 7–8, 14, 31, 35 and APK/release steps 43–55 were SKIPPED by runtime-only scope. No APK was packaged or published; no user device was touched. The inspected host smoke script uses fake grants and local 127.0.0.1 calls only; no live OpenAI/Anthropic login or request.

### Run #28 official APK evidence audit

Run 50667613971 / job 156344186624 completed with artifact 17384379181, chatgpt-targeted-analysis-run28.zip, SHA-256 89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527. ZIP integrity test passed; 220 entries. The source index contains 106 source artifacts and all 106 SHA-256 values match the extracted files; 78 target classes were analyzed. Job logs report 227 redacted files and 6/6 redaction self-tests passed. Independent scan found no JWT, Bearer token or literal access/refresh/id-token matches. Call graph: 306,823 nodes, 1,075,859 edges, 6,414 target-edge records. These are static APK artifacts, not runtime or server acceptance evidence.

### Device-key challenge proof mapping and bridge gap closed at primitive level

Official source path: lookup_key_authentication / DEVICE_KEY challenge. The app canonical-decodes a 43-character base64url nonce to 32 bytes, signs those bytes with the per-account AndroidKeyStore P-256 key using SHA256withECDSA, converts DER ECDSA to 64-byte JOSE R||S, then base64url-encodes without padding. Evidence: oy2.c, ly2, p171, jan1.n and jan1.h; the result is paired with the public JWK in fxk0 and placed in the axk0 lookup-key-authentication request DTO. This is not a DPoP JWT.

Added patch 0126-chatgpt-device-key-challenge-proof-bridge.patch (current blob SHA 75376d0ce54f244728c8a26eb6d1cff7dc3f6477) in commit chain 04b3b46 → fa2cb35 → be19ca3 → 4f7c868. It adds native bridge operation DEVICE_KEY_PROOF=8, strict canonical 32-byte challenge decoding, 64-byte JOSE signature encoding, and Node dpop.signDeviceChallenge(accountId, challenge); response contains public JWK plus signature only. Private key material remains in AndroidKeyStore. Node and Kotlin tests were added. This is a local primitive only; the provider does not yet invoke it, and axk0 serializer field mapping (ywk0/zwk0) remains unconfirmed.

### Run #1606 validation and failed attempts

Run 50674813706 / job 156366811018 / source SHA 4f7c8680a5da7aac4a2ff2c61eb604261ac9c99f: patch-application step 5 SUCCESS with all 126 patches; SIWC guard step 6 SUCCESS; localization step 15 SUCCESS; Kotlin compilation step 18 IN_PROGRESS at last poll; DPoP/Node tests pending. Runtime-only; APK packaging excluded. Runs #1603–#1605 were workflow-SKIPPED because their commit messages lacked the required [runtime-only] marker; no test steps ran. The marker was added in commit 4f7c868, triggering #1606. An earlier patch-generation attempt failed at JavaScript parse time due to a duplicate const helperTest declaration; no repository changes resulted, and the corrected generation succeeded. Raw GitHub URL download/open attempts did not produce a local copy; the exact patch was instead read through GitHub file tools. No source was inferred from those failed retrieval attempts.

Official APK Run #29 50673756148 / job 156363491176 remains at its 21-class targeted decompilation step 7 IN_PROGRESS. No new artifact yet. Remaining proof gaps include the exact axk0 serializer keys, DSH package/app_hash acceptance, real login/token exchange, Free entitlement, catalog, generation, streaming, cancellation, quota, hardware-backed AndroidKeyStore behavior and physical-device validation.


## 2026-12-20T20:32:21.668Z — Run #1602 terminal evidence; patch #0126 test/DTO gaps identified

### Run #1602 final result
- Corrected workflow run `50672694514`, job `156360159456`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`: terminal SUCCESS. Kotlin compile, DPoP keystore/proof tests, metadata, route-scope, Node22/24 OAuth/SIWC, subscription API contracts, browser-attempt, secret-prompt, provider diagnostics, localization, same-session model switching and provider capability checks passed. Runtime build completed: ARM64 `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, zero wrong-architecture objects, zero warnings; upgrade-path contract and host auth-bridge smoke passed. APK steps 43–50 were skipped by `[runtime-only]`; no APK packaged.
- Kotlin compile log contained transient Maven Aliyun HTTP 502 failures on earlier attempts; retry logic recovered and the final compile step passed. This was not a runtime-build failure.
- Full subscription UI diagnostic step27 reported 36 passed / 6 failed. The six failures are the official OpenAI UI cases: local Android OpenAI row/shared sheet; three previous-registration actions (cancel/original account/other account); official catalog/no pi-ai overrides; disabled-plan/revocation state. The step is `continue-on-error`, so the overall run can succeed despite these failures.
- Likely test-fixture cause (not yet verified): `providerOverrides` pins a fake local `activeConnectionProvider` but does not pin `activeHostProvider`; `ActiveHostController` asynchronously restores the saved host from SharedPreferences. If a remote host is restored, `readListConnection` rejects the fake local connection and `officialChatGptStatusProvider` hides the OpenAI row. A targeted patch should pin `activeHostProvider` to `HostRef.local` using existing `FixedActiveHost`, then rerun the suite. Do not mark this as root cause until the rerun proves it.

### Patch #0126 — Device-key bridge and verification gap
- Patch `0126-chatgpt-device-key-challenge-proof-bridge.patch` adds bridge operation 8 (`DEVICE_KEY_PROOF`), strict canonical 43-character Base64URL/32-byte challenge validation, JWK and 64-byte JOSE signature encoding, Node-side account/challenge validation, and Node bridge tests. Run #1606 applied all 126 patches; Kotlin compilation and step19 passed; Node22/24 suites passed.
- Important coverage gap: workflow step19 currently runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; it does NOT run the new `ChatGptDeviceKeyProofTest`. Add that class to step19 before claiming its Kotlin unit tests passed.
- The bridge method returns JWK + signature only. Official `axk0` is serializable and contains three fields: `g150` JWK, `daz` challenge metadata, and signature. `axk0.Companion` references missing serializer classes `zwk0/ywk0`. The Node provider must validate the full `eaz` DEVICE_KEY challenge object and combine the unchanged `daz` metadata with the bridge's JWK/signature; exact JSON keys/order are still unknown until `zwk0/ywk0` are decompiled. Add `ywk0` and `zwk0` to a later non-overlapping Run #30 if Run #29 does not cover them.

### Current parallel runs
- Run #1606 `50674813706`, job `156366811018`, source patch #0126: 126 patches applied; Kotlin compile, DPoP tests, metadata, route scope, Node22/24, API and provider regressions passed. ARM64 runtime step38 passed; step39 Android/runtime upgrade contract is IN_PROGRESS; host smoke and runtime-only APK-skip confirmation remain pending.
- Official APK Run #29 `50673756148`, job `156363491176`: 21-class target decompilation step7 remains IN_PROGRESS; no artifact yet.
- Planned next patch #0127 after Run #1606 terminates: pin provider test active host to local via `FixedActiveHost`, and add `ChatGptDeviceKeyProofTest` to workflow step19. Keep the UI suite diagnostic until a clean rerun confirms all tests pass.


## 2026-12-20T20:33:43.899Z — Run #1606 terminal SUCCESS; patch0126 coverage clarified

- Run #1606 `50674813706`, job `156366811018`, source includes patch0126 and 126 active patches: terminal SUCCESS. Step18 Kotlin compile passed; step19 DPoP keystore/proof tests passed; Node22/24, metadata, route-scope, API/provider regressions passed. ARM64 runtime completed at `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, 0 wrong-arch, 0 warnings; runtime upgrade-path contract and host auth-bridge smoke passed. APK steps skipped by `[runtime-only]`.
- Important precision: the test source list contains `ChatGptDeviceKeyProofTest.kt`, but workflow step19 command runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; the new Kotlin device-key test class was NOT executed. Step18 compiles main Kotlin source; Node22/24 bridge tests exercise the Node operation. Add `ChatGptDeviceKeyProofTest` explicitly to step19 in next workflow update.
- Step27 full subscription UI diagnostic again reports 36 passed / 6 failed, same official OpenAI UI cases listed above. The step remains non-blocking; test fixture active-host hypothesis is still unproven.
- Host auth-bridge smoke logs `[dsh-app auth] OpenAI channel initialization failed` but the host smoke tests themselves report zero failures. This is expected with no ChatGPT consumer provider module yet; it is not evidence of a working ChatGPT login/generation path.
- Official APK Run #29 `50673756148` / job `156363491176`: target decompilation and callgraph passed; redaction/validation step9 is IN_PROGRESS. No final artifact yet.
