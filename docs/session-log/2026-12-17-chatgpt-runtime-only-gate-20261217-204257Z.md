# DSH ChatGPT runtime-only delivery gate audit — 2026-12-17T20:42:57Z

## Repository state
- qwen branch: `dsh-go-russian-integration`; HEAD at start of this check: `c151f61d28e78bda5b3434bc5992b624945c7a72`.
- Compare from `b8ce7d933bc1609e74fa387554a0422dfa275f8b`: 26 ahead, 0 behind. Changed paths are documentation only; no DSH source/provider patch was introduced.
- Current apply workflow blob SHA: `8b51c235c46663e32d6ace0f1bf8327bcc6c2f50`; 1,247 lines.

## Runtime-only marker — exact observed behavior
- `[runtime-only]` is a valid push trigger in `.github/workflows/dsh-go-russian-apply.yml`.
- It does not skip patch application, Flutter/Node regression tests, ARM64 Android runtime build, or host-architecture DSH install/auth smoke.
- It does skip pinned Android NDK setup, release signing, Gradle/APK build, APK hash/packaged-asset checks, APK artifact upload and release publication.
- Regression steps in the workflow include OAuth bridge/SIWC tests, runtime Node bridge tests, usage tests, unified provider diagnostics, Anonymous session-header/protocol/runtime tests, localization/subscription/model-switching tests, and the provider-neutral capability contract test. The qwen-specific subscription tests are conditional.
- The separate Android runtime engine-upgrade regression task is gated off for `[runtime-only]`. This marker therefore validates patched source/runtime/auth-smoke but does not validate the Android APK or device installation.
- Before a future patch 0119 run, add dedicated ChatGPT consumer unit/mock tests and native bridge tests; existing SIWC tests are not consumer protocol tests, and existing Anonymous tests do not establish Free-account behavior.

## Legacy overlay distinction
- The workflow's two invocations of `apply-chatgpt-anon.py` are followed by dedicated Anonymous tests and analysis. The second application is an idempotence check, not a second distinct provider implementation.
- This remains a legacy build overlay; it is not the selected genuine consumer Free route. Keep its tests/route isolated and never report them as ChatGPT consumer acceptance.

## Evidence run #26
- Last poll still shows `50148131423` / job `154638197361` in progress at step 6; steps 1–5 passed; no artifacts yet. Do not duplicate the run.
- Workflow is `.github/workflows/chatgpt-dpop-key-lifecycle-audit.yml` at commit `7bb00a7e97fbf1377792103e5c2e4b8080098b9f`, 31 default target classes. The other `chatgpt-apk-targeted-analysis.yml` is a separate workflow and is not the active run.

## Next
1. Continue polling run #26; independently verify its artifact before using class findings.
2. Keep closing protocol gaps from source evidence, especially missing auth DTO/challenge transitions, conversation sentinel/body/SSE, usage serializers/Free attribution, and model picker service.
3. When implementation is justified, add patch 0119+, update patch bounds/README, add consumer-specific mock and native tests, then run `[runtime-only]`. Do not claim APK validation from that gate.
4. Real account acceptance requires a separately authorized user-driven login/runtime test after source and security boundaries are closed.
