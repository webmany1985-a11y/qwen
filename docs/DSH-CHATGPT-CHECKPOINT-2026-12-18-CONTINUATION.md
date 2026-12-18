# DSH ChatGPT continuation checkpoint — 2026-12-18

Checkpoint timestamp (UTC): 2026-12-18T20:22:22.531Z

## Goal and scope

Deliver a working ChatGPT consumer integration in DSH, with Free and paid account behavior kept distinct. Do not substitute Codex, SIWC subscription inference, Anonymous route, OpenAI API billing, or WebLogin branch for the consumer route. ChatGPT remains the only active provider.

## Repository baseline

- Repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Parent HEAD immediately before this checkpoint: `673ff55cc6e3763c11162d757fb6f31725b391a5`
- Active patch series: 119 numbered patches; patch 0119 is the secure login prompt prerequisite.
- No active patch 0120 exists. A deferred OAuth/SIWC patch in `dsh-go-russian/deferred/` is not part of the active series and must not be activated as the consumer route.
- The branch's source pipeline applies patches to the pinned DSH Go source. Do not edit the upstream source directly.

## Changes made in this continuation

1. Rechecked branch, HEAD, patch tree, session ledger, ChatGPT progress and current workflow.
2. Inspected `providers/chatgpt/PROGRESS.md`, `DSH-SESSION-LEDGER.md`, consumer design, native-auth addendum and relevant source files.
3. Inspected the existing Host adapter seam and Android lifecycle:
   - `app/assets/engine/auth/index.mjs`
   - `app/assets/engine/auth/bridge.mjs`
   - `app/assets/engine/auth/siwc/provider.mjs`
   - `app/assets/engine/auth/siwc/store.mjs`
   - `app/assets/engine/auth/siwc/oauth.mjs`
   - `app/android/.../runtime/AppAuthGuest.kt`
   - `app/android/.../runtime/RuntimeController.kt`
   - `app/android/.../runtime/SiwcStoreBridge.kt`
4. Verified that the current Host registers Codex/Claude and SIWC only; there is no `openai-chatgpt-consumer` provider. Existing SIWC Responses API, OAuth and plan gating are not the Android consumer protocol.
5. Read the user-uploaded approved roadmap (2026-12-10) and ChatGPT execution plan (2026-12-11). They confirm ChatGPT-only priority and no Codex substitution. They do not specify an original-APK package-substitution mechanism. Later 2026-12-18 native-auth decisions remain the current implementation direction.
6. Rechecked the user-uploaded 2026-12-11 screenshots: the account is shown as Free and the SIWC authorization page explicitly says the required permission is unavailable for that workspace/plan. This confirms the observed SIWC route was rejected for that Free account/session; it does not prove native Android consumer access.
7. Updated `.github/workflows/dsh-go-russian-apply.yml` to execute:
   - `dart pub get`
   - `dart analyze lib/src/subscriptions_api.dart test/subscriptions_api_test.dart`
   - `dart test test/subscriptions_api_test.dart`
   - `flutter test test/providers/subscriptions_test.dart`
   This closes a CI coverage gap: previous successful run 50167389838 did not execute these Dart subscription tests.
8. Workflow commit: `bb06f1e92dec4d95604b4aad660573b05f25623e`.
9. Append-only progress and ledger updates were committed after that workflow commit. See `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md` at current branch HEAD.

## CI state

- Previous run `50167389838` / job `154706129329` / source SHA `c65f8c7cde43d422b4d210a84b946f7d283dab76`: SUCCESS. Applied all 119 patches, Kotlin compilation, Node 22/24 OAuth/SIWC tests, runtime build and host DSH auth smoke passed. APK steps were skipped. Crucially, Dart subscription API and UI tests were not run.
- New run `50379640345` / job `155428442378` / source SHA `bb06f1e92dec4d95604b4aad660573b05f25623e`: IN PROGRESS at checkpoint time. Patch application, resources, Flutter dependency resolution passed; Kotlin compilation was running. The new Dart subscription API and secret-prompt UI tests had not started yet. This is runtime/source CI, not APK packaging or device verification.
- A job-log retrieval attempt briefly returned Azure `BlobNotFound`; subsequent retrieval worked. Current status should be checked through GitHub Actions job steps.
- No APK was built or installed. No phone, account, credentials, region, timezone, VPN or network settings were changed. No live ChatGPT requests were sent.

## Verified native Android source evidence

Evidence artifact:
- Repository: `webmany1985-a11y/telefon-kanal`
- Run: `50306772036` (SUCCESS)
- Artifact: `17231661440`
- ZIP SHA-256: `14b18ab13e5b9897fbed60b802ccc704ea6bba4a01dc74201b97ca77fbc91a0f` (matches GitHub artifact digest)
- 8 targeted Java sources and full callgraph are present.

Source-index validation: 7/8 source hashes match. `vmd.java` differs because a post-index redaction inserted one `<redacted>` placeholder at line 114; its index hash is stale and that line is incomplete. Do not treat the whole class as hash-verified.

Confirmed facts:
- `z68` constructs a redirect URI from the runtime package name.
- `o7j1` is a separate `WebLoginImpl` branch with an `ib8` OAuth dependency; do not treat it as the first-party onboarding route.
- `wg8` registers onboarding serializers for lookup-key auth, about-you, email OTP, contact verification, external URL, social continuation, create/login password, workspace, push auth, MFA, passkey, token exchange/response and error.
- `pf91` is part of onboarding step/state orchestration, but JADX exited 3 and the decompile is partial.
- `qdx` is `AuthenticatedValdiApiService`: it builds `/backend-api` + path, forwards supplied headers/body, and may add `x-openai-use-sheep: 1`. It does not itself mint Sentinel payload or Conduit token.
- `vmd` declares allowed paths `/backend-api/conversation`, `/backend-api/f/conversation`, `/backend-api/sentinel/chat-requirements`, and trusted first-party origins.
- `vmd.l` parses client-side purchase/entitlement cache fields; it does not create or prove server entitlement.
- `vmd.n` hashes JSON fields `account_id`, `device_id`, `parent_message_id`, and optional `conversation_id`; callgraph caller is `com.openai.valdi.integrity.a.run()`. Treat this as a conversation/device-integrity branch, not proof of OAuth DPoP requestHash or of a generation failure.
- JADX auto_exit=3 for `pf91`, `o7j1`, `v771`, `vmd`, `qdx`; those sources are partial.

A later evidence run `50377017667` failed before producing an artifact: Git fetch returned curl 92 HTTP/2 stream cancellation and curl 56 GnuTLS termination; checkout remained incomplete, then the redaction step failed because its script path was absent. No unchanged retry was started.

## Current implementation state

- Patch 0119 adds `LoginStep.secret`, obscures secret prompt input, disables interactive selection and clipboard affordance for secret prompts, clears the controller on prompt transition/disposal, and adds Dart tests.
- This is a UI/API prerequisite only. It does not implement native ChatGPT authentication.
- No separate `openai-chatgpt-consumer` adapter, native first-party auth client, provider-scoped consumer grant store, DPoP keystore bridge, consumer model catalog, Conduit/Sentinel request pipeline or consumer SSE decoder exists in the active patch series.
- Exact `td8` / `axk0` serializer details and the complete first-party token exchange callsite are not yet verified.
- DSH package/app-hash/Play Integrity acceptance by the ChatGPT backend is unknown. Do not reuse OpenAI's Play Integrity project number or spoof OpenAI package/signing identity.
- Exact consumer model-catalog endpoint and nested model DTOs remain unknown.
- The live `POST /backend-api/sentinel/chat-requirements` experiment in an already authenticated Free session has not been approved or performed.

## Next actions

1. Poll run `50379640345` until terminal; verify the new Dart API test and Flutter secret-prompt UI test specifically. Record exact result and SHA.
2. If a test fails, fix the actual cause in the patch/workflow and rerun only after a source change.
3. Continue the native consumer implementation only from verified first-party DTOs/callsites. Keep WebLogin, SIWC, Codex and Anonymous separate.
4. Do not send live requests, use account credentials, build/install APK, or change device/account settings without the required explicit user action.
5. Do not mark ChatGPT complete until real consumer login, model catalog, inference, streaming, cancellation/session and quota attribution are demonstrated.

## Evidence classification

- **Confirmed:** branch and active patch state; workflow change and read-back; prior CI run steps; targeted artifact digest; 7/8 source hashes; facts listed above; SIWC Free-plan denial screenshot.
- **Pending:** run 50379640345 and its new Dart tests.
- **Not implemented:** native consumer provider and its storage/transport/UI integration.
- **Unknown:** backend acceptance of DSH app identity, exact native OAuth serializers/token exchange, consumer model catalog and live generation behavior.
- **Blocked by explicit gate:** live authenticated-session requirements request has not been authorized.
