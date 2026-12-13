# ChatGPT anonymous — DSH loopback adapter

This is the next integration layer after the isolated Node protocol parser, transport and session work.

## Runtime design

- A DSH Flutter runtime starts an HTTP server bound only to 127.0.0.1 on an ephemeral port.
- The runtime obtains the anonymous endpoint's actual model catalogue before creating a provider route.
- The local bridge exposes only /v1/models and /v1/chat/completions, protected by a random local bearer key.
- It registers a hand-declared DSH openai-completions provider at the loopback URL using the existing ProviderActions API.
- Upstream requests use a persistent DSH-generated UUID in OAI-Device-Id, with ordinary JSON/SSE headers only. No official Android package/version/User-Agent, device tier, Sentinel failure payload, or fabricated Play Integrity data is sent.
- Chat history is replayed as role-labelled text per request; the endpoint conversation id is not shared across separate DSH chats.
- Text-only input is supported. Function tools and multimodal content are rejected explicitly. JSON response mode is expressed as a prompt instruction.
- If the upstream rewrites text after streaming has begun, the bridge fails closed because OpenAI Chat Completions deltas cannot retract emitted tokens.
- HTTP 403 (identity/eligibility/attestation unknown) and 429 (rate limit) remain distinct. No automatic POST retries.

## Source files

- chatgpt_anon_protocol.dart: request DTO, model parsing, SSE framing, delta application and assistant-only text extraction.
- chatgpt_anon_client.dart: HTTP transport and SSE-to-text event stream.
- chatgpt_anon_runtime.dart: loopback bridge, local bearer auth and provider registration.
- chatgpt_anon_page.dart: provider status, enable/disable and quota display.
- chatgpt_anon_protocol_test.dart: protocol regression tests.
- chatgpt_anon_runtime_test.dart: Flutter import/compile smoke test.
- ../scripts/apply-chatgpt-anon.py: idempotently copies source into the pinned upstream tree and inserts the provider card.

## Status and limitations

This integration passed its first runtime-only Flutter/ARM64 CI run (49025020789). The opt-in model-list GET returned HTTP 200 with five models from the GitHub runner. This does not yet prove POST inference, streaming, quota attribution or Android-device operation. The runtime deliberately fails if the endpoint rejects DSH's honest identity; it does not bypass attestation or anti-abuse checks. No APK has been installed.


## Read-only endpoint probe

The one-shot `chatgpt_anon_live_probe.dart` performs exactly one GET to `/backend-anon/models` with a freshly generated DSH UUID. It runs only with `[chatgpt-anon-live-probe]`. CI run `49025020789` returned HTTP 200 and five models (`gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, `auto`) from the runner; this does not prove Android or inference access.

The one-shot `chatgpt_anon_generation_probe.dart` sends a single short text prompt with DSH identity only. It runs only with `[chatgpt-anon-generation-probe]`, has no retry, and reports 403/429 distinctly. The first run returned HTTP 403 `Unusual activity has been detected from your device` (server correlation id `6fbd9bc6-546d-4ca9-819f-279e2902e709`). Do not rerun or change network/identity to evade this refusal. The catalogue GET remains HTTP 200; anonymous inference is blocked and no account-plan quota attribution is available.

## Local bridge regression coverage

The Flutter test suite now exercises the actual loopback HTTP server with a mocked upstream client:
- bearer-key enforcement and live model-list projection;
- distinct upstream 403 and 429 propagation;
- rejection of function tools before any upstream conversation POST;
- SSE assistant text translated into OpenAI Chat Completions chunks and [DONE].

These tests do not contact the anonymous endpoint. The one live POST attempt returned HTTP 403 with an unusual-activity message; do not retry or attempt identity/network evasion. The model-list GET had returned HTTP 200 with five models from the CI runner. Live generation remains blocked/unconfirmed.


## Latest CI and status

- Runtime-only CI run 49027507510 passed on source SHA fde6fb5146e5820f8e493b9b7390240a712473b6. The Flutter protocol and loopback bridge suite passed 21/21 tests; ARM64 Android runtime build and runtime-upgrade contract passed. APK packaging was intentionally skipped.
- The local provider route is now labelled as "generation not yet verified" until a successful turn. Upstream 403/429 failures are surfaced in the DSH status; a later successful mocked turn clears the error.
- The one live anonymous conversation POST was rejected with HTTP 403 unusual activity. No retry or identity/network evasion. Live generation remains blocked/unconfirmed.


## Primary-route integration update — 2026-12-14

The installer now initializes the Anonymous runtime at app startup. When the local DSH engine becomes available, an already configured Anonymous bridge is restored and its loopback provider endpoint is refreshed. After the provider's route appears in the live DSH model catalog, the runtime attempts a one-time new-chat default selection through the host's `agent-default-model` settings. It marks that selection complete only after reading the chosen provider/model back from the host. A later manual model choice is not overwritten.

This is still a custom OpenAI-compatible route inside DSH, not a replacement of the native ChatGPT OAuth/account identity. The route becomes the default model route for new chats; existing sessions retain their own model selection. If the host model catalog or settings cannot confirm the selection, the provider remains registered and can be selected manually.

Validation pending: the runtime-only workflow must apply the updated installer and compile/test the Flutter integration. No new live inference probe was made. The previously observed single HTTP 403 remains the only live generation evidence.


## Runtime-only validation — 2026-12-14

The updated startup/default-route integration is now validated by workflow `49167091154` on source SHA `35ca1acb983d8422ced8214902c6f9b5f530aafc` (SUCCESS). The installer applied, 22/22 Anonymous protocol/runtime Flutter tests passed, 131/131 localization/regression tests passed, 48/48 real DSH auth-bridge smoke tests passed, and the ARM64 runtime built successfully as `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`. The runtime upgrade contract and exclusion of Antigravity runtime also passed.

The run skipped live Anonymous model and generation probes, APK packaging/signing/release, and all device operations. Its source-tree artifact is not an APK. The previous single HTTP 403 remains the only live inference evidence.

Current adapter behavior: each DSH OpenAI-compatible request contains the full message history, which is normalized into a single text transcript. The Flutter adapter starts a fresh upstream Anonymous conversation for each request. Context is therefore forwarded, but native upstream conversation ID/assistant-parent continuity is not persisted. Function tools and multimodal message parts are explicitly rejected. Next engineering step is to inspect whether DSH exposes a stable thread ID; only then should per-thread upstream session state be added, to avoid mixing separate chats.


## Per-session conversation continuity — 2026-12-14

The loopback provider now receives the DSH-owned Session id through the official `llm-pi-ai/request-headers` waterfall in the bundled `dsh-go-bridge`. The listener is restricted to the local `127.0.0.1:<port>/v1` route and preserves an explicitly supplied header. The Flutter bridge keeps at most 128 in-memory upstream session states, keyed by DSH Session id. A new session sends the complete message history; later turns send only the newest user message with the upstream conversation id and previous assistant message id. Concurrent requests within one DSH Session are rejected with 409 rather than mixed; failures/cancellation clear upstream state so a later request safely restarts from the full DSH history. Disabling the provider clears the map.

This path passed runtime-only workflow `49168458909` on source SHA `136fbe0ff2565827035e10e36cb8fecdd80108f0`: Node header tests 3/3, Flutter Anonymous tests 25/25, localization 131/131, host DSH auth bridge smoke/SIWC tests 48/48, and ARM64 runtime build. Live Anonymous generation was not probed and remains unconfirmed (last real result HTTP 403). APK packaging and device testing were skipped.


## Legacy endpoint status and next transport candidate — 2026-12-14

The existing Flutter transport still targets the legacy Android `backend-anon/conversation` endpoint. Our only real generation attempt returned HTTP 403 `Unusual activity`. A public community issue reports the same failure on the legacy endpoint since 2026-03-24, and current `xtekky/gpt4free` source states that the old anonymous JSON endpoint no longer serves unauthenticated requests. These are external community observations, not an official OpenAI root-cause statement; the exact cause of our response remains unproven.

The candidate replacement is ChatGPT's guest `web-mobile` surface under `chatgpt.com/unauth-mweb/`. Community source documents a requirements prepare/finalize flow, conversation prepare, and conversation updates returning HTML partial updates rather than the old JSON SSE stream. DSH already depends on `webview_flutter`. Next research is a browser-backed guest route where the official page performs its own flow and the user can complete any challenge; do not implement third-party proof-token/Turnstile solvers. Streaming must be verified, not assumed.
