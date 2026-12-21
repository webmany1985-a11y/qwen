# 2026-12-21 — Consumer transport audit: unverified model and sentinel routes

## Finding

- Re-read the committed Consumer transport and its tests against the current implementation design and the 2026-12-21 contract review.
- `transport.mjs` currently sends model discovery to `GET /backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`. However, the source-audit checkpoint explicitly says no model-catalog endpoint was confirmed in the full-source export and says not to invent `/backend-api/models`. The test title calling this route Valdi-confirmed is not sufficient evidence in the current project evidence set. Treat this route as unverified until a concrete source callsite is recorded.
- More importantly, `streamConversation()` calls `checkRequirements()`, which sends `POST /backend-api/sentinel/chat-requirements`. The implementation design explicitly marks this route internal-only and says not to use it or fabricate a fallback marker. The transport's challenge checks do not cure that route-selection problem.
- The same test suite currently asserts both unverified behaviors as expected success. This is a contract/test mismatch, not a harmless documentation typo.

## Required correction before production wiring

- Fail closed on model discovery and conversation startup until the public Android model-catalog and sentinel/Conduit request contracts are established from exact original-app callsites.
- Replace tests that bless the two unsupported routes with tests proving no network request is made and a stable `CHATGPT_CONSUMER_PROTOCOL_UNVERIFIED` error is returned.
- Keep independently confirmed `/backend-api/wham/usage`, conversation path/SSE observations and OAuth transport evidence separate; do not let a verified adjacent route imply that model discovery or requirements endpoints are verified.
- No production patch was applied in this pass. The next implementation unit should be a narrow corrective patch 0132 plus focused regression tests, then run the existing runtime-only pipeline before adding provider registration.

## Files checked

- `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/transport.mjs`
- `dsh-go-russian/app/tool/engine_auth/chatgpt-consumer-transport.test.mjs`
- `docs/DSH-CHATGPT-CONSUMER-IMPLEMENTATION-DESIGN-2026-12-17.md`
- `docs/session-log/2026-12-21-chatgpt-consumer-integration-contract-review.md`