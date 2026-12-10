# Gemini account-route investigation — 2026-12-10 20:17Z

## Decision and evidence

The Google AI Plus consumer-account route remains a **technical blocker**, now with a newly verified independent reason: Google deprecated consumer Google sign-in for Gemini CLI / Gemini Code Assist individual, AI Pro and AI Ultra tiers effective 2026-06-18. The official deprecation page says these clients stopped serving requests and Login with Google is no longer available; consumer users are directed to Antigravity. This removes the previously tempting Gemini CLI OAuth route as an independent consumer-plan backend.

Primary source: https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals
Relevant source lines on the page: 41–48; page last updated 2026-06-23 UTC.

Google's 2026-12-09 third-party coding-agent pilot grants a separate monthly inference allowance only to Google AI Ultra subscribers, via the named eligible apps (Amp, fx, Hermes Agent, omp, OpenClaw, OpenCode, Pi). Google explicitly excludes Google AI Pro and Google AI Plus, and says only officially listed apps using the built-in Google AI Ultra plan option are eligible. DSH is not on the list.

Primary source: https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/
Published 2026-12-09. Google AI Ultra plan support page: https://support.google.com/googleone/answer/16286513?hl=en

The public Gemini CLI source confirms the old consumer OAuth path is tied to Code Assist: its OAuth implementation requests `cloud-platform`, `userinfo.email`, and `userinfo.profile`; its Code Assist backend is `cloudcode-pa.googleapis.com` / `v1internal`. This is not a general Gemini Apps subscription token or a separately documented AI Plus inference API. Source:
- https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/code_assist/oauth2.ts
- https://github.com/google-gemini/gemini-cli/blob/main/packages/core/src/code_assist/server.ts

## DSH code audit

The branch already contains a custom OpenAI-compatible provider path supporting user-entered Gemini API keys, model IDs, streaming and tool calls. The separate note `DSH-GEMINI-API-OPENAI-COMPAT-INTEGRATION-2026-12-10.md` correctly documents that as Gemini Developer API / AI Studio key billing, not Google AI Plus consumer subscription quota. It is not accepted as a substitute for the requested plan.

The old `antigravity-oauth-adapter.mjs` is specifically coupled to:
- Antigravity token-store reader;
- `ANTIGRAVITY_ENDPOINT_DAILY`;
- `loadCodeAssist` with `ideType: ANTIGRAVITY`;
- Antigravity model catalog and `streamGenerateContent`;
- Antigravity managed project/session metadata.

Its own tests use fixture credentials and mock responses. They prove adapter mechanics only, not independent AI Plus entitlement. Re-enabling this adapter would reintroduce the rejected Antigravity route, not solve the target requirement.

Phone-channel evidence remains unchanged: the 587-byte local token store and successful Antigravity load/catalog probes are Antigravity-specific; currentTier/paidTier were not returned; no AI Plus non-Antigravity generation was proven. No new phone task or prompt was run in this investigation.

## Outcome

- Gemini CLI consumer OAuth: **closed as a route** by Google's deprecation.
- AI Ultra third-party pilot: **not eligible for AI Plus and DSH is not allowlisted**.
- Antigravity ACP / direct adapter: **wrong entitlement/backend for the target; retain historical diagnostics only**.
- Gemini API key / Vertex: **separate developer billing; not a substitute**.
- Independent Google AI Plus consumer-account inference for DSH: **no public supported route identified; technical blocker documented**.

No source/runtime code, device, account, region, timezone, VPN, network, credentials or APK was changed. No live prompt was issued. This closes the current Gemini investigation increment and permits moving to Qwen Chat, while keeping Gemini marked as a blocker rather than falsely calling it implemented.

## Next step

Start the next approved provider: inspect Qwen Chat consumer Free and paid account authentication, current official web/app client architecture, model catalog, entitlement and inference. Do not count Qwen Code/Serve as Qwen Chat.