# SUPERSEDING UPDATE — 2026-12-10 20:24Z

This file is a historical checkpoint from 2026-12-03. The current user-approved roadmap requires active provider research, including technical routes beyond official docs; do not treat this old note as the controlling plan. The following facts were established in the 2026-12-10 follow-up:

- Qwen's official homepage confirms Qwen is free to use and open to all: https://qwen.ai/home. Qwen Chat Free definitely exists.
- Public catalog endpoints `https://chat.qwen.ai/api/models` and `/api/v2/models` are accessible without login and return active model metadata, including `is_visitor_active: true`. This is catalog evidence only, not proof of inference.
- Official Qwen Code OAuth exists (device-code + PKCE, `model.completion` scope, refresh token, `resource_url`) but Qwen's own docs limit that subscription flow to Qwen Code/Agent on Plus or Pro. It is not Qwen Chat Free and must not be substituted for it.
- DSH still has no Qwen adapter/source/tests. No consumer account token, browser cookie, prompt, or quota-consuming request was accessed or used.
- No documented stable third-party consumer Free inference contract has been confirmed. Qwen Chat Free is therefore **product confirmed / DSH account inference route unresolved**, not "product unavailable" and not implemented.

Detailed audit: `docs/session-log/2026-12-10-qwen-chat-free-account-route-audit.md`.

---

# Ordinary Qwen Chat integration status

Date: 2026-12-03
Branch: `dsh-go-russian-integration`

## User acceptance criteria

- Ordinary consumer Qwen Chat at qwen.ai, not Qwen Code.
- Free personal account; no paid subscription, API key, or paid API usage.
- Browser/account sign-in.
- A normal selectable provider in the existing DSH Go model picker.
- Switching providers inside an existing conversation must retain the same DSH conversation and its context.
- No separate WebView/chat presented as a provider; no private endpoints, copied cookies, token extraction, or browser automation.

## Current official findings

1. Qwen's consumer Terms of Service, last updated 2026-05-19, apply to Qwen Studio and services accessible via qwen.ai. They prohibit automated interaction with the services, automated extraction/download of service information or outputs, scraping/mining, and attempts to circumvent authentication or security controls:
   https://qwen.ai/termsservice

2. Qwen's official Qwen Code authentication documentation says the legacy free Qwen OAuth allowance was discontinued on 2026-04-15. The current Qwen Account OAuth option is for users with an active Plus or Pro subscription:
   https://qwenlm.github.io/qwen-code-docs/en/users/configuration/auth/
   https://qwenlm.github.io/qwen-code-docs/en/users/support/tos-privacy/
   https://qwenlm.github.io/qwen-code-docs/en/developers/qwen-serve-protocol/

3. That Qwen Code OAuth path is not ordinary Qwen Chat's free consumer interface and is explicitly outside this integration target. Paid QwenCloud/ModelStudio/API-key routes also fail the user's requirements.

## Decision

**Ordinary Qwen Chat is blocked under the current requirements.**

Do not implement:
- Private or reverse-engineered qwen.ai web endpoints.
- Automated browser interaction or scraping.
- Reuse of browser cookies, copied session credentials, or extracted OAuth tokens.
- A WebView or external Qwen Chat tab masquerading as a model backend.
- Qwen Code's paid Plus/Pro OAuth route as a substitute.

Reopen this decision only if Qwen publishes a documented third-party OAuth/model-provider interface that explicitly permits integration with a third-party chat client on the free consumer tier.

## Current Gemini deliverable

The separate Gemini/Antigravity ARM64 APK has already been published:
- Workflow: https://github.com/webmany1985-a11y/qwen/actions/runs/47118107176
- Release: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47118107176
- APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47118107176/app-arm64-release.apk
- SHA-256: `e5c9ac79e928a810f7b8bc174af110ac96c8c290ebcb32e190df9249b39b51a5`

Build-time verification passed. Actual Google sign-in and a live generation on an Android device remain unverified. No device installation, phone command, or settings/data change has been performed.

## Next safe engineering work

Continue with Gemini/Antigravity validation and hardening, not Qwen scraping:
- Verify the official ACP server's ARM64 execution in the packaged Android/PRoot runtime.
- Exercise official browser OAuth handoff and a real prompt only after user-controlled installation/login.
- Verify DSH conversation history projection across provider switches, including switching away and back.
- Keep secrets out of logs and Git. Do not install or alter anything on the user's phone without separate explicit permission.
