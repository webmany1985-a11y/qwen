# Public ChatGPT APK: Valdi stream, file and integrity audit

Snapshot: 2026-12-16T20:35:20Z  
DSH repository/branch: `webmany1985-a11y/qwen` / `dsh-go-russian-integration`  
DSH HEAD before this documentation update: `110498743868798e2471973ba73b6feef52133d0`

## Evidence artifacts and package identity

The embedded-assets workflow was extended with a pure-Python binary AndroidManifest parser and a synthetic AXML self-test. Run #16 (`49898494157`) completed successfully and uploaded artifact `17044819774` (ZIP SHA-256 `fb3615017c05c5fe8648a1178b296238bc0ea14a6995dfcf935b0c8fb40ab57d`). The manifest summary SHA-256 is `f73dddc8c0a3ef827fcfcecb45561b854a150290804d26ed3b8f1e1066662d5e`; module string index SHA-256 is `66f5c918420e4186ade513c9bb65b784e5a6efabf9888e079d18a1e288723d2a`.

The APK SHA-256 matches the already audited base APK exactly: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Parsed manifest identity:

- Package: `com.openai.chatgpt`
- Version: `1.2026.342` (versionCode `2634224`)
- minSdk: `32`; targetSdk: `37`
- Manifest SHA-256: `018838fc7d5ef06d72e5c64585f57d5f380cab65cc7fdd713c3700c6d77d0bdf`
- Binary manifest size: `124480` bytes

This resolves the prior ambiguity: the audited base APK is the public package `com.openai.chatgpt`, not `com.openai.chatgpt.internal`. The internal-only integrity implementation described below is a dormant/internal-specific component in this public APK; do not treat it as the public package's supported integration path.

Asset audit run #15 (`49849716513`, artifact `17023104036`) and run #16 both contain the redacted Valdi module string index. Run #16 includes the verified manifest summary. The full-source DEX artifact #15 remains separate: run `49880064056`, artifact `17039468587`, with 6,247/6,247 Java source hashes verified (see the official APK audit log).

## Consumer request and model flow found in the Valdi bundle

Relevant module: `assets/chatgpt_services.valdimodule`.

- Model discovery: GET `/backend-api/models` with `iim=false` and `supports_model_picker_upgrade_presets=true`. The client validates `default_model_slug`, collects model slugs and intelligence presets, and rejects a selected model not available to the active account.
- Parent-message resolution: if the caller did not supply `parentMessageId` for an existing conversation, GET `/backend-api/conversation/{id}` and read `current_node`. A new conversation uses a generated message UUID.
- Requirements: POST `/backend-api/sentinel/chat-requirements` with an empty JSON object. The response includes a token and optional `turnstile`, `proofofwork` and `so` requirement objects.
- Generation: POST `/backend-api/f/conversation`. Confirmed body fields include `action: "next"`, optional `conversation_id`, `conversation_mode.kind: "primary_assistant"`, `history_and_training_disabled: false`, one latest user message with a generated ID and text/multimodal parts, optional attachment metadata, `model`, `parent_message_id`, optional model-written DIL settings, `stream: true`, and `timezone_offset_min`. This client sends the latest user turn plus server conversation/parent IDs; it does not resend the complete canonical transcript on every turn.
- Headers include Bearer access token, `ChatGPT-Account-Id`, JSON content type and the sentinel/device headers returned by the selected integrity provider. The module validates provider header names, rejects duplicates and CR/LF/NUL values, and permits only a fixed allowlist plus `openai-sentinel-*`.

The API client uses the Android backend origin, not the Codex/web `chatgpt.com` route. The Host API abstraction rejects absolute URLs and non-`/backend-api/` paths, and can add `x-openai-use-sheep: 1` when a request explicitly selects the Sheep gateway. Actual use of that gateway flag by each consumer endpoint remains to be mapped.

## SSE, resume and event decoding

The Valdi worker's direct path uses POST-based SSE with automatic reconnect disabled. It handles `stream_handoff` by closing the current transport and resuming at the server-provided endpoint. The resume request appends `/resume` to the supplied path, sends `{conversation_id, model, offset, stream: true}`, and includes `x-conduit-token`. The worker allows at most three handoffs.

The event decoder recognizes `delta_encoding`, `delta`, `message`, `stream_handoff` and `message_stream_complete`. Delta events apply JSON-patch-like operations (`Add`, `Append`, `Patch`, `Remove`, `Replace`, `Truncate`) against prior channel state with prototype-pollution path guards. It extracts conversation ID, parent message ID, assistant text, reasoning, DIL results and entity references. It filters tool-role messages, thoughts/reasoning recap/hidden content and recipient-directed internal assistant messages. No generic external tool-call event is surfaced by this decoder.

The JS worker path confirms local request cancellation/close and no automatic reconnect. DEX interfaces separately expose cancellable API tasks and an authenticated WebSocket service (`connect`, `revalidate`, `sendText`, `receiveNextMessage`, `close`). The `subscribe_ws_topic` marker exists, but its relationship to the main response stream and native `ConversationStreamingService` remains open pending run #23. Do not claim remote cancellation or complete WebSocket parity yet.

## Attachments and conversation history

`ChatGPTFileUploadService` uses:

- POST `/backend-api/files` to create the file record/upload intent.
- Upload to the returned signed URL only when its host matches the client allowlist (`.blob.core.windows.net`, `.blob.storage.azure.net`, `.amazonaws.com`, `.oaiusercontent.com`).
- POST `/backend-api/files/process_upload_stream` to process the uploaded file.
- Message parts reference images as `file-service://{fileId}`; metadata includes file ID, MIME type, name, size and local source.

The client validates file IDs and signed upload URLs before use. A DSH implementation must preserve strict host allowlisting and must not accept arbitrary model- or server-provided upload destinations.

The history client exposes GET `/backend-api/conversations` (paged, updated order), GET `/backend-api/conversation/{id}`, GET `/backend-api/pins?item_type=conversation`, PATCH conversation for rename/hide, POST/DELETE conversation pin, and GET `/backend-api/files/download/{assetPointer}?conversation_id=...`. These are confirmed optional history/library operations; the initial adapter can preserve DSH canonical sessions without implementing all history UI operations.

## Integrity boundary — important qualification

The JavaScript client has two integrity-provider modes:

1. If a native device-integrity service is supplied, it creates `ChatGPTDeviceIntegrityProvider` and validates its returned headers plus a body patch containing exactly one non-empty `app_attest_challenge`.
2. Otherwise it uses `ChatGPTRequirementsIntegrityProvider`: obtain the sentinel requirements token; if any of `turnstile`, `proofofwork` or `so` is required, it throws an explicit error requiring a first-party device-integrity provider. If no challenge is required, it returns `OpenAI-Sentinel-Chat-Requirements-Token`.

The bundled native `DeviceIntegrityService` implementation is explicitly internal-only: it checks that `context.getPackageName() == "com.openai.chatgpt.internal"` and throws “Install the official-debug-signed internal Android application to verify this device.” It calls `/backend-api/sentinel/chat-requirements` and `/backend-api/playintegrity`, uses Google Play Integrity Standard API and an OpenAI-owned integrity project, and returns integrity headers/body patch. The audited manifest is `com.openai.chatgpt`, so this internal native service is not an implementation target for DSH and must not be copied.

The exact public runtime's native-service availability is not proven by this static export. The safe DSH baseline is the sentinel-only fallback: proceed only when the server says no first-party challenge is required. If a Free account receives a turnstile/proof-of-work/device-integrity requirement, record the exact response and treat it as a platform enrollment blocker; do not forge package identity, reuse OpenAI's Play Integrity project number, spoof headers or bypass attestation.

## DSH Host integration lifecycle

The pinned Host adapter example confirms that a prepared stream is bound to the current account abort signal; stream execution combines account, transport and per-call signals. `invalidate({stopRequests})` aborts/replaces catalog work, optionally aborts/replaces account work, clears cached model state and replaces the registration; `dispose()` aborts and unregisters. For ChatGPT, account switch/logout/token refresh must invalidate account/model state and cancel in-flight streams. This is a Host lifecycle pattern only, not a reason to reuse the SIWC provider route.

The DSH `LlmAdapter` seam remains the integration point. Use truthful DSH attribution headers; acceptance by the Android consumer backend is unverified. Controlled tool orchestration remains a separate DSH-side feature because the official event decoder suppresses tool-role/internal tool messages.

## Workflow status and next work

At this snapshot:

- Asset audit run #16 `49898494157` succeeded; artifact `17044819774` verified and manifest parsed.
- Targeted DEX run #23 `49892544896` remained in progress at conversation/request/usage decompilation; no artifact yet.
- Non-overlapping run #24 `49896080851` remained pending behind run #23, targeting 19 missing auth/DPoP/usage classes.
- Remaining integrity serializer classes are reserved for a later non-overlapping run.

Next: inspect run #23 artifact on completion, then run #24, then the remaining integrity classes. Close the native WebSocket/conduit and cancellation map, finalize the public fallback/attestation boundary, and only then build mock-only Host adapter, tool-orchestration and secure-vault tests. No DSH source/runtime/device/account changes or live ChatGPT requests were made in this audit.

## Tooling failures and recovery

- Direct UTF-8 fetch of binary `AndroidManifest.xml` failed decoding; raw GitHub download through the container tool was blocked because the URL had not been opened through the web tool, and opening raw/blob URLs through web also failed. Recovered by adding a bounded manifest-summary extraction step to the existing GitHub Actions asset-audit workflow.
- The first exact multi-line workflow replacement did not match; the workflow was then updated using a stable step anchor.
- The first JavaScript string-escape correction left the AXML script blob unchanged; a corrected one-backslash replacement was applied and verified by successful run #16 self-test and manifest extraction.
- The first synthetic AXML test fixture omitted the eight-byte XML node line/comment fields; the fixture was corrected and the parser self-test passed.
- Initial artifact inspection looked under `audit/` although the artifact stores the summary at its root; corrected the path and read the output successfully.

## Addendum — shared request identity headers and run #23 log retrieval

The DEX network interceptor `r50` adds `User-Agent` and `OAI-Package-Name` to requests from the shared app configuration object `t651`, then applies any configured extra-header map. In this audited configuration the extra-header map is empty. The config embeds public package/version `com.openai.chatgpt` / `1.2026.342` / versionCode `2634224`; the actual `OAI-Package-Name` header value is supplied through a constructor field and its exact runtime value was not traced in this slice. This supports a shared identity-header layer, not a JS-only request header. DSH must send its own truthful package name and User-Agent; server acceptance remains unverified. The internal integrity helper separately hardcodes `com.openai.chatgpt.internal` for its internal-only requests.

The native integrity failure paths also expose `oai-android-play-integrity-token-failed` and `X-Sentinel-Payload` markers. These are failure/attestation protocol values, not headers for DSH to fabricate.

A second attempt to fetch run #23 job logs at `2026-12-16T20:41:40Z` returned HTTP 404 Azure `BlobNotFound` while the job was still in progress. No log content or class-level progress was available. Wait for job completion before trying log retrieval again; do not treat this as a failed workflow.

## Addendum — redaction verification and job-inspection limitation

The completed run #16 job log (`153778478370`) confirms `APK_REDACTION_SELF_TEST=PASS cases=6`, then `REDACTED_ASSET_AND_INDEX_FILES 866`. The artifact uploader reports 1,845 files, 11,553,044 bytes, SHA-256 `fb3615017c05c5fe8648a1178b296238bc0ea14a6995dfcf935b0c8fb40ab57d`. This verifies the redacted asset/index export used for the Valdi analysis.

A direct GitHub fetch of the raw `/actions/jobs/{job_id}` endpoint was rejected with `INVALID_ARGUMENT` because that URL is not supported by the connector. The supported workflow-jobs function provides job/step status but not per-step start times. Run #23 job logs remain unavailable until the job finishes (Azure `BlobNotFound` while in progress).
