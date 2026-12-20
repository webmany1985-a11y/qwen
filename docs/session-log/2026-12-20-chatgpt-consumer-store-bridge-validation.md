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
