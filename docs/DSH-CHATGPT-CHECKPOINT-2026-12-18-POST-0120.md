# DSH ChatGPT checkpoint — post patch 0120 — 2026-12-18

Checkpoint UTC: 2026-12-18T20:36:32.823Z

## Repository

- Repo: webmany1985-a11y/qwen
- Branch: dsh-go-russian-integration
- Parent HEAD before this checkpoint: a4d96a41e2fd4dea078ab6563ed332ad58aff495
- Active patch series: 120 patches, 0001–0120.
- Patch 0119: opt-in secret prompt metadata, password masking, disabled interactive selection/clipboard for secret input, controller clearing.
- Patch 0120: restores the existing CJK/localized-only helperText filter so ordinary English flow messages are not surfaced verbatim.
- Active patch 0120 path: dsh-go-russian/patches/0120-restore-localized-prompt-helper.patch.
- Patch commit: ffcde6f80d859843d6232e551564f8066cb972be; patch blob: 413355e8500950b159c493a2e00de7801850f1ae.
- Workflow count updated to 120 in commit 6c3271f4970a38e05e60556c2b81eb8a520d3bb9; README updated in 0de4a163d7eb99afd9a70832c3755cbefc9426b7.

## What changed in this continuation

1. Rechecked repo/branch/HEAD, active patch tree, session ledger, ChatGPT progress, provider adapter seam and Android lifecycle.
2. Verified the previous successful CI 50167389838 did not run Dart subscription API/UI tests.
3. Added CI steps for dart analyze, dart test test/subscriptions_api_test.dart, full subscriptions UI diagnostics, and two blocking targeted UI tests (secret prompt and ordinary paste/localization).
4. First expanded test run 50379640345 / SHA bb06f1e92dec4d95604b4aad660573b05f25623e:
   - Kotlin compile PASS.
   - Node 24 OAuth/SIWC tests PASS.
   - Dart analyze + dsh_client API tests PASS.
   - Full subscriptions_test.dart: 32 passed / 9 failed.
   - New secret prompt masking/clipboard test PASS.
   - Ordinary paste test exposed a real regression in patch 0119: English helper text was shown verbatim.
5. Added patch 0120 to restore _cjk.hasMatch(widget.helper ?? '') for helper text, preserving secret input behavior.
6. First patch 0120 attempt run 50382315250 failed at app/lib/ui/providers/subscription_sheet.dart:535 due incorrect hunk offset. This failure is retained in history.
7. Corrected patch hunk to line 536 with surrounding hint/helper context. Apply run 50382429358 confirms all 120 patches apply successfully.
8. Updated the workflow so the full subscriptions UI suite is diagnostic/non-blocking while the two targeted prompt tests are blocking.

## Current CI

- Run: 50382429358
- Job: 155438503126
- Source SHA: ffcde6f80d859843d6232e551564f8066cb972be
- Confirmed PASS: checkout, restore patches 0001–0009, apply all 120 patches, ARB/Android XML validation, Flutter setup/dependency resolution/fonts/L10n.
- In progress at checkpoint: Compile Android Kotlin sources (no APK packaging).
- Pending: Node 22/24 OAuth/SIWC tests, Dart subscription API tests, full UI diagnostic, targeted secret/paste UI tests, Qwen subscription model test, runtime build/smoke tests.
- This is runtime/source CI only. No APK packaging or device test is requested by the [runtime-only] marker.
- Job log retrieval twice returned Azure BlobNotFound (RequestIds adb6b4ed-401e-0033-1c2e-8fafc9000000, 7c828ad8-f01e-0027-242f-8f6239000000). Use the job-steps endpoint until the run completes; do not retry log retrieval while compile is active.

## Full UI suite failures from run 50379640345

Nine failures were observed; only one is confirmed as a product regression and is addressed by patch 0120. The remaining eight are not yet fixed:
- Six SIWC/OpenAI UI tests have label/fixture mismatches. Patch 0100 changed the official label to ChatGPT plan; some tests still search for 登录 ChatGPT. The test harness also does not currently model the live read-list connection required by official subscription status. Exact test updates still need verification.
- One provider-row test collects all ListPageRow widgets, including the NewChatDefaultsCard row; its selector/fixture needs scoping.
- One retry/cancel test expects cancel:att-2; this conflicts with patch 0099's keep-attempt-on-close behavior. The test expectation needs reconciliation with the intended browser-owned session lifecycle.
- The full suite is diagnostic and marked continue-on-error. The blocking targeted prompt tests are run separately so unrelated fixture mismatches do not hide the secret prompt regression result.

## Native ChatGPT evidence

- User screenshots (2026-12-11) show a ChatGPT Free account and the SIWC OAuth page rejecting the observed workspace/plan with “required permission unavailable”. This proves that specific SIWC route was rejected for that Free session; it does not prove native Android consumer access.
- User-uploaded roadmap (2026-12-10) and execution plan (2026-12-11) confirm ChatGPT-only priority and no Codex substitution. They do not describe an original-APK package-substitution mechanism. Later 2026-12-18 native Android auth decisions remain current.
- Targeted JADX artifact from telefon-kanal run 50306772036, artifact 17231661440, ZIP SHA-256 14b18ab13e5b9897fbed60b802ccc704ea6bba4a01dc74201b97ca77fbc91a0f. Seven of eight source hashes match index; vmd.java has one post-index <redacted> insertion at line 114 and a stale index hash.
- Confirmed: wg8 onboarding serializer registry; pf91 partial onboarding state orchestration; o7j1 is separate WebLoginImpl; z68 builds package-derived redirect URI; qdx forwards /backend-api path/headers/body; vmd declares conversation/Sentinel allowed paths and trusted origins; vmd.n hashes account_id/device_id/parent_message_id/optional conversation_id in a conversation/device-integrity branch.
- The failed evidence run 50377017667 had Git fetch RPC failures (curl 92, then curl 56) and incomplete checkout; no artifact was produced.

## Current product implementation state

- No openai-chatgpt-consumer provider is implemented in the active patch series.
- No native first-party auth client, provider-scoped consumer grant storage, DPoP keystore bridge, consumer model catalog, Sentinel/Conduit request pipeline or native consumer SSE decoder exists yet.
- Exact first-party serializer/callsite details and backend acceptance of DSH package/app-hash/Play Integrity identity remain unknown.
- The live POST /backend-api/sentinel/chat-requirements experiment in an authenticated Free session has not been approved or performed.
- No live ChatGPT requests, credentials, device changes, APK install or account/settings changes occurred.

## Next steps

1. Poll run 50382429358 until terminal and verify the two blocking targeted prompt tests specifically.
2. If the ordinary paste test passes, record patch 0120 as verified. Keep the eight legacy UI test mismatches open and fix their fixtures/expectations in a separate patch after confirming intended semantics.
3. Continue the actual native ChatGPT consumer provider implementation from verified first-party DTOs/callsites; do not substitute WebLogin, SIWC, Codex or Anonymous.
4. Do not send live requests or touch the phone/account without the required explicit user action.
5. Do not claim completion until consumer login, model catalog, inference, streaming, cancellation/session and quota behavior are demonstrated.

## Status

- Confirmed: patch 0120 applies; 120 active patches apply in order; secret prompt test passed in prior run; API contract tests passed in prior run.
- Pending: run 50382429358 and targeted UI tests.
- Not implemented: native ChatGPT consumer provider.
- Unknown: server acceptance of DSH identity and exact native auth/token exchange/model catalog behavior.
