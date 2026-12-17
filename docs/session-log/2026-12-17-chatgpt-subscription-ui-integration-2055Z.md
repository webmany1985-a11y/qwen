# DSH ChatGPT subscription UI and auth prompt audit — 2026-12-17

## Subscription API and current routes

Pinned DSH source 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442:
- Subscription currently maps chatgpt -> openai-codex, claude -> anthropic, chatgptOfficial -> openai-siwc. These names/wires are not a consumer ChatGPT route. A distinct openai-chatgpt-consumer value is needed.
- SubscriptionBackend already exposes beginLogin, pollLogin, answerLogin, cancelLogin, signOut, subscriptions and subscriptionUsage. Its polled state machine supports starting/open/device/prompt/done/failed/cancelled.
- SubscriptionStatus.planEnabled is documented as whether an official ChatGPT grant permits subscription inference. This is SIWC-specific and must not gate a real consumer Free account.
- SubscriptionUsage expects windows with id, usedPercent, resetAt and windowSeconds; the official Android soe1 nested serializers are still needed before mapping those values.

## Prompt safety gap

- LoginStep currently contains phase, url, userCode, message, placeholder and error; there is no secret/password flag.
- SubscriptionSheet._PromptBody renders a normal Flutter TextField without obscureText; the prompt is designed for pasting an authorization code or callback URL.
- Do not ask the user to enter a ChatGPT password into this unmasked field. The initial native consumer flow should prefer email OTP where supported. If password is required, extend LoginStep with a secret-input flag, render an obscured field, suppress clipboard handling for secret prompts, and add widget/API tests before using it. Passkey, Google, SSO or external identity steps may require additional UI and must not silently fall back to browser OAuth.

## Provider and test integration

- auth/index.mjs registers the appAuth bridge and SIWC adapter; bridge.mjs handles Codex/Claude generic OAuth and SIWC separately. There is no consumer provider yet.
- siwc-provider.test.mjs is a useful Host adapter test-pattern reference: fake llm registration, fake fetch, SSE framing, catalog failure/timeouts, abort, tool calls, image capability and usage events. Do not copy its Responses API endpoint/protocol.
- New consumer adapter tests should use the same mock-only discipline but assert Android ChatGPT conversation routes, Conduit reservation lifecycle, DPoP signing via a fake native signer, X-Sentinel-Payload handling, SSE mapping, cancellation and no secret logging.
- The new subscription status and usage path must use the Android consumer backend, not Codex's current chatgpt.com/backend-api/wham/usage request. Android GET /backend-api/wham/usage plus OAI-App-Brand: chatgpt is the source-backed route.

## Execution status

Evidence workflow run 50148131423, job 154638197361, remained in single-class debug decompilation at last poll (five setup steps passed, no artifact). One log retrieval attempt returned Azure BlobNotFound; run status/artifact polling remains available. No duplicate workflow started.

No DSH source patch, runtime/APK build, device/account action or live ChatGPT request was performed.

Tool-call correction: the first documentation-write payload failed to parse because an inline code backtick was not escaped. No repository write occurred in that attempt; the corrected payload is the one recorded by the following commit.
