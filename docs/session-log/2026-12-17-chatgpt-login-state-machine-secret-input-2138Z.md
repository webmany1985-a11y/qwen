# DSH ChatGPT — Existing sign-in state machine and secret-input gap — 2026-12-17T21:38Z

## Exact pinned Host sources

- `packages/dsh_client/lib/src/subscriptions_api.dart`
- `app/lib/state/subscriptions_state.dart`
- `app/lib/ui/providers/subscription_sheet.dart`

The earlier shorthand path `app/lib/providers/subscriptions_state.dart` was wrong; the actual file is under `app/lib/state/`.

## Provider/status/usage contract

- Current `Subscription` enum maps `chatgpt -> openai-codex`, `claude -> anthropic`, `chatgptOfficial -> openai-siwc`. The consumer route needs a new distinct enum value with wire ID `openai-chatgpt-consumer`; do not relabel either existing value.
- `SubscriptionStatus` carries signedIn/account/planEnabled/reconnectAvailable/signOutPending. `planEnabled` is documented as official ChatGPT grant subscription inference; it is SIWC-specific and must not gate consumer Free.
- `SubscriptionUsage` contract: status (ok/unsupported/notSignedIn/unavailable), windows [{id, usedPercent, resetAt, windowSeconds}], optional plan/reason. The ChatGPT consumer usage adapter must map verified usage data into this contract without inventing a plan.
- `SubscriptionBackend` is the tested seam: list, begin, poll, answer, cancel, signOut. `ClientSubscriptionBackend` forwards to appAuth RPC methods.
- `LoginSession` already implements begin → poll every second → open/device/prompt → done/failed/cancelled, answer-and-repoll, retry after transient poll misses (max 3), and cancellation on close. It is reusable for the native first-party login state machine.

## Confirmed prompt security gap

- `LoginStep` fields are phase, url, userCode, message, placeholder and error. There is no `secret`/password flag.
- `subscription_sheet.dart` `_PromptBody` renders a normal Flutter `TextField`; no `obscureText`, no secret-specific context-menu suppression, and it exposes a paste button. Autocorrect, suggestions and personalized learning are disabled, but this does not make password entry secret.
- If the consumer login ever asks for a password, the current prompt must not be used unchanged. Add optional `secret` to LoginStep wire model, parse it, set `obscureText`, disable interactive selection/copy and hide the paste button for secret prompts; add parser/widget tests. OTP/code prompts remain paste-friendly.
- No passwords or tokens have been collected in this session.

## Implementation boundary

The native consumer auth bridge can reuse SubscriptionBackend/LoginSession and the current open/device/prompt UI lifecycle, but it must add a provider-specific secure prompt signal before password collection. Use the same state machine for email OTP and first-party step transitions. Keep the new provider distinct from Codex and SIWC.

No source changes, tests, build, APK or device interaction were made.
