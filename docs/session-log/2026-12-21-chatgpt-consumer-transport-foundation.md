# 2026-12-21 — ChatGPT consumer transport foundation

## Scope

Work continued only in `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`. No changes were made to another owner's repository. SIWC, Codex credentials, Anonymous/guest and WebView remain excluded as the ChatGPT consumer solution.

## Verified baseline

Official APK Run #31 (`telefon-kanal`, run `50787922911`, artifact `17433820941`) completed successfully. The recorded artifact SHA-256 is `97e40b43471dd4784bc6f183bcd01150695ca4b86234e0cbbc6b1969cc33c983`; the original APK hash matched the pinned base APK. Fifteen target classes were emitted and the callgraph/upload completed. The verified source report is `docs/session-log/2026-12-21-chatgpt-apk-run31-targeted-results.md`.

Run #31 confirmed the nested DEVICE_KEY challenge fields, response shape, rate-limit window fields, and several conversation coordinator/cancellation helper roles. It did not establish actual Free quota values, full server-accepted auth transitions, complete SSE/WebSocket event semantics or remote cancellation.

## Implemented in the qwen research branch

- `store.mjs` remains the isolated client for the AndroidKeyStore-backed encrypted-grant bridge and account-keyed DPoP/DEVICE_KEY signing operations. Native bridge patches 0125/0126 are still distinct from a working login/provider.
- `sse.mjs` is a bounded SSE frame reader. It handles chunk boundaries, multiple data lines, comments, final frames and AbortSignal cancellation. It does not decode message deltas or implement WebSocket handoff.
- `transport.mjs` exposes the public Valdi-confirmed Android routes: model discovery, current-node conversation lookup, requirements-token retrieval, and raw usage retrieval. It uses Bearer plus `ChatGPT-Account-Id`; usage adds `OAI-App-Brand: chatgpt`. Requirements challenges fail closed; no attestation/challenge is solved.
- The transport rejects redirects, omits ambient credentials, validates the grant and does not forward upstream error bodies. DPoP-bound grants use the native signer with the confirmed `htm/htu/iat/jti` claim shape; `ath` remains omitted because endpoint-specific policy is not proven.
- The earlier usage-only revision was too restrictive. The public Valdi bundle confirms `/backend-api/models`, `/backend-api/conversation/{id}` and `/backend-api/sentinel/chat-requirements`; these routes have been restored with strict catalog/current-node validation and a fail-closed challenge gate. The internal-only Play Integrity service remains excluded.

## CI result

Consumer mock CI Run #11: `50813438464`, job `156817202570`, terminal SUCCESS. Node 22 reported **17 tests passed, 0 failed** across the secure-store, usage-transport and SSE suites.

Patch `0127-chatgpt-consumer-transport-foundation.patch` adds the transport and its mock test to the ordered DSH patch series. The patch workflow count was advanced from 126 to 127. Main DSH integration workflow Run #1609 (`50813581450`) was started by the `[runtime-only]` commit and is being used for patch application, source tests and ARM64 runtime validation; it is not an APK packaging/install run.

## Exact limits

This is a tested transport foundation in the qwen mirror and ordered patch series, not a registered provider and not a production DSH integration. There is still no `provider.mjs`, native first-party login coordinator, verified token exchange/refresh serializer, complete conversation request builder, Conduit/Sentinel header pipeline, message-delta decoder or remote cancellation implementation. No live OpenAI request was sent. No APK was built, installed or modified; no phone, account, settings, package identity or signing state was changed.

## Next implementation gate

Continue the separate consumer auth coordinator and direct `LlmAdapter` only from confirmed first-party request/response DTOs. Keep unverified request bodies, app identity/attestation, challenge handling and WebSocket/cancellation semantics explicit rather than filling gaps by imitation.


## 2026-12-21 — strict usage-window decoder (patch 0129)

- Added `usage.mjs` to decode only the APK-confirmed `rateLimit` / `codeReviewRateLimit` window structures: nullable `primaryWindow`/`secondaryWindow`, nullable finite `usedPercent`, required integer `limitWindowSeconds` and `resetAfterSeconds`.
- It deliberately does not infer a Free plan, remaining messages, which window gates requests, or reset policy. The raw `/backend-api/wham/usage` DTO remains available unchanged from transport.
- Consumer mock CI Run #15 `50816234659`, job `156826829098`: SUCCESS, 22 passed, 0 failed. This includes secure-store/account isolation, confirmed usage endpoint, strict window decoder and bounded SSE framing.
- Patch 0129 adds `usage.mjs` and its test to the ordered patch series; count is now 129. Main runtime-only workflow Run #1618 `50816342940` is validating the 129-patch application and native/runtime checks. APK packaging/install remains skipped.


## 2026-12-21 correction — public Valdi route contract restored

- The public Valdi bundle audit (docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md; later consolidated in design checkpoint section 26) confirms GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, GET `/backend-api/conversation/{id}`, POST `/backend-api/sentinel/chat-requirements`, POST `/backend-api/f/conversation`, and GET `/backend-api/wham/usage` on `https://android.chat.openai.com`.
- The earlier transport-only-usage revision was over-restrictive and has been superseded. Current transport restores model discovery, current-node lookup and requirements-token retrieval. It sends `Authorization: Bearer` and `ChatGPT-Account-Id`; usage also sends `OAI-App-Brand: chatgpt`.
- Requirements flow is safe/fail-closed: return the sentinel token only when no `turnstile`, `proofofwork`, or `so` challenge is present; if a challenge or `cf-mitigated: challenge` appears, surface an explicit blocker. No challenge is solved, spoofed or bypassed. The internal-only `DeviceIntegrityService` for `com.openai.chatgpt.internal` is not copied.
- DPoP proof generation remains separate from consumer API transport until per-endpoint attachment and `ath` policy are source-confirmed. DSH sends truthful package/User-Agent identity only.
- The updated transport and tests are included in patch 0127; main runtime-only Run #1620 `50817829600` validates the refreshed 129-patch chain. The dedicated consumer mock suite for this exact revision is running separately.
- Generation body, Conduit/Sentinel header provenance, full SSE delta decoder, resume handoff and remote cancellation still require implementation/verification; no live ChatGPT request or APK/device operation is claimed.


## 2026-12-21 latest transport checkpoint — public Valdi routes restored

- Current `transport.mjs` now covers the Valdi-confirmed Android API surface needed for the first adapter slice: model catalog GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, existing-conversation GET `/backend-api/conversation/{id}` returning `current_node`, requirements POST `/backend-api/sentinel/chat-requirements`, and usage GET `/backend-api/wham/usage`.
- Requests use Bearer plus `ChatGPT-Account-Id`; usage adds `OAI-App-Brand: chatgpt`. The model response validates unique slugs and the default slug. The requirements response returns a token only when no `turnstile`, `proofofwork`, or `so` challenge is present; Cloudflare challenge headers also fail closed. No integrity challenge is solved, no OpenAI identity is spoofed, and the internal-only `DeviceIntegrityService` is not copied.
- Current transport tests CI Run #17 `50817731015`, job `156831999049`: SUCCESS, 28 passed, 0 failed. It covers model catalog, conversation parent lookup, requirements gate, usage DTO, error handling, store/account isolation and SSE framing.
- The 129-patch runtime-only Run #1616 `50815999971` has passed ordered patch application, Android Kotlin compilation and DPoP keystore/proof JVM tests; later regression/runtime steps are still running. Run #1618 `50816342940` and refreshed Run #1620 `50817829600` are also validating the latest 129-patch series. No APK packaging or device install.
- Public consumer conversation generation body, Conduit/Sentinel header provenance, full SSE delta decoding/resume and remote cancellation remain to implement. First-party auth/token exchange still needs exact DTOs and identity acceptance; no live ChatGPT login or inference is claimed.


## 2026-12-21 — text conversation request and SSE resume implementation

- Added `conversation.mjs`: the public Valdi text-only request body (`action=next`, primary-assistant mode, `history_and_training_disabled=false`, user message envelope, parent message ID, model slug, stream flag and timezone offset) plus a bounded delta-event decoder.
- `transport.streamConversation()` now resolves the selected model against the active account catalog, obtains the public requirements token, sends `POST /backend-api/f/conversation`, and emits text deltas plus conversation-state updates. It filters tool/visually-hidden/reasoning-only messages; attachments remain explicitly unsupported.
- The decoder handles delta-encoding metadata, message JSON-patch operations, terminal events, `resume_conversation_token`, and `stream_handoff`. Resume uses `/backend-api/f/conversation/resume`, `{conversation_id, model, offset, stream:true}` and the `x-conduit-token` header, with a maximum of three handoffs. Early SSE exit now cancels the local reader; this is not a claim of remote server cancellation.
- The requirements-token header is `OpenAI-Sentinel-Chat-Requirements-Token`; `x-conduit-token` is used only for the confirmed resume handoff. The internal-only Play Integrity provider and `X-Sentinel-Payload` generation remain excluded; challenge responses fail closed.
- Consumer mock CI Run #25 `50820196685`, job `156840452338`: SUCCESS, 37 passed, 0 failed. It covers the store, model catalog, conversation lookup, requirements gate, usage windows, text generation body, delta decoding, SSE framing and resume handoff.
- Patch 0130 adds the conversation body/decoder tests; patch 0127 carries the final direct transport and SSE implementation. Main runtime-only Run #1627 `50820583758` is validating the final 130-patch chain, Kotlin compilation, native tests and ARM64 runtime. No APK packaging/install or live OpenAI request.
- Remaining: first-party login/token exchange/refresh, approved app/device integrity enrollment, attachments, reasoning/tool/DIL event handling, complete cancellation semantics and real account/server acceptance.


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
