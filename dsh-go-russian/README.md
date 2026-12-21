# DSH Go — Russian localization integration package

This directory contains the ordered Russian localization patch series for the public DSH Go 1.4.1 upstream source.

- Upstream repository: https://github.com/ccch1mneyyy/dsh-go
- Pinned upstream commit: `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`
- Patches: `patches/0001-*.patch` through `patches/0125-*.patch` (125 active ordered patches)
- Patches 0001–0009 are restored from `inbox/dsh-go-russian-patches.tar.gz`.
- Integration workflow: `.github/workflows/dsh-go-russian-apply.yml`

The workflow applies patches in numerical order, runs `git diff --check`, parses all ARB files and Russian Android XML resources, and builds the side-by-side test APK. APK artifacts and GitHub releases are uploaded only for a manual run with `publish_apk=true`.

The original working copy and project notes remain in the private `android-team` repository; this public copy contains only the localization integration inputs needed by GitHub Actions.


The provider-neutral model capability contract is introduced by patch 0117. The client
keeps each capability explicitly `unknown` unless the Host supplies a validated
declaration; it does not infer tool, streaming, cancellation, image, file, or
reasoning support from provider/model names. The runtime workflow runs the
corresponding `dsh_client` model parsing regression.


The deferred SIWC/plan-use implementation remains under `deferred/` and is not applied by the active workflow. Active patch 0118 only aligns Codex route labels in regression fixtures and smoke checks with patch 0100; it does not activate SIWC/plan-use code. The workflow strict-applies its four-file diff, then `scripts/apply-codex-route-labels.py` verifies and updates the three Claude-shifted smoke lines by exact line number. See `deferred/README.md`. Active patch 0119 adds an opt-in secret flag to `LoginStep` and masks password prompts without changing OTP/code paste behavior. Patch 0120 restores the existing localized-only helper-text filter so English flow messages are not surfaced verbatim. Patch 0121 extends the filter to Cyrillic and CJK localized flow text and adds a Russian Claude helper regression; its workflow handler applies the changes through unique source anchors and verifies that later Claude normalization does not overwrite the filter. Patch 0122 adds per-account AndroidKeyStore P-256 DPoP key primitives, public JWK export, ES256 JOSE signature conversion, and JVM unit coverage. Patch 0123 builds compact DPoP proofs with the verified header/claim schema, optional access-token hash, caller-supplied request target and issued-at value. Patch 0124 adds AndroidKeyStore P-256 key-pair self-check on enrollment, deletes an unusable key if verification fails, and adds matching/mismatched key-pair JVM tests. Patch 0125 adds an isolated ChatGPT consumer native vault bridge with AES-GCM grant storage, same-UID local socket/HMAC, per-account DPoP JWK/proof/delete operations, Node client tests, and lifecycle wiring that remains dormant until `chatgpt-consumer/provider.mjs` is shipped. Patch 0126 adds the native DEVICE_KEY challenge proof operation. Patch 0127 adds the public-Valdi-confirmed model catalog, conversation-parent, requirements-gate and usage routes plus the direct POST/SSE transport; patch 0130 supplies the conversation body, delta decoder and resume-handoff logic. First-party login and live server acceptance remain unproven. Patch 0128 changes the consumer grant vault to independent per-account encrypted records and account-specific AES-GCM keys, with account-isolation and lost-ack tests. Patch 0129 adds strict rate-limit window and credits/usage metadata decoding without inferring Free-plan entitlement or reset policy. Patch 0130 adds the public text-only conversation body, delta decoder and resume-handoff continuation. Patch 0131 adds the direct LlmAdapter core with durable ReplayEnvelope conversation state and explicit capability gates; provider registration and first-party login remain separate follow-up patches. Patch 0099 also names the retry-after-Host-failure regression according to the retained browser-owned attempt; the sheet stops polling without cancelling the engine-owned attempt.


## Current owner-directed ChatGPT task

The active ChatGPT task and recovery instructions are maintained in repository-level DSH-CHATGPT-ACTIVE-TASK.md. The official Android APK audit checkpoint is docs/session-log/2026-12-16-chatgpt-official-apk-audit.md. Deferred SIWC/plan-use and the Codex route-label patch are not the active ChatGPT Free integration.


## 2026-12-21 latest transport checkpoint — public Valdi routes restored

- Current `transport.mjs` now covers the Valdi-confirmed Android API surface needed for the first adapter slice: model catalog GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, existing-conversation GET `/backend-api/conversation/{id}` returning `current_node`, requirements POST `/backend-api/sentinel/chat-requirements`, and usage GET `/backend-api/wham/usage`.
- Requests use Bearer plus `ChatGPT-Account-Id`; usage adds `OAI-App-Brand: chatgpt`. The model response validates unique slugs and the default slug. The requirements response returns a token only when no `turnstile`, `proofofwork`, or `so` challenge is present; Cloudflare challenge headers also fail closed. No integrity challenge is solved, no OpenAI identity is spoofed, and the internal-only `DeviceIntegrityService` is not copied.
- Current transport tests CI Run #17 `50817731015`, job `156831999049`: SUCCESS, 28 passed, 0 failed. It covers model catalog, conversation parent lookup, requirements gate, usage DTO, error handling, store/account isolation and SSE framing.
- The 129-patch runtime-only Run #1616 `50815999971` has passed ordered patch application, Android Kotlin compilation and DPoP keystore/proof JVM tests; later regression/runtime steps are still running. Run #1618 `50816342940` and refreshed Run #1620 `50817829600` are also validating the latest 129-patch series. No APK packaging or device install.
- Public consumer conversation generation body, Conduit/Sentinel header provenance, full SSE delta decoding/resume and remote cancellation remain to implement. First-party auth/token exchange still needs exact DTOs and identity acceptance; no live ChatGPT login or inference is claimed.


## 2026-12-21 — usage DTO decoder extended; mock CI Run #27 PASS

- `parseChatGptConsumerUsage()` now decodes the confirmed `credits.unlimited` boolean and optional string `credits.balance`, while preserving `additionalRateLimits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown` and `showUnifiedUsageInSettings` as source values. It still makes no Free-plan or remaining-message inference.
- Consumer mock CI Run #27 `50823635775`, job `156852384255`: **39 passed, 0 failed**.
- Patch 0129 has been refreshed to include the expanded credits/metadata decoder. The ordered patch count remains 130; the next runtime-only pass will validate this exact patch content.


## 2026-12-21 — direct LlmAdapter core added; CI Run #33 PASS

- Added `adapter-core.mjs`, a host-injected `LlmAdapter` implementation core. It reads the active account's grant from the Android-backed store, exposes text-only model metadata, and maps transport events to `block-start`, `text-delta`, `block-end` and `finish` chunks.
- Conversation continuity is durable: `finish.replayState.response` stores ChatGPT `conversationId`, `parentMessageId`, system-prompt hash and model; the next DSH turn recovers this from the prior assistant message's `source.replayState`. It refuses cross-provider transcripts, changed system prompts, tools, images/attachments and unsupported generation options rather than silently dropping them.
- The observed ChatGPT conversation endpoint has no native system-role slot in the public Valdi request builder; the adapter includes the leading DSH system prompt as an explicit text prefix on the first user turn and verifies it has not changed on later turns.
- `attributionHeaders()` is injected into the transport and invoked for every HTTP request, including resume requests. Mock CI Run #33 `50825448362`, job `156858701902`: **50 passed, 0 failed**.
- Patch 0131 adds the adapter core and its tests; the ordered chain now has 131 patches. Runtime-only Run #1632 `50825707620` is validating patch application and Android/Kotlin/runtime integration. No `provider.mjs` registration, first-party login, token exchange or live account request is claimed yet.
