# Qwen Chat consumer-route investigation — 2026-12-10 20:24Z

## Product existence: confirmed

Qwen's official homepage describes Qwen as free to use and open to all, and presents the API Platform as a separate product. Source: https://qwen.ai/home. Qwen Studio overview likewise describes Qwen Studio as free to use: https://qwen.ai/qwenchat.

The live public model catalog is reachable without an account at:
- https://chat.qwen.ai/api/models
- https://chat.qwen.ai/api/v2/models

The inspected response lists models including Qwen3.8-Max, Qwen3.7-Plus and Qwen3.7-Max. Model metadata includes `is_visitor_active: true`, `access_control: null`, and active flags. This establishes that public visitor model metadata exists; it does **not** establish anonymous inference, a consumer account token, a stable API contract, or the user's Free account entitlement. No prompt was sent.

## Authentication routes found

### Qwen Chat consumer web login
The official Qwen Chat login page presents email/password login and account registration. No documented public third-party OAuth/model-provider interface for ordinary Qwen Chat Free was found in the official materials reviewed.

### Qwen Code OAuth (separate product; not counted as Qwen Chat Free)
The official QwenLM/qwen-code source currently implements:
- base URL `https://chat.qwen.ai`;
- device-code endpoint `/api/v1/oauth2/device/code`;
- token/refresh endpoint `/api/v1/oauth2/token`;
- public client ID in source;
- scope `openid profile email model.completion`;
- PKCE device authorization and token polling;
- token response fields including `access_token`, `refresh_token`, `resource_url`, `endpoint`;
- shared token manager with serialized refresh and persisted credentials.

However, official Qwen Code auth docs explicitly say this Qwen OAuth route uses the user's Plus or Pro subscription to access **Qwen Code and Agent**. Its content generator uses the returned `resource_url` (or DashScope default) with the DashScope OpenAI-compatible provider. This is a separate Qwen Code consumer-subscription integration; it does not prove a Qwen Chat Free route and must not be relabelled as one.

Sources:
- https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/qwen/qwenOAuth2.ts
- https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/qwen/qwenContentGenerator.ts
- https://github.com/QwenLM/qwen-code/blob/main/docs/users/configuration/auth.md

## DSH branch audit

The DSH integration branch contains no Qwen-specific provider source, adapter, OAuth implementation or test suite. Its only Qwen-specific file is the historical `dsh-go-russian/QWEN-CHAT-FREE-INTEGRATION-STATUS-2026-12-03.md`. No source code was changed during this audit.

The prior note's blanket "Qwen Chat Free does not exist" position is wrong; the product exists and is officially free. Its narrower conclusion that no documented third-party consumer Free inference contract had been found remains unproven/unchanged by the new public catalog evidence.

## Technical feasibility boundary

Public model listing is not inference. Unofficial public projects describe Qwen Chat v2 flows using `/api/v2/chats/new` and `/api/v2/chat/completions`, browser-session tokens/cookies, and browser/WAF-dependent request behavior. These are reverse-engineered web-app internals, not a documented stable consumer API. Their existence is not enough to build a robust provider adapter or to assert that Free account quota is usable through DSH.

No user credentials, cookies, access tokens, Qwen account or device state were accessed. No model prompt, generation, quota-consuming request, or WAF/security test was performed.

## Current status by plan

- Qwen Chat Free: **product confirmed; public visitor model catalog confirmed; DSH inference/auth route not confirmed.** The next valid evidence must establish a documented/authorized consumer account route and real generation without treating Qwen Code or API billing as Free Chat.
- Qwen Chat Plus/Pro: official Qwen Code OAuth route exists for Qwen Code/Agent, but it is a separate product path. Do not silently substitute it for Qwen Chat. It may be recorded as an adjacent paid-account route, not a completed Qwen Chat provider.
- Qwen API Platform / QwenCloud / ModelStudio: separate developer billing and not a substitute for the user's Chat consumer plan.

## Outcome

Qwen Chat Free is not a missing product; it is a missing DSH-compatible documented account inference contract. Keep the provider at **investigated / technical integration blocker**, not "not available" and not "implemented". Continue with the next provider in the approved order: Claude technical integration research.