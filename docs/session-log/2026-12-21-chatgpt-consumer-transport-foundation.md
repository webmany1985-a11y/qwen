# 2026-12-21 — ChatGPT consumer transport foundation

## Scope

Work continued only in `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`. No changes were made to another owner's repository. SIWC, Codex credentials, Anonymous/guest and WebView remain excluded as the ChatGPT consumer solution.

## Verified baseline

Official APK Run #31 (`telefon-kanal`, run `50787922911`, artifact `17433820941`) completed successfully. The recorded artifact SHA-256 is `97e40b43471dd4784bc6f183bcd01150695ca4b86234e0cbbc6b1969cc33c983`; the original APK hash matched the pinned base APK. Fifteen target classes were emitted and the callgraph/upload completed. The verified source report is `docs/session-log/2026-12-21-chatgpt-apk-run31-targeted-results.md`.

Run #31 confirmed the nested DEVICE_KEY challenge fields, response shape, rate-limit window fields, and several conversation coordinator/cancellation helper roles. It did not establish actual Free quota values, full server-accepted auth transitions, complete SSE/WebSocket event semantics or remote cancellation.

## Implemented in the qwen research branch

- `store.mjs` remains the isolated client for the AndroidKeyStore-backed encrypted-grant bridge and account-keyed DPoP/DEVICE_KEY signing operations. Native bridge patches 0125/0126 are still distinct from a working login/provider.
- `sse.mjs` is a bounded SSE frame reader. It handles chunk boundaries, multiple data lines, comments, final frames and AbortSignal cancellation. It does not decode message deltas or implement WebSocket handoff.
- `transport.mjs` now exposes only the source-confirmed Android usage route `GET /backend-api/wham/usage` on `https://android.chat.openai.com`, with `OAI-App-Brand: chatgpt`. It returns the raw usage DTO; the nested window schema does not yet justify a Free-quota interpretation.
- The transport rejects redirects, omits ambient credentials, validates the grant and does not forward upstream error bodies. DPoP-bound grants use the native signer with the confirmed `htm/htu/iat/jti` claim shape; `ath` remains omitted because endpoint-specific policy is not proven.
- The earlier draft's `/backend-api/models` route, `/backend-api/sentinel/chat-requirements` call, generic account header and conversation lookup were removed: the model route was not source-confirmed, and the internal sentinel route is not the public consumer conversation path. Tests now assert only the verified usage route.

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
