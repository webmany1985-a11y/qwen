# DSH ChatGPT Anonymous — Checkpoint 2026-12-14

## Purpose and current objective

Continue the owner's DSH project autonomously. The only active ChatGPT objective is to make **ChatGPT Anonymous work in an ordinary DSH chat**. Do not drift back to SIWC/OAuth, WebView, another provider, or a mock-only substitute.

The owner explicitly corrected the assistant for independently excluding `lordmacu/chatgpt_free` and directed that its implementation be continued. It is an active reference, not a closed option. Port its independently useful protocol/session features and verify them in DSH. The public reference is reverse-engineered, not an official OpenAI contract.

## Repository integrity

- Repository: `webmany1985-a11y/qwen`
- Working branch: `dsh-go-russian-integration`
- Latest branch HEAD at checkpoint: `77d9dad6bf2de823f335779fb3144bfeee6606bd`
- HEAD before this implementation batch: `7d4ed75322a1a4c1f8358180e0081d0cae6c7968`
- Changes relative to that baseline are limited to:
  - `.github/workflows/dsh-go-russian-apply.yml` (CI marker gate only);
  - `DSH-SESSION-LEDGER.md` (append-only journal);
  - `dsh-go-russian/chatgpt-anon/PROGRESS.md` (append-only progress);
  - `chatgpt_anon_client.dart`;
  - `chatgpt_anon_runtime.dart`;
  - `chatgpt_anon_protocol.dart`;
  - `chatgpt_anon_page.dart`;
  - `chatgpt_anon_protocol_test.dart`;
  - `chatgpt_anon_runtime_test.dart`.
- No other source paths changed in this batch. The installer already maps all six Dart source/test files into the upstream DSH tree; this was verified by reading `dsh-go-russian/scripts/apply-chatgpt-anon.py`.
- No APK was built or installed. No device settings were changed. No live endpoint was called, no generation prompt was sent, no challenge was solved, and no user quota was consumed.

## Active plan and hard project constraints

The current plan is `docs/DSH-CHATGPT-EXECUTION-PLAN-2026-12-14.md`, version 3.0. It supersedes the December 11 plan and any older SIWC/WebView instructions.

- Stage C remains open: identify and implement a direct Anonymous transport that genuinely returns an assistant answer.
- ChatGPT-specific WebView transport is prohibited.
- SIWC/OAuth is not the active goal.
- Do not fabricate Play Integrity/Sentinel attestation, package/app identity, or device identity; do not solve PoW/Turnstile or impersonate browser fingerprints; do not rotate proxies/device IDs to evade quotas.
- Do not build/package an APK until the approved transport and source/runtime gates justify Stage D.
- Mock tests validate DSH code, not upstream availability.
- Do not repeat the unchanged legacy generation POST. Do not send a prompt while the current Sentinel/MWeb challenge gate remains unresolved.
- The owner controls project goals and technical choices. Do not independently discard a reference or option; report facts and continue permitted implementation.

## Work completed in this batch

### Reference transport headers

Ported from `lordmacu/chatgpt_free`:
- `X-OpenAI-Target-Path` for models, limits, conversation, and translation requests;
- `Accept-Language: en-US,en;q=0.9`;
- per-turn fresh `oai-session-id`, `x-oai-convo-session-id`, `x-oai-turn-trace-id`;
- SSE Accept and `Cache-Control: no-cache`.

Not ported: static `X-Sentinel-Payload` failure blob, false Android/package/client identity, emulator-shaped User-Agent, and quota/device-ID rotation. Those conflict with the active plan's truthful-identity and no-quota-evasion requirements.

### Translation

- Added `ChatGptAnonClient.translate()` for `/backend-anon/language-learning-block/translate`.
- Uses camelCase `targetLanguageCode` and optional `sourceLanguageCode`.
- Added authenticated local loopback route `POST /v1/translate`; local JSON is `text`, `target_language`, optional `source_language`.
- Uses a dedicated utility device ID separate from the chat device ID.
- Empty text/target is rejected locally; upstream language validation is preserved. No guessed language allowlist is shipped. Upstream HTTP 400 is surfaced as local HTTP 400 with its detail.
- No live translation call has been made from DSH.

### Session continuity and rollback

- Persists versioned `conversation_id` and `parent_message_id` in SharedPreferences, keyed by DSH's persisted anonymous device ID and DSH session ID.
- Restores cursor before a continuing turn after runtime/process restart.
- Persists only after a fully completed successful answer.
- Failed/partial turns roll back to the last confirmed cursor.
- Corrupt/unavailable stored cursor falls back to a fresh conversation rather than blocking chat.
- Concurrency marks the DSH session busy before asynchronous restore.
- Regression tests cover restart restore and interrupted partial-stream rollback.

### Model aliases and limits

- Legacy aliases: `gpt-4o -> auto`, `gpt-4o-mini -> gpt-5-3-mini`, `gpt-4 -> gpt-5-5`, `gpt-3.5-turbo -> gpt-5-3-mini`.
- Every alias is still checked against the live enabled model catalogue. Aliases do not enable unavailable slugs.
- Provider page displays `limits_progress`, `model_limits`, and `blocked_features`.
- Client now captures `conversation_detail_metadata` SSE frames and passes them in `ChatGptAnonTextDelta.limitsSnapshot`; runtime updates the live limits snapshot so the page refreshes during a real turn.

### Error handling

- Malformed model/limits/translation JSON yields stable protocol error codes with at most a 300-character body excerpt.
- HTTP 400 and 422 are classified as invalid request.
- Local chat/translation routes preserve upstream 400 rather than converting it to 502.
- 403 Unusual activity remains distinct from generic forbidden/eligibility and 429 rate limiting.

## Exact source blob SHAs at checkpoint

| File | Blob SHA |
|---|---|
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_client.dart` | `12d385d6ce5cc88a7ad672e809a82e24be42a37e` |
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime.dart` | `60917db32419a69579272161ae61be0768408e98` |
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_protocol.dart` | `ef30774487961f437ef885039cfaf390484be926` |
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_page.dart` | `75ff72bdfded650404e9174ec22d39289b66d330` |
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_protocol_test.dart` | `b025e781b566ecda2edc8d759a55b1862aebeb4d4` |
| `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime_test.dart` | `e5f582bfd28d260bb224507b406479a88bc6bccc` |
| `dsh-go-russian/chatgpt-anon/PROGRESS.md` | `f9d8c5e6bbd58a6116f321b6be53d22123a5e279` |
| `DSH-SESSION-LEDGER.md` | `d8ea7003db21f6c6b1cd73ee6622f0bca5be7e4e` |

## CI and test evidence

All runs use the same workflow marker `anon-reference-transport-ci`. This marker runs source tests and ARM64 runtime checks but skips APK packaging/signing/publication. The workflow push path filter excludes root `DSH-SESSION-LEDGER.md`; to trigger CI, the marker commit must touch `dsh-go-russian/chatgpt-anon/**`.

Terminal SUCCESS runs:
- `49256148959`, SHA `068dd5bb46b61b9d72f3c52b2612b84d19a80fc0`: Kotlin compile, Anonymous session-header seam, Flutter protocol/runtime tests, localization, ARM64 runtime, runtime-upgrade contract, Antigravity exclusion, real DSH auth-bridge smoke. No APK. Artifact only: integrated source `16736133326`, digest `sha256:3c999162e18b966992a09417e98a43c381bea9ca5ce3c48bc9d5e96e9e0e9176`.
- `49257632936`, SHA `67c51747f08568abe0a780b9b13e607b8e34850f`: full workflow SUCCESS; includes translation, durable session restore, aliases, catalogue gating, rollback tests. No APK. Artifact only: `16737651078`, digest `sha256:23714efcbeea29b6a02dd95873b7626d23454a297999113ea8dec559c540446a`.
- `49257770426`, SHA `61cb1efcc7d238ce72b3a4f3b73d100f63a0833e`: full workflow SUCCESS; additionally includes limits UI parity. No APK. Artifact only: `16737916028`, digest `sha256:a540a238af78ebe243bc20158264182f2e87365077e2147309e4fe792c649f93`.
- `49258369390`, SHA `6dd608d91d0d4a20c4b55e322c8a286eb81e8671`: full workflow SUCCESS; includes bounded malformed JSON diagnostics. No APK. Artifact only: `16737418911`, digest `sha256:8d4ecc2838849025f70e4ee4a37695a4de0d725a2b23627901ffc6420708f0bd`.

Active at checkpoint:
- `49259154178`, SHA `e18929588170cf2909d2576f1210bbef8ef2eb4b`, job `151548411807`: at ARM64 runtime build; Flutter protocol/runtime step had passed. Includes HTTP 400 preservation.
- `49260166394`, SHA `7da89619db6fa6a444272b5c2a153238e6509641`, job `151551872063`: at Android Kotlin compilation. Includes inline `conversation_detail_metadata` limits propagation and all prior code.
- Earlier completed runs `492561`, `492576`, `492577`, `492583` explicitly skipped live Anonymous probes and all APK/NDK/signing/packaging/hash/upload/release steps. Only integrated source artifacts were produced.

Do not claim the latest inline limits code or HTTP 400 changes are fully CI-verified until runs 492591 and 492601 reach terminal SUCCESS. Do not claim real Anonymous inference is working.

## Upstream status and reference freshness

- Current DSH direct client still targets `android.chat.openai.com/backend-anon/models`, `/conversation/init`, and legacy `/conversation`.
- December physical Android test: models and conversation init return 200; one exact legacy generation POST returns 403 `Unusual activity`, no SSE data and no assistant reply. Do not repeat unchanged request.
- New `backend-anon/f` and Sentinel requirements indicate `force_login=true` and PoW/Turnstile/`so` required. MWeb no-context prepare returns 200 with conduit token; no-prompt updates returned 409. No real prompt was sent on these routes.
- This is a confirmed blocker for the three checked variants, not proof that every Anonymous route is impossible.
- `lordmacu/chatgpt_free` latest main commit is `ad21eea487783c56574202aa4140d2ae5b782c2f`, last pushed 2026-08-21. Its README/live test is a reverse-engineered package claim; the live tests are tagged `live`, and the repository currently has zero GitHub Actions runs. Do not treat it as December 2026 upstream proof.
- Reference README says translation uses a separate utility ID and no chat allowance; target language codes are a measured fixed list, not a derivable standard, and package ships no allowlist. Unsupported targets return HTTP 400. DSH passes through server validation.

## Next actions

1. Poll runs `49259154178` and `49260166394` to terminal status. Inspect exact job steps, artifacts, and confirm APK steps skipped. Append results to `DSH-SESSION-LEDGER.md` (never rewrite history).
2. If a failure occurs, identify the exact failing test/step and fix only that issue; rerun CI on the new exact HEAD.
3. Continue porting useful reference behavior that fits the direct DSH client: review remaining history/title/citation/control-event semantics. Preserve strict malformed-frame behavior unless there is evidence to change it; do not blindly copy reference behavior.
4. Continue Stage C static discovery for a genuinely distinct direct Anonymous route. No WebView, SIWC/OAuth, fake attestation, browser impersonation, PoW/Turnstile solving, proxy rotation, or quota evasion.
5. Keep client/runtime unchanged with respect to upstream generation until a route is demonstrated to return a real answer under the plan's constraints. No APK until approved Stage D.

## First message for a new continuation

Continue DSH from `docs/DSH-CHATGPT-ANON-CHECKPOINT-2026-12-14.md`. First verify branch HEAD and append-only ledger, then poll CI runs `49259154178` and `49260166394` on their exact SHAs. Do not repeat research already recorded. Continue the `lordmacu/chatgpt_free` reference implementation without independently excluding it, keep the current plan's identity/challenge/quota constraints, and continue Stage C until a real Anonymous route is proven or its blocker is established.



## Checkpoint update — 2026-12-14 10:11 UTC

### New branch state

- Current branch HEAD: `b750d2430df35e6d9ec4cb3fdbc9673790cc8daf`.
- Runtime now uses the same dedicated utility/probe ID for model catalogue and translation, while generation and per-session limits continue to use the persistent chat device ID. Runtime blob: `667623c3e851c6e5e609e3ca93af91eaecd2d192`; regression test blob: `678490453c4f16dc7945c70f4707ae26ca127ade`.
- Inline `conversation_detail_metadata` assignment bug fixed: use backing field `_limits`, not nonexistent `_limitsSnapshot`.
- CI workflow now configures resilient Maven mirrors **before** Android Kotlin/Dart compile. The earlier mirror step was too late (after compile); the new step is inserted after Gradle setup and before compile. Workflow blob: `d1d1624d87f64d422e33f77b2906db909f742c80`.
- Latest progress blob: `7cb0d178700cd1b1b40da8ead2fbabca52a6a1b9`; ledger blob: `37a2d619d8fbae37c7188a91c80d2e78a119160a`.

### Additional CI results and failures

- Run `49259154178`, SHA `e18929588170cf2909d2576f1210bbef8ef2eb4b`, terminal SUCCESS. It validates HTTP 400 translation pass-through and earlier malformed JSON behavior, but predates inline limits and shared-probe changes. APK steps skipped; source artifact only.
- Run `49260166394`, SHA `7da89619db6fa6a444272b5c2a153238e6509641`, failed due a real Dart compile error: assigning to nonexistent `_limitsSnapshot`. Fixed in `0137b51198300d813a7df07f947ee6762b85a8e6`.
- Run `49261509818`, SHA `ae131326a963bc61363fa370ef24538593340510`, failed due Maven Central HTTP 429 resolving `org.gradle.kotlin.kotlin-dsl:6.4.2`. The mirror setup was excluded for the Anonymous marker and the later mirror step ran after compile. The workflow now adds mirrors before compile.
- Run `49262234686`, SHA `a454a5f1983866371bafa322dbcbd3e4035b1607`, still active at compile at last poll; it predates the precompile mirror step and may repeat the 429.
- New run `49262554123`, SHA `aff4fb3721de3f00f010f0599420a7f636e82819`, was active at Flutter setup at last poll. It includes the precompile mirror step and shared-probe change. Verify step 17 mirror configuration SUCCESS before compile, then Flutter tests and ARM64 runtime. APK steps remain excluded.

### First action on resume

Poll `49262554123` and confirm the new precompile mirror step actually runs before Kotlin/Dart compile. If mirrors work, verify the inline limits tests and full runtime checks. If it fails, inspect the exact dependency URL/status and adjust mirror strategy; do not misclassify infrastructure 429 as source failure.



## Checkpoint update — 2026-12-14 11:10 UTC

### Current repository state

- Branch: `dsh-go-russian-integration`.
- HEAD: `12b9446052125eb4a8fccda906e17be3da4ebbcc`.
- Active plan remains `docs/DSH-CHATGPT-EXECUTION-PLAN-2026-12-14.md`, version 3.0. Stage C is still open; do not revert to SIWC or WebView.
- Current source blobs:
  - `chatgpt_anon_client.dart`: `294a3145f5e0bf91b66886521c425080bb17cbf0` (one conversation method, one translation method, one send method; structural readback checked).
  - `chatgpt_anon_protocol.dart`: `9181f7e40ff07a581eb08084adeb4934f584ec85`.
  - `chatgpt_anon_runtime.dart`: `753c209cf066654fd1e12422479368e3c8f2f7ff`.
  - protocol tests: `406e365626dd89d461dc189b960e79e718bc5a6f`.
  - runtime tests: `a9bdcd2b8badda810f94a85ee66316647a01ed7f`.
  - progress: `90969b9b101adcf25ea68d0d81d3f8ba0f5252fc`.
- New implementation: same-device conversation detail fetch and parent-linked history parser; authenticated loopback `GET /v1/chat/history`; CORS preflight permits the DSH session header; persisted JSON-mode state with explicit retraction after restart (session storage v2, v1 compatible).
- New regressions: history parser chronology/cycle/malformed cases; client same-device GET and unsafe ID validation; runtime history retrieval, empty session, CORS preflight and JSON-mode retraction across runtime restart.
- Failed patch `e9b415bcf18213c5b071d0b925376579d65129c6` is recorded: its method insertion was split and made the client source invalid. Repaired from exact parent source in `02ab4bb42923e6fcf9ce07c01222cf1c60228afb`; current source structural readback confirms a single complete class and methods. Exact-HEAD CI must still confirm compilation.

### CI state

- Run `49262554123`, SHA `aff4fb3721de3f00f010f0599420a7f636e82819`, terminal SUCCESS: precompile Maven mirrors, Android Kotlin compile, Anonymous session-header seam, 41 Anonymous protocol/runtime tests, 131 related Flutter tests, ARM64 runtime build, upgrade contract, Antigravity exclusion and DSH auth-bridge smoke passed. Only source artifact; APK/NDK/signing/package/release skipped.
- Run `49272437921`, SHA `598aa6aafb242239308ac04cdae5f93dfcf80af2`, was in progress at Android Kotlin compile at last poll. It includes the session-vs-probe limits identity regression but predates history/JSON changes.
- New run `49273586900` is in progress on the latest source/marker SHA `12b9446052125eb4a8fccda906e17be3da4ebbcc`. Poll to terminal; inspect the Dart/Flutter test result for the new history and JSON-mode tests, Android compile, ARM64 runtime, auth smoke, and verify APK steps remain skipped.

### Next actions

1. Poll `49273586900` to terminal status and inspect the exact job log.
2. Fix any source/test failure and rerun on the new exact HEAD.
3. Continue reference parity review: conversation title propagation, citation/control events, text attachment semantics and JSON parsing behavior. Do not copy unsupported function/UI schema experiments into the DSH chat bridge.
4. Continue Stage C for a distinct direct Anonymous route. The legacy POST's 403 remains unresolved; no unchanged generation request was repeated. No live request/prompt/challenge/rotation was made in this stage.
5. Keep APK out of scope until Stage D requirements in the active plan are met.



## Checkpoint update — 2026-12-14 14:08 +03

### Current repository state
- Repository: `webmany1985-a11y/qwen`.
- Branch: `dsh-go-russian-integration`.
- Source/test HEAD before this checkpoint append: `a3f8805c8282d2c5a3486ca67290325928396fc5`; after append commits verify branch HEAD again.
- Active plan: `docs/DSH-CHATGPT-EXECUTION-PLAN-2026-12-14.md`, version 3.0. Stage C remains open. Anonymous-only; no WebView/SIWC pivot.
- Latest source/test blobs:
  - client `chatgpt_anon_client.dart`: `6bdf6840fe35dd95e367eae637defad802de44b9`;
  - runtime `chatgpt_anon_runtime.dart`: `1822a7d0110c142f02e08ce19fed4f5bfba9892f`;
  - protocol `chatgpt_anon_protocol.dart`: `a21830d835f15925f2e121dff3cfef74055e52e3`;
  - protocol tests: `673e9080af6b3b43c77e66c3dda9550c29ca5d42`;
  - runtime tests: `82ba6e6a2530814c49af6c3a9b2ef8c4e7c25fa1`.
- New verified-by-readback changes: citations parsed from assistant `content_references`, restricted to HTTP/HTTPS URLs and appended deduplicated to final replies; generated conversation titles captured and persisted in session storage v3; empty control IDs/titles ignored and titles trimmed; failed turns restore the previous title along with conversation ID, parent message ID and JSON-mode state.
- Regression tests now cover citation metadata and formatting, empty control events, title rollback after interrupted streaming, and title restoration after runtime restart when upstream history omits a title.
- Important exact source failure found and fixed: title state had not been restored in the catch path after a title_generation event. Fix commit `34b3dd3f5b45d043e5a979e42e67da19a36eafb1`; regression `6b8c32f041a6faf34346a65059c854d67bac8b38`. Empty control event guard commit `3fc7f72567b8c505b3f09b6b4bfb65f6ebb3c2e4`; regression `ea412315445df8cdfff693614d50ce21496fb35f`. Title restart test commit `a3f8805c8282d2c5a3486ca67290325928396fc5`.

### CI state
- Older run `49273586900` on SHA `12b9446052125eb4a8fccda906e17be3da4ebbcc`, job `151597839750`, was still `in_progress` at Kotlin compile at last poll; log tail stopped at 11:20 UTC. It predates the citation/title and rollback changes.
- Earlier successful run `49262554123` on SHA `aff4fb3721de3f00f010f0599420a7f636e82819` passed 41 Anonymous tests, 131 related Flutter tests, Kotlin compile, ARM64 runtime, upgrade contract and auth-bridge smoke, but predates history/JSON/citation/title work.
- No current exact-HEAD CI pass for the current source/test set. Must trigger `anon-reference-transport-ci` after docs/checkpoint updates and inspect terminal result. APK steps must remain skipped; this marker does not build an APK.

### Stage C / live upstream
- Old Android legacy generation POST previously returned 403 `Unusual activity`; do not repeat it unchanged.
- Direct `chatgpt.com/backend-anon/f/conversation/prepare` no-message handshake had a confirmed HTTP 200 / conduit token in an earlier diagnostic. This does not prove inference. Requirements and MWeb routes had required PoW/Turnstile/so and/or force_login gates; no challenge solver, fake identity, proxy rotation or browser emulation is permitted by the active plan.
- No live requests, prompt, challenge attempt or quota-consuming call occurred during this continuation.

### First action on resume
1. Verify branch HEAD and the last appended ledger/checkpoint/progress entries.
2. Poll old run `49273586900` only for its eventual terminal evidence; never apply its result to a later SHA.
3. Trigger fresh `anon-reference-transport-ci` on the latest source/test SHA; verify Flutter protocol/runtime suite, Kotlin compile, ARM64 runtime, auth smoke and source artifact; confirm APK steps skipped.
4. Continue Stage C research for a distinct direct Anonymous path; keep porting independently useful reference protocol features without treating mocks as proof of upstream inference.



## Checkpoint update — 2026-12-14, continued reference options port

### Current implementation
- Active branch: `dsh-go-russian-integration`; re-check exact HEAD on resume.
- Reference options from `lordmacu/chatgpt_free` are now ported through the DSH bridge:
  - `force_use_search`, `force_use_tools`, `force_use_canvas` (optional booleans);
  - `thinking_effort`: `standard`, `extended`, `max`;
  - `service_tier`: `standard`, `priority`.
- Invalid types/values fail locally before generation. Unspecified fields are omitted from upstream JSON.
- Implementation commits: protocol `b0ca600baefa23a3724207c819a73298ceb0595d`; client `b6dcd0fe068972340eaec98f0723c08e07822f48`; runtime `b0f02c72ebf3782762970de69d58460b3c403bb9`; protocol tests `382243ddcfe242a2120e4c67802190f8fe6932e8`; runtime tests `04a5849fa3f357ed6ab91d854baf043d94b3bd7a`.
- README updated with implemented parity and current route audit: `351574bea0e823aad0679f0e5b093861e9278d20`.
- Prior title/citation changes remain: generated titles persist across restart; failed turns restore previous title; citations restricted to HTTP/HTTPS and deduplicated.

### Latest upstream route evidence
- DSH no-message direct conduit prepare works (HTTP 200 + conduit token), but requirements reports `force_login=true` and PoW, Turnstile, `so` required. MWeb finalize reports same gate. No prompt or conversation generation sent.
- Public gpt4free `OpenaiChat.py` current blob `9ac1747fae6628894d48a003299c7100373b8931` describes legacy anonymous conversation route as no longer serving unauthenticated requests and uses the MWeb guest route.
- Public Rafix4x implementation inspected: it computes a fingerprint config and solves PoW; transport supports fingerprint profile, cookies and egress rotation. Public itsmejrb1 README describes VM fingerprint, PoW and Turnstile solving and IP rotation. None of those bypass/challenge/identity mechanisms were copied.
- Stage C remains open. Do not retry the old Android generation POST unchanged. Continue searching for a direct Anonymous route that accepts truthful DSH identity without solving required challenges or fabricating attestation.

### CI
- Run `49275287004`, SHA `4b49773a61c508273c4ae4160266fca4911ca308`, job `151603725149`, was in progress at Android Kotlin compile at last poll; its logs were unavailable through the log endpoint (`BlobNotFound`) while active. It predates the new turn-options implementation.
- No exact-HEAD CI pass yet for current options/tests. Next trigger must use `anon-reference-transport-ci` after documentation updates. Confirm APK packaging/signing/release steps remain skipped.

### First action on resume
1. Verify branch HEAD and append-only ledger/progress/checkpoint.
2. Poll runs `49275287004` and the next exact-HEAD marker run; only use results for their exact SHA.
3. Inspect Flutter protocol/runtime test output, Kotlin compile, ARM64 runtime, auth smoke and source artifact.
4. Continue independent Stage C work. No live prompt/challenge/rotation/APK/device action unless a new permitted hypothesis justifies it.



## Checkpoint update — upstream finish reason parity

- Active plan remains version 3.0; Stage C open; direct Anonymous only, no WebView/SIWC pivot.
- Ported reference finish-reason extraction from assistant message metadata. DSH now maps upstream max_tokens/length to OpenAI length, safety/content_filter to content_filter, tool_calls to tool_calls, and ordinary/unknown completion to stop. Both SSE terminal chunks and non-streamed completions receive the normalized reason.
- Implementation commits: protocol abe281a268509fc5d51a22c3df7b4d2fbc654164; client b5779421f495ec8e356df42473bef8d8bc3afa76; runtime f8b2615e8ba1ffc0ed9f60de84b6820e2ee1235b; protocol test b78e95381c5a46f3bb3c12368e90a0e014d38310; runtime test 7f32ac334345761f6fecc90cb857496ecb91f68d.
- Source blobs: protocol e972c062252a0b212b1c9b20dfbad073bbf56261; client 5e4e94e15d5884e66c00ca09ca9c2755cec6d4ce; runtime 3ceede3d9d40d8cebc4a36d8a3aeec7cd33b2486; protocol tests 4d152c37bbf1ad6cb3e01b415f094d059cffc0f8; runtime tests 805acabfa58a558ff3c16a3a2d720ef12c7c7a08.
- Exact-HEAD run 49276027775 (SHA 1ef9d28675b8a20018d2641a8b3041735dfb0a3d) remained in progress at Flutter setup; it predates finish-reason changes. Run 49275287004 (SHA 4b49773a61c508273c4ae4160266fca4911ca308) remained in progress at Kotlin compile; it also predates turn-options and finish-reason changes. Neither validates current code.
- New marker CI required after this checkpoint append; APK packaging/signing/release must remain skipped.
- Stage C remains blocked on the known requirements gate: direct prepare yields a conduit token, but requirements still report force_login=true and PoW/Turnstile/so required. Do not send a prompt or solve challenges. Public source audit supports the current legacy route retirement and challenge-gated new route.
- First action on resume: verify latest branch HEAD; poll the exact current marker run; inspect Flutter protocol/runtime suite, Kotlin compile, ARM64 runtime, auth smoke and artifacts; continue independent direct Anonymous route research.



## Checkpoint update — JSON response-format parity

- Ported the reference JSON reply extraction helper from lordmacu/chatgpt_free:
  - strips a leading Markdown code fence;
  - extracts a valid outer JSON object/array when prose surrounds it;
  - rejects non-JSON replies with protocol code invalid_json_reply and a bounded diagnostic excerpt.
- DSH response_format json_object now normalizes both streamed and non-streamed completions. Streamed JSON is buffered until validation; only normalized JSON is emitted. Citation footers are omitted in JSON mode.
- Important session correctness: upstream cursor and JSON-mode state are committed before local JSON decoding. A malformed JSON reply returns HTTP 502 but does not roll back a completed upstream conversation turn. Non-streamed upstream rewrites are now accepted safely because no content was emitted; streamed non-JSON rewrites still fail closed after emission.
- Commits: JSON helpers e4c1a4c9e082a1b13e4e8632e5704e6b2423ac23; newline escape correction 7b49912f2ae06bee40a20758825894f09b8f4545; runtime integration f3dc13c75df77bf84ad4a487c567d510be75b3c2; protocol tests abaeff7c60ac1fad94925394caf5f7b5e86a9a86; nonstream JSON/citation test 5cae8ee156c2cf9919694c51dfcd9fb5d65370df; invalid JSON cursor-commit test 3bf1dcea271f0972d79a7e4359e0e448919d3c2f; streamed JSON test aa0e182c1a61c37e83e9ab70db5c976e578dc10b.
- Source blobs: protocol 0ca81a9e95d10acae3c8a3eb69b9e3d957bdabe2; runtime a421e4cd67fac60dc00ad48eca9c2f61c1b76004; protocol tests 1ff3c521d0b8eb98e90ac4b113abf950105a7bd4; runtime tests 266322a63bddf4907310fcfc0b97edecfe9441ce.
- CI run 49276536411 on SHA 72aeab89ce581d56a73c506525748b3ee4d54c66 was still in progress at checkout at last poll; it predates JSON changes. Runs 49276027775 and 49275287004 remain older and cannot validate this batch.
- No live prompt/challenge/quota use, APK packaging, or device change. No real inference proof. Fresh exact-HEAD CI required after docs update.

First action on resume: verify current branch HEAD; poll the next marker run; inspect JSON/protocol/runtime tests, Kotlin compile, ARM64 runtime, auth smoke and artifact; continue direct Anonymous route research.



## Checkpoint update — bounded text attachments

- Ported reference TextAttachment behavior as an explicit local bridge extension: top-level text_attachments array with string name/content. Each is formatted as [Attached file N]: then filename and content, inserted before the current turn.
- Bounds: max 16 files, 256 KiB per file, 1 MiB combined. Missing/empty/wrong-type/oversized entries are rejected locally with HTTP 400 before upstream generation. Binary/image attachments are not accepted.
- Commits: protocol formatter 291e2d484ab7d7f06b33e04c7105198359f08f2f; newline/regex correction c6c0988902aae009d266fc9f1dae8bfa69589413; runtime 466fea8a41f63308acf845b4064077374a718c59; protocol tests 8b8c2564b9510bea8eb7cf7b46963cdc16e8eedb; runtime tests 58b1f79db400ed6b566134c21e53279dbb7348c8; README 278db43e9c574e37627c913abad0676e97fdabdf.
- Source blobs: protocol e0ad4433f5d5ccb73c3ea8029a3ff6c72305ea7d; runtime 02b77029714f853bb004efa9eb9d0d097f3c8df4; protocol tests 13dd5bc4218cc8ec414d3b5a36ecbacecc558b82; runtime tests 9fa9a447a3525e151f0ed272d6b8e9a048d572d7.
- CI run 49277147868 on SHA e6a0eda2f2e3ea69c6d8e8b7a05925c21aefbd71 reached Kotlin compile at last poll; it predates attachment support. Exact-HEAD validation required after documentation.
- Stage C remains unchanged: direct prepare yields a conduit token, but requirements still report force_login=true and PoW/Turnstile/so required. No prompt or challenge-solving attempt. Old Android generation 403 not repeated.
- First action on resume: verify latest branch HEAD, poll new exact-HEAD marker CI, inspect all tests/compile/runtime/artifact steps, continue route research.



## Checkpoint update — text attachments and history citation fidelity

- Added bounded text_attachments support to the local bridge: up to 16 files, 256 KiB each, 1 MiB combined; string name/content only; invalid inputs rejected before upstream generation; no binary/image upload.
- Conversation history now joins all textual parts, strips PUA markers, and returns validated HTTP/HTTPS citations per assistant message.
- Citation fixture correction: actual upstream shape is content_references[] -> items[]; initial direct-title/url fixture was wrong and corrected after parser readback. PUA fixture initially used double escaping and was corrected to a real Dart private-use escape.
- Commits: text attachment protocol 291e2d484ab7d7f06b33e04c7105198359f08f2f, newline fix c6c0988902aae009d266fc9f1dae8bfa69589413, runtime 466fea8a41f63308acf845b4064077374a718c59, tests 8b8c2564b9510bea8eb7cf7b46963cdc16e8eedb and 58b1f79db400ed6b566134c21e53279dbb7348c8. History parser 1794206d9e6c1e948778b06daa2e57a081c5bfc0; history fixture commits 51f86390736ad67b8cbc2ffa26592dae2866ac47, 6b4bad4f35b70413558df2465dd710c22e81d81b, d582029aea60cbf06ce27c68bbc9f75472269f4b, PUA fixture correction dc71bb089453f779366af03ab0a5b5a3a6cc3ccc.
- Latest blobs: protocol e0ad4433f5d5ccb73c3ea8029a3ff6c72305ea7d; runtime 02b77029714f853bb004efa9eb9d0d097f3c8df4; protocol tests cfa7556f261b112dde946e76766271fef308e1d4; runtime tests a0f7b234c44fec97502565a39f823b26bc3ae14a.
- CI run 49277750275 on SHA d6563cd3738c449eecf25298caf274a5685dee9d remained in Kotlin compile at last poll; it predates attachment and history-citation changes. Exact-HEAD run required.
- Stage C remains unchanged: known direct route prepare works but requirements force_login=true and PoW/Turnstile/so required. No prompt or challenge-solving attempt. Continue research for a route accepting truthful DSH identity.



## Checkpoint update — model capability UI and attachment limits

- Diagnostics page now displays model slug, reasoning type, enabled server-side tools, inference availability/unavailability reason and context window. Parser already carried these fields; UI now exposes them.
- Model capability parser regression: commit 7565a938e6426499cfc838e82320ba92f6046310, blob 2fe84c82741e4cd646945a5c0edc2f044ed80df2. UI commit 80dc6a21075bfdd2c69d9ac3468acd212dbd042a, blob bde0bdee73cc4f432bbe59e5f6afc46fae33de0c.
- Added attachment boundary regression for max 16 files, 256 KiB/file and 1 MiB combined: commit ff43461ffcf19ce98384dc93e7943fcf5ccae2a3, blob 86215454519de4f3287694f89db6d581890abbb0.
- README updated: 9d1407625a130bd18d2fff0fb0ae783a1409bd34.
- CI run 49278270711 on SHA 8148d1a932f3edb800b5497c2a7879e5e753b23f was in progress at Flutter setup at last poll; it predates the new UI and boundary tests. Need a fresh exact-HEAD run after this checkpoint.
- No live requests/prompts/challenge attempts, quota use, APK packaging, or device changes. Stage C gate unchanged.



## Checkpoint update — CI failure recovery

### Confirmed CI failures and fixes
- Flutter runs 49275287004, 49276027775, 49276536411 and 49277147868 failed with two test issues:
  - The control-event test incorrectly read events.last; title/conversation metadata is attached to the first content delta. Fixed by selecting the first event carrying metadata (commit 03a8bdcf013a96cdf62cdf022768d1d65c76069b).
  - A title rollback test returned StreamedResponse from MockClient, which only accepts Response, preventing runtime test file compilation. Changed this one fixture to return a Response containing valid title/partial frames followed by malformed SSE; runtime still exercises error rollback. Commits bb680c125c564a8c48048abdae8891696c5bf276 and 0c684d2f77773bd0e8badf863d28ab5e810be8aa.
  - During patching, a broad replacement initially hit the earlier cursor rollback test; that original streaming fixture was restored and its newline escapes corrected (commits 023fef6acc77ce004a3f6a2812cc24df78b6195f and 3796dcc3a3c732931253571c9572fb990458d1e6). Do not remove the custom streaming test; it validates actual stream interruption.
- Run 49277750275 failed Android Kotlin compile because android_file_picker's project buildscript still queried Maven Central for kotlin-gradle-plugin 1.8.22 and received HTTP 429. Settings-level mirrors did not govern that buildscript classpath.
- Workflow now injects Aliyun central, Google Maven Central mirror, Aliyun Google and Aliyun Gradle Plugin into each project's buildscript.repositories via gradle.beforeProject before project scripts run. Initial commit f52b33dd8427bfad27e94ae12e9e1188faf5554c; follow-up removed project.repositories injection to avoid settings repository policy conflict; final workflow commit 4326c382dca838f7a3f9d9d59a904f67f63394f3. Treat this as a targeted hypothesis until CI validates.
- Latest readback blobs: workflow c8413abc35853a852ec0132f22123627fb89591c; protocol tests c8aa0d280010bda90ad6f07bcac269d5744de859; runtime tests ed254c9c05ded96dc82d1f437dcc72666e8650d6.
- Older run 49278673159 on SHA db6528d1f9958897bd1a137a69110672b2edf2bc was still in Kotlin compile at last poll; it predates these fixes.
- Current branch head before documentation update: 4326c382dca838f7a3f9d9d59a904f67f63394f3.

### Next
Append this triage to progress, trigger fresh anon-reference-transport-ci on the final docs HEAD, verify the control-event/title rollback tests pass and Kotlin plugin resolves through mirror. Then inspect ARM64 runtime, auth smoke, source artifact and confirm APK steps skipped. No live prompts/challenges/quota/APK/device actions.



## Checkpoint update — final Maven mirror scope

- Final workflow HEAD after the mirror-scope correction: 4326c382dca838f7a3f9d9d59a904f67f63394f3.
- Kept the Gradle init-script injection only in project.buildscript.repositories. Removed project.repositories injection because it can conflict with settings repository modes and is not needed for the observed android_file_picker Kotlin Gradle plugin failure.
- Final workflow blob: c8413abc35853a852ec0132f22123627fb89591c.
- Run 49279883629 on SHA 2e0ae5b46cb157c3059d7c1242d7a797324e08ec includes the earlier version with both project and buildscript mirrors; it was still in Android Kotlin compile at last poll. It cannot validate the final workflow file.
- Ledger note: 14fccf158daaefc887a3c908d5e69582b997e738. Next append a progress marker and trigger a new exact-HEAD run; inspect Flutter tests and whether Kotlin 1.8.22 resolves through buildscript mirrors.



## Checkpoint update — quota rotation boundary

- Reference lordmacu session.dart rotateDevice() changes the device UUID after hourly quota cap and clears its conversation cursor; reset() calls rotateDevice() and clears local history. This is a quota-bucket rotation behavior, not merely a conversation reset.
- DSH does not rotate device IDs or reset quota. A new DSH session ID starts a fresh conversation cursor while retaining the same persisted DSH device identity and upstream quota accounting.
- README note commit d799a1e8c42d2b40e22be394280c2b85f6849beb; ledger append e5d4bec3f408dab03811325a061861d2e718b46e.
- The current exact source/workflow CI run is 49280381909 on SHA f9269651f7a9d094a2a2070482c949a4a3bebffc. README/ledger/checkpoint-only commits after that SHA do not change compiled source or workflow; report CI evidence against f9269651 exactly.



## Checkpoint update — model catalogue and history metadata

- Authenticated GET /v1/models now includes reasoning_type, enabled_tools, enabled_for_inference, unavailable_reason and context_window for each model, in addition to the OpenAI list envelope.
- Restored assistant history entries now preserve model slug and normalized finish reason alongside citations.
- Commits: models response c28805d075c5592e5fb71b17701f5f9b9a2f0556; models test 4d88560e948f04f44c766ee36d6cb204323309da; history metadata 14b62d29661dc52d7776052bab2ca556984db217; history test e112f70bd9f08df3cf4816c5c186bad3fbe3ae55; README 0891dc39e41d72f102feebba8857b7a51e51781e.
- Source blobs: protocol models/history updates 8c9296e24d4ded5c937fecc17359869f628eb862; models regression 895354f8e10cf9b548f680d80b4889cf5f2e1101; history regression fb77d7db032e5c8b5fcf5993231da3edb2997d0c.
- CI run 49280381909 on SHA f9269651f7a9d094a2a2070482c949a4a3bebffc was still in Kotlin compile at last poll; it predates these changes. New exact-HEAD run required after progress marker.



## Checkpoint update — Dart static analysis

- CI now runs dart analyze on the ChatGPT anonymous bridge protocol, client, runtime, diagnostics page and both dedicated test files after the Flutter protocol/runtime tests.
- Workflow commit a2bb5b4a26585c296d429934f00bfb96f46c0868; blob e01e5a2f3212914380f224243aa651cf95c9d891. Readback verified the YAML block and shell continuation lines.
- Run 49281231062 on SHA cff3ea2167ebe9b6692ad247f58ae854066dd32e predates this analysis step and latest model/history source updates. Trigger fresh anon-reference-transport-ci after progress append.
- Final mirror setup remains project.buildscript.repositories only; no project.repositories injection. APK packaging/signing/release must stay skipped.



## Checkpoint update — public legacy anonymous implementation audit

- Inspected yukkcat/chatgpt2api at commit f76c8310f018b52ae7f9b4b67675ff985b297ae8:
  - utils/pow.py blob 65f48138189510d7345da1795f7a17ad18dac6ce builds the legacy gAAAAAC requirements config and implements SHA3-512 PoW; it can emit a failure fallback when it cannot solve.
  - services/openai_backend_api.py blob d611f3489a5d3aa389c1e8fc3afba4d4b0f79a59 performs prepare, conditionally solves PoW and Turnstile, finalizes, then calls legacy /backend-anon/conversation; aborts if Arkose is required.
- This is not a challenge-free Anonymous route; it depends on generated PoW/Turnstile material and is not copied into DSH.
- Ledger append 364b420816e8e4b683683a3ba6daf584e49a685b.
- Static public source audit only; no live request, prompt, challenge attempt or quota use.



## Checkpoint update — independent mobile/web anonymous implementation audit

- Inspected etrnkz/chatgpt-unofficial-api at commit b4dff161b8d81160d2f37c77d8e3b9c45b6ac4b7:
  - Mobile client source src/app/index.mjs (blob 3dd179ae22abadcfe8e9a63758c25e4ad6a471fa) sends official Android package/client identity and Play Integrity failure/token headers; its own comment says anonymous mobile requires hardware attestation and 403 unusual activity means anonymous mobile is rejected.
  - README (blob bbd09cafa490a1da1148a91f7570bca16171baed) explicitly documents the mobile attestation gate.
  - Web client (blob e1c336882e95af8f1e471043b06e618b37655e5c) uses CFBypass, PoW, MWeb PoW and TurnstileVM; Sentinel source (blob 8ed88e3c5463367e4debcbeaef2b1ebdd593efa6) includes prepare/finalize and PoW.
- This is not a no-challenge alternative; no code copied. No live requests/prompts/challenges/proxies/quota used.
- Ledger append 5d77d2ee8a65e849f3c751015064f84fe1873fd1.



## Checkpoint update — Kotlin Maven mirror resolution evidence

- Exact run 49281623545, job 151625644286, source/workflow SHA f33223b4a75dbb1f6cf69296c71af1495dcdd9a1.
- Live Gradle log confirms org.jetbrains.kotlin:kotlin-gradle-plugin:1.8.22 POM, module and Gradle JAR are downloading from maven.aliyun.com/repository/central. No repo.maven.apache.org HTTP 429 appears in the current log. Kotlin 2.3.0 plugin artifacts also resolve from the mirror.
- This confirms the buildscript mirror injection reaches project plugin classpaths and resolves the exact dependency that failed earlier. Kotlin compilation remains in_progress; do not mark it passed until terminal status.
- Dart analyze step has not run yet; APK packaging remains excluded by marker. No artifacts yet.
- Ledger append 1d73095e625b3fbc90f7e4a2d006a49569b5547f.



## Checkpoint update — exact CI Kotlin compile success

- Run 49281623545, job 151625644286, source/workflow SHA f33223b4a75dbb1f6cf69296c71af1495dcdd9a1.
- Confirmed successful: patch restore/apply, Flutter setup/dependencies/fonts/localization, Gradle setup, resilient Maven mirrors, Android Kotlin compile (no APK), Antigravity metadata contract, Node 22 and Node 24 OAuth regressions.
- Log proves Kotlin Gradle plugin 1.8.22 and Kotlin 2.3.0 artifacts resolved from Aliyun central; no Maven Central 429.
- At last poll the run was on unified provider diagnostics regression tests. Anonymous Flutter protocol/runtime suite, Dart analyzer, ARM64 runtime, upgrade contract, auth-bridge smoke and source artifact still pending. APK steps excluded.
- This is partial CI success only; no live Anonymous generation proof.
- Ledger append 6c1f76796c3c33aee06f121e7e731c0ac89fdc1c.


## 2026-12-14 — Latest CI regression triage and UI metadata correction (pending fresh CI)

- Inspected failed Anonymous test jobs in runs 49281231062 (SHA cff3ea2167ebe9b6692ad247f58ae854066dd32e) and 49281623545 (SHA f33223b4a75dbb1f6cf69296c71af1495dcdd9a1). Android Kotlin compile and earlier setup steps passed; the ChatGPT Anonymous protocol/runtime test step failed.
- Failure 1: protocol test OpenAI models endpoint includes reference capability metadata supplied context_window: 128000, while the upstream model parser intentionally consumes max_tokens; live model catalogue records expose max_tokens. Corrected only the test fixture to max_tokens: 128000 in commit af63f67987ee88a349c04e454b587e512bbaef93.
- Failure 2: streamed JSON test searched raw SSE wire text for an unescaped JSON object. The bridge correctly JSON-encodes each SSE delta, escaping quotes in the wire representation. Corrected the test to parse each data: frame, decode the JSON chunk, collect choices[].delta.content, and assert extracted content in commit 6e5c58117e3357cf1fdc5d6de55e45279f63568f.
- Additional UI review found that the provider page displayed Unavailable whenever raw model enable_infer=false, despite the client correctly selecting effective availability from versions.enabled/slugs (live gpt-6 and auto are enabled). Removed this misleading raw-flag/reason display; retained raw metadata in the model object/API response. UI commits: 9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f and 90ee94af517ace225a460dabfd6b90c1d2b608d9.
- Fresh runtime-only workflows: 49300060871 on SHA 6e5c58117e3357cf1fdc5d6de55e45279f63568f (includes SSE test fix but predates max_tokens fixture/UI corrections); 49300274846 on SHA af63f67987ee88a349c04e454b587e512bbaef93 (includes both test fixes); 49300452508 on SHA 9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f (includes UI correction, predates final comment-only cleanup commit 90ee94af517ace225a460dabfd6b90c1d2b608d9). At last check these workflows were in progress; inspect terminal results and exact job logs before marking verified.
- APK packaging/signing/upload/release remain excluded by runtime-only. No live ChatGPT prompt, challenge attempt, inference quota use, APK install, or device setting change occurred.
- Next: verify workflow on latest UI HEAD 90ee94af517ace225a460dabfd6b90c1d2b608d9 (or later exact tip); if the test suite passes, inspect Dart analyzer, ARM64 runtime, upgrade contract, Antigravity exclusion, auth-bridge smoke and artifacts. Then continue Anonymous route research; current upstream challenge gate remains unchanged.


## 2026-12-14 — Public reference-source audit of MWeb and Android Anonymous variants

- Read the current public reference implementation xtekky/gpt4free, file g4f/Provider/needs_auth/OpenaiChat.py (GitHub: https://github.com/xtekky/gpt4free/blob/main/g4f/Provider/needs_auth/OpenaiChat.py). Its MWeb path performs requirements prepare/finalize, then conversation prepare using form-urlencoded conversationRetryOwner/conversationState plus clientContextualInfo containing browser-only claims (app_name=chatgpt.com, web-push capability, dark mode, viewport/screen dimensions, pixel ratio, page-load timing), followed by conversation/updates carrying prompt and chatRequirementsToken. It also generates a proof-of-work token and can attach Sentinel challenge tokens. This explains why DSH's no-context prepare HTTP 200 and no-prompt updates HTTP 409 are not an end-to-end MWeb test. It does not create a truthful non-browser DSH route: do not copy fabricated browser metadata or implement challenge solving.
- Read public reference implementation 6Kmfi6HP/chatgpt2api-cf (GitHub: https://github.com/6Kmfi6HP/chatgpt2api-cf), including src/client.ts and src/device.ts. It claims an Android client identity (ChatGPT Android User-Agent, package name and client type), maintains a pool of device UUIDs and replaces/rotates identities after upstream 401/403/429; README also describes configurable Cloudflare egress placement. These mechanisms are not copied into DSH because they would replace truthful DSH identity with official-app impersonation and identity/egress rotation.
- Research result: these public implementations do not establish a new route usable by the current DSH client under the approved Anonymous-only constraints. They reinforce the existing evidence that the old legacy route is rejected and current new/MWeb routes require challenge/browser prerequisites. No live request, challenge response, prompt, quota use, or device change was made during this source audit.
- Next: wait for runtime-only CI runs 49300274846 / 49300452508 / 49300472506 to reach terminal states; inspect exact logs and analyzer/runtime/auth-smoke results. Continue searching for a direct Anonymous route that accepts truthful DSH identity without fabricated browser context or challenge solving.


## 2026-12-14 — Deferred fallback candidate: Android client identity

The project owner requested that the alternative observed in 6Kmfi6HP/chatgpt2api-cf be retained as a fallback implementation candidate, to be considered only if the approved direct ChatGPT Anonymous path cannot be made to work.

Candidate characteristics observed in the public reference: ChatGPT Android application identity headers (Android User-Agent, package/client identity fields) and a pool/rotation of device UUIDs after upstream refusals. This is a static reference observation, not evidence that the method is reliable, authorized for DSH, or sufficient to pass current server-side eligibility checks.

Sequencing: keep ChatGPT Anonymous as the sole active implementation. Do not start the Android-identity candidate in parallel. Activate a separate feasibility/design stage only after Anonymous has been conclusively closed as unsuccessful with current CI and endpoint evidence recorded.

Before any implementation, separately verify the official Android integration contract, required Play Integrity/device attestation, supported enrollment/credential flow, and whether DSH can obtain and present genuine authorized app/device credentials. Do not assume that changing or rotating identifiers resolves an attestation or eligibility rejection; do not implement identity rotation as a way to evade 401/403/429 or anti-abuse controls. Any future candidate must use legitimately provisioned identity and truthful device state, preserve server error semantics, and have isolated tests and diagnostics. No code from the reference has been copied; no identity rotation, live request, challenge attempt, prompt, or quota use was performed for this note.

Status: DEFERRED BACKUP CANDIDATE — not active, not implemented, not validated. Current work remains the direct Anonymous transport and its runtime-only CI.


## 2026-12-14 — Anonymous CI analyzer failure and source correction

- Runtime-only run 49300274846, job 151690451134, source SHA af63f67987ee88a349c04e454b587e512bbaef93: the dedicated Anonymous protocol/runtime suite completed successfully with 71 tests passed.
- The following Dart analyzer step exited 2. Its only warning-level diagnostic was `unused_field` for `ChatGptAnonRuntime._providerId`; the field was assigned after provider registration and cleared on disable, but never read. The other 53 diagnostics were info-level lint notices. This is a source cleanliness failure, not a failing runtime assertion.
- Removed the dead field and its two write-only assignments in commit f629f2d24f1722afd86011c54e63bf8a2f87f1b2. The route ID continues to be passed directly to `_ensurePrimaryModel(id)`; provider lookup is performed by the existing snapshot lookup, so the removed cached field was redundant.
- Exact diff reviewed: only the unused field and its assignments were removed. No transport, session, model, UI, or error behavior was changed.
- Validation still required: a fresh runtime-only workflow on f629f2d24f1722afd86011c54e63bf8a2f87f1b2 must pass Dart analysis and downstream ARM64 runtime/auth-bridge checks. No successful CI run for this correction has been observed yet.
- Earlier exact run 49300472506 on SHA 90ee94af517ace225a460dabfd6b90c1d2b608d9 remained in Android Kotlin source compilation at the latest poll; it does not contain this correction. Runs 49300452508 and 49300060871 are older SHAs and do not validate it.


## 2026-12-14 — CI recheck after Anonymous fixes (runs 49300060871–49300472506)

Confirmed run states on final source candidate SHA 90ee94af517ace225a460dabfd6b90c1d2b608d9:
- Run 49300472506 / job 151691147736: FAILED at step 18, Android dependency/asset merge. Exact Gradle failure: :app:mergeArm64DebugAssets could not resolve org.bouncycastle:bcutil-jdk15to18:[1.81,1.82) required by org.bouncycastle:bcpkix-jdk15to18:1.81 because Maven Central metadata request returned HTTP 429 Too Many Requests. This is a dependency-repository rate-limit failure; it does not establish a Kotlin source defect. Build stopped after 7m30s; no APK packaging occurred.
- Run 49300452508 / job 151691076604: FAILED at step 28, Analyze ChatGPT anonymous bridge source and tests. Log reports 54 analyzer issues and exit code 2; the exact mix includes info-level lint findings such as avoid_relative_lib_imports and use_super_parameters. Need inspect full analyzer output and separate pre-existing repository policy from new-code findings before changing source.
- Run 49300274846 / job 151690451134: same analyzer step failure (54 issues, exit 2).
- Run 49300060871 / job 151689706077: FAILED at step 27, ChatGPT Anonymous bridge protocol/integration compile tests. Exact failing test assertion has not yet been isolated in this note; inspect full test log before any source changes.

Interpretation: current final-source CI is not green. The newest run was blocked by Maven Central HTTP 429 during dependency resolution, before later runtime/test steps could provide complete coverage. Earlier candidate runs independently expose analyzer and protocol-test failures; do not conflate these with the network rate limit. No source fix is justified until exact analyzer/test diagnostics are isolated. No APK, device test, or real ChatGPT generation is confirmed.

Next actions: inspect exact step 27 protocol-test failure; compare analyzer findings against baseline and active project lint policy; then rerun the runtime-only workflow with a controlled dependency mirror/retry strategy for the Maven 429, without modifying app dependency versions merely to mask repository throttling. Continue direct Anonymous transport research separately.


## 2026-12-14 — Isolated Anonymous protocol/runtime test and analyzer result

Further inspection of run 49300452508 / job 151691076604 (candidate SHA 9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f) confirms:
- ChatGPT Anonymous protocol + runtime test suites completed with 71 tests passed. The previously observed assertion failure in run 49300060871 (SHA 6e5c58117e3357cf1fdc5d6de55e45279f63568f; expected max_tokens 128000, actual null in the OpenAI models endpoint metadata test) is absent after the fixture correction; that earlier failure belongs to the pre-fix SHA and is not an outstanding failure on 9c872cc.
- The following targeted dart analyze step failed. It reports 54 total findings, but only one is a warning: lib/providers/chatgpt_anon_runtime.dart:63:11 — unused field _providerId. The remaining findings are info-level style/import lints (string interpolation, null-aware elements, relative test imports, braces, etc.). The one warning is sufficient to make dart analyze exit 2. Need verify whether _providerId is dead state or should be consumed by diagnostics/provider routing before removing it; do not mechanically delete without inspecting its lifecycle and references.
- The newest final-source run 49300472506 / SHA 90ee94af517ace225a460dabfd6b90c1d2b608d9 remains blocked earlier at Android dependency resolution by Maven Central HTTP 429, so it has not yet re-executed these 71 tests and analyzer on the exact final SHA.

Next: inspect _providerId declaration and all references in the actual upstream submodule source; resolve the warning with a minimal behavior-preserving change; rerun the full targeted 71-test suite + analyzer on final SHA. Separately mitigate Maven 429 using repository/mirror configuration or bounded retries; do not alter app dependency versions as a workaround. Keep real upstream generation and Android E2E unconfirmed.


## 2026-12-14 — Corrected analyzer finding and fresh-head CI dispatch

The earlier analyzer warning `_providerId` was confirmed on historical candidate SHA `9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f` only. It is NOT present in the current branch source: `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime.dart` at current HEAD `a6cf9c4f753ea764e7ccbbae3bff3f3a602f9db9` has blob `067be327cf957abb2675a0519432257f0208d2ca` and contains no `_providerId` declaration/reference. Comparing `90ee94af...` to current HEAD shows 23 commits ahead and exactly one runtime-source file changed (3 deletions), removing the unused field. Therefore do not remove or otherwise alter the current runtime for that stale warning. The 53 info-level lints remain informational; targeted analyzer on the current HEAD still needs fresh confirmation.

A rerun of the prior failed job was queued against old run `49300472506` (old source SHA `90ee94af...`), job ID `151766422494`; it is not authoritative for current HEAD. A new runtime-only workflow will be dispatched from current branch HEAD after this append-only record. Current code is source-verified to have no `_providerId`; tests/analyzer/build on this exact HEAD remain pending.


## 2026-12-14 — Confirmed runtime-only CI success after removing stale provider state

Source fix: commit `f629f2d24f1722afd86011c54e63bf8a2f87f1b2` (`[runtime-only] fix(anon): remove write-only provider id state`). The diff removes only the unused `_providerId` field, its write after provider registration, and its reset on disable; no routing/session behavior depended on it. Current runtime source blob is `067be327cf957abb2675a0519432257f0208d2ca` and contains no `_providerId`.

Authoritative CI evidence for that exact source SHA: workflow run `49302305429`, job `151697518510`, completed SUCCESS. Confirmed steps:
- Android Kotlin source compile: SUCCESS (`BUILD SUCCESSFUL`, 7m33s).
- ChatGPT Anonymous DSH session-header seam tests: SUCCESS.
- ChatGPT Anonymous protocol/runtime integration suite: SUCCESS, 71 tests passed.
- Targeted Dart analyzer: SUCCESS; 53 findings are info-level only, no warning/error (the former unused-field warning is gone).
- Node 22/24 OAuth/SIWC regressions, unified provider diagnostics, Antigravity metadata contract, localization tests: SUCCESS.
- ARM64 Android runtime build, upgrade contract, Antigravity exclusion, real DSH auth-bridge smoke: SUCCESS.
- APK packaging/signing/hash/upload/publication: SKIPPED intentionally by runtime-only marker. Live model/generation/Sentinel/MWeb probes: SKIPPED because no probe marker was supplied. Thus this run proves source/runtime build and mocked regressions, not live ChatGPT generation or Android APK readiness.

The older Maven Central HTTP 429 on run `49300472506` was transient/repository-specific; the later run above passed after resilient Maven mirror configuration. A separate exact-current-doc-head run `49321895038` was dispatched from SHA `796689df3ce8e997d1a2affcee0f28162b115d44` and was still in progress at the last poll (step 18 Android Kotlin compile). It is not yet a terminal result; poll before claiming it passed.

Current Anonymous state remains Stage C: local implementation and runtime checks are green, but direct live generation remains unconfirmed. No prompt was sent by this CI run, no challenge was solved, and no APK was packaged or installed.


## 2026-12-14T15:41Z — Exact-head CI recheck and independent Anonymous route audit

- Rechecked the working branch `dsh-go-russian-integration` against base `f629f2d24f1722afd86011c54e63bf8a2f87f1b2`. Current branch tip is `7ba798ef2fb2f968bc654cb3f2061dae45234814`; compare reports 17 commits ahead and only documentation files changed since the source fix (session ledger, Anonymous checkpoint, execution plan, Anonymous progress). No application source changes after the validated source line were found.
- Previously pending runtime-only workflow `49321895038`, source SHA `796689df3ce8e997d1a2affcee0f28162b115d44`, job `151767184686`, is now terminal SUCCESS. Android Kotlin compile, Anonymous session-header seam, Anonymous bridge protocol/integration tests, Dart analyzer, ARM64 runtime build, runtime upgrade contract, Antigravity exclusion, and real DSH AuthBridge smoke all succeeded. The four live Anonymous catalogue/generation/Sentinel/MWeb probe steps were SKIPPED. APK packaging/signing/hash/upload/publication were also SKIPPED. This is runtime CI evidence only, not live inference or APK evidence.
- Independent public-source check: `lordmacu/chatgpt_free` describes the same undocumented anonymous Android endpoint family already represented by DSH's `ChatGptAnonClient`; it is not a distinct transport candidate. Source: https://github.com/lordmacu/chatgpt_free .
- Independent community report: `realasfngl/ChatGPT` issue #5, opened 2026-03-25, reports `/backend-anon/f/conversation` returning HTTP 403 `Unusual activity` despite successful page load, PoW/Turnstile token generation and conduit-token acquisition, including across tested IPs. This is community evidence, not an official OpenAI statement or proof of universal failure: https://github.com/realasfngl/ChatGPT/issues/5 .
- Independent implementation audit: `etrnkz/chatgpt-unofficial-api` documents that its anonymous mobile route requires Google Play Integrity hardware attestation and recommends a separate web client for unauthenticated use. That web route relies on challenge machinery; it does not establish a challenge-free direct DSH route: https://github.com/etrnkz/chatgpt-unofficial-api .
- Cross-check against already recorded DSH evidence: legacy Android and chatgpt.com `/backend-anon/conversation` both returned 403; new direct `/backend-anon/f/conversation` requirements report `force_login=true` and PoW/Turnstile/`so` required; MWeb reports the same requirements. No prompt or challenge response was sent during this audit. No device/app identity spoofing, proxy/egress rotation, APK packaging/install, or quota use occurred.
- Result: no new independent direct Anonymous transport accepting truthful DSH identity without the documented server gates has been found. Do not repeat the rejected legacy POST or the already-guarded no-message probes unchanged. Do not reintroduce WebView, SIWC/OAuth, challenge solvers, fabricated attestation, or identity/egress rotation.
- Next technical action: continue static source audit for a genuinely distinct, server-supported Anonymous endpoint or an officially provisionable DSH identity/attestation path. Any live request must test a new, explicit hypothesis and stop before sending a prompt if the server advertises mandatory prerequisites DSH cannot truthfully supply. Keep ordinary DSH composer integration as the acceptance path.


## 2026-12-14T20:10Z — Further static audit: current guest MWeb implementation and anonymous bootstrap endpoints

- Revalidated exact branch tip before writing: `dsh-go-russian-integration` = `1bf4d5ae60c824a1d9f6a41839b9b1e1b325cd90`. The branch had no source commits after the previously verified runtime-only CI line; this step is static research/documentation only.
- Inspected current public xtekky/gpt4free `ChatGPTLightweight.py` at commit `e6dca3ed08bf368fdff71811a93b09a0fe0c1a60`. It confirms the guest web-mobile route is not a no-challenge plain HTTP transport: its own implementation depends on a browser/CDP session, browser-issued cookies including `cf_clearance`, browser-derived client hints, Sentinel requirements/proof tokens, Turnstile VM processing, and session-bound document-worker state. Its comments describe 403 verification gates and explain that captured session-bound affinity headers cannot be replayed. This is third-party reverse-engineered evidence, not an OpenAI contract. No code, cookies, tokens, challenge data, or browser identity were copied.
- Cross-checked current xtekky `OpenaiChat.py` at the same commit: it labels the old `backend-anon/f/conversation` surface retired for unauthenticated requests and routes guest traffic through `unauth-mweb`. This matches DSH's already recorded MWeb gate (`force_login=true`, PoW/Turnstile/`so` required) and does not provide a new truthful no-challenge route.
- Audited a separate September 2026 public implementation's `core/chatgpt_bootstrap.py`. Its claimed real-device anonymous bootstrap comprises only GETs to `/backend-anon/accounts/check/{version}`, `/backend-anon/me`, and `/backend-anon/checkout_pricing_config/configs/{country}`; its own comments state the real device did not send the extra models/system_hints/conversation/init/Sentinel warmup calls in that capture. These are bootstrap/eligibility/pricing reads, not a generation transport. The publicly accessible `checkout_pricing_config/configs/DE` returns plan pricing and tax data only; it is not evidence of inference entitlement or a prompt route. The accounts/check and /me paths could not be retrieved by the public page reader, so no response fields are asserted.
- Re-inspected the repository's isolated `providers/chatgpt-anon` foundation: its `FetchTransport` still targets `https://android.chat.openai.com/backend-anon` and `POST /conversation`, the same legacy endpoint family already rejected by the recorded physical-device 403 `Unusual activity`. README explicitly says it is not registered in DSH and has not been tested against the live endpoint. It is not a distinct candidate and remains unregistered; no integration change made.
- Current public chatgpt.com page snapshot presents sign-in/sign-up and “Log in to use” for chat, consistent with the guest-flow restrictions above. Treat this as a crawler-visible UI observation, not a complete entitlement verdict.
- Outcome: this audit did not discover a distinct server-supported Anonymous inference route. It eliminated two apparent leads: anonymous bootstrap GETs (non-inference) and the existing isolated Node adapter (same rejected legacy Android route). MWeb remains the only independently observed guest web route, but its prerequisites are browser/challenge-bound and not available to the honest DSH HTTP client in the current design.
- No live prompt, generation POST, challenge-solving attempt, CAPTCHA interaction, proxy/egress rotation, account/device identity spoofing, APK build/install, or device setting change occurred. No quota was used.
- Next: continue static endpoint/source discovery for a genuinely distinct consumer Anonymous inference surface or a documented/provisionable truthful DSH identity/attestation contract. Do not repeat unchanged legacy, Sentinel, or MWeb probes. If no new route emerges, finish the route matrix and produce a precise technical closeout before considering the deferred, separately gated backup design.


## 2026-12-14 — Проверка гипотезы Play Integrity и реальной идентичности Android-приложения

- Перед записью повторно проверены ветка и diff: `dsh-go-russian-integration` = `e02bcf814566af231de77bfd194e053b71c4b737`. Сравнение от валидированного source SHA `796689df3ce8e997d1a2affcee0f28162b115d44` до HEAD показывает 13 коммитов и только четыре документа, изменённых добавлениями; удалений и изменений application source нет. Это подтверждает, что runtime CI на source SHA остаётся применим к исходникам текущего HEAD, но не является CI-запуском на новом HEAD.
- Изучен workflow репозитория, который фиксирует исходную DSH Go версию: `ccch1mneyyy/dsh-go`, commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`. В его `app/android/app/build.gradle.kts` базовые `namespace` и `applicationId` — `io.github.ccch1mneyyy.dsh_app`; для отдельной side-build конфигурации добавляется суффикс `.test`. В этом Gradle-файле не объявлена зависимость Play Integrity. По дереву этого pinned commit не найдено Android-файлов интеграции Play Integrity; это ограниченный статический аудит указанных исходников, не утверждение о любых будущих версиях.
- Официальная карточка ChatGPT в Google Play указывает package ID `com.openai.chatgpt`: https://play.google.com/store/apps/details?id=com.openai.chatgpt . Это другой package ID, не DSH.
- Официальная документация Google Play Integrity говорит, что token содержит request package name, а app-integrity verdict — распознанный package name, сертификат и version; `PLAY_RECOGNIZED` означает соответствие приложения и сертификата версии, распространяемой через Google Play. Для стандартного запроса приложение получает токен и передаёт его собственному backend, который проверяет его через Google Play: https://developer.android.com/google/play/integrity/verdicts и https://developer.android.com/google/play/integrity/standard .
- Независимая сторонняя реализация `etrnkz/chatgpt-unofficial-api` прямо утверждает, что anonymous mobile conversation endpoint требует Google Play Integrity hardware attestation, и рекомендует для unauthenticated chat отдельный web-клиент. Это reverse-engineering evidence, а не официальный контракт OpenAI: https://github.com/etrnkz/chatgpt-unofficial-api .
- Вывод по идентичности: DSH может в принципе получать собственный Play Integrity verdict для своего зарегистрированного приложения и своего package/certificate. Такой токен доказывал бы идентичность DSH, а не официального ChatGPT. Он не превращает `io.github.ccch1mneyyy.dsh_app` в `com.openai.chatgpt` и сам по себе не доказывает, что OpenAI backend примет DSH как разрешённый mobile client.
- В просмотренных официальных материалах OpenAI не найден публичный контракт, позволяющий стороннему приложению зарегистрировать свой package/certificate и передавать собственный Play Integrity token в Anonymous ChatGPT inference. Отсутствие найденного публичного контракта не доказывает, что частный allowlist/партнёрский процесс невозможен; такой путь пока не подтверждён.
- Этот вывод также не снимает уже наблюдавшиеся серверные требования нового Anonymous route: `force_login=true`, PoW, Turnstile и `so`. Нет доказательств, что добавление Play Integrity SDK к DSH отменит эти отдельные gates. Поэтому не добавлялась зависимость и не менялся код: без серверного контракта это не проверяемое решение.
- Не использовались package/certificate spoofing, токены официального приложения, cookies, challenge solvers, proxy/egress rotation; не выполнялись live inference запросы, APK build/install или изменение устройства. Квота не расходовалась.
- Статус: гипотеза «добавить Play Integrity в DSH и получить Anonymous ChatGPT» не подтверждена; в текущем виде технически недостаточна. Условие, при котором её можно снова рассматривать: подтверждённый OpenAI server-side контракт/allowlist для DSH package либо иной независимый Anonymous transport, который явно принимает честную DSH identity.
- Следующий шаг: продолжить поиск альтернативных server-supported Anonymous inference route и публичного контракта/процесса допуска стороннего Android package; не повторять старые endpoint probes без новой гипотезы.


## 2026-12-14 — Проверка ещё одной реализации Anonymous Android API

- Найдена и прочитана независимая реализация `6Kmfi6HP/chatgpt2api-cf`: README, `src/client.ts`, `src/device.ts`, `src/index.ts`. Зафиксированные версии файлов: README blob `8f93ef87672b4bcae50c01b3dc1335057ab4f534`, client `0a25a52f93e9781db99ff4c69b0fd630f96b04b4`, device manager `7d002bcd2114d58dcf27027b0a442a02c43707ff`.
- Эта реализация не обнаруживает новый transport: upstream base URL — `https://android.chat.openai.com/backend-anon/`; цепочка — `sentinel/chat-requirements`, `f/conversation/prepare`, `f/conversation`. Это та же Anonymous Android endpoint family, а не отдельный серверный маршрут.
- Существенное отличие от честного DSH клиента: сторонняя реализация явно отправляет `OAI-Package-Name: com.openai.chatgpt.internal` и User-Agent официального ChatGPT Android приложения. Её README также описывает пул случайных device UUID и замену identity после 401/403/429. Это не доказательство, что её заявленный сценарий сейчас проходит live inference; это описание стороннего проекта и его исходников.
- Для DSH это не переносимое решение: подставлять package ID/UA официального ChatGPT означало бы заявлять чужую app identity, а ротация device UUID после отказов противоречит принятой в DSH модели устойчивой идентичности и уже записанному запрету на обход отказа через identity rotation. Ничего из этого не копировалось.
- Другой найденный кандидат, `ded648238/chatgpt-unauth-proxy`, использует `unauth-mweb` через headless Chrome/браузерный JS challenge; это тот же уже проверенный MWeb transport с браузерной challenge-зависимостью, а не независимый HTTP endpoint. Он не меняет предыдущий вывод.
- Вывод: ещё одна Android-реализация подтвердила только, что публичные проекты используют тот же legacy/new Anonymous route family; видимое отличие — официально выглядящие package headers и ротация device UUID. Это не является доказанным честным DSH identity path.
- Live запросов, challenge solving, prompt отправки, identity spoofing/rotation, APK build/install и расхода квоты не было.
- Следующий шаг: искать именно отдельную server-supported Anonymous inference family или публично подтверждённый способ допуска DSH package. Если таких данных нет, зафиксировать route matrix как исчерпывающую по найденным публичным реализациям и переходить к следующему разрешённому этапу плана только после документированного решения по Anonymous.


## 2026-12-14 — Уточнение мобильного attestation-контракта по независимому клиенту

- Перечитан исходник `etrnkz/chatgpt-unofficial-api` на точном upstream HEAD `b4dff161b8d81160d2f37c77d8e3b9c45b6ac4b7` (2026-11-19, commit message: migrate guest to `/unauth-mweb/`). Проверены `src/app/index.mjs` blob `3dd179ae22abadcfe8e9a63758c25e4ad6a471fa` и `src/app/constants.mjs` blob `079f80bb116aad02857208a06f26f5f2a4da0856`.
- Клиент указывает официальный Android package name `com.openai.chatgpt`, mobile client type `android`, поддерживает отдельный параметр Play Integrity token и отправляет соответствующий integrity header, если токен предоставлен. При его отсутствии он явно выставляет признак `oai-android-play-integrity-token-failed: true`.
- В исходнике 403 `Unusual activity` для mobile Anonymous трактуется самим автором как `PLAY_INTEGRITY_REQUIRED`; рекомендация этой реализации для guest chat — использовать отдельный `ChatGPTWeb` маршрут. Её web guest route в текущей версии переведён на `unauth-mweb`, уже проверенный DSH и имеющий challenge/browser prerequisites. Это сторонняя reverse-engineering интерпретация, не официальный OpenAI contract.
- В constants этой реализации mobile Anonymous всё ещё использует те же `/backend-anon/sentinel/chat-requirements`, `/backend-anon/f/conversation/prepare`, `/backend-anon/f/conversation`. Нового inference transport не обнаружено.
- В сопоставлении с DSH: DSH сейчас честно отправляет собственный UUID и не заявляет `com.openai.chatgpt`; его наблюдаемый direct gate дополнительно содержит `force_login=true`, PoW, Turnstile и `so`. Один только собственный DSH package header/UA не имеет доказанного эффекта; не отправлять его из CI так, будто запрос пришёл из установленного DSH APK. Возможную проверку только с реальной DSH package identity можно рассматривать позже как отдельный no-prompt on-device эксперимент, если появится основание и будет разрешён требуемый build/install шаг.
- В сочетании с предыдущим аудитом `6Kmfi6HP/chatgpt2api-cf` это показывает, что сторонние mobile-клиенты используют одну и ту же Android Anonymous route family, но расходятся в заявленных identity/attestation деталях. Ни один источник не предоставляет подтверждённый server-side контракт, по которому OpenAI разрешает собственный DSH package.
- Не копировались чужие package IDs/User-Agent, Play Integrity tokens, challenge processing или identity rotation. Live запросов и prompt не было.
- Следующий шаг по Stage C: продолжить проверку оставшихся публично описанных route families и завершить evidence-based matrix; не активировать deferred Android identity candidate до документированного closeout прямого Anonymous.


## 2026-12-14 — Сводная матрица публично обнаруженных ChatGPT Anonymous/API маршрутов

- Проверены и сопоставлены собственные DSH live observations, публичные реализации `xtekky/gpt4free`, `etrnkz/chatgpt-unofficial-api`, `6Kmfi6HP/chatgpt2api-cf`, `Rafix4x/chatgpt-api`, `ded648238/chatgpt-unauth-proxy`, `paakjong/chatgpt-session-cli`, а также официальный OpenAI API reference. Reverse-engineered проекты — вспомогательные свидетельства, не контракт OpenAI.
- **Legacy Android Anonymous:** `android.chat.openai.com/backend-anon/conversation`. DSH уже получил HTTP 403 `Unusual activity` на реальном Android; legacy web-host no-message POST также дал 403. Модели и `conversation/init` читаются, но это не inference. Не повторять прежний запрос без новой гипотезы.
- **New direct Anonymous Android/web:** `chatgpt.com/backend-anon/sentinel/chat-requirements` → `/backend-anon/f/conversation/prepare` → `/backend-anon/f/conversation`. Requirements и no-message prepare доступны (HTTP 200), но requirements явно сообщает `force_login=true`, PoW, Turnstile и `so` required. Guarded probe корректно остановился до conversation POST; prompt не отправлялся.
- **Guest MWeb:** `/unauth-mweb/sentinel/chat-requirements/prepare` + `finalize` → `/unauth-mweb/conversation/prepare` → `/unauth-mweb/conversation/updates`. DSH получил requirements и conduit prepare 200; requirements по-прежнему `force_login=true` и challenge flags required. No-prompt updates вернул 409. Независимые реализации описывают браузер/CDP/JS-challenge/Turnstile-зависимость. Это тот же MWeb guest family, не независимый challenge-free HTTP route.
- **Authenticated web/mobile:** `/backend-api/sentinel/chat-requirements`, `/backend-api/f/conversation/prepare`, `/backend-api/f/conversation` и соседние `backend-api` read endpoints используются сторонними реализациями с access token или captured authenticated browser session. Это не Anonymous; текущий план запрещает возвращать SIWC/OAuth/account route.
- **Anonymous bootstrap/read-only:** `/backend-anon/models`, `/backend-anon/conversation/init`, `/backend-anon/accounts/check/{version}`, `/backend-anon/me`, `/backend-anon/checkout_pricing_config/configs/{country}` — каталог, preflight, eligibility/pricing metadata; ни один найденный источник не показывает их как генерационный маршрут.
- **Third-party gateways:** найденные Node/Cloudflare/Render проекты переводят запросы в одну из перечисленных Android Anonymous или MWeb цепочек. Отдельного server-side Anonymous inference family в проверенных публичных источниках не обнаружено. Некоторые проекты заявляют official package headers, UUID pool/rotation, browser impersonation или challenge handling; эти механизмы не доказывают доступность для честного DSH и не копируются.
- **Play Integrity:** сторонний мобильный клиент `etrnkz/chatgpt-unofficial-api` на HEAD `b4dff161b8d81160d2f37c77d8e3b9c45b6ac4b7` явно классифицирует mobile 403 `Unusual activity` как `PLAY_INTEGRITY_REQUIRED`, использует package `com.openai.chatgpt` и отдельный MWeb guest route. Это подтверждает гипотезу attestation для mobile endpoint только на уровне стороннего reverse engineering. Официальный DSH package другой, а OpenAI-процесс допуска/allowlist для него не найден.
- **Официальный OpenAI Platform API:** публично документированные Responses/Chat Completions API требуют Bearer API key или short-lived token через workload identity federation; usage относится к OpenAI API organization/project. Это отдельный developer billing/runtime, не ChatGPT consumer Anonymous и не подтверждение использования ChatGPT subscription: https://developers.openai.com/api/reference/overview и https://developers.openai.com/api/docs/quickstart . В текущий Anonymous scope этот маршрут не подменяет задачу.
- **Результат Stage C на текущих доказательствах:** ни один найденный публичный вариант не подтверждён как реальный prompt/response transport, который принимает честную DSH identity без недоступных server-side prerequisites. Runtime-only CI подтверждает DSH build/tests, но не upstream inference; последнее известное подтверждение CI относится к неизменившемуся source SHA `796689df3ce8e997d1a2affcee0f28162b115d44`, а текущая ветка содержит только append-only docs поверх него.
- **Открытый остаточный вопрос:** может ли OpenAI server-side принять собственный DSH package identity/Play Integrity token либо выдать иной официальный/партнёрский client credential. Публичного контракта или подтверждённого provisioning flow не найдено. Это точный остаточный blocker, а не утверждение о невозможности частного allowlist.
- **Статус:** Stage C — BLOCKED по найденным Anonymous transport families; реальная генерация, streaming, cancellation, session continuity и фактическая quota attribution не подтверждены. Не объявлять ChatGPT готовым.
- **Последнее действие по этому этапу:** закончить статический closeout по текущим evidence, затем перейти только к отдельно отложенной feasibility/design проверке Android client identity из этого плана. Не реализовывать identity spoofing, rotation или challenge bypass; без подтверждённого server-side contract не добавлять Play Integrity SDK как бессмысленную зависимость.


## 2026-12-14 — Feasibility check: Play distribution and DSH runtime targetSdk

- Проверены точные файлы upstream DSH Go на pinned commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
  - `README.en.md`, blob `672bbda2b835652e79b86bf7cc34b002c9e4f20a`: строки 47/50/189 направляют пользователя скачивать APK из GitHub Releases или сайта и явно описывают установку из выбранного стороннего источника.
  - `app/android/app/build.gradle.kts`, blob `ec8563b3d746514dbe5f4626b589d521dfb063a3`: строки 75–76 задают `applicationId = io.github.ccch1mneyyy.dsh_app` и optional `.test`; строка 82 задаёт `targetSdk = 28`; строка 135 прямо комментирует `targetSdk 28 is deliberate ... not a Play build`.
  - `docs/architecture.md`, blob `1ba83e2e42fa1046b97c062138da7835a27fa521`, строки 410–411 объясняют, что target 28 выбран вместе с Termux, чтобы избежать Android 10+ запрета исполнения файлов из приватной writable app directory.
- Официальная политика Google Play на 2026 год: с 31 августа 2026 новые приложения и обновления должны target Android 16 / API 36 или выше. Текущий targetSdk 28 нельзя просто загрузить как новую Play-версию: потребуется отдельная миграция target SDK и проверка runtime execution model. Источник: https://support.google.com/googleplay/android-developer/answer/11926878?hl=en-US .
- Официальная Android security documentation подтверждает W^X ограничение: untrusted app с target API 29+ не может вызывать `exec()` для файлов из writable app home; исполняемый код должен быть встроен в APK. Это совпадает с причиной, зафиксированной в pinned DSH architecture: https://developer.android.com/privacy-and-security/security-best-practices .
- Следовательно, для получения `PLAY_RECOGNIZED` DSH недостаточно просто добавить Play Integrity dependency. По текущему публичному каналу DSH распространяется sideload APK, а Google описывает `UNLICENSED` для sideload/не Play-установки и `UNRECOGNIZED_VERSION`, если package/certificate не соответствует записи Google Play: https://developer.android.com/google/play/integrity/setup и https://developer.android.com/google/play/integrity/verdicts . Device-integrity signal может существовать отдельно, но это не доказывает app recognition или прием DSH OpenAI backend.
- Теоретическая ветка публикации DSH в Google Play потребовала бы как минимум: новый Play-compatible targetSdk (сейчас API 36), миграцию/проверку proot/runtime execution при W^X, Play Console + Cloud project linkage, Play App Signing/package registration и подтверждённое решение OpenAI, что backend принимает именно DSH package/certificate. Ни один из последних двух server-side пунктов не подтверждён. Нельзя считать targetSdk bump косметической настройкой: он затрагивает основной DSH runtime.
- Статус fallback candidate: **BLOCKED для текущей сборки/распространения**. Самостоятельная Play Integrity интеграция в текущий sideload target-28 APK не создаст официальную ChatGPT app identity; переход на Play build требует отдельного архитектурного проекта и всё равно не решает неизвестный OpenAI allowlist/eligibility.
- Не менялись targetSdk, APK, package ID, подпись, Play Console или устройство; APK не собирался/не устанавливался. Не создавались Play Integrity tokens и не использовались чужие credentials.
- Следующий шаг: проверить, существует ли публично подтверждённый OpenAI server-side allowlist/enrollment для стороннего package. Без него не начинать дорогую Play distribution/runtime migration; если контракт не найден, оформить точный blocker fallback candidate и продолжить только в рамках текущей ChatGPT Anonymous цели.


## 2026-12-14 — Проверка жизненного цикла Play Integrity token

- Открыта официальная документация Google Play Integrity Standard API. Токен не является статическим package-ID или постоянным credential: приложение получает подписанный/зашифрованный token для конкретного запроса; `requestHash` связывает token с защищаемым действием. Документация рекомендует отправить token на backend приложения, а backend должен вызвать Google Play `decodeIntegrityToken`, получить расшифрованные verdicts и сам принять решение. Стандартные tokens защищены от повторного использования: https://developer.android.com/google/play/integrity/standard (разделы “Make a standard API request”, “Protect requests against tampering”, “Decrypt and verify the integrity verdict”).
- Это значит, что DSH не может честно «включить Play Integrity» одной библиотекой и считать вопрос решённым: нужен собственный Cloud project, зарегистрированная app identity и backend-side verification. Если token должен защищать запрос к OpenAI, OpenAI backend должен знать ожидаемый requestHash/пакет и сам проверить Google token. В публичных материалах OpenAI такой DSH enrollment/verification contract не найден.
- Сторонний `etrnkz` клиент принимает `playIntegrityToken` как параметр и передаёт его в заголовке, но это не доказывает актуальную серверную схему token binding или то, что один token пригоден для разных запросов. Не копировать эту реализацию без server contract и не переиспользовать token.
- Google docs отдельно подтверждают: sideload обычно даёт `UNLICENSED`; `PLAY_RECOGNIZED` требует совпадения app и сертификата с версией, распространяемой через Google Play; `UNRECOGNIZED_VERSION` означает несовпадение package/certificate с Play records. Device verdict `MEETS_DEVICE_INTEGRITY` — отдельное поле и не заменяет app recognition. Источник: https://developer.android.com/google/play/integrity/setup (строки default verdicts) и https://developer.android.com/google/play/integrity/verdicts .
- Результат feasibility: даже если DSH сможет получать собственные device/app tokens после отдельной Play-публикации, нет подтверждения, что OpenAI backend принимает DSH package, DSH certificate или соответствующий requestHash. Нельзя считать этот механизм решением текущего Anonymous gate.
- Никакие tokens не запрашивались, не извлекались и не отправлялись. Код, зависимости, Cloud project, Play Console, APK и настройки устройства не менялись.


## 2026-12-14 — Официальное подтверждение Anonymous product и endpoint namespace

- Проверена актуальная статья OpenAI Help Center `Corporate Network Controls in ChatGPT Enterprise`, обновлённая 26 дней назад. В строках 53–55 OpenAI прямо называет logged-out ChatGPT «anonymous or logged-out product» и указывает, что этот продукт использует URL prefix `https://chatgpt.com/backend-anon/`. В строках 62–67 перечислены домены официальных приложений, включая `android.chat.openai.com`. Источник: https://help.openai.com/en/articles/20001323-corporate-network-controls-in-chatgpt-enterprise .
- Это официально подтверждает, что DSH исследует правильное пространство Anonymous product, а не случайный несуществующий namespace. Но статья описывает сетевую блокировку продукта, а не API для сторонних клиентов: она не публикует endpoint schemas, third-party enrollment, attestation acceptance, model/inference contract или streaming protocol. Нового рабочего маршрута и основания для повторного POST не появилось.
- В той же статье указано certificate pinning в ChatGPT desktop/mobile applications. Это дополнительное объяснение, почему сетевые/браузерные имитации не следует принимать за официальный third-party client contract; DSH не менял TLS, certificates или network configuration.
- Результат: официальное подтверждение namespace добавлено в evidence matrix; вывод Stage C не изменился — публичный продукт существует, но публичный third-party Anonymous inference contract не обнаружен.


## 2026-12-14 — Остаточная гипотеза: честные DSH app-identity headers

- Повторно проверен актуальный DSH `ChatGptAnonClient._headers` (blob `5e4e94e15d5884e66c00ca09ca9c2755cec6d4ce`). Сейчас отправляются `OAI-Device-Id`, `X-OpenAI-Target-Path`, `Accept-Language`, `Accept` и per-request trace IDs; явные `User-Agent`, `OAI-Package-Name` и `OAI-Client-Type` не задаются.
- В `6Kmfi6HP/chatgpt2api-cf` найдено использование `OAI-Package-Name: com.openai.chatgpt.internal` + ChatGPT Android User-Agent; в `etrnkz/chatgpt-unofficial-api` — `OAI-Package-Name: com.openai.chatgpt`, Android client type и Play Integrity token/failure header. Значения package у этих двух third-party проектов расходятся; ни одно не является официальной схемой OpenAI.
- Отсюда остаётся отдельная, ещё не проверенная гипотеза: сервер может учитывать явные client identity headers наряду с device ID/attestation. Единственная допустимая проверка для DSH — **только** собственные правдивые значения: package `io.github.ccch1mneyyy.dsh_app` (или реальный side-build package), `OAI-Client-Type: android` только в настоящем Android-процессе и DSH User-Agent; без official ChatGPT package/UA, без Play Integrity token, без Sentinel/Turnstile/PoW synthesis, без UUID rotation и без prompt. Запрос должен быть no-message и иметь stop condition на первом server gate.
- Такой тест нельзя достоверно выполнить из GitHub Actions: CI runner не является установленным Android DSH package, а подстановка package header из Linux runner ложно представляла бы происхождение запроса. В текущем наборе доступных инструментов нет ADB/phone-task execution channel. Исторические phone-channel результаты от 2026-12-14 проверяли Sentinel/MWeb gates и legacy 403, но не эту новую header-гипотезу.
- Не изменялся клиент и не создавался APK. Не отправлялся повторный live POST. Не объявлять Anonymous окончательно закрытым до проверки этой отдельной гипотезы либо получения официального подтверждения, что third-party package не принимается.
- Следующий технический шаг: если снова доступен реальный phone-channel, выполнить один no-message probe из DSH Android process с truthful DSH package/UA и сравнить status/body с зафиксированным legacy 403; если такого канала нет, не подменять его CI spoofing и продолжить только статический поиск официального contract/route.


## 2026-12-14 — Уточнение безопасного on-device identity-header теста

- Проверен runtime blob `chatgpt_anon_runtime.dart` SHA `067be327cf957abb2675a0519432257f0208d2ca`: устойчивый upstream device ID хранится в Android Flutter `SharedPreferences` под ключом `chatgpt_anon_device_id` (строки 111–115); runtime создаёт его один раз, если он отсутствует. Для нового диагностического запроса нужно использовать именно этот сохранённый ID, не создавать новый и не ротировать его.
- Значит, будущий no-prompt identity-header тест должен исполняться внутри настоящего DSH Android app process, где доступны реальный package name текущего flavor, версия приложения и сохранённый device ID. Отправка того же запроса из Linux CI с вручную указанным Android package/UA не является валидной заменой.
- Рекомендуемый минимальный тест-контракт (ещё не реализован и не запускался): один запрос requirements/prepare с реальными DSH package name и version, truthful `OAI-Client-Type: android`, DSH User-Agent и существующим `chatgpt_anon_device_id`; без Play Integrity token, browser cookies/fingerprint, Sentinel proof, Turnstile, `so`, challenge-solving, новых UUID и prompt. Сохранить только status + безопасные requirement booleans; не сохранять token/cookies. Если `force_login=true`, любой challenge required/unknown или server gate остаётся — немедленно завершить без conversation POST.
- Для side-build нужно читать package name из самого Android package manager, а не угадывать суффикс `.test`; для base build pinned Gradle задаёт `io.github.ccch1mneyyy.dsh_app`.
- Ограничение выполнения остаётся: текущая сессия не имеет ADB/phone-task tool, а добавление кнопки/диагностического runtime hook потребовало бы новой сборки и установки. Без явного согласия на установку APK этого не делать. Поэтому гипотеза записана как точный следующий тест, а не как выполненный результат.


## 2026-12-14 — Новый приоритетный кандидат: Android-host Anonymous chain с truthful app headers

- Найден независимый upstream `dwgx/any2api`, HEAD `59089429838d7bf931ee999d56a3e8b817faa79e` (2026-10-19). Его `src/service/chatgpt_web.go` blob `dd5c9ccd83656168388ba02f253ca6a9dc5f483d` описывает Android Anonymous chain на **`https://android.chat.openai.com`**:
  - `POST /backend-anon/sentinel/chat-requirements`
  - `POST /backend-anon/f/conversation/prepare`
  - `POST /backend-anon/f/conversation` (SSE)
- В source comments заявлено: Android User-Agent даёт app response mode без поля `persona`; Chrome User-Agent даёт web mode с `persona=chatgpt-noauth`. В описанном Android capture requirements были без PoW/Turnstile/Arkose. Указаны `OAI-Device-Id` и одно из `OAI-Client-Type` / `OAI-Package-Name` как обязательный identity header. Сам код отправляет оба заголовка, `X-OpenAI-No-Http-Logging: 1` и официальный ChatGPT Android User-Agent.
- `src/translate/convert/chatgpt_web/testdata/README.md` blob `1e2e25485b7202d8663f71c4d3aefc8f6857149b` утверждает, что три обезличенных golden SSE-файла получены из **zero-account Android capture 2026-10-15**; direct sample metadata содержит `user_agent=app_android`, `plan_type=guest`, `model_slug=gpt-6`. Это историческое third-party evidence, не текущая проверка на 2026-12-14.
- В `src/service/chatgpt_web_upstream_test.go` blob `a4a5870044eccafd6f7020e076b6fec5528f9e9f` имеется opt-in W53 live matrix (строки 955–1129): сравнивает `chatgpt.com` и `android.chat.openai.com`, TLS-профили и варианты header face. Он требует `A2A_W53_LIVE=1`; в публичном commit нет сохранённых результатов этой матрицы. Обычные upstream tests используют fake server и golden replay, поэтому не считать их live validation.
- Сопоставление с DSH выявило важную дыру: текущие DSH probes нового chain используют `https://chatgpt.com` и отправляют `OAI-Device-Id` + build ID, но не `OAI-Client-Type`, `OAI-Package-Name` или явный DSH User-Agent. Именно этот web-style probe вернул `persona=chatgpt-noauth`, `force_login=true` и challenge flags. DSH ещё **не проверял новый `/backend-anon/f/*` chain на `android.chat.openai.com`** с правдивыми Android app headers. Legacy Android `/backend-anon/conversation` 403 не закрывает этот новый endpoint family.
- **Не копировать** официальный package `com.openai.chatgpt.internal`, официальный ChatGPT User-Agent, случайный UUID на каждый запрос, TLS impersonation, PoW/Turnstile/Arkose solvers или challenge submission. Эти элементы есть в third-party implementation и противоречат честной DSH identity / ограничениям проекта. Исторический capture не доказывает, что DSH package будет принят.
- Новый допустимый эксперимент: один no-message `POST https://android.chat.openai.com/backend-anon/sentinel/chat-requirements` из настоящего DSH Android app process, используя сохранённый `chatgpt_anon_device_id`, package name, прочитанный из PackageManager для текущего flavor, `OAI-Client-Type: android`, DSH-owned `OAI-Package-Name` (не ChatGPT package), truthful DSH User-Agent и `X-OpenAI-No-Http-Logging: 1`. Без Play Integrity token, cookies, browser fingerprint, Sentinel/PoW/Turnstile/Arkose values, UUID rotation и prompt. Сохранить только status, persona presence/value и безопасные boolean flags. При `force_login=true`, любом challenge required/unknown или ином server gate — немедленно остановиться до prepare/conversation.
- Если requirements на Android host явно возвращает app/guest mode без login/challenge, отдельным шагом допустим no-message prepare; conversation POST и prompt — только после отдельной проверки prerequisites. Если DSH package отклонён, зафиксировать точный ответ и не подменять его official package.
- Текущий доступный инструментальный набор не содержит phone/ADB task channel; CI не подходит, потому что не является настоящим DSH Android app process. APK build/install не выполнялся. Поэтому это новый **OPEN** кандидат, а не выполненная проверка.
- Коррекция статуса: предыдущая route matrix и `BLOCKED` вывод охватывают legacy Android conversation, web-host direct chain и MWeb. Они не закрывают новый Android-host `/backend-anon/f/*` variant с truthful DSH headers. Stage C остаётся OPEN до выполнения этого одного no-message on-device test или получения server-side отказа/официального контракта.


## 2026-12-14 — Разница wire-shape между DSH web probe и историческим Android capture

- Построчно сопоставлены DSH `chatgpt_anon_sentinel_probe.mjs` (blob `bda087b4dd79931ae0b78c42c259dd0e8898cf41`) и third-party Android capture implementation `dwgx/any2api`:
  - **Host:** DSH → `chatgpt.com`; historical Android capture → `android.chat.openai.com`.
  - **Requirements body:** DSH → `{"p":null}`; Android capture code → пустой JSON object `{}`.
  - **Accept:** DSH → `application/json`; Android capture → `text/event-stream`.
  - **Client headers:** DSH probe не задаёт явный User-Agent, `OAI-Client-Type`, `OAI-Package-Name`, `X-OpenAI-No-Http-Logging`; Android capture code задаёт эти headers.
  - **Client version:** DSH отправляет `oai-client-version: <data-build>`; Android capture code комментирует, что Android surface не отправляет этот header.
  - **Device ID:** DSH probe генерирует случайный UUID на запуск; Android runtime использует устойчивый DSH ID из `SharedPreferences`. Для будущего DSH теста использовать только сохранённый ID.
- Следовательно, ответ DSH `persona=chatgpt-noauth`, `force_login=true` и challenge flags не является проверкой Android app variant: DSH отправлял web-host/web-style request shape. Это объясняет возможное расхождение, но не доказывает, что DSH-owned headers будут приняты.
- Исторический Android capture source датирован 2026-10-15, а его текущий код/тесты датированы не позднее 2026-10-19. W53 live matrix в публичном commit лишь описана и env-gated; результаты не опубликованы. Поэтому это основание для нового теста, не подтверждение текущего server behavior.
- Уточнённый будущий no-message test должен сохранить Android route shape, но не чужую идентичность: Android host, `{}`, `Accept: text/event-stream`, `Content-Type: application/json`, `OAI-Device-Id` из SharedPreferences, `OAI-Client-Type: android`, собственный DSH package name, DSH User-Agent, `X-OpenAI-No-Http-Logging: 1`; не посылать `oai-client-version`, если он не требуется. Не использовать официальный ChatGPT UA/package, TLS impersonation, случайный UUID на каждый запрос или challenge solver. Проверять только requirements; если любой challenge/login gate присутствует — stop.
- Не менялись source, probe scripts, workflow или APK. Live request не отправлялся из-за отсутствия реального phone execution channel в текущей сессии.


## 2026-12-14 — Реализован Android-host no-prompt requirements preflight (runtime-only validation pending)

- Основание: исторический Android Anonymous capture в `dwgx/any2api` указывает на `android.chat.openai.com/backend-anon/sentinel/chat-requirements`, Android request shape и отсутствие web `chatgpt-noauth` persona. Это third-party historical evidence, не текущая гарантия. DSH web probe ранее проверял другой host/body/header shape.
- Изменён `dsh-go-russian/chatgpt-anon/chatgpt_anon_client.dart`: добавлены безопасный `ChatGptAnonRequirementsProbeResult` (только status/keys/body length/persona/force_login/token presence/challenge booleans/error code; token value и raw body не сохраняются) и один requirements-only POST на Android host. Request shape: `{}`, `Accept: text/event-stream`, `Content-Type: application/json`, persistent `OAI-Device-Id`, truthful `OAI-Client-Type: android`, `User-Agent: DSH/1.4.1+1 (Android)`, `X-OpenAI-No-Http-Logging: 1`. Нет official ChatGPT package/UA, `OAI-Package-Name`, `oai-client-version`, Play Integrity, cookies, browser fingerprint, Sentinel/PoW/Turnstile/Arkose values, prompt или conversation POST. Response bounded to 512 KiB.
- Изменён `chatgpt_anon_runtime.dart`: probe доступен только на Android; использует существующий `chatgpt_anon_device_id` из SharedPreferences и отказывается генерировать новую identity; если bridge client не активен, создаёт и закрывает временный HTTP client. Не меняет provider enabled/error state.
- Изменён `chatgpt_anon_page.dart`: добавлена явная кнопка `Проверить Android Anonymous (без prompt)` и отображение только безопасных requirement flags. Успешный requirements response не запускает prepare/generation.
- Изменён `chatgpt_anon_runtime_test.dart`: тесты wire shape/persistent device ID/no prompt, challenge/login gate и Android-only guard. `README.md` дополнен описанием diagnostic.
- Во время автоматического редактирования первая попытка вставить тесты не нашла ожидаемую сигнатуру helper; update_file не вызывался и файлы не изменились. Фактический helper был перечитан, затем тесты вставлены по точному anchor. Отдельно упрощено присваивание temporary client для non-null flow.
- В локальном container нет Dart/Flutter SDK; runtime-only GitHub Actions — обязательная проверка перед дальнейшим шагом. APK не собирался/не устанавливался; live request не отправлялся; prompt/quota не использовались.
- Следующий шаг: запустить runtime-only workflow на текущем HEAD, исправить все ошибки до зелёного результата. После этого отдельно запросить явное согласие на diagnostic APK install для одного реального no-prompt Android test; без согласия не устанавливать.


## 2026-12-14 — Runtime-only CI не стартовал через доступный GitHub connector

- После source/test updates создан checkpoint commit `5505b31bacdcc81d1f3ac6c0fd91d56e5345828b` с message `[runtime-only]`; изменённый путь `dsh-go-russian/chatgpt-anon/PROGRESS.md` попадает под push path filter workflow.
- GitHub workflow `dsh-go-russian-apply.yml` проверен через REST: workflow ID `433099624`, state `active`; в нём есть `workflow_dispatch` inputs `tests_only` и `publish_apk`, а push job принимает marker `[runtime-only]`.
- Однако `fetch_commit_workflow_runs(commit_sha=5505b31..., event=push)` вернул пустой список; commit status endpoint вернул `total_count=0`, `state=pending`, без statuses. Причина отсутствия push-triggered run пока не установлена. Нельзя утверждать, что workflow запущен или что тесты прошли.
- Проверены доступные GitHub tools: есть GET/fetch, inspect run/jobs/logs и rerun существующих jobs, но нет workflow-dispatch action; GitHub fetch connector принимает только GET. В локальном container отсутствуют `dart` и `flutter`. Поэтому выполнить новые Dart/Flutter тесты из этой сессии доступным способом пока нельзя.
- Это конкретный блокер верификации, не ошибка исходников: источник/тесты закоммичены, но CI для нового SHA не запущен. APK не собирался/не публиковался/не устанавливался.
- Единственный необходимый ручной шаг: открыть https://github.com/webmany1985-a11y/qwen/actions/workflows/dsh-go-russian-apply.yml , выбрать branch `dsh-go-russian-integration`, `tests_only=true`, `publish_apk=false`, затем запустить workflow. После появления run ID проверю каждый job/step и исправлю ошибки; APK packaging останется выключенным.


## 2026-12-14 — Уточнение Android preflight headers и неудачная README replacement попытка

- Удалён `X-OpenAI-No-Http-Logging: 1` из диагностического request и соответствующее unit assertion: это undocumented logging-control header, не необходимый для честного DSH identity, поэтому не включаем его без подтверждённого контракта.
- Текущий диагностический request ограничен обычными/правдивыми значениями: DSH User-Agent, `OAI-Client-Type: android`, существующий `OAI-Device-Id`, `Accept: text/event-stream`, `Content-Type: application/json`, `Accept-Language`, body `{}`. Не задаётся `OAI-Package-Name` и не копируется official ChatGPT identity.
- Автоматизированная попытка убрать упоминание logging header из README завершилась на проверке anchor: README такого упоминания не содержал. До ошибки успешно обновлены только client и test; README не изменён и не потерял данные. Повторно перечитанный README уже соответствует текущему поведению.


## 2026-12-14 — Runtime-only CI повторно запущен после analyzer fix

- После удаления единственного analyzer warning создан push-triggered workflow run **49388863092** (run 1380) на точном SHA `168ddfca2a6920e2aa96e189d012f2f51c3f18fa`, message `docs(dsh): record analyzer fix and rerun runtime checks [runtime-only]`.
- На последней проверке run находится в `in_progress`; шаги восстановления patchset, Flutter setup/dependencies, ARB/XML validation и Gradle setup завершены успешно; активен `Compile Android Kotlin sources (no APK packaging)`. Failed steps пока не зарегистрированы.
- Попытка получить live job log до завершения вернула GitHub API 404 BlobNotFound; это ограничение выдачи логов для текущего активного job, не ошибка сборки. Проверка статуса выполняется через GitHub Actions job summaries.
- Результат analyzer после удаления cast ещё не получен. Не объявлять CI зелёным до завершения run 49388863092.
- APK packaging/build/upload не запрашивались; реальный Android-host requirements probe и установка на телефон не выполнялись.


## Update 2026-12-15 — GPT-6/Auto model-switch compaction budget

**New reported evidence:** three attempts to switch to `auto` at 09:06 failed before generation; both `gpt-6` and `auto` were reported to reserve 65,536 completion tokens against a 34,834-token context window. The user reports no Android preflight result or new server response in the archive. The archive itself was not attached to this conversation, so its raw lines have not been independently checked.

**Source diagnosis:** the pinned DSH model API supports per-model `maxTokens`, but the Anonymous provider registration previously set only `contextWindow`. The pinned `dsh-compaction-basic@0.2.2-rc.1` also defaults headroom and summary output cap to 65,536. Model-switch compaction validates the output reservation and headroom before proceeding, even when history is short.

**Implementation now committed (CI pending):**
- Anonymous `gpt-6` and `auto` model specs set DSH-local `maxTokens=8192`, preserving their contextWindow metadata.
- Runtime build applies a narrowly scoped compaction policy for route `custom-chatgpt-anonymous-dsh` (plus numeric collision suffixes) and model IDs `gpt-6`/`auto`: `headroomTokens=4096`, summary `maxTokens=4096`.
- Explicit per-model `modelPolicies` override the defaults. Other providers and model IDs remain unchanged.
- Added Dart and Node regression tests. Integrated the patcher into `runtime/build-runtime.sh`; recipe revision r16 and runtime identity include the patcher and smoke test. README and append-only logs updated.

**Relevant commits:** `25e089cd291e40c332d5e585563a64b87337a352`, `59cd8e3865ad7196cffc9d401c6124dc77414c16`, `4518fbbc64717d184f2abe84c04b85c384ddce3b`, `4aa55a02181bbc84aef22d66dfbbc0a981a64ae1`, `ecad5b0aa5311715f3dd1e70208adab5925312f2`, `4fe4d7ec38a79d1b39d5ca07b4fe86f4dd90a6f9`.

**Next:** run runtime-only CI and inspect the exact workflow logs. Do not retry the historical 403 or send a prompt as part of this local budget fix. No Android preflight, APK build/install, or device-setting changes have been performed.


## Correction 2026-12-15 — shipped compaction bundle

The first patcher draft targeted `lib/config.js`; inspection of the exact pinned `0.2.2-rc.1` package showed only `lib/index.js` is shipped. This was corrected before any runtime CI run. The patcher and syntax check now target bundled `lib/index.js`. The smoke now exercises the real `BasicCompactionEngine` for GPT-6/Auto switching, 65,536 reservation failure, unrelated-provider isolation, default 4,096 summary cap, and explicit model-policy cap. The next runtime-only CI run is the first validation of this corrected package patch.

Prior run `49388863092` (SHA `168ddfca2a6921d1f3ac6c0fd91d56e5345828b`) completed successfully, including ARM64 runtime build and host auth smoke, but predates this budget change; Android live probes and APK packaging were skipped.


## Adapter mapping confirmation 2026-12-15

At pinned DSH source `deepseek-ai/deepseek-harness@66491b05`, `ProviderModelSpec.toJson()` serializes `maxTokens`; `llm-pi-ai/catalog.ts` turns explicit model entry maxTokens into `configuredMaxTokens`; `adapter.ts:modelInfo()` exposes it as `defaultMaxTokens`. Compaction reserves `header.config.maxTokens ?? info.defaultMaxTokens ?? 0`. The Anonymous model-spec value 8,192 therefore corrects the adapter-default path. An explicit request-envelope `maxTokens=65536` still takes precedence; the real-engine smoke tests this negative case. Since the archive is not attached to this chat, whether the reported value was explicit or defaulted remains unverified.


## Same-provider smoke refinement 2026-12-15

Latest smoke commit `776be0a80f9eebbf06bb8dc29a418658da889f07` now tests the exact same-provider switch `gpt-6` ↔ `auto`, plus aligned turn-5 large-history pressure compaction. Current run `49478878517` is on earlier SHA `af5e90d42d29ded0be335cabf2a8d2719494c464`; it cannot validate this refinement. Queue a final runtime-only run on latest HEAD after the current run closes.


## Runtime smoke correction 2026-12-15

Run `49478878517` (SHA `af5e90d42d29ded0be335cabf2a8d2719494c464`) applied the package patch successfully; GPT-6/Auto switch tests and negative controls passed. It failed only because the summary-cap smoke invoked `agent/pre-step`, which did not trigger a summary call in this harness (`0 !== 1`, line 219). Both summary tests now use the actual `agent/request` model-switch path with large history, asserting caps 4,096 and 1,024. Fix commit `a6c493a64c4899f2dfbc95ecc1d491f56dbea331`; rerun runtime-only on latest HEAD.


## Multi-turn smoke fixture 2026-12-15

Latest test commit `514e235c0e9f05876ee34cec856a15619cc67191` expands summary-cap history to four completed 8,000-word turns plus pending turn 5, ensuring a safe compactable range. Run `49480507510` is on earlier SHA `2208ba41fbaab6278ad2d94706bce26c56ea0bcc`; it does not contain this refinement.


## Retry-tolerant compaction smoke 2026-12-15

Latest test commit `b5afdebf44072517ffebbb119541322bd8e49d1f` asserts at least one compaction summary and that all summary calls use the bounded output cap, allowing multiple safe compaction retries. Run `49480507510` started before this commit and does not validate it.


## Both-model summary coverage 2026-12-15

Latest smoke commit `d7495b219e79fa16877efa1a95fc342527107098` checks large-history summary behavior in both switch directions (gpt-6 ↔ auto), requiring summary cap 4,096 for both and preserving the explicit gpt-6 override at 1,024. Run `49480507510` started before this commit.


## Safe-range smoke diagnosis 2026-12-15

Run `49480507510` failed only at the summary smoke: `no safe compaction range can reduce context below threshold (37520 estimated tokens >= threshold 22546)`. Pinned DSH `region.ts` confirms the range selector must preserve a recent tail and returns null when the sole turn is not safely compactable. Latest branch uses four completed turns plus pending turn 5 and checks both model directions. The patcher and switch/negative-control checks passed; no live probes or APK packaging ran.


## Context-safe compaction fixture 2026-12-15

Latest smoke commit `0affeb3079d6c3c2d65886d52ff4c5c6932fcee1` reduces each of four completed turns to 5,000 words so the older summary range fits the available input budget while total history exceeds the pressure threshold. Run `49482084926` predates this adjustment.
