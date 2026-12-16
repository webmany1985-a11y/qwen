# DSH — ChatGPT integration decision and recovery entry

**Status:** OWNER-APPROVED WORKING DIRECTION  
**Decision date:** 2026-12-16  
**Repository:** `webmany1985-a11y/qwen`  
**Branch:** `dsh-go-russian-integration`

> **OPEN THIS FILE FIRST for ChatGPT integration.** Then open `DSH-CHATGPT-ACTIVE-TASK.md`, `docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md`, the latest APK audit checkpoint and the last entry in `DSH-SESSION-LEDGER.md`. Do not start from historical SIWC, Anonymous or browser-login notes.

## 1. Product and architecture boundary

DSH remains a universal multi-provider AI workspace, not a ChatGPT clone and not a single-provider app. It is the user's primary app replacing the official ChatGPT Android app in the intended delivery experience, while preserving the complete DSH product concept:

- One DSH-owned persistent conversation and complete canonical history.
- Switch ChatGPT, Gemini, Qwen Chat, Claude, DeepSeek and future providers/models/accounts inside the same conversation.
- Multiple accounts per provider where the actual integration route supports them.
- Independent provider adapters; provider-specific auth, credentials, entitlements, model catalogs, quotas and protocols remain separate.
- Shared Conversation Manager, Model Selector, Account Manager, Context Manager, DSH Tool Gateway, streaming/cancellation/diagnostics and per-execution provenance.
- Context handoff, attachments and tool results are passed only to the extent each provider supports them; preserve original history and disclose truncation/unsupported content.
- Cross-model comparison, review and handoff must preserve which provider/model/account produced each result.
- ChatGPT is the first active provider task, not the architecture that dictates or replaces the multi-provider design. Do not start another provider before ChatGPT reaches a clear result or documented blocker.

Canonical product concept: `docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md` and `docs/DSH-UNIFIED-MULTI-MODEL-GOAL-2026-12-15.md`.

## 2. ChatGPT integration route A — primary: research and reuse mechanisms

The primary path is to study the installed official ChatGPT Android application as a technical reference, establish its actual account/auth/session/network lifecycle, then implement the reusable mechanisms in DSH's own ChatGPT provider adapter and ordinary chat runtime.

Research and map, with source/class/method evidence:

1. APK identity, manifest, exported components, deep links, network configuration, DEX inventory and native boundaries.
2. OAuth/client registration and exact client identity, authorize parameters, scopes, PKCE/state/nonce, callback dispatch and token exchange.
3. Credential storage, account identity, plan/entitlement, refresh, expiry, revoke, logout and process-restart recovery.
4. Model catalog, account-specific availability, consumer inference route and request schema.
5. Streaming protocol, continuation/history, cancellation, attachments, tool calls, errors, usage and quota attribution.
6. Play Integrity / app attestation references and any server-side enforcement, proving the exact callsite and endpoint binding rather than inferring enforcement from SDK presence.
7. A DSH gap matrix: official behavior → existing DSH equivalent → missing behavior → reusable design/code → tests/evidence.

Goal: DSH independently authenticates the user's real ChatGPT account and uses the actual account's consumer entitlement/quota in the ordinary DSH chat. Login alone is not success. Confirm account/plan, models, real prompt, streaming, cancellation, conversation continuity, refresh/expiry/logout and quota attribution.

Use official-app architecture as a reference, but keep DSH's own application architecture and provider boundary. Do not turn DSH into a one-provider fork.

## 3. ChatGPT integration route B — reserved fallback: client compatibility investigation

If route A cannot provide complete functionality, investigate whether the missing capability is caused by client-specific protocol or app-recognition requirements. This fallback may study and implement legitimate protocol/client compatibility needed for DSH to communicate with the same ChatGPT consumer service.

Evidence to collect before deciding:
- Which request headers, client/version/device metadata, request ordering and protocol details the official app actually sends.
- Which of those are informational versus authenticated/cryptographically bound.
- Whether server behavior differs by account entitlement, client registration, app identity or integrity attestation.
- Exact response/error evidence and the endpoint/callsite that triggers each check.
- Whether an official enrollment, authorization or supported compatibility mechanism exists.

This is a **fallback investigation**, not the default implementation and not permission to assume that changing package name or User-Agent makes DSH an official client. Do not claim that a copied header, package string or version value reproduces official identity. Do not forge signatures, impersonate another app's cryptographic identity, fabricate Play Integrity/attestation assertions, replay another app's credentials, or bypass CAPTCHA/Turnstile/Sentinel/PoW/login/entitlement/security gates. If a cryptographic or server-side trust check is required, record the exact blocker and investigate legitimate authorization/enrollment or other technically valid alternatives.

Route B must remain inside DSH's independent provider adapter and preserve the same account/plan/quota verification criteria as route A.

## 4. Explicitly excluded as active ChatGPT solutions

These are historical research/experiments, not current implementation routes. Do not revive them merely because an old plan or log appears first in search results:

- **SIWC / Dynamic Client Registration / browser OAuth as the active solution:** superseded. Historical tests and `invalid_grant` diagnostics remain evidence only; do not resume the old flow as the selected route.
- **ChatGPT Anonymous / guest endpoint / guest WebView:** superseded. Not a substitute for the user's real account, plan entitlement or quota.
- **Codex / Codex CLI / app-server / Codex quota:** separate product/provider; never a ChatGPT account substitute.
- **OpenAI developer API key / API billing:** separate billing/product route; not consumer ChatGPT account access.
- **Generic browser OAuth or session-cookie transfer:** not approved as a new route unless a future evidence-backed owner decision explicitly selects it.
- **Another provider as a fallback:** does not satisfy the ChatGPT task.

Historical documents are not deleted or rewritten. Their old active instructions are superseded by this decision and by `DSH-CHATGPT-ACTIVE-TASK.md`.

## 5. Current evidence status — 2026-12-16

Current detailed evidence is maintained in `DSH-CHATGPT-ACTIVE-TASK.md`, `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md`, `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md` and the append-only `DSH-SESSION-LEDGER.md`. This section is a concise status summary; later ledger evidence supersedes older historical checkpoint text.

### Confirmed from the official APK/source exports

- Public XAPK acquisition run `49888299556` verified the public package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`; XAPK SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`; 20/20 split APK signatures valid and match the expected signer; 11 DEX. Extracted public base APK SHA-256 is `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`.
- Earlier source runs #14/#15/#21 used base SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, while the verified public base is `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`. Corrected comparison run `49889565637` succeeded: all 11 DEX hashes are identical (11 identical, 0 different, 0 missing). Therefore all prior DEX/auth/quota findings apply to the public release. Run #22 `49887375620` still targets the prior container but its DEX output is applicable.
- On the prior base `99dd...`, per-DEX run #15 emitted 89,554 Java source outputs. Nine of eleven DEX had JADX exit 3 with 2,536 reported errors; two exited cleanly. The selected priority export has 6,247 indexed sources and 6,247/6,247 hashes matched. Run #21 exported 17 targeted classes and a successful callgraph. This is broad but imperfect static evidence, not a clean decompile of every class; run `49889565637` confirms all 11 DEX hashes match the public base.
- Public Android OAuth client ID: `app_xwBKzt04752TTSfXnki17hmB`; package-derived callback template `{packageName}://auth.openai.com/android/{packageName}/callback`, resolving for the audited package to `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`. The client ID is public, not a secret. Authorization builder confirms code + PKCE S256, state/nonce/verifier, audience, scopes and conditional app_hash. Server acceptance remains unproven.
- Token serializers: authorization-code (`clientId/code/codeVerifier/redirectUri` + optional authSessionLoggingId), refresh (`clientId/refreshToken`) and revoke (`clientId/token`).
- DPoP uses an EC P-256 keypair in AndroidKeyStore, `SHA256withECDSA`, JWK + request claims and a DPoP header. Refresh retry can correct a bounded clock offset from HTTP `Date` for classified errors. The 32-byte Base64URL lookup-key nonce is a separate app-level operation; do not conflate it with standard HTTP DPoP-Nonce.
- Native first-party onboarding uses `/api/first_party_authorize/next` and a staged login/signup/MFA/passkey/workspace state machine. Its exact request DTO/body and challenge transitions remain pending.
- Usage is fetched by `GET /backend-api/wham/usage` with `OAI-App-Brand: chatgpt`; response is decoded as `soe1` and cached, but serializer semantics/UI mapping are missing. Reset-credit consume is `POST /backend-api/wham/rate-limit-reset-credits/consume` with `redeemRequestId` and nullable `creditId`; Free eligibility/quota attribution remains unproven.
- Play Integrity includes separate conversation-integrity, request-level Sentinel payload and device-integrity flows. Client presence does not prove server enforcement for a given endpoint.

### Unresolved / not yet demonstrated

- No live consumer login/token exchange, ChatGPT Free plan attribution, model list, prompt generation, streaming, cancellation or quota attribution has been verified.
- Missing static evidence includes first-party DTO/body, usage-response serializer/field semantics, complete lookup-key nonce caller/transport, remaining DPoP helpers, complete integrity callsite/payload mapping and conversation inference request/response/stream/cancel schema.
- DSH has a verified credential-storage design gap: Host `credentials-local` writes OAuth grants to app-private `$DSH_HOME/.credentials.yaml` (mode 0600, not application-level encryption). The custom API-key secure vault does not protect generic OAuth grants. Design a provider-specific secure backend/native Keystore-backed service before storing a ChatGPT refresh token.
- The prior unauthenticated authorize probe returned `invalid_authorize_request` using a deliberately non-equivalent request; it does not prove client/callback rejection. No credentials were entered.
- The separate product-delivery mechanism for replacing/substituting the official ChatGPT Android app with DSH remains unspecified in the finalized project docs/context retrieved so far. Do not assume package-name reuse, signing-key reuse, installer behavior, data migration or same-package update. Recover that exact mechanism from the later owner discussion and verify against source before any device/package action.

### Android consumer transport and DSH adapter boundary

- The official Android client defaults to native API base `https://android.chat.openai.com`; OAuth token endpoints remain on `https://auth.openai.com`. Native routes include `/backend-api/models`, `/backend-api/sentinel/chat-requirements`, `/backend-api/conversation` and `/backend-api/f/conversation`. Do not reuse the Codex/web `chatgpt.com` host for this consumer adapter.
- DSH's hand-declared custom-provider settings support only generic OpenAI Completions, OpenAI Responses and Anthropic Messages profiles; they do not expose consumer session lifecycle, DPoP, Sentinel, custom streaming or native account state. A separate Host-side `LlmAdapter` is the appropriate extension seam (`providerInfo/listModels/resolveModel/prepareCall/stream`, registered through `llm.registerAdapter`).
- Existing `openai-codex` subscription bridge is Codex, not ChatGPT consumer. Do not relabel it or reuse its endpoint/usage parser as ChatGPT Free evidence. Historical SIWC adapter is inactive; it is only a static reference for the Host adapter event contract.
- The inspected public Android conversation request builder sends user messages, model, parent, primary-assistant mode, stream and optional DIL settings; it does not send a DSH tool/function schema. Its decoder suppresses tool-role and internal recipient-directed assistant messages rather than emitting generic external tool-call events. Native DSH tool-call parity is therefore unproven, not a hard blocker.
- Owner-approved candidate: bounded DSH-controlled orchestration (prompt/parse/dispatch/follow-up) through the existing shared Host tool registry. Never execute arbitrary model text or unregistered tool names; validate schemas/permissions, preserve canonical history and tool-result provenance, and test role/history fidelity with mock-only tests before enabling. Do not report this as native model function calling. Patch 0117's current capability model lacks a native-versus-orchestrated mode; extend it if orchestration is adopted.

## 6. Required execution order — current checkpoint

1. Verify current repository, branch, HEAD and latest ledger entry before each work phase.
2. Finish evidence workflow run `49887375620` in `webmany1985-a11y/telefon-kanal`; verify APK hash, targeted source hashes, callgraph, redaction and per-class decompilation exits.
3. Export any remaining missing first-party DTO, usage serializer and Play Integrity payload/callsite classes only where the current evidence still has gaps. Do not repeat already verified source exports.
4. Close the static auth/session, DPoP, first-party onboarding, usage/quota, integrity and conversation transport map with class/method/serializer evidence; distinguish client behavior from server-side enforcement.
5. Complete the Official App → DSH gap matrix, including secure credential persistence and the legitimate boundary for app identity/integrity. Separately recover the owner-approved Android app-substitution mechanism; do not guess it from package/signature conventions.
6. Build mock-only protocol/adapter tests and secure-storage tests. Do not make live authorize probes or attempt package/signature/app-hash impersonation.
7. Only after static gaps are closed or individually classified as concrete blockers, implement a separate ChatGPT consumer adapter in the ordinary DSH chat while preserving the universal multi-provider architecture.
8. Verify real account/plan, models, generation, streaming, cancellation, continuity, refresh/expiry/logout and quota attribution. Run unit/integration/regression CI and packaged Android checks as applicable; state exact source SHA and run IDs.
9. No app installation, uninstallation, data deletion, credential access, or phone/account/region/network/time/VPN/settings changes without the owner's explicit instruction.

## 7. Recovery instruction

For any new chat, the first message/work step is:

1. Open `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` (this file).
2. Open `DSH-CHATGPT-ACTIVE-TASK.md`.
3. Open `docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md`.
4. Read the latest append-only entry at the end of `DSH-SESSION-LEDGER.md`.
5. Open `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`.
6. Verify current branch HEAD and working state.
7. Continue the first unfinished item in section 6 above.

**Never begin by searching old SIWC/Anonymous handoffs.** Search this canonical filename and the active task first. If search returns stale records, apply the precedence rules in section 4.


## 8. Superseding APK audit checkpoint — 2026-12-16

This section supersedes the older "35% / raw APK unavailable" coverage statements in section 5. The route decision itself is unchanged.

- Official base APK was reconstructed and verified against SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; ZIP integrity passed; 11 DEX files were extracted.
- Per-DEX JADX run #2 `49786349784` completed and emitted 89,554 Java files. The first nine DEX returned nonzero JADX statuses while still emitting source files; classes10/11 returned zero. Coverage is broad but imperfect, not a clean 100% decompilation.
- The initial 600-source export was incomplete due to broad matching and first-600 truncation. Priority-ranked run #5 `49790003646` completed decompilation but failed in the Python redaction helper before source export; no artifact was uploaded.
- Redaction helper fixed in evidence repository commit `129cc519973389259deb0ac86ca8badb64278812`; local Python compile/behavior validation passed six redaction cases. Workflow now triggers on helper changes, commit `cc5203cdb06ca398b9d1c39512acd166dd3befb6`.
- Corrected run #6 `49795475164` / job `153413661334` had passed checkout, APK reconstruction/hash/ZIP validation, DEX extraction, Java and JADX setup, and was still in per-DEX decompilation at last poll. Priority extraction, redaction validation and artifact upload remain unconfirmed.
- Preliminary leads from the incomplete bundle: `dgt.java` is a conversation integrity token generator using Play Integrity Standard API with cached/refreshable tokens; `x9e.java` contains redirect-sensitive Ktor header handling for `OAI-client-session`, `ChatGPT-Account-ID` and `ChatGPT-Residency-Region`. These are leads only until reconciled against the corrected priority export. DEX strings for OAuth and conversation endpoints remain string hits, not active callsite proof.
- Current DSH branch checkpoint before this update: `0a45c11da652e6efab452f840c00d372c8c69465`. The current active task and append-only history are in `DSH-CHATGPT-ACTIVE-TASK.md`, `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md`.
- Next: poll run #6, inspect its artifact and source index, trace exact auth/session/network callsites, then complete the Official App → DSH gap matrix before adapter implementation. No official consumer ChatGPT adapter exists yet.


## 9. Superseding APK source review — 2026-12-16

The run #6 in-progress note in section 8 is superseded by the completed audit:

- Per-DEX run 49795475164 / job 153413661334 succeeded and uploaded artifact 17000352607 (4,250,846 bytes; SHA-256 1752bfbd28450507e48ca6ac865a5f65057c283bab427983161fc93f8983b267).
- Base APK hash verified; 11 DEX; 89,554 Java source files emitted. First nine DEX returned nonzero JADX statuses while still emitting source; the result is broad but imperfect.
- 2,760 priority sources were exported, all source hashes verified, six redaction self-tests passed and 92,330 text files were redacted.
- Source evidence now confirms the authorization-code/PKCE/state/nonce builder, package-derived callback, conditional app_hash, token exchange and ID-token validation, Auth0/DPoP credential structures, two Play Integrity paths, redirect header sanitization and SSE-to-WebSocket handoff metadata.
- The exact OAuth client ID, token serializer/network client, secure storage implementation, consumer inference request/callsite, integrity-token transport, cancellation and quota attribution remain open. No server-side enforcement is inferred from SDK presence.
- Dependency-aware run #7 (49803958202 / job 153443036248) is pending completion. It must be inspected before adapter implementation.
- DSH provider source remains unchanged; no official ChatGPT consumer adapter exists. The existing Codex provider remains separate and cannot satisfy this task.

Detailed source references and hashes are in docs/session-log/2026-12-16-chatgpt-official-apk-audit.md. The primary route remains unchanged: finish evidence, build the DSH gap matrix, then implement the independent ChatGPT adapter in the ordinary DSH chat.


## Addendum — consumer request protocol and public build qualification (2026-12-16T17:02Z)

The internal APK reveals the actual ChatGPT consumer generation protocol: model catalog GET /backend-api/models; requirements POST /backend-api/sentinel/chat-requirements; generation POST /backend-api/f/conversation with Bearer and ChatGPT-Account-Id; SSE event parsing and resume handoff. The exact body and event contract are in the active task and gap matrix.

However, the inspected native DeviceIntegrity implementation is explicitly internal-only: it rejects any package other than com.openai.chatgpt.internal and requires the official-debug-signed internal app. The public Google Play package is com.openai.chatgpt. Therefore the internal APK's integrity implementation is not an implementation target for DSH. Before choosing the final authenticated integration, audit the public package and verify its Browser auth, account session, integrity requirements, model catalog and generation protocol. Public APK download was not completed; no public-build parity claim is made.

## 10. Superseding public APK and Valdi protocol checkpoint — 2026-12-16T20:35Z

This section supersedes the final bullet of section 9 stating that public APK download was not completed. The verified base APK manifest is the public package.

- Asset-audit run `49898494157` succeeded. Manifest proves package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, minSdk `32`, targetSdk `37`. The base APK SHA-256 matches the audited DEX source artifact.
- The Valdi bundle confirms model discovery at GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, parent-message resolution via GET `/backend-api/conversation/{id}`, and generation via POST `/backend-api/f/conversation`. The request carries the latest user message, model, conversation/parent IDs, primary-assistant mode, stream flag and timezone offset; it does not resend the complete transcript on every turn.
- The direct worker uses SSE with reconnect disabled. `stream_handoff` resumes by POSTing to the supplied path plus `/resume` with `conversation_id`, `model`, `offset`, `stream:true` and `x-conduit-token`; at most three handoffs are supported. `subscribe_ws_topic` and authenticated WebSocket interfaces exist, but their use in the main response stream remains unproven pending the native service audit.
- The event decoder applies JSON-patch-like delta operations, extracts conversation/parent IDs, text, reasoning, DIL and entity references, and filters tool-role/internal recipient-directed messages. No generic external tool-call events are surfaced; DSH controlled orchestration remains the approved path.
- Attachments use POST `/backend-api/files`, a signed upload URL restricted to approved blob/S3/OAI host suffixes, then POST `/backend-api/files/process_upload_stream`; message parts reference `file-service://{fileId}`. Conversation history/list/pin/rename/download endpoints are also present.
- The JS fallback integrity provider obtains `/backend-api/sentinel/chat-requirements` and proceeds with the sentinel token only when no `turnstile`, `proofofwork` or `so` challenge is required. If a challenge is required without a supported first-party provider, it fails explicitly.
- The bundled native `DeviceIntegrityService` is internal-only: it rejects any package other than `com.openai.chatgpt.internal` and requires an official-debug-signed internal app. It is not a DSH implementation target. The public package's runtime provider availability is not fully proven; do not copy the OpenAI Play Integrity project, internal package identity or attestation.
- Host API interfaces support cancellable HTTP tasks and authenticated WebSocket connect/revalidate; the main SSE resume path is now confirmed, but remote cancellation, WS topic handoff and `useSheepGateway` usage remain open.
- No DSH source/runtime/device/account changes or live ChatGPT requests. Full evidence and hashes: `docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md`.

### Request identity header detail

The public app's shared DEX interceptor adds `User-Agent` and `OAI-Package-Name` from app configuration; the config embeds package/version `com.openai.chatgpt` / `1.2026.342` / 2634224. The runtime package-header value is supplied as a config field and was not independently traced. DSH must send its own package and User-Agent truthfully. Native integrity failure markers `oai-android-play-integrity-token-failed` and `X-Sentinel-Payload` must not be fabricated.
