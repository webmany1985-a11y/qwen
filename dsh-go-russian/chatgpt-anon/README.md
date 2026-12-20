# ChatGPT Anonymous — archived research (not an active DSH provider)

> **Superseded on 2026-12-16.** This directory, scripts and probe records are retained as historical technical evidence only. The owner-approved ChatGPT integration decision excludes Anonymous/guest endpoints as an active DSH solution. The active DSH build must not apply `apply-chatgpt-anon.py`, copy these modules into the pinned DSH source, register the provider or UI, patch runtime compaction/session handling, run its tests as active-provider validation, or execute its live probes.

## Historical experimental architecture (not active)

The earlier prototype was integrated into ordinary DSH chat through a local OpenAI-compatible loopback provider. That integration is no longer part of the active DSH build and is not evidence of a working ChatGPT consumer-account route.

**WebView is not used.** The experimental guest WebView transport, page driver, Android plugin, and related runtime/UI wiring have been removed from the source overlay and installer. The installer also removes stale generated WebView files and registrations from an existing pinned DSH source tree.

**SIWC/OAuth is not part of this Anonymous route.** Do not substitute account login, Codex, or another provider.

## Request path

1. The Flutter runtime creates a persistent DSH-generated UUID in `OAI-Device-Id`; it does not claim to be the official Android app and does not manufacture Play Integrity or Sentinel values.
2. The runtime requests the actual model catalogue from `android.chat.openai.com/backend-anon/models`.
3. It registers a local provider at `http://127.0.0.1:<ephemeral-port>/v1`, protected by a random local bearer key.
4. The DSH bridge forwards its durable Session ID as `x-deepseek-harness-session-id` only to this loopback route.
5. The runtime keeps isolated in-memory upstream `conversation_id` and `parent_message_id` values per DSH Session, bounded to 128 sessions.
6. The upstream conversation SSE stream is parsed and converted to OpenAI Chat Completions chunks for the normal DSH chat composer.

Only text prompts are supported. Function tools and unsupported response formats are rejected explicitly. If upstream rewrites text after streaming starts, the bridge fails closed because OpenAI deltas cannot retract previously emitted tokens.

## Direct upstream endpoints

- `GET /backend-anon/models` — actual Anonymous model catalogue.
- `POST /backend-anon/conversation/init` — legacy init/limits response used by the direct client.
- `POST /backend-anon/conversation` — legacy Anonymous conversation request, parsed as SSE.

No automatic retries are made for generation. HTTP 403 and 429 remain distinct and are surfaced to DSH.

## Confirmed live evidence and limitations

- A historical CI-runner model-list probe returned HTTP 200 with five models: `gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, and `auto`. This is evidence for the catalogue GET only, not inference.
- The one recorded live generation POST returned HTTP 403 with an `Unusual activity` response. No assistant answer was received.
- Do not repeat the same failed POST unchanged. Do not change identity, network, region, or device settings to evade that refusal.
- The exact cause of the 403 is not established. Do not describe it as a proven entitlement, quota, account, or attestation failure.
- Structured quota data is not confirmed. Only display fields actually returned by the direct init endpoint.

## Source files

- `chatgpt_anon_protocol.dart`: request DTOs, model parsing, SSE framing, bounded body reads, delta application, and text extraction.
- `chatgpt_anon_client.dart`: direct Anonymous HTTP transport and SSE parser.
- `chatgpt_anon_runtime.dart`: local loopback bridge, bearer auth, DSH provider registration, session mapping, cancellation and lifecycle.
- `chatgpt_anon_page.dart`: Anonymous route status, connection controls, model catalogue and returned limit information.
- `chatgpt_anon_protocol_test.dart`: protocol regressions.
- `chatgpt_anon_runtime_test.dart`: mocked loopback/upstream integration tests.
- `dsh_session_header.mjs`: forwards DSH's durable session ID to the local Anonymous route.
- `../scripts/apply-chatgpt-anon.py`: idempotently installs the direct client and bridge into the pinned DSH tree and removes stale experimental WebView artifacts.

## Historical validation policy

All test counts, endpoint responses and workflow links below are historical research evidence. They do not establish an active DSH provider, consumer-account entitlement, or real ChatGPT generation. The current build workflow deliberately excludes this directory and its installer. Do not run live probes or revive this route without a new explicit owner decision that supersedes the 2026-12-16 integration decision.

## New direct Anonymous endpoint candidate — research only

Third-party reverse-engineered sources currently describe a newer direct HTTP chain:

- `POST /backend-anon/sentinel/chat-requirements`
- `POST /backend-anon/f/conversation/prepare`
- `POST /backend-anon/f/conversation` (SSE)

This differs from the legacy `/backend-anon/conversation` path used by the current DSH client. It is not an official OpenAI API contract and is not implemented yet.

`chatgpt_anon_sentinel_probe.mjs` is an opt-in, one-shot requirements-only diagnostic. It fetches the public landing page for the current build ID, then makes one Sentinel requirements POST with a DSH-owned UUID and `p: null`. It does not send cookies, account credentials, browser fingerprint headers, Sentinel/Turnstile values, or fabricated browser context; it does not solve a challenge, retry, or send a conversation. Run only with workflow marker `[chatgpt-anon-sentinel-probe]`.

### Latest probe result (2026-12-14)

The plain DSH HTTP diagnostic reached the landing page (HTTP 200, build ID present) and the Sentinel requirements endpoint (HTTP 200, no Cloudflare mitigation). Sending `p: null` returned a requirements token, a proof-of-work challenge, and a Turnstile object. This proves only that the requirements endpoint is reachable; it does not prove that the conversation prepare or generation endpoints accept the DSH client. No proof was solved and no conversation was sent.

The next diagnostic is a no-message `/backend-anon/f/conversation/prepare` request with honest DSH headers and without Sentinel proof, Turnstile, browser fingerprint, cookies, or TLS impersonation. It will only test whether a conduit token can be obtained; no prompt or inference will be sent.


### No-message conduit prepare result (2026-12-14)

A separate plain-HTTP diagnostic then called `POST https://chatgpt.com/backend-anon/f/conversation/prepare` with a minimal no-message payload and truthful DSH headers. The landing GET returned HTTP 200 and the prepare endpoint returned HTTP 200 with a `conduit_token`. No Sentinel, proof-of-work, Turnstile, cookie, browser-fingerprint, proxy, or TLS-impersonation data was sent. The token value was not logged or persisted. No prompt or inference request was sent. See workflow run [49245032160](https://github.com/webmany1985-a11y/qwen/actions/runs/49245032160) and `chatgpt_anon_prepare_probe.mjs`.

This confirms only that the no-message conduit handshake works over plain DSH HTTP. The final `/backend-anon/f/conversation` request, its required Sentinel fields, and real generation remain unverified. The Flutter client still uses the legacy `android.chat.openai.com/backend-anon/conversation` path; the new chain is research-only until a guarded live inference probe succeeds.


### Direct challenge-gate results (2026-12-14)

The follow-up probes confirmed that the new direct endpoints are reachable but do not currently provide an unchallenged generation path:

- `POST /backend-anon/sentinel/chat-requirements` returned HTTP 200 and a token, but the server explicitly reported `force_login=true`, `proofofwork.required=true`, `turnstile.required=true`, and `so.required=true`. The persona was `chatgpt-noauth`. The no-message `/backend-anon/f/conversation/prepare` still returned HTTP 200 with a conduit token.
- The guarded generation probe checks these flags conservatively and skipped before sending any prompt. No request to `/backend-anon/f/conversation` was made.
- The `/unauth-mweb/sentinel/chat-requirements/prepare` and `finalize` requests both returned HTTP 200, but PoW, Turnstile and `so` were explicitly required. An attempted `/unauth-mweb/conversation/prepare` with a `clientContextualInfo` object returned HTTP 400 (`Invalid clientContextualInfo`); a later no-context request returned HTTP 200 with a conduit token. No-prompt `conversation/updates` still returned HTTP 409.
- No challenge was solved, no browser/device identity was spoofed, no proxy rotation was used, and no prompt was sent. These two endpoint variants are not currently usable under the Anonymous-only, no-WebView, no-challenge-solving requirements. This does not prove that every possible Anonymous route is unavailable; further direct-route research remains open.

Probe evidence: [Sentinel/conduit run 49245721294](https://github.com/webmany1985-a11y/qwen/actions/runs/49245721294), [guarded generation run 49246151263](https://github.com/webmany1985-a11y/qwen/actions/runs/49246151263), [MWeb conversation-prepare run 49245671130](https://github.com/webmany1985-a11y/qwen/actions/runs/49245671130), and [MWeb error-text run 49245784180](https://github.com/webmany1985-a11y/qwen/actions/runs/49245784180).


### MWeb follow-up (2026-12-14)

A later no-context probe refined the earlier `Invalid clientContextualInfo` result: the MWeb `conversation/prepare` endpoint returns HTTP 200 with a conduit token when the request omits `clientContextualInfo` entirely. Supplying the attempted DSH/native object in that field returns HTTP 400; do not invent browser dimensions, browser push capability, or `app_name=chatgpt.com` to satisfy it.

This still does not make MWeb a usable DSH transport. Its requirements prepare response marks proof-of-work, Turnstile and `so` as required, and finalize reports `force_login=true`. The guarded probe stops before any prompt. A no-prompt `conversation/updates` request after prepare returned HTTP 409 with an empty body; this is not an inference test. No real prompt, conversation update, browser emulation, or challenge-solving was performed. See [guarded MWeb probe 49246545057](https://github.com/webmany1985-a11y/qwen/actions/runs/49246545057) and [no-prompt direct diagnostics 49246625622](https://github.com/webmany1985-a11y/qwen/actions/runs/49246625622).

The MWeb diagnostic's initial HTML-block regex syntax error was corrected; the current probe passes Node syntax validation and refuses generation unless the server explicitly reports `force_login=false`, persona `chatgpt-noauth`, and no required/unknown PoW, Turnstile, `so`, or Arkose challenge.


### Runtime-only CI verification (2026-12-14)

The follow-up runs `49244757934`, `49244843683`, and `49244933785` all completed successfully on their recorded SHAs. They passed Android Kotlin compilation, ChatGPT Anonymous bridge/session tests, relevant localization regressions, ARM64 runtime build, runtime-upgrade contract, and real DSH auth-bridge smoke. Sentinel/MWeb diagnostic steps also completed. APK packaging, signing, hash verification and upload were skipped. These CI results validate build/runtime seams only; they do not establish that ChatGPT Anonymous returns a real model response. Run `49245246102` was still running at ARM64 runtime build on its own SHA at the last check.


### Physical Android network result (2026-12-14)

Read-only probes from the actual Android device reproduced the CI result: direct Anonymous Sentinel requirements returned HTTP 200 but `force_login=true` and PoW, Turnstile, and `so` all required; direct no-message conduit prepare returned 200. MWeb requirements finalize also returned 200 with `force_login=true`; no-context MWeb conversation prepare returned 200 with a conduit token. MWeb updates after prepare, with no prompt and no challenge data, returned HTTP 409 with an empty body. No prompt or challenge response was sent.

The legacy Android model catalogue and `conversation/init` still return HTTP 200 on the phone network; the catalogue lists `gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, and `auto`. This confirms catalogue/limits access only, not inference. The current blocker is the explicit Anonymous requirements gate, not a CI-only network issue. See the latest phone evidence recorded in `PROGRESS.md` and the active plan.


### Model catalogue and usage preflight (2026-12-14)

Both current `chatgpt.com/backend-anon/models?iim=false&is_gizmo=false` and legacy `android.chat.openai.com/backend-anon/models` return HTTP 200 without a custom User-Agent and expose the same five model slugs: `gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, `auto`. The current parser already understands the returned model fields; no catalogue code change is needed. The legacy `conversation/init` preflight also returns HTTP 200 with default model `auto` and three non-chat `limits_progress` entries.

The phone's returned feature limits are for image generation, deep research, file upload, paste-to-file and dictation; no text-chat remaining quota was exposed. In particular, `image_gen limit=0` is not a text-chat quota. The current generation blocker remains the explicit Sentinel gate (`force_login=true`, PoW/Turnstile/`so` required), not a demonstrated chat-quota exhaustion.


### Model picker availability and cookie check (2026-12-14)

The live model catalogue sets `enable_infer=false` on all model records, but its `versions` array explicitly marks `gpt-6` and `auto` as enabled; the Instant preset points to `gpt-6`. The bridge now follows `versions.enabled/slugs` and therefore exposes `gpt-6` and `auto`, rather than treating `enable_infer` as a general chat gate. Older responses without `versions` retain the old model-list fallback.

The legacy `conversation/init` response sets Cloudflare cookies `__cf_bm`, `__cflb`, `_cfuvid`. A no-message POST to legacy `/backend-anon/conversation` returned HTTP 403 both with and without those server-issued cookies. Cookie persistence alone does not solve the legacy refusal. No prompt was sent.


### Legacy Android generation result (2026-12-14)

A single physical-Android direct generation attempt was made against the legacy `/backend-anon/conversation` route after fetching the public build ID, collecting server-issued cookies in memory, and receiving HTTP 200 from `conversation/init`. It used the DSH request shape and model `auto`, without account cookies, Sentinel values, PoW, Turnstile, proxy, browser identity or WebView. The generation POST returned HTTP 403 with the `Unusual activity` response, zero SSE data frames and no assistant answer. This is not a quota failure: the init response exposed no text-chat remaining quota, and the 403 persisted with build ID and cookies. Do not repeat this request unchanged.

The DSH client now distinguishes this response as `unusual_activity` instead of generic `forbidden_or_ineligible`. The current model picker uses `versions.enabled/slugs` to expose `gpt-6` and `auto`; the top-level `enable_infer=false` flag is not a reliable availability gate.

**CI identity correction:** earlier Node probes used an Android-labelled User-Agent while running on GitHub Actions. That was inaccurate and those results are not Android-device evidence. The custom User-Agent was removed from CI probes and they were rerun with the runtime's default identity; the Sentinel force-login and challenge requirements remained. Separate phone-channel tasks provide the actual Android-network evidence.


### Web-host legacy endpoint check (2026-12-14)

The legacy /backend-anon/conversation route was also tested on chatgpt.com: landing and conversation/init returned HTTP 200, but an empty-messages POST returned HTTP 403 both without cookies and with server-issued cookies. This matches the Android-host result. The old route is not rescued by switching from android.chat.openai.com to chatgpt.com, nor by retaining the standard Cloudflare cookies.

The bridge now classifies a 403 body containing Unusual activity as unusual_activity and surfaces it as an upstream restriction distinct from DSH-local quota or transport errors. The model picker uses versions.enabled/slugs and exposes gpt-6 and auto.


### APK artifact status (2026-12-14)

The only newly completed APK workflow found is run 49227665600 on rejected WebView source SHA 42d8a4ddd23e0bbfe2567b6faf5066a8372504a5. Its artifact 16725788201 is not approved and must not be installed or distributed. No APK has been packaged from the current Anonymous-only source. The older 49169473065 APK predates the WebView transport and the current Anonymous work, so it is not current either.



## Reference parity currently ported

The direct DSH client has now ported the independent, non-attestation parts of `lordmacu/chatgpt_free`:

- Legacy model aliases are resolved to backend slugs and checked against the live model catalogue.
- Translation uses the reference language-learning endpoint and its camelCase language-code fields.
- Conversation detail is fetched with the same DSH device ID; the parent-linked history parser restores chronological user/assistant turns and title.
- Session conversation/parent cursors, JSON-mode state, and generated titles persist per DSH device + DSH session. Failed turns roll back cursor, JSON-mode and title state to the last confirmed turn.
- Citation metadata is restricted to HTTP/HTTPS links, deduplicated and appended to completed replies.
- Reference turn options are exposed through the local Chat Completions bridge: `force_use_search`, `force_use_tools`, `force_use_canvas`, `thinking_effort` (`standard`, `extended`, `max`) and `service_tier` (`standard`, `priority`). Invalid values fail locally before an upstream generation request.
- Empty conversation control IDs and empty titles are ignored; accepted titles are trimmed.

These are DSH source-level changes with mocked protocol/integration regressions. They do not prove that the real upstream generation endpoint accepts DSH.

## Updated upstream route audit

The reference implementation's legacy Android endpoint family (`android.chat.openai.com/backend-anon/conversation`) is no longer a viable inference path in the current environment: the previously recorded DSH request returned HTTP 403 `Unusual activity`. Recent public reverse-engineered sources also describe the classic anonymous conversation route as retired and use the newer `chatgpt.com/backend-anon/f/conversation` chain instead:

- [gpt4free OpenaiChat implementation](https://github.com/xtekky/gpt4free/blob/main/g4f/Provider/needs_auth/OpenaiChat.py) documents the web-mobile guest surface and the retired classic endpoint.
- [Rafix4x/chatgpt-api](https://github.com/Rafix4x/chatgpt-api) documents the Sentinel requirements -> conduit prepare -> conversation SSE chain.
- [itsmejrb1/chatgpt-anon-api](https://github.com/itsmejrb1/chatgpt-anon-api) documents the same chain and explicitly uses PoW/Turnstile challenge solving.

The current DSH no-message prepare probe confirms a conduit token can be obtained, but the live requirements response reports `force_login=true` and PoW, Turnstile and `so` required. MWeb requirements finalize likewise reports `force_login=true` and required challenge flags. No prompt has been sent to either route. The third-party implementations' challenge solvers, browser/device impersonation, synthetic attestation, cookies and proxy/egress rotation are not copied into DSH. The next valid route must accept a truthful DSH client without those mechanisms; otherwise the exact blocker is recorded and research continues.


The bridge also preserves upstream turn completion semantics: reference finish details are normalized to OpenAI finish reasons (`max_tokens` → `length`, safety/content filtering → `content_filter`, normal completion → `stop`) for both streamed and non-streamed Chat Completions.


For `response_format: {type: json_object}`, the bridge now ports the reference JSON extraction behavior: it removes a leading Markdown fence, extracts a valid outer object/array when prose surrounds it, and rejects non-JSON replies. JSON-mode streaming is buffered until validation so raw prose/fences are never emitted as if they were valid JSON. Citation footers are omitted in JSON mode to preserve valid JSON. The upstream conversation cursor remains committed if local JSON decoding fails after the upstream turn has completed.


Plain-text file context can be passed through the local bridge as a bounded `text_attachments` array of `{name, content}` objects. It accepts up to 16 files, 256 KiB per file and 1 MiB combined; binary/image attachments are rejected rather than silently misrepresented. Each file is labeled and inserted into the prompt before the current turn, matching the reference's text-only attachment behavior.


Conversation history now also joins all textual message parts, strips private-use markers before display, and preserves each assistant message's validated HTTP/HTTPS citations in the returned history object.


The diagnostics page now shows each model's reasoning type, enabled server-side tools, inference availability/unavailability reason, and context window rather than only its slug.


## Device reset and quota behavior

The reference session's `rotateDevice()` replaces its device ID after an hourly cap and `reset()` calls that rotation before clearing history. DSH intentionally does not rotate device IDs or clear a quota bucket. Starting a new DSH session ID creates a fresh conversation cursor while retaining the same persisted DSH device identity and upstream quota accounting. This keeps conversation reset separate from quota reset.


The authenticated `GET /v1/models` response includes the reference model capability fields (`reasoning_type`, `enabled_tools`, `enabled_for_inference`, `unavailable_reason`, and `context_window`). Restored assistant history entries also retain their model slug and normalized finish reason alongside citations.


### Android-host requirements preflight (2026-12-14)

The provider page now has an optional **Проверить Android Anonymous (без prompt)** diagnostic. It makes exactly one requirements-only POST to `android.chat.openai.com/backend-anon/sentinel/chat-requirements` from the actual Android app process, using the existing persisted DSH device ID, truthful `OAI-Client-Type: android`, DSH User-Agent, `Accept: text/event-stream`, and an empty JSON object body. It does not send `OAI-Package-Name`, official ChatGPT headers, `oai-client-version`, Play Integrity, cookies, browser context, Sentinel/PoW/Turnstile/Arkose values, or a prompt. It does not call conversation prepare or generation.

The result displays only HTTP status, persona, force-login, token presence, challenge presence/required flags, and a safe error code. Token values and response bodies are not stored or displayed. It reuses `chatgpt_anon_device_id`; if no persisted ID exists, it refuses rather than creating a new identity. A successful requirements response is not proof of generation availability; the next step remains separately gated.

### DSH-local compaction budget for GPT-6 and Auto (2026-12-15)

The DSH custom route `custom-chatgpt-anonymous-dsh` now gives the enabled `gpt-6` and `auto` model entries an explicit local completion reservation of 8,192 tokens while preserving the catalogue-derived context window. The pinned `dsh-compaction-basic@0.2.2-rc.1` runtime applies a route-scoped `headroomTokens: 4096` and summary-output `maxTokens: 4096` policy for those two model IDs only. An explicit per-model `modelPolicies` override still takes precedence; unrelated providers and other model IDs retain the package defaults.

These values are DSH-side budgeting controls. The Anonymous loopback bridge does not forward the OpenAI `max_tokens` field to the upstream endpoint. This change addresses the local model-switch compaction budget only; it does not establish that inference is accepted by the server and does not change the separately recorded historical HTTP 403 `Unusual activity` result. CI verification is required before treating the runtime patch as confirmed.
