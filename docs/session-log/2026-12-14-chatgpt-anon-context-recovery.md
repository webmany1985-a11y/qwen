# DSH ChatGPT Anonymous — context recovery and CI handoff

Date: 2026-12-14
Audit time: approximately 2026-12-14T11:52Z
Repository: webmany1985-a11y/qwen
Branch: dsh-go-russian-integration

## Scope and governing plan

Reopened the owner-approved roadmap dated 2026-12-10, the 2026-12-11 historical SIWC plan, the current ChatGPT Anonymous execution plan version 3.0, the Anonymous checkpoint, PROGRESS.md, README.md, and session ledger.

The 2026-12-14 Anonymous plan supersedes the older SIWC plan. Active goal remains direct ChatGPT Anonymous in the ordinary DSH chat. WebView/browser transport and SIWC/OAuth are out of scope. Do not use Codex. Do not start another provider.

## Confirmed technical state from repository records

- Stages A/B are marked complete: active runtime restored to direct ChatGptAnonClient; ChatGPT-specific WebView transport/host/driver/plugin removed; installer/source gate guards against reintroduction.
- Earlier exact-source runtime-only CI run 49242585177 passed on SHA 5f200408f42f142822c55ff7d75ef6af2b603f75. It validated source/install/build/runtime seams, not live inference.
- Current and legacy model catalogues were observed returning HTTP 200 and model metadata. Enabled versions are gpt-6 and auto; top-level enable_infer=false is not the availability gate.
- Legacy conversation/init returns HTTP 200, but actual Android generation POST returned HTTP 403 Unusual activity even after build ID and server-issued cookies. Do not repeat unchanged.
- New direct Sentinel requirements returned HTTP 200 but force_login=true and PoW, Turnstile, and so are required. No-message conduit prepare returned HTTP 200 and a conduit token. Guarded generation was skipped before sending a prompt.
- MWeb requirements also report force_login=true and required challenges. No-context prepare returned 200; no-prompt updates returned 409. No real prompt was sent.
- Therefore real ChatGPT Anonymous generation, streaming, cancellation, multi-turn continuity and quota attribution remain unconfirmed. The known gate is not evidence of text-chat quota exhaustion.
- Recent source work ports reference semantics: model version filtering, conversation/history parsing, citations, finish reasons, JSON response normalization, text attachments, model capability UI. These are source/mock-test results, not proof of live upstream acceptance.

## CI failure classification

Repository main currently points at 3a33bc68e82d4fc010a22985d6a8a1c5bc37465b. A push workflow run 49246140807 on that SHA failed because the generic build workflow could not find a root gradlew. Its job was the generic “Сборка Домашки”; it is not evidence about the active branch's Anonymous-only runtime tests and must not be conflated with them.

The latest recorded branch workflow repair is 4326c382dca838f7a3f9d9d59a904f67f63394f3, adding buildscript repository mirrors for the observed Maven Central 429 issue. Previous marker run 49278673159 predates the corrected Flutter fixtures and mirror fix, so it cannot validate them.

## Safety and change boundary

No source code or device settings were changed during this audit. No APK was built or installed. No live prompt, challenge attempt, proxy/device rotation, or inference quota use occurred. Do not synthesize attestation or solve server-required challenges.

## Next action

Trigger a fresh runtime-only validation on the latest active branch tip using the existing commit-message marker anon-reference-transport-ci and [runtime-only]. Confirm the exact checked-out SHA from the run, then inspect Flutter protocol/runtime tests, Android Kotlin compile, ARM64 runtime build, upgrade contract, auth-bridge smoke, and artifacts. APK packaging/signing/release must remain skipped. After CI, continue independent Stage C research for a direct Anonymous route that accepts truthful DSH identity without browser impersonation or challenge solving.
