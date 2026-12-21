# 2026-12-21 — Patch 0132: fail closed on unverified Consumer routes

## Changes

- Added `dsh-go-russian/patches/0132-chatgpt-consumer-fail-closed-unverified-routes.patch`.
- The patch removes the speculative `/backend-api/models?...` route and the internal-only `/backend-api/sentinel/chat-requirements` route from the active transport path.
- `listModels`, `resolveModel`, and `checkRequirements` now fail with `CHATGPT_CONSUMER_PROTOCOL_UNVERIFIED` and a capability identifier before any HTTP request.
- `streamConversation` now fails closed before model lookup, integrity preflight, or generation. It does not send a fabricated sentinel, use a fallback marker, or attempt a challenge.
- Independently scoped operations remain: the Android `/backend-api/wham/usage` request with `OAI-App-Brand: chatgpt`, and the existing conversation-parent lookup. This does not establish that live inference is ready.
- Replaced tests that previously blessed the unverified model and sentinel routes with assertions that zero HTTP requests occur. Retained focused tests for the independently confirmed usage and conversation lookup paths, missing grants, sanitized upstream errors, and Cloudflare challenge handling.

## Pipeline

- Updated `.github/workflows/dsh-go-russian-apply.yml` to apply patches 0001–0132 and run `chatgpt-consumer-transport.test.mjs` under both Node 22 and Node 24.
- The workflow change commit carries `[runtime-only]`; it is intended to trigger the existing runtime-only gate. This is not an APK build or device test.
- Patch application and test results are pending until the Actions run is inspected. Do not claim the patch is validated before a successful run.

## Scope / blockers retained

- No `provider.mjs`, auth coordinator, Host registration, or APK build was added.
- Exact public Android model-picker route/schema and conversation-integrity/Sentinel source remain unresolved. The transport intentionally reports that state rather than guessing.
- No live requests, account credentials, phone, or device settings were touched.