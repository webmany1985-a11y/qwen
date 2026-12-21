# 2026-12-21 — ChatGPT consumer transport foundation

## Scope

Work continued only in `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`. No changes were made to another owner's repository. SIWC, Codex credentials, Anonymous/guest and WebView remain excluded as the ChatGPT consumer solution.

## Verified baseline

Official APK Run #31 (`telefon-kanal`, run `50787922911`, artifact `17433820941`) completed successfully. The recorded artifact SHA-256 is `97e40b43471dd4784bc6f183bcd01150695ca4b86234e0cbbc6b1969cc33c983`; the original APK hash matched the pinned base APK. Fifteen target classes were emitted and the callgraph/upload completed. The verified source report is `docs/session-log/2026-12-21-chatgpt-apk-run31-targeted-results.md`.

Run #31 confirmed the nested DEVICE_KEY challenge fields, response shape, rate-limit window fields, and several conversation coordinator/cancellation helper roles. It did not establish actual Free quota values, full server-accepted auth transitions, complete SSE/WebSocket event semantics or remote cancellation.

## Implemented in the qwen research branch

Added `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/transport.mjs`:

- Fixed Android consumer origin and the statically verified model catalog route.
- Account-scoped Bearer and `ChatGPT-Account-Id` headers; DPoP is attached only for a DPoP-bound grant.
- DPoP proof fields use the confirmed `htm/htu/iat/jti` shape. `ath` is intentionally omitted until endpoint-specific policy is proven.
- Redirects are rejected, ambient credentials are omitted, and upstream error bodies are not forwarded.
- Conversation lookup returns only the verified `current_node`.
- Requirements request uses an empty JSON object and fails closed if login, Turnstile, proof-of-work or `so` is required. No challenge is solved or bypassed.

Added `sse.mjs`, a bounded SSE frame reader. It handles chunk boundaries, multiple data lines, comments, final frames and AbortSignal cancellation. It deliberately does not pretend to decode message deltas or implement WebSocket handoff.

Added mock-only tests:
- `chatgpt-consumer-transport.test.mjs`
- `chatgpt-consumer-sse.test.mjs`

Expanded `.github/workflows/chatgpt-consumer-store-tests.yml` to run the store, transport and SSE suites.

## CI result

Run `50812546174` (run #9), source commit `f72f4d94b3ec500029804f4d9622b68718560201`, job `156814078074`: terminal SUCCESS. Node 22 reported **23 tests passed, 0 failed** across the existing secure-store tests plus the new transport and SSE tests.

Earlier test-only failure retained in history: run `50812033228` had 17 pass / 1 fail because a test incorrectly expected a hostile-looking conversation ID to be rejected, although the implementation safely percent-encodes it as a path segment under the fixed Android origin. The test was corrected; the current run proves the corrected behavior. A separate whitespace-token validation defect was fixed and is covered by the passing suite.

## Exact limits

This is a tested transport foundation in the qwen mirror, not a registered provider and not a production DSH integration. There is still no `provider.mjs`, native first-party login coordinator, verified token exchange/refresh serializer, complete conversation request builder, Conduit/Sentinel header pipeline, message-delta decoder or remote cancellation implementation. No live OpenAI request was sent. No APK was built, installed or modified; no phone, account, settings, package identity or signing state was changed.

## Next implementation gate

Continue the separate consumer auth coordinator and direct `LlmAdapter` only from confirmed first-party request/response DTOs. Keep unverified request bodies, app identity/attestation, challenge handling and WebSocket/cancellation semantics explicit rather than filling gaps by imitation.
