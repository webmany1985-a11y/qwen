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

## 5. Confirmed facts vs unresolved research

Current APK audit checkpoint: `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`.

Confirmed in that checkpoint:
- Official package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- Manifest contains `chatgpt:` and `com.openai.chat://auth` callback paths; callback dispatch is not fully traced.
- Authorization URLs and scope strings were found in `ib8.java`; exact OAuth client ID and callsite are unresolved.
- Auth serializers expose client/session/token-related fields.
- Play Integrity classes and payload category strings were found, but server enforcement and endpoint binding are not proven.
- JADX coverage was about 35% (21,856 / 60,940 classes) with 110 errors; full multidex analysis is incomplete.
- Raw APK/DEX are not currently in the analysis workspace according to the checkpoint; restore/retrieve read-only and revalidate the recorded APK hash before relying on it.

Not yet established: complete DEX inventory/decompilation; exact client ID; full OAuth/PKCE/callback/token flow; secure credential storage and refresh lifecycle; actual inference endpoint/payload; streaming/cancellation; quota attribution; exact attestation enforcement; complete DSH gap matrix.

Do not turn an unresolved item into a fact or a hypothesis into a root cause.

## 6. Required execution order

1. Read this decision, active task, product concept, latest audit and ledger.
2. Verify repository, branch, current HEAD and working state; check the newest ledger entry before acting.
3. Restore the official APK and splits read-only; verify SHA-256/signature; enumerate all DEX.
4. Complete APK/auth/session/network research with evidence and explicit coverage/errors.
5. Build the official-app-to-DSH gap matrix and identify reusable DSH components.
6. Implement the selected account-based route in the ordinary DSH chat while preserving the multi-provider architecture.
7. If route A is concretely blocked or incomplete, investigate route B from observed evidence; do not jump to spoofing or assume identity can be copied.
8. Test account/plan identity, models, real consumer prompt, streaming, cancellation, continuity, refresh/expiry/logout, quota attribution, Android runtime and regression CI as applicable.
9. Update the active task, roadmap and append-only ledger. Do not declare complete without end-to-end evidence.

No app installation, uninstallation, data deletion, credential access, or phone/account/region/network/time/VPN/settings changes without the owner's explicit instruction.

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
