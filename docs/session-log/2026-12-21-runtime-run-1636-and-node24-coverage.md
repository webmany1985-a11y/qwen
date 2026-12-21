# 2026-12-21 — Runtime-only Run #1636 completed; Node 24 coverage corrected

## Run #1636 result

- Run ID: 50894284955; job ID: 157098189512.
- Source commit: b697c0a8685ba44decf61d8756629f3d5d5a02a6.
- Final job conclusion: **success**.
- All 132 active patches applied successfully; Android Kotlin source compilation passed; DPoP, SIWC/OAuth, subscription API/UI, browser-attempt, secret-prompt UI, provider diagnostics, localization, same-session model switching, provider capability contract, ARM64 runtime build/upgrade checks and real DSH runtime auth-bridge smoke all passed.
- Node 22 OAuth/bridge regression passed and included chatgpt-consumer-transport.test.mjs.
- APK packaging, signing, APK verification, upload and release steps were skipped as expected for [runtime-only]. No APK was built or installed.
- Audit correction: the Node 24 regression command did **not** include chatgpt-consumer-transport.test.mjs, despite the previous progress note saying it was wired for both Node versions. The omission was found by reading the committed workflow.

## Correction committed

- Updated .github/workflows/dsh-go-russian-apply.yml to add tool/engine_auth/chatgpt-consumer-transport.test.mjs to the Node 24.22.1 regression command.
- Commit: 2b44022a82744e04dc7e67dc1e6171d9010dc38d.
- New runtime-only Run #1637: 50899053925, job 157114501580.
- Run #1637 has passed patch application for all 132 patches. At the time of this log, Flutter setup was running; Kotlin compile and Node 22/24 tests were still pending. Do not call #1637 green until it completes.

## Scope

- No provider registration, auth coordinator, live Consumer requests, credentials, phone/device actions, APK packaging or installation were performed.
- The exact Android model-picker catalog route/schema and first-party integrity requirements remain unresolved. Patch 0132 deliberately fails closed on those unverified capabilities.
