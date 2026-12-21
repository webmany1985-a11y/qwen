# DSH ChatGPT — Official Android → DSH gap matrix

**Date:** 2026-12-16  
**Status:** Preliminary evidence-based matrix; source-level audit is still in progress.  
**Project repository/branch:** \`webmany1985-a11y/qwen\` / \`dsh-go-russian-integration\`  
**Project HEAD at creation:** \`2a31e72ca3ac42c90b8d84fc57faa3f4a9655571\`  
**Upstream DSH baseline:** \`ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442\`  
**Official APK:** \`com.openai.chatgpt\` 1.2026.342 / versionCode 2634224  
**Base APK SHA-256:** \`99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0\`

This is a working matrix, not a completion claim. Evidence coverage, JADX warnings and unresolved callsites remain explicit. Do not begin the authenticated adapter until the remaining official-app source gaps are closed or individually documented as blockers.

## 1. Confirmed official-app behavior vs DSH

| Area | Official Android evidence | Existing DSH equivalent | Gap / status |
|---|---|---|---|
| APK identity and signature | Manifest/signature artifact independently verified. Package/version above; base and three supplied splits verify v3 with the same signer certificate. | DSH is a distinct upstream app/runtime build. | **Unknown / owner product direction:** the intended substitution mechanism is not yet technically specified or validated. Do not guess package/signing/update migration. |
| OAuth authorization | \`zsq0\` builds authorization code + PKCE S256 request with random state/nonce/verifier, audience, scopes and app/device metadata. \`ib8\` holds native authorize endpoints/scopes. \`t9h\` supplies app OAuth configuration. | Existing SIWC bridge and Codex subscription bridge are separate routes. | **Missing:** no native ChatGPT Android consumer OAuth flow in DSH. Native client ID/config and server acceptance constraints need full callsite review. |
| OAuth callback | \`z68\` constructs package-derived callback; manifest independently registers scheme/host/path on exported \`WebRedirectActivity\`. | DSH has generic browser OAuth infrastructure for other providers and a separate SIWC bridge. | **Missing:** no DSH-owned implementation of the official-app callback contract. Must establish whether an independently registered DSH callback is accepted. |
| Token exchange | \`vdp0\` coordinates \`oauth/token\` TokenExchange, checks returned ID-token nonce and account lookup-key identity before saving credentials. | DSH has generic OAuth/credential plumbing and a Codex/SIWC auth bridge. | **Partial only:** the native Android exchange/serializer/network contract is not yet completely mapped. Codex/SIWC grants are not interchangeable. |
| Credential storage | \`di8\` schema; \`xg8\` persistence; \`bg8/zf8\` Auth0 SharedPreferences namespace; \`xh8\` guarded deletion/update. | DSH engine credential store and Android Keystore-backed provider-key vault exist. | **Missing:** DSH ChatGPT-specific secure persistence, account binding, migration/recovery, refresh, revoke and logout semantics. Do not copy Auth0 app secrets or assume SharedPreferences is suitable for DSH. |
| DPoP | \`py2\` coordinates DPoP key lifecycle via \`g73\`; \`oy2/jy2\` sign/prove. App request builder attaches DPoP only when token type is DPoP. | No ChatGPT consumer DPoP adapter. | **Partial:** concrete key-store implementation \`gax\` and proof object \`zp\` remain targeted export items. DPoP must be conditional on observed token type. |
| Account / plan identity | Token response parser \`ob8\` requires \`user_id\`; token expiry derives from \`exp\`. | DSH account state is provider-specific; Codex usage/plan is a separate product route. | **Missing:** prove real ChatGPT account identity and Free plan/consumer entitlement. Login success alone is insufficient. |
| Model catalog | Official-app full catalog callsite not yet established. | Generic DSH provider model catalog and model selector exist. | **Missing:** account-bound consumer model catalog, availability and capability metadata. |
| Consumer inference request | Android API/integrity and conversation strings are present, but exact active request callsite/body is not yet mapped. | DSH has generic provider execution and a separate anonymous protocol research adapter. | **Missing:** real consumer inference route and request schema. No inference route is inferred from endpoint strings alone. |
| Streaming / continuation | Earlier source review shows SSE-to-WebSocket handoff metadata; exact consumer callsite, parser, ordering and continuation state remain open. | DSH ordinary chat already has event streaming and cancellation orchestration; anonymous parser/session is isolated under \`providers/chatgpt-anon\`. | **Partial:** protocol mapping and provider-specific event translation remain unproven. |
| Cancellation | Official-app cancellation request/callsite not yet identified. | DSH chat runtime has turn cancellation. | **Missing:** provider cancellation semantics and safe abort/cleanup. |
| Conversation continuity | Official token/session and conversation state are not yet fully mapped. | DSH owns canonical conversation history and provider context handoff. | **Partial:** need map official continuation identifiers and determine what can be stored per DSH provider account without replacing canonical DSH history. |
| Attachments / tools | Official consumer attachment and tool round-trips not yet mapped. | DSH has attachments and shared Tool Gateway; model capability contract keeps unknown values explicit. | **Missing:** ChatGPT-specific supported modalities/tools and tested round-trip. |
| Quota / usage | Refresh telemetry exists; actual consumer usage/quota endpoint and attribution remain unknown. | DSH has usage tracking, but no ChatGPT consumer source. | **Missing:** show actual account plan, remaining/reset values and which consumer quota was consumed. Never infer from HTTP 403/429 or Codex usage. |
| Integrity / attestation | Client has nonce-bound Play Integrity path to \`/backend-api/playintegrity\`; a separate conversation-integrity path exists. | No official ChatGPT app attestation in DSH. | **Unknown:** client-side presence is proven; server enforcement, required endpoints and DSH enrollment/authorization are not. Do not fabricate or bypass assertions. |
| Refresh / expiry / logout | Credential fields and refresh bookkeeping are proven; exact refresh network contract is not. | DSH generic credential store handles other provider grants. | **Missing:** refresh request, token rotation, expiry races, revoke, logout and restart recovery. |
| Redirect/header security | \`x9e\` strips account/session headers on cross-origin redirects unless managed-redirect conditions apply. | DSH generic HTTP stacks have their own header behavior. | **Missing:** reproduce only the verified origin-scoped security behavior; do not forward bearer/account/session headers across origins. |

## 2. Existing DSH implementation inventory

### Present, but not a ChatGPT Free adapter

- \`providers/chatgpt/\` currently contains documentation and progress files only; no authenticated consumer adapter source is present.
- \`providers/chatgpt-anon/\` contains a research-only JavaScript parser/transport/session. It uses DSH-generated device identity and the anonymous endpoint; it has no ChatGPT OAuth bearer token, ChatGPT account ID or verified consumer entitlement. Its own README explicitly says it is not registered as a live provider and has not been tested against the live endpoint.
- The anonymous adapter has deterministic unit tests for request DTO shape, parsers, HTTPS transport, cancellation, SSE and session behavior. These tests do not establish consumer-account access and the route is superseded as an active solution.
- DSH's generic provider backend (\`app/lib/state/provider_backend.dart\`) configures \`llm-pi-ai\` custom routes and API-key credentials. The local key vault is for key-based custom providers; it is not a ChatGPT consumer OAuth store.
- DSH account UI/bridge (\`app/assets/engine/auth/bridge.mjs\`, \`index.mjs\`) exposes \`openai-codex\` (Codex subscription) and a separate \`openai-siwc\` path. Both are explicitly excluded as the ChatGPT Free solution by the current owner-approved decision.
- DSH's provider-neutral model contract, shared conversation/runtime, provider routing and account surfaces are reusable foundations. Reuse must preserve the DSH-owned canonical conversation and provider provenance.

### Reusable DSH foundations to confirm against the current branch

- Provider/model routing and model catalog: \`app/lib/state/models_state.dart\`, \`providers_state.dart\`, \`provider_backend.dart\`.
- Account UI/backend state: \`app/lib/state/account_state.dart\`, \`account_api.dart\`.
- Ordinary chat, canonical history and cancellation orchestration: \`app/lib/state/chat_state.dart\` and related session/runtime state.
- Secure local storage abstraction: \`app/lib/secrets/secure_storage.dart\` and \`app/lib/state/provider_keys.dart\`.
- Host-side authentication and subscription bridge: \`app/assets/engine/auth/bridge.mjs\`, \`index.mjs\`.

These are architectural entry points from the pinned upstream tree; verify their current patched versions and tests before implementation.

## 3. Evidence quality and open source-export work

- Run #8 artifact \`17008486344\` was independently checked: ZIP SHA-256 \`82976a1bd28833ccf5c8a74dcfb95ad8dbd275364b8f46651b59533b49122700\`; 5,810 exported source files and 5,810 matching index hashes; no missing/mismatched indexed sources.
- JADX emitted 89,554 source files across 11 DEX, but nine DEX returned nonzero exit statuses. Run #8 includes broad source output, not proof of clean full decompilation.
- Run #8 source export did not include concrete \`dng\`, \`gax\` or \`zp\` classes, though callsites refer to them. These were added to \`EXACT_CLASSES\` in evidence repository commit \`4f376632699ad07e3cb2d2b4dd797b330e009545\`.
- Run #8 classes3 had an observed Java heap OutOfMemoryError at JADX save stage. Evidence workflow now retries only classes3 on OOM with a larger heap and uploads the first-attempt log separately; workflow commits \`9c39d5fc6f4ee1b8085bb5f2a2aca1a7debdbc74\` and \`0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25\`.
- Evidence run #9 (\`49815168926\`, SHA \`9b8f78448ae9463efe196642fcc0263ba0e0e2bd\`) was interrupted by newer commits; DEX step was cancelled and the redaction step had started. It has no confirmed final artifact.
- Evidence run #12 (\`49819133967\`, SHA \`0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25\`) is the current run. At the last poll, checkout and APK reconstruction/hash/ZIP validation passed; Java 17 passed; JADX download/verification was in progress. No artifact yet.

## 4. Next ordered work

1. Poll evidence run #12; validate the artifact and every source-index SHA if uploaded.
2. Review \`dng\`, \`gax\`, \`zp\` and the classes3 retry log; then trace concrete token exchange serializer/transport, DPoP keystore/proof object and request-header semantics.
3. Identify the official consumer model-catalog and inference callsites, including stream, cancellation, continuation, attachment/tool, quota and integrity enforcement.
4. Complete and review the official-app → DSH matrix; update statuses only with source or runtime evidence.
5. Only then implement the independent ChatGPT consumer adapter in the ordinary DSH chat, preserving the multi-provider architecture.
6. Run unit, integration, Android runtime/build and end-to-end account/plan/inference/stream/cancel/continuity/refresh/logout/quota tests. Keep live account tests gated and explicit.

**Current result:** no ChatGPT Free consumer adapter has been implemented; no live ChatGPT account inference has been tested. The research adapter and Codex/SIWC routes do not count as completion.


## 5. Supplemental source trace — authenticated API, stream handoff and DSH integration seams (2026-12-16)

### Additional official-app evidence

| Area | Newly verified source evidence | What it proves | Still unresolved |
|---|---|---|---|
| Authenticated account API | classes2/com/openai/valdi/oai/platform/OAIAuthenticatedAccountService.java exposes account identity, scope/lifetime, API service, authenticated WebSocket connect and revalidation. | A first-class account-scoped API abstraction exists in the Android app. | Exact creation/authorization callsite and whether conversation execution uses this same instance. |
| Unary/stream API | OAIAPIService.java exposes send and chunked stream; both return OAIAPIRequestTask, whose cancel() is exposed. OAIAPIRequest.java carries method/path/body/headers/retry/gateway fields. | The platform API abstraction has request, streaming and cancellation surfaces. | Actual consumer chat request path/body, response schema and which calls use this service. |
| Authenticated WebSocket | OAIAuthenticatedWebSocketRequest.java contains path, extra headers, subprotocols and health policy; the account service returns a WebSocket connection. | The authenticated account abstraction supports WebSocket transport. | Exact conversation WS URL, topic framing, revalidation behavior and cancellation/close mapping. |
| SSE handoff | classes5/com/openai/feature/conversations/impl/conversation/stream/a.java detects resume_sse_endpoint and subscribe_ws_topic, captures resume endpoint/topic and triggers StreamHandoffException. | Conversation streaming can hand off from SSE to a resume/WebSocket path. | Complete resume request, event ordering, auth headers, terminal/error semantics and live behavior. |
| DSH custom provider seam | Pinned upstream provider_backend.dart supports generic route settings, credentials and model declarations. | Existing reusable route/catalog/configuration boundary. | Not a ChatGPT consumer account auth/refresh/entitlement implementation. |
| DSH account and secret storage | account_state.dart/account_api.dart are DeepSeek-specific; AppSecureStorage and ProviderKeyVault store generic secrets/custom API keys. | Reusable storage and account UI patterns exist. | ChatGPT account-bound secure credential lifecycle and provider account metadata are absent. |
| DSH chat/model runtime | models_state.dart reads Host model catalog; chat_state.dart owns canonical conversation and turn orchestration. | Reusable ordinary-chat/model-selection/cancellation foundation. | A registered ChatGPT consumer route and provider-specific event adapter are absent. |

### Updated assessment

The official app's platform layer now has a concrete generic authenticated API/WebSocket contract, and the conversation SSE handoff condition is source-confirmed. This improves the streaming architecture map but does not identify the account bootstrap or consumer inference request itself. Do not equate an interface declaration with proof of the exact callsite.

The DSH integration seam is clear enough to plan: add a provider-specific Host/runtime adapter and expose it through the existing model catalog and ordinary chat; retain DSH-owned history and provider provenance. Do not implement token import, app-identity spoofing, or attestation emulation as a shortcut. Account bootstrap, entitlement, consumer request and quota evidence remain hard prerequisites.

Evidence run #12 49819133967 on 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25 is still in progress at the last poll (2026-12-16T14:33:35Z); DEX decompilation is active and no artifact is available. The job-log 404 is a retrieval issue only.


## 6. Supplemental source trace — native auth and renewable-session bridge (2026-12-16)

| Area | Newly verified source evidence | What it proves | Still unresolved |
|---|---|---|---|
| Native auth methods | OAIAuthenticationMethod contains Browser and Codex; OAIAuthenticationCapabilities exposes browser/codex booleans. | The app's native bridge declares two auth method families. | Whether Browser corresponds to the consumer ChatGPT login flow and whether it is externally enrollable. |
| Auth callback | OAIAuthenticationService.signIn(method, completion); completion returns accessToken or typed failure; task is cancellable. | A bridge-level sign-in contract and typed failure surface exist. | Concrete callback implementation, token type/audience/scope and account binding. |
| Renewable auth | OAIRenewableAuthentication supports signIn, restore(sessionId), accessToken(sessionId, rejectedAccessToken) and clear(..., revokeRefreshToken). | The platform exposes session restore/renew/clear lifecycle callbacks. | Concrete implementation, refresh endpoint/body, token rotation, revoke semantics and durable store. |
| Scoped authorization | OAIScopedAuthorizationRequest carries scope, reauthentication and workspaceId. | The app has a separate scoped authorization operation. | Actual scope values, response and use sites. |
| Bridge implementation | OAIPlatformServices aggregates these services; generated adapters arq0/hsq0 delegate to supplied functions. | The DEX interfaces are Valdi/Kotlin bridge contracts, not the concrete callback implementations. | Need inspect embedded APK assets/Valdi JS bundles and trace the callbacks to account/session services. |

The next evidence step after run #12 is to extend the read-only workflow beyond DEX: inventory APK entries, identify embedded textual JS/JSON/config bundles, and export only bounded source-like assets with redaction and SHA-256 index verification. The current per-DEX workflow does not export those assets. Do not assume Browser == consumer ChatGPT, and do not treat callback signatures as a third-party authorization route.


## Superseding run #12 poll — 2026-12-16T14:43:11Z

The earlier status line above saying JADX verification was still in progress is superseded. The evidence workflow is `webmany1985-a11y/telefon-kanal`, run #12 `49819133967`, job `153497665365`, exact SHA `0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25`. Checkout, base APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX 1.5.7 verification have passed. Per-DEX decompilation is currently in progress; priority source export, redaction and artifact upload are pending; no artifact is available yet. The workflow retries classes3 with 6 GiB only when its first attempt reports OOM and preserves the first-attempt log. A job-log retrieval returned Azure 404 BlobNotFound; this is not a workflow failure. Next: validate run #12 artifact and inspect dng/gax/zp/classes3, then extend the read-only workflow to inventory and export bounded embedded Valdi JS/JSON/config assets with redaction and SHA-256 verification. No DSH ChatGPT provider implementation or live consumer inference has been completed.


## 7. Supplemental Valdi module trace — account check, credential recovery and native transport (2026-12-16T16:44Z)

| Area | Verified embedded module evidence | What it proves | Still unresolved |
|---|---|---|---|
| Account check | oai_authentication_session: ChatGPTAuthenticationApiClient.checkAccounts(), GET /backend-api/accounts/check/v4-2023-04-27; typed response includes account IDs, plan_type, can_access_with_session, account list/order. | A concrete account-check endpoint and response schema are embedded in the official app. | How the authenticated session is created, exact response semantics for Free, and whether DSH can obtain this session. |
| Session-authenticated requests | SessionAuthenticatedAccountService validates bearer token and safe encoded origin-relative path. | The app gates session requests on token/path validation. | Actual consumer chat callsite and required request headers. |
| Rejected credentials | recoverRejectedCredential recognizes revoked/invalidated, SSO-required and expired-token errors; handles Revoked/RequiresSSO/Renew separately. | Credential recovery is typed and distinguishes renewal from revocation/SSO. | Concrete refresh endpoint, request body, rotation and durable credential lifecycle. |
| Native renewable auth | OAINativeCredential delegates signIn/restore/accessToken to host renewableAuthenticationService. | Valdi invokes a native-owned auth/session bridge. | Whether Browser auth maps to consumer ChatGPT, concrete host implementation and DSH-usable grant. |
| Native API | OAINetworkClient delegates unary send and chunked stream to apiService.send/stream; lifecycle retains native refs and propagates cancellation. | The host API service owns request/stream execution and cancellation. | Exact conversation inference path, payload, model selection, headers and response mapping. |
| SSE | valdi_http SSE parser/client validates event-stream responses, retry, Last-Event-ID, reconnect and close cancellation. | Generic SSE transport behavior exists. | Whether this transport is used for consumer chat and its direct binding to the conversation handoff class. |
| WebSocket | oai_websocket implements session states, send queues, health checks, abort/close/error propagation; platform creates native WS factory. | WebSocket lifecycle and native transport integration exist. | Exact authenticated conversation WS path/topic/frame protocol and resume request. |
| Protected keys | oai_crypto declares hardware Secure Enclave / OS-protected non-extractable key protection and typed failures. | Native protected-key capability contract exists. | Actual callsites and whether the consumer session uses these keys. |

Evidence details: run #12 49848248026, exact evidence SHA 7df39c2e2e8c91a817d5bc1ff75c674394a11f14, artifact 17021274825, SHA-256 54e0140990d1195271203f2d75f453f462c6e3b98678c863728705a1d56df0a1. APK base hash matched expected. Scanner found/decompressed 119/119 Valdi modules but reached its 500,000 extracted-string ceiling; full source extraction is not claimed. Run #13 failed due scanner variable initialization (UnboundLocalError: variants); fixed in evidence-repo commit a9d38a77c3c41785393ed065f1688441fb39d2c5. Run #14 49849716513 is pending verification at checkpoint time.

The official native transport/auth contracts are evidence, not proof of an independently authorized DSH route. No ChatGPT provider source implementation or live Free inference has been completed.


## 8. Native host API implementation and conversation stream handoff (2026-12-16T16:47Z)

| Area | Confirmed source | What is established | Remaining gap |
|---|---|---|---|
| Authenticated API host | defpackage.qdx implements AuthenticatedValdiApiService. | Concrete host implementation, safe /backend-api path validation, host rejection, header/body mapping, timeout/policy handling, typed failure mapping. | Exact route-specific auth/session binding and whether DSH may invoke it. |
| Request contract | OAIAPIRequest / OAIAPIResponse / OAIAPIService. | Method/path/bodyJson/useSheepGateway/headers/retry controls; response status/body text/bytes/content type; unary and chunked stream callbacks. | Exact conversation request schema and model selection. |
| Request execution | qdx with ndx, pdx and mdx; underlying p5k1 extends qx9 HttpRequester. | Native HTTP client handoff, stream callback, cancellation/error/telemetry plumbing. | Concrete DSH-compatible transport and session lifecycle. |
| Account boundary | OAIAuthenticatedAccountService / yqq0 / OAIAuthenticatedAccountIdentity / OAIAccountScope. | accountUserId, workspaceId, apiOrigin, scope lifetime, API service, revalidate and authenticated WS connect. | Construction callbacks and source of valid consumer account session. |
| SSE → resume handoff | conversation stream handler recognizes resume_sse_endpoint and subscribe_ws_topic, then raises StreamHandoffException. | Actual event-driven stream handoff, not just generic transport support. | Dynamic endpoint value, exact WS frames, auth headers and reconnect/resume behavior. |
| DPoP/key store | zp AccessToken contains optional DPoP signer; gax uses AndroidKeyStore AES/GCM and P-256 EC. | Protected local key operations and DPoP signer slot. | Exact signer producer/callsite and token binding. |
| Device-integrity origin helper | vmd lists /backend-api/conversation, /backend-api/f/conversation, /backend-api/sentinel/chat-requirements and validates trusted HTTPS first-party origins. | Configured path/origin set exists. | Do not assume it is the live chat request builder; trace consumers/callsites. |

Evidence: DEX run 49819133967, SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25, artifact 17013078248, SHA-256 eaa2b0c44e45ecd7d9f079de0659d95b3b59426586751555d0007871cc1fc916. classes3.dex hit Java heap OOM at 72% during save, but exported 7,968 sources and included dng. dng is a synthetic dispatcher, not the API wrapper; qdx is the actual wrapper. Valdi run #14 49849716513 passed against SHA a9d38a77c3c41785393ed065f1688441fb39d2c5; artifact 17023104036, SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c; 119 modules, 477,542 strings, all 119 covered, raw modules not exported. Common credential-pattern scan returned no matches, which is not a proof of absence of secrets.

No DSH provider runtime, account login or live inference has been completed. Native app internals are not automatically an independently authorized consumer API route.


## 9. Native authentication bridge and workspace token lifecycle (2026-12-16T16:53Z)

| Area | Confirmed source | What is established | Remaining gap |
|---|---|---|---|
| Login mode | OAIAuthenticationMethod / OAIAuthenticationCapabilities. | Browser and Codex are separate enum values and separately advertised capabilities. | Concrete Browser callback implementation and the exact consumer ChatGPT grant returned. |
| Login bridge | OAIAuthenticationService / arq0 / OAIAuthenticationCompletion. | signIn(method) and typed completion callback. | Callback binding and redirect/token exchange callsite. |
| Renewable session | OAIRenewableAuthentication / hsq0 / OAIRenewableAuthenticationCompletion. | signIn, restore(sessionId), accessToken(sessionId,rejectedAccessToken), clear(...,revokeRefreshToken), credential/cleared/failure callbacks. | Exact session ID creation, persistence mapping and refresh API declaration. |
| Auth repository | com.openai.feature.auth.impl.a, ci8, nve1, zp, ob8. | Credential storage, JWT user_id/exp, DPoP signer slot, token refresh/recovery and protected-key support. | Complete auth route declaration and how native account/session is attached to Valdi. |
| Workspace exchange | com.openai.feature.auth.impl.b calls AuthApiImpl.p68.c and validates chatgpt_account_id. | Workspace token exchange is account-bound; mismatch is rejected. | Endpoint/body and which account/workspace scopes are accepted. |
| Auth error/telemetry | w051. | Sentry sanitizer redacts authorize/first-party authorize and OAuth token/revoke data. | Route strings are not proof of actual callsites or request schema. |

Targeted source export commit 78acdbffd6f3abf97f9430b8ae78c44933af2597 adds ytp0/p68 exact classes; run 49851588371 pending at checkpoint time. No DSH provider runtime or live ChatGPT generation changed.


## 10. Consumer generation protocol and internal/public integrity split (2026-12-16T17:02Z)

| Area | Confirmed internal APK evidence | Remaining gap for DSH |
|---|---|---|
| Model catalog | GET /backend-api/models with supports_model_picker_upgrade_presets=true; response default_model_slug, models and versions/intelligence_presets. | Public build parity and current Free model catalog. |
| Requirements | POST /backend-api/sentinel/chat-requirements; response token and optional turnstile/proofofwork/so required challenges. | Public-build response semantics and challenge requirements for a real Free account. |
| Generation | POST /backend-api/f/conversation; Bearer + ChatGPT-Account-Id; action=next, primary_assistant, messages, model, parent_message_id, stream=true, timezone offset and optional attachment/DIL metadata. | Public-build parity, exact optional fields and real account entitlement. |
| Context | GET /backend-api/conversation/{id}; current_node used to resolve parent message. | Public-build parity and full context/attachment contract. |
| SSE resume | resume_conversation_token, stream_handoff, resume_sse_endpoint, message_stream_complete; up to three handoffs. | Exact dynamic resume URL, WS topic/frame protocol and live reconnect semantics. |
| Device integrity | DeviceIntegrityService.prepare(accountId, accessToken, baseUrl, conversationId, parentMessageId); returns bodyPatchJson and header arrays. Internal native implementation uses Play Integrity and bot_token patch. | Internal implementation hard-guards com.openai.chatgpt.internal; public package com.openai.chatgpt requires its own verified implementation. |

Package qualification: internal DEX code explicitly rejects any Android package other than com.openai.chatgpt.internal and says the official-debug-signed internal app is required. Official Google Play listing identifies the public app as com.openai.chatgpt (https://play.google.com/store/apps/details?id=com.openai.chatgpt). The internal APK must not be treated as the public package. Public 1.2026.328 package metadata is available on APKMirror but public APK bytes were not downloaded in this session. No DSH provider runtime or live inference has been completed.


## 11. AuthApiImpl request and DPoP follow-up — 2026-12-16T18:35Z

| Area | Newly verified source evidence | What it establishes | Still unresolved |
|---|---|---|---|
| Auth API implementation | defpackage.p68 (AuthApiImpl) delegates typed requests through ytp0. | Concrete auth API orchestration and typed request DTO usage. | Exact route declaration, URL composition, serializer and all callsites. |
| Authorization-code exchange | sn8 DTO defaults to authorization_code; p68.a constructs/submits it. | An authorization-code exchange request path exists. | Exact field names/values, PKCE/callback binding, client ID and route. |
| Refresh request | zvz0 DTO defaults to refresh_token; p68.g submits it. | A refresh-token request DTO/call path exists. | Endpoint, body serialization, refresh rotation and revoke semantics. |
| Google token exchange | hg81 defaults to token-exchange grant, Google ID-token subject type/issuer and audience https://api.openai.com/v1. | A distinct Google identity/workspace token-exchange DTO exists. | Whether/how it is used for a particular account/workspace; not the general consumer ChatGPT login route. |
| DPoP recovery | p68.d corrects timestamp offset using server timing and retries after proof timestamp errors; retry code set includes invalid_dpop_proof, refresh_token_reused, token_expired. | DPoP clock-skew recovery and typed error classification are implemented. | Exact proof construction/headers and low-level request body; p68.f decompilation failed. |
| Key storage | gax uses AndroidKeyStore AES/GCM and P-256 EC keypairs; zp stores token metadata plus optional DPoP signer. | OS-protected key operations and DPoP signer slot. | Exact key alias lifecycle and DSH-usable authorized credential flow. |

Evidence: evidence repo run 49851588371, job 153612022679, source SHA 78acdbffd6f3abf97f9430b8ae78c44933af2597, artifact 17024489686, SHA-256 cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270. The bounded export contains 5,847 Java sources; no full-APK completeness claim. dng is not the network wrapper; qdx remains the authenticated API host implementation. No DSH provider runtime or live ChatGPT generation has been completed.


## 12. Credential persistence / signer binding — 2026-12-16T18:46Z

| Area | Verified source evidence | What it establishes | DSH implication / remaining gap |
|---|---|---|---|
| Auth0 store | bg8 → zf8 calls Context.getSharedPreferences("com.auth0.authentication.storage", 0); di8 enumerates access/refresh/ID token, expiry, token_type, scope, session IDs, refresh bookkeeping, workspace_tokens, user_id and key_pair_alias. | The inspected client uses an Auth0 SharedPreferences-backed credential namespace with per-user/workspace keying. | Do not copy this storage implementation; DSH must use its own secure storage and account ownership checks. |
| Account binding | ci8 checks stored user_id/session logging ID/pending deletion; ob8 parses JWT user_id and exp. | Credential records are tied to user identity and token expiry. | Exact active account/plan check still required; JWT user_id is not Free entitlement. |
| DPoP signer | AuthRepository creates zp and attaches nve1 signer only for DPoP token type; gax uses AndroidKeyStore AES/GCM and P-256. | Token-type-conditioned DPoP signer and protected-key lifecycle. | Exact public-client parity and signer proof header/body still unresolved. |

Evidence is static source inspection only; no token/key material exported, no DSH credential import, no live inference.


## 13. Public APK identity and integrity-branch reclassification — 2026-12-16T18:50Z

| Area | Confirmed evidence | Conclusion | Remaining gap |
|---|---|---|---|
| Public APK identity | Manifest run 49806690548; base SHA-256 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; package com.openai.chatgpt, version 1.2026.342 / 2634224; v3 signature verified; signer SHA-256 b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c. | Public package identity confirmed. Earlier "public APK not acquired" gap is closed; DEX audit uses same base hash. | No separate APK acquisition needed. |
| Configuration splits | arm64-v8a, ru and xhdpi splits each verify v3 with the same signer and verified source stamp. | Supplied splits match the base signer. | Other device-specific splits not present in the evidence bundle. |
| Device-integrity branch | Public APK's DeviceIntegrityNativeModuleFactoryImpl → w9z constructs b; b.prepare rejects unless package is com.openai.chatgpt.internal and hardcodes that identity in integrity request/header. | Internal-only branch is embedded in the public APK but unusable under its public package name. This is not proof the APK itself is internal. | Whether the public Free flow ever returns requiresDeviceIntegrity and what public fallback exists; no live account probe performed. |

Evidence artifact 17003318679, downloaded ZIP digest 7a45d80d0d8aaa27dbc381ebf6269ecc1aea08ee2527823ac995a95159491a8d; base expected/actual SHA verified. No DSH provider code or live inference changed.


## 14. Public build integrity provider selection — 2026-12-16T18:55Z

| Path | Verified source behavior | Implication |
|---|---|---|
| Default | ChatGPTDirectResponseClient uses ChatGPTRequirementsIntegrityProvider when getDeviceIntegrityService(platformServices) is absent. It calls /backend-api/sentinel/chat-requirements and throws if requiresDeviceIntegrity is true. | Public client can continue only when the server does not demand a first-party device-integrity provider. |
| Optional native injection | If getDeviceIntegrityService returns a service, ChatGPTDeviceIntegrityProvider calls native prepare with account/access-token/base-url context. | Requires an actual injected service; no Java callsite was found in exported sources. |
| Platform service builder | fsq0 creates default OAIPlatformServices and sets API/auth/account services but not deviceIntegrityService; no-arg constructor initializes it null. | Normal builder path leaves the optional integrity service unset. |
| Embedded native module | DeviceIntegrityNativeModuleFactoryImpl → w9z → b, but b rejects package com.openai.chatgpt and requires com.openai.chatgpt.internal. | Not a usable provider under the public package if it is injected. |

Evidence: artifact 17021274825, downloaded ZIP SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c; module scanner reached its 500,000-string cap. The actual live Free-account requiresDeviceIntegrity value is not known.


## 15. Public OAuth authorization-code + PKCE trace — 2026-12-16T19:02Z

| Stage | Verified evidence | Status / remaining |
|---|---|---|
| OAuth client | t9h supplies public client ID `app_xwBKzt04752TTSfXnki17hmB`; z68 injects it into ib8. | Confirmed public identifier; not a client secret. DSH's independent use/enrollment authorization remains unproven. |
| Authorization endpoint | ib8.i = `https://auth.openai.com/api/accounts/authorize`. | Confirmed. |
| Redirect | `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`. | Confirmed package-derived callback and matching manifest intent filter. |
| PKCE | zsq0 generates 32-byte random verifier/state/nonce; S256 challenge. | Confirmed. Verifier/state/nonce held with in-memory auth transaction. |
| Auth parameters | response_type=code, audience=https://api.openai.com/v1, scope list, client_id, redirect_uri, challenge, state, nonce, app version, locale; interactive issuer/screen_hint/hydra_flow and optional workspace metadata. | Confirmed source construction; optional app_hash is package/signing-derived, not proof of attestation acceptance. |
| Browser callback | WebRedirectActivity forwards; WebAuthenticationActivity validates scheme/host/path/state and extracts code/errors. | Confirmed. |
| Token exchange | p68.a builds authorization_code DTO sn8 with client ID/code/verifier/redirect URI; vdp0 calls relative path `oauth/token`. | Exact endpoint confirmed. Serializer property names, DPoP headers and token response details still pending. |
| ID token validation | k5j1 nonce match; v6j1 validates issuer, subject, audience, azp, exp, iat. | Confirmed. Account check and credential storage were separately traced. |

Evidence: public base APK SHA-256 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; bounded DEX artifact 17024489686. Do not treat the public client ID as authorization for independent DSH use; server policy/enrollment remains a separate question.


## 16. Public conversation wire contract and streaming — 2026-12-16T19:10Z

| Function | Verified public-client behavior | Remaining gap |
|---|---|---|
| Models | GET /backend-api/models; decoder maps default_model_slug and available slugs. | Live account catalog/entitlement not observed. |
| Requirements | POST /backend-api/sentinel/chat-requirements; decoder checks requiresDeviceIntegrity and token. | Live response for user's Free account unknown. |
| Send | POST /backend-api/f/conversation with Bearer, ChatGPT-Account-Id, JSON, selected model, parent message, primary_assistant mode, text/multimodal content, attachments, stream=true and timezone offset. | Server acceptance for DSH identity not tested; serializer and optional body-patch schema need more export. |
| Upload/history | /backend-api/files, /backend-api/files/process_upload_stream, /backend-api/files/download; GET /backend-api/conversations, GET /backend-api/conversation/{id}, PATCH conversation metadata, pins endpoints. | Full file-upload serializer/limits and all history decoders remain partial. |
| Streaming | Foreground SSE; optional background stream worker; handoff uses resume_sse_endpoint, resume_conversation_token, endpoint + /resume, x-conduit-token, event offset; cancellation closes in-flight request/upload/stream. | No live stream/resume/cancel test. |
| WebSocket | Separate oai_websocket and authenticated-account WS factory exist; no chatgpt_services conversation callsite found. | Do not describe conversation stream as SSE→WS; prior wording withdrawn. |

Evidence: artifact 17021274825; module string export is bounded by 500k strings. No live consumer request or DSH runtime changes.


## 17. Challenge requirement semantics — 2026-12-16T19:15Z

| Condition | Public client behavior | Meaning |
|---|---|---|
| No required challenge | Default provider returns OpenAI-Sentinel-Chat-Requirements-Token header. | Conversation request may proceed on this requirements-only path. |
| turnstile.required OR proofofwork.required OR so.required | Computed requiresDeviceIntegrity=true; default provider throws before send. | This boolean covers multiple challenge families; it is not a raw server field or equivalent to Play Integrity alone. |
| Native service injected | ChatGPTDeviceIntegrityProvider invokes native prepare, validates allowed headers and optional app_attest_challenge body patch. | Requires a first-party native provider; not a generic external-client route. |
| Public APK native implementation | Google Play Integrity Standard API path hardcodes com.openai.chatgpt.internal and rejects com.openai.chatgpt. | Not a usable public-package fallback. |

No live public-account challenge response has been captured. Attestation project identifiers/tokens/nonces are intentionally not recorded.


## 18. External app integration surface — 2026-12-16T19:22Z

| Surface | Manifest/source evidence | Result |
|---|---|---|
| OAuth callback | WebRedirectActivity exported for com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback; WebAuthenticationActivity non-exported; redirect activity forwards intent internally. | Internal OAuth callback only; no token result exposed to DSH. |
| Account/session provider | No exported account/session ContentProvider or credential-broker Service found in verified manifest. | No supported manifest-level credential-sharing surface identified. |
| File providers | File/glyph/persona/clipboard providers are non-exported. | Not a credential bridge. |
| Other exported components | System/deep-link/widget/sticker/payment and Android service integrations. | Not account-session access. |

This is manifest-level evidence, not proof that no future documented integration could exist. No token extraction or package identity spoofing is planned.


## 19. Official OSS SIWC plan-usage route — assessed, not activated (2026-12-16T19:30Z)

| Item | Official docs / project fact | Result for current DSH target |
|---|---|---|
| OSS eligibility | OpenAI documents plan usage for open-source partners; qwen repository is public. | Project visibility fits the OSS client category. |
| Registration | dynamic_agent_client, agent_name_hint, stable ext_agent_host_id, loopback callback, PKCE, issued per-user/workspace oaiapp client ID. | A documented legitimate client registration route exists. |
| Permission | Requires granted scope chatgpt.tokens.use.direct; Quickstart names eligible Plus and Pro users. | Free account not listed as eligible; no plan-use entitlement confirmed. |
| Inference | Responses API at api.openai.com/v1; store=false, stream=true. | Not the private Android /backend-api/conversation protocol. |
| Limitations | No ChatGPT conversation access; no Image Generation, File Search, Code Interpreter, native computer use, hosted MCP/connectors, audio/video, Files upload or transcription in this preview route. | Does not fully satisfy DSH's ChatGPT feature parity requirement. |
| Owner priority | 2026-12-16 canonical decision explicitly marks SIWC/DCR/browser OAuth inactive. | Record only; do not activate or pivot without owner direction. |

The 2026-12-11 screenshot's plan-permission-unavailable result is consistent with the documented Free-vs-Plus/Pro eligibility boundary. Official sources: https://developers.openai.com/siwc/quickstart ; https://developers.openai.com/siwc/token-sharing-open-source ; https://developers.openai.com/siwc/token-sharing-open-source/sign-in ; https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations .


## 20. SIWC OSS program eligibility caveat — 2026-12-16T19:33Z

The qwen repository is public, but recursive tree inspection found no LICENSE/COPYING file. Public visibility does not establish open-source license or program acceptance. In addition, OpenAI Quickstart lists eligible Plus/Pro users, not Free. Therefore neither project eligibility nor current-account plan-use permission is established; route remains inactive.


## 2026-12-16T21:54+03:00 — Account session, transport and quota evidence addendum

| Requirement | Newly confirmed | Still open |
|---|---|---|
| Account eligibility | /backend-api/accounts/check/v4-2023-04-27 returns account IDs, plan_type, deactivation and can_access_with_session. | Free-plan generation entitlement/quota not exposed by this decoder. |
| Session restore | Native session ID/access token restore, secure persistent credential store and bearer service are traced. | DSH-owned OAuth client/redirect and native credential lifecycle still need a legitimate integration path. |
| Token renewal | JS bearer service delegates to native credential provider; token_expired can trigger one retry; revoked/SSO errors invalidate. | Exact native token-exchange serializer/request and DSH implementation still pending. |
| Model catalog | Account-bound GET /backend-api/models; default/model/version preset slugs decoded. | Live catalog for the target Free account and quota/plan semantics unknown. |
| Requirements | Empty POST /backend-api/sentinel/chat-requirements; computed challenge gate and requirements-token header confirmed. | Actual challenge response for target Free account unknown. |
| Conversation | POST /backend-api/f/conversation; account header, model, parent, primary-assistant mode, stream and multimodal body confirmed. | DSH server acceptance under its own client identity not tested. |
| Streaming | SSE, explicit /resume, x-conduit-token, event offset and max-three handoffs. | Live stream/resume/cancel test not performed. |
| Quota | wham/usage and reset-credit consume endpoints exist. | Callers, response schemas and Free-plan quota interpretation remain unproven. |

Additional correction: the standard browser OAuth path calls the authorize builder with z=false, so the package/signing-derived app_hash is absent there. The package-derived redirect URI remains a separate compatibility question. No runtime source changes.



## 2026-12-16T21:57+03:00 — DSH host/provider seam and tool-parity assessment

Evidence: pinned upstream ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442; providers_api.dart blob 2f45666295b46e535a910769e29896ef729bb7f7; models_state.dart blob f0f133afbf3d63aa1197b27a1729aac76c2b13d1; auth bridge blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163; auth service blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6. Current qwen patch 0118 is the Codex-label regression patch, not a ChatGPT adapter.

### Generic provider path is insufficient for the consumer protocol
- The pinned DSH client ProviderApi enum exposes only openai-completions, openai-responses and anthropic-messages for hand-declared custom providers.
- ProviderProfile contains route/display name, protocol, base URL, API-key reference, static model list, headers, model overrides and default context/input metadata. It has no consumer-session object, account ID, token-refresh callback, sentinel challenge provider or custom transport lifecycle.
- Therefore a settings-only custom provider cannot implement the official Android ChatGPT consumer route. That route uses /backend-api/models, /backend-api/sentinel/chat-requirements and /backend-api/f/conversation, not the generic OpenAI Responses/Completions wire protocols. A separate Host-side adapter is required if the route proves viable.

### Existing subscription bridge is Codex, not ChatGPT
- The pinned appAuth bridge registers the llm-pi-ai/openai-codex and anthropic subscription routes through ctx.authorization.begin and stores their grants through the DSH credentials service. The current qwen patch 0118 explicitly changes the visible openai-codex label and tests from ChatGPT to Codex.
- The bridge's /backend-api/wham/usage call is attached to the openai-codex route. Its usage tests are explicitly mock-only and do not contact the service. This is adjacent evidence for the Codex adapter, not proof of ChatGPT Free message quota or eligibility. Keep it separate from the official Android ChatGPT session route.
- Patch 0117 adds ModelCapabilities parsing on the Dart client side. The hand-declared ProviderModelSpec does not carry this capability contract, and the earlier Host audit found no matching capability emitter. Do not mark tool support from provider/model names.

### Tool gateway parity gap
- DSH already has a shared Host tool registry and agent-loop pipeline; do not build a parallel registry.
- The inspected public ChatGPT Android conversation request builder sends user messages, model, parent, primary_assistant mode, stream and optional DIL settings; it does not include a DSH tools/function schema. Its event decoder suppresses tool-role messages and internal recipient-directed assistant messages rather than emitting generic external tool-call events.
- No source evidence currently shows that the public consumer conversation route can receive DSH tool definitions or return tool-call events to DSH. A text-only adapter would not satisfy the DSH shared-tool requirement. This is a confirmed gap in the inspected client contract, not proof that no other undocumented server contract exists.

### Decision and next work
- Do not wire ChatGPT into the generic custom-provider form or relabel openai-codex as ChatGPT.
- Continue the bounded DEX debug run for p68.f and serializer companions; trace the official APK's wham/usage caller/decoder separately from Codex; search the public ChatGPT modules for any external tool/function request contract; then decide whether a first-party consumer adapter can preserve DSH tools. No DSH runtime/provider source changed and no live account request was made.


## 21. Quota endpoint shape — 2026-12-16T19:58Z

| Endpoint | Verified request | Unknown |
|---|---|---|
| wham/usage | GET; header OAI-App-Brand: chatgpt; no body set in yrp case 4. | Caller, response DTO/decoder, model-specific usage, remaining quota, reset window and Free-plan meaning. |
| wham/rate-limit-reset-credits/consume | POST; body is `yle1` with two String fields, constructed from caller-supplied values in u7y default case. | JSON field names, values' semantics, caller/UI, response and relationship to ordinary message limits. |

Both endpoint-bearing classes are synthetic multi-case coroutine dispatchers; do not infer product semantics from their names. Next: reverse-reference export for `yrp/u7y`, exact serializer companions `xle1/wle1`, caller and response DTOs.


## 22. PKCE app_hash branch distinction — 2026-12-16T20:00Z

Normal browser login callsite k5j1 passes z=false to zsq0.b and does not add app_hash. A separate z=true callsite can add it. Treat app_hash as conditional to that alternate flow, not a required field in standard browser sign-in.



## 2026-12-16T21:59+03:00 — Confirmed DSH Host adapter extension point; SIWC code used as static architecture reference only

Pinned upstream evidence: app/assets/engine/auth/siwc/provider.mjs, blob 4bfc70c5177e73ac5b9246bb12463404b5d6f712; app/assets/engine/auth/index.mjs, blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6; app/assets/engine/auth/bridge.mjs, blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163. These are source inspections only; SIWC remains inactive and no SIWC request or login was performed.

- The existing DSH custom Host adapter pattern is explicit: a provider module imports LlmAdapter from @deepseek-ai/dsh-llm, implements providerInfo/listModels/resolveModel/prepareCall/stream, and registers with llm.registerAdapter([providerId], adapter). It returns unregister/dispose/invalidate lifecycle hooks and uses AbortController/AbortSignal for request cancellation.
- The SIWC reference adapter maps the DSH message/tool model to the OpenAI Responses API: options.tools are converted to Responses tools; function_call output events become DSH tool-call blocks; tool results are replayed in the transcript. It also maps text/reasoning/usage events, image attachments, model catalog and typed errors.
- That reference is specifically tied to provider ID openai-siwc, API openai-responses, https://api.openai.com/v1/responses and the SIWC OAuth grant/plan-use permission. It is not the official Android ChatGPT consumer route and must not be activated for the current Free-account target.
- This confirms a reusable Host-side adapter seam and demonstrates how DSH's shared tool registry can be preserved when the upstream protocol has a real function-call contract. It does not solve the official consumer route: the inspected Android /backend-api/f/conversation builder has no external tools schema, and its decoder does not emit generic external function-call events. Therefore a ChatGPT-specific LlmAdapter can be designed, but complete DSH tool parity remains unproven.
- The ordinary custom-provider settings model remains a separate, insufficient path: only OpenAI Completions, OpenAI Responses and Anthropic Messages protocols are configurable, with static API-key references and headers; it has no consumer account/session lifecycle or custom streaming transport.

Next: recover the official DEX debug artifact and exact token exchange serializers; trace the official APK's usage endpoint caller; then determine whether any legitimate consumer endpoint exposes an external tool-call round-trip. Do not copy the SIWC adapter's OAuth scope or Responses endpoint into the Free consumer adapter.



## 2026-12-16T22:01+03:00 — Controlled orchestration candidate and app-replacement delivery boundary

### Tool support status — refine the blocker classification
The public Android client source still shows no native external tool/function schema or generic function-call event. However the owner-approved DSH goal explicitly permits a controlled orchestration adaptation for providers without native tool calling. Therefore absence of native tool calling is not yet a hard blocker.

Candidate to test (hypothesis, not implemented or confirmed): a ChatGPT-specific LlmAdapter can add a bounded, explicit tool protocol to the user-content instruction, parse structured tool intents from assistant text/SSE, emit standard DSH tool-call events, and dispatch only through the existing shared tool registry with schema/permission validation. Tool results may need to be sent back as explicit follow-up user messages in the same server-side conversation because the inspected public request builder sends user messages and uses server-managed conversation history. This changes role semantics and may expose orchestration text in the server transcript; test before adopting and disclose any fidelity loss. Preserve original DSH canonical history and tool-result provenance. Never execute arbitrary model text or unregistered tool names.

The DSH SIWC adapter is only a static architectural reference: it proves the Host LlmAdapter can emit tool-call blocks and use llm.registerAdapter, but its OpenAI Responses function-call contract and plan-use permission are not the Free consumer route. SIWC remains inactive.

### App replacement boundary
The owner-approved product goal says DSH is intended to replace the official ChatGPT app in the user experience, not to become a parallel optional client. The current canonical decision does not specify a same-package install/upgrade/signing mechanism, and the active protocol audit does not establish one. Do not assume either a new independent package identity or the official ChatGPT package/signature. Keep delivery/package/installer work separate and unresolved; do not change the device, install/uninstall apps, or modify package/signing configuration until the exact owner-approved mechanism is recovered and technically verified.

### Next work
1. Finish DEX debug run 49873947466 and recover p68.f plus auth serializers.
2. Reverse-reference yrp/u7y and export xle1/wle1 callers/response DTOs to understand usage/quota.
3. Design a mock-only controlled-tool orchestration prototype against the existing DSH LlmAdapter event contract; no live ChatGPT account request until its protocol and user interaction requirements are established.
4. Keep the delivery/package mechanism as a separate unresolved requirement.


## 23. Quota HTTP method correction — 2026-12-16T20:18Z

The earlier table's GET/POST method labels are withdrawn. yrp and u7y both invoke vjc0.b(..., 23), which installs hb0(22) to configure the request builder; hb0 is not present in the bounded source export. rjc0 default GET does not prove the final method. Reset-credit endpoint has a serialized yle1 body; both final methods unresolved pending hb0 export.



## 2026-12-16T22:06+03:00 — DEX debug run 14 complete; expanded serializer and reverse-reference export queued

### Run 14 result
- Evidence repository: webmany1985-a11y/telefon-kanal, commit ba7d170ea9b1b8c2f12d0dc461adc3c72a038913.
- Workflow run 49873947466, job 153691332849: all 9 operational steps completed successfully, including APK verification, per-DEX JADX with --comments-level debug, source export, redaction/validation and artifact upload.
- Artifact 17038290516, 14,156,279 bytes, SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06. Extracted 6,005 ZIP entries.

### New auth findings from the debug method dumps
- AuthApiImpl method p68.f now has a recovered JADX debug method dump. It constructs the token endpoint https://auth.openai.com/oauth/token and executes through the ytp0 HTTP service using a request-builder lambda class tp and response continuation k68. The tp class itself was not selected in run 14, so exact request serialization/headers remain open.
- p68.d wraps the request and retries after invalid_dpop_proof by correcting the DPoP proof timestamp from the server Date header. This confirms DPoP clock correction/retry behavior in addition to the earlier error categories.
- p68.g constructs a refresh DTO zvz0 and calls the generic token request path. Exact serialized field names remain open because its generated serializer companion classes yvz0/xvz0 were not in the artifact.
- p68.h issues POST https://auth.openai.com/oauth/revoke using a two-string DTO aic1. Its serializer companion zhc1/yhc1 remains to be exported.
- p68.a constructs the authorization-code DTO sn8; its generated serializer companions rn8/qn8 remain to be exported.
- The o68 coroutine debug dump confirms the revoke request body is serialized through aic1 and sent to auth.openai.com/oauth/revoke. No credential values were copied.

### Expanded evidence export
- Updated evidence-repo .github/scripts/chatgpt_apk_source_export.py at commit 134e892aaee475087cbefd6c588802ea4fc9181a (blob ae24c476da3104c9ea16096d54863a6e726d5e1f).
- Added exact classes tp, k68, i68, o68, aic1, sn8, zvz0, rn8, qn8, yvz0, xvz0, zhc1, yhc1, xle1, wle1, yrp and u7y; added a reverse-reference scan to include classes that instantiate/reference yrp/u7y in the full decompiled source roots.
- This triggered evidence workflow run 49880064056 (run number 15), currently in progress. It will validate the modified exporter and upload the targeted caller/serializer evidence.
- A local container.download syntax-check attempt was blocked because the raw URL had not been opened in the conversation; no script error was observed. The workflow run is the validation path. This was a tool limitation, not a workflow failure.

### Next
1. Poll run 49880064056; inspect the exported tp and serializer classes, plus reverse-reference callers for yrp/u7y and DTO serializers xle1/wle1.
2. Trace the official APK usage endpoint caller and response schema; keep Codex bridge mock parser separate from ChatGPT Free evidence.
3. After the auth/quota source audit is complete, prototype controlled tool orchestration against DSH LlmAdapter with mock-only tests. No live ChatGPT account request or DSH runtime change yet.



## 2026-12-16T22:08+03:00 — Token request headers and DPoP clock-skew retry detail from p68/k68 debug dumps

Run-14 artifact 17038290516 was inspected beyond the top-level p68 method dump. The exported k68 request continuation shows the actual token HTTP request builder behavior:
- Method is POST to https://auth.openai.com/oauth/token.
- It adds ChatGPT-Account-ID when an account ID is supplied, adds DPoP when a proof is available, and adds oai-uit: True.
- The request body is serialized through the supplied ltq0 serializer; if absent, an empty body serializer is used. The request is executed through the shared ytp0 HTTP service.
- Additional standard header constants are referenced through wrr and the DPoP proof through tnw; those small classes were not included in run 14 and are queued for a later exact-class export. Do not guess their values.

The p68.i/p68.d path confirms a specific refresh-only clock correction:
- It applies only when the request DTO is zvz0 (refresh token), and only for HTTP 400/401/403 with a response Date header and a server/local DPoP timestamp difference greater than 30 seconds in one direction or 300 seconds in the other.
- For the refresh request, error codes invalid_dpop_proof, refresh_token_reused and token_expired are considered, and HTTP 400 invalid_grant is also allowed into this clock-correction branch.
- The implementation updates the DPoP time offset from the server Date and retries the refresh request once. This does not mean every invalid_grant is a clock error; it means an invalid_grant from this refresh path is not by itself enough to rule out DPoP clock skew. Compare the response Date and DPoP iat before diagnosing.

Run 15 exporter is already in progress and includes tp, k68, i68, the OAuth DTOs/serializers and yrp/u7y reverse references. A subsequent exact-class pass may be needed for wrr, tnw, vnw and the feature-flagged request interceptor r3f1. No DSH runtime changes or live account calls.


## 24. OAuth token exchange / refresh / revoke — debug export #16 (2026-12-16T20:25Z)

| Operation | Confirmed endpoint and request | Remaining |
|---|---|---|
| Authorization code | POST https://auth.openai.com/oauth/token; JSON Kotlin-serialized sn8; fields by callsite: client ID, code, PKCE verifier, redirect URI, optional auth_session_logging_id; grant_type defaults authorization_code; DPoP header, optional ChatGPT-Account-ID, oai-uit: True. | qn8/rn8 serializer property names; tp DPoP proof builder; wrr default header names/values. |
| Refresh | Same POST https://auth.openai.com/oauth/token; JSON zvz0 with two strings; grant_type defaults refresh_token; same DPoP/account/UI headers. | xvz0/yvz0 serializer property names and refresh caller mapping. |
| Refresh clock correction | Only for zvz0; if selected DPoP/refresh errors plus Date header indicate skew >+30s or <-300s, adjusts DPoP clock offset and retries once. | Exact callsite/cooldown policy and full error decoder. |
| Revoke | POST https://auth.openai.com/oauth/revoke; JSON aic1 with two strings. | yhc1 serializer field names/order; caller and exact values. |

Do not confuse Android app `/oauth/token` with OSS SIWC `/api/accounts/oauth/token`. Evidence run 49873947466 artifact 17038290516, SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06. 5,988/5,988 exported source hashes match; no missing/mismatches.


## 25. Targeted DEX analysis #17 — 2026-12-16T20:28Z

Workflow `.github/workflows/chatgpt-apk-targeted-analysis.yml` created in evidence repo commit de2fb6831b04ad1057d7cc45a97fe609c530b9a5; run 49881258447 is in progress. It targets missing auth/serializer helpers via single-class debug/fallback and emits a DEX call graph to identify quota endpoint callers. Read-only evidence work only.



## 2026-12-16T22:13+03:00 — Corrected Android consumer API base host

The public APK's OAIAuthenticationController constructor defaults its baseUrl to https://android.chat.openai.com on native platforms and https://chatgpt.com on web platforms (unless an explicit baseUrl override is injected). It constructs the HTTPClient from that baseUrl. ChatGPTConversationApiClient/ChatGPTDirectResponseClient use the session apiService, so the inspected Android account-check, model catalog, sentinel requirements, conversation, history and file routes are relative to the native default host https://android.chat.openai.com. OAuth token exchange remains on https://auth.openai.com.

Do not copy the DSH openai-codex bridge's https://chatgpt.com host into the Android consumer adapter: that is the Codex/web route and is separate evidence. Also do not classify the separate android.chat.openai.com/ces/v1 string as an inference endpoint; its purpose remains unknown.



## 2026-12-16T22:13+03:00 — Capability contract needs native-versus-orchestrated tool distinction

Patch 0117 currently defines ModelCapabilities.toolCalling as supported/unsupported/unknown, alongside streaming, cancellation, imageInput, fileInput, reasoning and contextWindowTokens. It has no field describing whether tool execution is native model function-calling or DSH-controlled orchestration.

If the ChatGPT consumer adapter uses the approved prompt/parse/dispatch/follow-up orchestration candidate, do not report native toolCalling=supported. Keep native toolCalling unsupported (or unknown until verified) and extend the provider-neutral capability contract with an explicit mode/capability such as toolCallingMode=native|orchestrated|unsupported|unknown or toolOrchestration=CapabilitySupport. The UI can then truthfully distinguish model-native function calling from DSH-managed orchestration. This is a design requirement, not yet implemented.


## 26. Credential-store architecture distinction — 2026-12-16T20:32Z

| Store | Evidence | Contents / policy |
|---|---|---|
| Auth0 SDK cache | Android SharedPreferences `com.auth0.authentication.storage`, mode 0. | access/refresh/ID tokens, token_type, expiry, scope, refresh bookkeeping, key_pair_alias. |
| Valdi OAICredentialStore | PersistentStore `com.openai.valdi.authenticated_session`; `enableEncryption=true`, `disableBatchWrites=true`, userId and optional foreground-only access policy. | bootstrap record with nativeSessionId OR accessToken, plus account/session metadata; web memory fallback; Android fails closed when secure store unavailable. |
| DPoP key | Separate Android Keystore lifecycle. | Private signing key is not stored in either textual credential record. |

These are distinct layers; do not describe Auth0 SharedPreferences as the Valdi encrypted store or imply the encrypted store exposes credentials externally.



## 2026-12-16T22:16+03:00 — Verified Auth0 DPoP key alias and Android Keystore lifecycle

The run-14 DEX source confirms the DPoP signing key is not stored as plaintext in either token cache or Valdi session record:
- Auth0 SDK token cache is Android SharedPreferences named com.auth0.authentication.storage. Its records include access_token, refresh_token, id_token, token_type, expires_at, scope, auth_session_logging_id, refresh bookkeeping and key_pair_alias.
- ci8.E reads the key_pair_alias from the Auth0 cache and calls py2.c(alias). py2.c retrieves the existing key pair through gax.f(alias), which loads an AndroidKeyStore PrivateKeyEntry.
- If a key pair must be created, py2.b calls gax.d(alias), which generates an EC key pair in provider AndroidKeyStore using secp256r1 and SHA-256. The private key remains in Android Keystore; only the alias is stored in the Auth0 cache. The key can be deleted through gax.e(alias).
- Separately, Valdi OAICredentialStore uses PersistentStore namespace com.openai.valdi.authenticated_session with enableEncryption=true, disableBatchWrites=true, userId and ForegroundOnly access policy. It stores a bootstrap record with nativeSessionId OR accessToken plus account/session metadata; web uses memory storage and Android fails closed when secure storage is unavailable.

These are two different storage systems. Do not describe the Auth0 SharedPreferences cache as the Valdi encrypted store. DSH must create and persist its own DPoP key and its own secure session; no official token or private key was copied or reused.



## 2026-12-16T22:17+03:00 — Historical SIWC invalid_grant is separate from ChatGPT refresh recovery

The historical HTTP 400 invalid_grant events in the DSH ledger belong to the earlier SIWC authorization-code exchange path. The newly recovered public Android ChatGPT DPoP clock-correction retry is explicitly limited to the refresh-token DTO zvz0 and depends on a server Date/DPoP timestamp skew; no equivalent automatic retry for the authorization-code DTO sn8 is confirmed. This finding does not explain or reclassify the old SIWC invalid_grant events. Do not attribute them to DPoP clock skew or Free entitlement without matching request type, DPoP iat, server Date and error evidence. Keep SIWC inactive.


## 27. Targeted auth serializers and quota request methods — 2026-12-16T20:45Z

| Operation | Exact serialized fields / method | Evidence status |
|---|---|---|
| OAuth authorization code | POST /oauth/token; `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, optional default `grantType=authorization_code`. | Serializer qn8 confirmed. |
| OAuth refresh | POST /oauth/token; `clientId`, `refreshToken`, optional default `grantType=refresh_token`. | Serializer xvz0 confirmed. |
| OAuth revoke | POST /oauth/revoke; `clientId`, `token`. | Serializer yhc1 confirmed. |
| Usage | GET `wham/usage`, no body, `OAI-App-Brand: chatgpt`. | hb0 case22 no-op; rjc0 default GET; verified. |
| Reset credit | GET `wham/rate-limit-reset-credits/consume` with JSON body `redeemRequestId`, nullable `creditId`. | Serializer wle1 and unchanged GET builder verified. Unusual GET-with-body behavior. |

`wrr` is a Ktor request-attribute registry (NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, NoHttpLogging, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity, BodyIntegrityCheck), not HTTP headers. Token request builder sets NoIntegrityCheck, ManualUnauthorizedHandling, NoHttpLogging and conditionally NoAuth; visible headers are DPoP, optional ChatGPT-Account-ID and oai-uit: True. DPoP proof generation is tp case 5 via oy2.a(url, p68 clock callback).

Callgraph callers: yrp → lsp.a, zne1.b, gq81.H, kaa.invokeSuspend, z880.a; u7y → nh71.p, q8y.L, ytj0.O, lhi0.v. Caller source/constructor case and product semantics still to inspect.



## 2026-12-16T22:22+03:00 — Run 17 resolves quota HTTP methods and serializer fields; correct wrr interpretation

Evidence artifact: webmany1985-a11y/telefon-kanal workflow run 49881258447, artifact 17038352455, 7,784,731 bytes, SHA-256 bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f. Targeted single-class JADX export and full DEX callgraph completed; callgraph exit code 0.

### Quota request methods and body
- yrp.invokeSuspend issues GET /backend-api/wham/usage and explicitly sets OAI-App-Brand: chatgpt. This is now confirmed from the caller method, not inferred from the request builder default.
- u7y.invokeSuspend issues POST /backend-api/wham/rate-limit-reset-credits/consume. It explicitly sets zic0.c (POST), serializes a yle1 DTO, and the wle1 serializer defines redeemRequestId (required string) and creditId (nullable string).
- The usage response decoder/caller semantics, reset-credit response meaning, and Free-plan eligibility remain unknown. The DSH Codex bridge's mock parser is not proof of the Android Free response.
- DEX callgraph identifies constructor callers: yrp from lsp.a, zne1.b, gq81.H, kaa.invokeSuspend and z880.a; u7y from nh71.p, q8y.L, ytj0.O and lhi0.v. Caller source export is pending from run 15's reverse-reference scan; no UI meaning inferred yet.

### Auth serializer details
- qn8 serializes the authorization-code request fields clientId, code, codeVerifier, redirectUri, optional authSessionLoggingId and optional grantType (default authorization_code).
- xvz0 serializes refresh fields clientId, refreshToken and optional grantType (default refresh_token).
- yhc1 serializes revoke fields clientId and token.
- The targeted exporter had partial JADX exits for tp/hb0/qn8/wle1 but produced Java files; callgraph succeeded. These are source artifacts, not runtime tests.

### Corrected wrr interpretation and DPoP path
- wrr is not an HTTP-header constants class. It defines typed Ktor request attributes: NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, NoHttpLogging, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity and BodyIntegrityCheck, plus host allowlists.
- The k68 request continuation sets several wrr attributes; the actual OAuth token headers separately confirmed are ChatGPT-Account-ID (when supplied), DPoP and oai-uit: True.
- tp.invokeSuspend case 5 creates a DPoP proof by calling oy2.a(endpoint, j68(nowEpochSeconds)) and returns tnw. The proof/key helper classes oy2, tnw and vnw still need exact export; do not infer their full JWT/nonce behavior from the callsite alone.

Next: inspect run 15 caller-source output; export oy2/tnw/vnw and request policy helpers; trace the wham/usage response decoder and UI caller; then prototype the DSH adapter with mock-only tests. No live account request or DSH runtime change.


## 2026-12-16T19:31Z — Correction: reset-credit consume method is POST, not GET

The earlier 2026-12-16T20:45Z note in section 27 and the matching progress entry saying GET-with-body were incorrect and are superseded. Rechecked the actual caller source from the run #14 artifact (artifact 17038290516, ZIP SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06; same official base APK SHA-256 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0). The indexed `u7y.java` source hash is 71bcf53c94ff017943a1bf1dd4529782c7ef71353ac75acde83e76c35840352f. Lines 169-182 set `rjc0VarK3.b = zic0.c` (POST) before and after attaching the `yle1` body, then execute the request. `zic0.c` is the POST method. The `wle1` serializer in run #17 confirms body fields `redeemRequestId` and nullable `creditId`. Correct result: POST `/backend-api/wham/rate-limit-reset-credits/consume` with that JSON body. `wham/usage` remains GET with `OAI-App-Brand: chatgpt` and no body. This is static APK source evidence, not a live request or proof of quota semantics.


## Evidence delta — 2026-12-16 22:30+03:00 (supersedes earlier quota/auth unknowns where stated)

### Confirmed from targeted and indexed DEX source

- Official Android native API base is `https://android.chat.openai.com`; OAuth token endpoints are on `https://auth.openai.com`. Do not reuse the Codex/web `chatgpt.com` host for this native consumer adapter.
- Authorization-code DTO serializer: `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, default `grantType=authorization_code`.
- Refresh DTO serializer: `clientId`, `refreshToken`, default `grantType=refresh_token`.
- Revoke DTO serializer: `clientId`, `token`.
- `GET /backend-api/wham/usage` is confirmed by its caller and sends `OAI-App-Brand: chatgpt`; response schema, UI interpretation, plan/eligibility and reset semantics remain unknown.
- `POST /backend-api/wham/rate-limit-reset-credits/consume` is confirmed by its caller. Body serializer fields are required `redeemRequestId` and nullable `creditId`. Do not infer reset-credit meaning or Free eligibility from endpoint names.
- Request policy metadata is represented by typed Ktor attributes (e.g. `NoAuth`, `DisableDPoP`, `RequestAccessToken`, `RetryExpiredAccessToken`, `NoAccountId`, `NoIntegrityCheck`, `FailOnPlayIntegrity`, `BodyIntegrityCheck`), not by same-named HTTP headers. OAuth token requests visibly include DPoP, optional `ChatGPT-Account-ID`, and `oai-uit: True`.
- DPoP construction source now shows a JWK header and request claims containing method (default POST), normalized origin/path URI, random `jti`, optional SHA-256 access-token hash and epoch `iat`; signing uses the app's KeyPair path. A separate 32-byte base64url lookup-key nonce is validated and passed through the crypto provider. The helper export is still in progress, so algorithm details and complete server challenge exchange remain open.

### Evidence quality / limits

- Run #14 artifact `17038290516`, ZIP SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`; base APK SHA matched the recorded original. Independently revalidated 5,988/5,988 indexed source hashes.
- Run #17 artifact `17038352455`, ZIP SHA-256 `bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f`; 10/10 targeted source hashes independently matched.
- No live consumer login, token exchange, account plan, model list, inference, quota attribution, streaming, cancellation or DSH adapter runtime has been verified by these static artifacts.
- Full-source caller export run `49880064056` and DPoP/integrity helper export run `49884093134` were still in progress at the last poll; neither had an artifact then. Continue those runs before treating the source matrix as complete.


### Additional evidence delta — native OAuth client/callback (2026-12-16 22:33+03:00)

- Exact official Android OAuth client ID recovered: `app_xwBKzt04752TTSfXnki17hmB`. Source chain: `t9h.e` → `z68` constructs `ib8` → `zsq0.b` writes `client_id`. This is a public client identifier, not a secret.
- Exact package-derived callback template: `{packageName}://auth.openai.com/android/{packageName}/callback`; audited package resolves to `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`.
- Authorization builder confirms response_type=code, PKCE S256, random state/nonce/verifier, audience `https://api.openai.com/v1`, configured scopes, app version, locale and Android device ID. App-specific mode additionally supplies issuer/login hints and may include `app_hash` derived from package+signing certificate.
- This resolves the static client ID/callback questions, but not server acceptance. The prior unauthenticated authorize probe returned `invalid_authorize_request`; exact `error.param`/`error.type` remain unknown. No user login, credentials or account state were used.
- Source hashes: `t9h.java` c5ee637443c7572f4184e3c12614afbc3367e69fe0c279d0bfedeea421077d5c; `z68.java` b0cbb29e2627dd1ed03b0d346aa53c5a1e8156e3d0be48add5cb2e41974513e5; `ib8.java` 46efb61376a0a46cd65506f78b2ee3ceadc8738830dccdb6bc1d31e3d8083418; `zsq0.java` 26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b.


## 2026-12-16T19:33Z — OAuth authorize probe #21: generic invalid request; official builder is app-bound

### Probe result
Evidence repo run `49884436796` (workflow run 7), artifact `17039082526`, ZIP SHA-256 `84f1c21e01b0cdbce5d59bfd5e0bb8ca7469c743c5cbb584cba12ef0596634f4`. HTTP 400, JSON, 160 bytes, no Location; body SHA-256 remains `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9`. Sanitized nested fields: `error.code=invalid_authorize_request`, `error.message=Invalid authorize request`, `error.type=invalid_request_error`, `error.param` absent/null; nested keys `code,message,param,type`. No credentials/cookies, no redirects followed, no login. This is a generic invalid-request response, not evidence that the official client or redirect is rejected.

### Why the probe was not equivalent to the official Android flow
Run #14 source index and SHA checks confirm `ib8.java` (`46efb61376a0a46cd65506f78b2ee3ceadc8738830dccdb6bc1d31e3d8083418`), `t9h.java` (`c5ee637443c7572f4184e3c12614afbc3367e69fe0c279d0bfedeea421077d5c`), `z68.java` (`b0cbb29e2627dd1ed03b0d346aa53c5a1e8156e3d0be48add5cb2e41974513e5`) and `zsq0.java` (`26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b`). The factory `z68` constructs redirect URI as `packageName + "://auth.openai.com/android/" + packageName + "/callback"` (verified `nrt0.n` is direct concatenation). The request builder `zsq0.b` also sends `requester_metadata_app_version`, `ui_locales`, `android_device_id`; the app-bound branch adds `issuer=https://auth.openai.com`, optional `ccaps`, `screen_hint=login_or_signup`, `hydra_flow=condense`, and `app_hash` derived from the application package and signing certificate. Its PKCE verifier, state and nonce are each generated from 32 random bytes encoded Base64URL; the probe used a loopback redirect and 16-byte hex state/nonce. The probe did match the source scope set and API audience, but omitted the package-derived callback and app metadata.

### Interpretation and next work
The 400 is explained only as rejection of a deliberately non-equivalent authorize request; exact rejected parameter remains unknown because `error.param` is null. Do not label it redirect mismatch, invalid client, or entitlement denial. No further live authorize probes or package/signature/app-hash impersonation. Continue static review of helper export `49884093134` and full-source caller export `49880064056`; then assess only supported external consumer auth and the DSH adapter boundary. No DSH source/runtime/device changes.


### DSH credential persistence gap — verified against pinned upstream (2026-12-16 22:36+03:00)

- Pinned DSH source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` documents that the Host's `credentials-local` provider writes OAuth grant payloads to `$DSH_HOME/.credentials.yaml`. The Android manifest explicitly comments that the rootfs contains plaintext credentials and sets `android:allowBackup=false`; the real-host smoke test writes the fixture credential file with mode `0600`. This is app-private/file-permission protection, not application-level encryption.
- `AppSecureStorage` / `SecureProviderKeyVault` use Android secure storage for a recovery copy of custom-provider API keys; `provider_keys.dart` explicitly says the Host credential store is what serves requests. That vault does not automatically encrypt OAuth grants written through `ctx.credentials`.
- Therefore, a ChatGPT refresh/access grant placed into the existing generic Host credential store would inherit the plaintext YAML posture. This is a concrete integration/security gap, not an observed leak or a claim that the current DSH installation is compromised.
- Before persisting a ChatGPT consumer grant, design and test a provider-specific secure credential backend or a native Keystore-backed secret service accessible to the provider runtime without copying token material into YAML. Keep the DPoP private key in Android Keystore; persist only a key alias and non-secret account metadata in Host settings. Add restart, rotation, logout, backup/restore and failure-closed tests. No implementation yet.
- Evidence: `app/android/app/src/main/AndroidManifest.xml` blob `ace1efe35e6a22611f64ddf679a375a951df8839`; `app/lib/secrets/secure_storage.dart` blob `54cbd7ec474927e47fbfee84c26058f98de97c9c`; `app/lib/state/provider_keys.dart` blob `887d5b73aecbc08d6c900e3f3a658d34a2cbf2ae`; `app/assets/engine/auth/bridge.mjs` blob `8ff4aeb7b099fbb2f06d222e95cdbf662a438163`; `app/tool/engine_auth/smoke-real-dsh.mjs` blob `f0166083beee3a870159e886ad8063da4e0f9965`.


### Native first-party onboarding path discovered in run #14 — payload export pending (2026-12-16 22:42+03:00)

- The official app has a staged first-party onboarding/auth flow in addition to the generic OAuth authorize builder. `gcp0` constructs `api/first_party_authorize/next` and calls `ysq0.a(..., true, ...)` to build the app-specific authorize parameters. `rcp0` issues repeated stage requests to `api/first_party_authorize/next` and carries the DPoP helper object through the request builder. The exact request DTO `jnb0` and network interceptor/header behavior are not exported in run #14; do not infer body schema or claim the endpoint is externally supported.
- The stage enum `rg8` includes lookup-key authentication, login/signup start, create-account password, email OTP, contact/phone verification, identity verification, about-you, login password, workspace, push-auth verification, MFA challenge/enroll, passkey, SSO, social-token exchange, token exchange, and terminal/error stages. This is not a single redirect-only OAuth exchange.
- `w051` explicitly includes `/api/accounts/authorize`, `/api/accounts/authorize/native`, and `/api/first_party_authorize/next` in its auth-sensitive path set and redacts code/token/DPoP/proof fields in diagnostics.
- Source hashes (run #14): `gcp0.java` 8fb328dea3fb45555f17c2e54888d5644fc0dfa5026c1892882a58856c729781; `rcp0.java` 27f71ac98cf6b2a98620a70b84f17f5a9b22663ac352b72c22eb47443be85a10; `rg8.java` a22b7c7a94b78b264a6b97782342c822dafd5429d3305243437d2357b70c1134; `w051.java` 5f7b68d0f8dffb6d105d088ba7ec0b573df6afb1294aefb2a56173b11eb54355; `xep0.java` 43b9be11253c76fda2f1afe3444e545bf2d70bb006f1263de368703e9fba7203; `t651.java` de601176e0229d1a4ae917378a1c310eb394a7cdeb699a59e706afab81b23a0e.
- Consequence: do not treat the public client ID + redirect URI as a complete substitute for the official Android login protocol. Wait for run #15 caller/dependency export and run #21 helper export to recover DTOs, challenge transitions and token handling. No DSH provider runtime changes.


### Run #15/#21 source closure — quota callers and DPoP key lifecycle (2026-12-16 22:45+03:00)

**Artifact verification**

- Run #15 artifact `17039468587`, ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`. Original APK SHA matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Recomputed all 6,247 indexed Java hashes: 6,247/6,247 match. Secret-pattern scan: zero JWT-shaped strings, bearer values and token-literal assignments; two API-key regex hits were both false positives from one concatenated `toString` line naming `googlePlacesApiKey`, with no literal key.
- Run #21 artifact `17041272137`, ZIP SHA-256 `308ede7d008c38ce18ddc8e62c143e7e890425a241491988a7f5661a3a367cdc`. Original APK SHA matched the same expected hash. Seventeen targeted Java files independently scanned: zero JWT, bearer, token-literal or API-key-literal hits. Full callgraph and target-edge export produced.

**Quota / usage route trace**

- `yrp` case 4 constructs `GET /backend-api/wham/usage` and sets `OAI-App-Brand: chatgpt`.
- `zne1.b` calls `yrp` case 4 through the shared account API repository and decodes the response as `soe1`; it wraps that response with a fetch timestamp and prior state in `kqe1`. This confirms a real usage-response consumer/cache path. The serializer `roe1` and field semantics/UI mapping are not in the exported source set, so actual quota windows, plan, limits and reset semantics remain unknown.
- `u7y` case 3 constructs `POST /backend-api/wham/rate-limit-reset-credits/consume`; serializer `wle1` requires `redeemRequestId` and includes nullable `creditId`. `ytj0` is a caller for this consume flow. This does not establish that Free accounts receive credits or how the server decides eligibility.

**OAuth / DPoP and request policy**

- Run #21 confirms the authorization-code token DTO serializer `qn8`: required `clientId`, `code`, `codeVerifier`, `redirectUri`; optional `authSessionLoggingId`; default `grantType=authorization_code`. Refresh serializer `xvz0`: required `clientId`, `refreshToken`; default `grantType=refresh_token`. Revoke serializer `yhc1`: `clientId`, `token`.
- DPoP private key lifecycle is now source-confirmed: `gax.d(alias)` creates an EC key pair in `AndroidKeyStore` using `secp256r1` and SHA-256 with sign/verify purposes; `gax.f(alias)` loads the existing private/public key pair; `py2.b(alias)` reuses or creates it; `ci8.E(alias)` fails closed with `SigningKeyUnavailable` if the alias/key is missing. Auth storage records the alias, while private key material remains in AndroidKeyStore.
- `oy2.a` builds a DPoP proof; `vk1.L` creates the JWK header and claims (default POST, normalized origin/path, random jti, optional SHA-256 access-token hash, iat); `jy2` delegates signing to the app's signer/crypto provider. `oy2.c` validates a 32-byte base64url lookup-key nonce, computes the public-key thumbprint and uses the crypto provider for the lookup-key nonce operation. Exact signature implementation and complete challenge exchange still need review of remaining crypto helpers.
- `wrr` confirms request policy is carried in typed Ktor attributes, including `NoAuth`, `DisableDPoP`, `RequestAccessToken`, `ManualUnauthorizedHandling`, `RetryExpiredAccessToken`, `MixedAuth`, `NoAccountId`, `NoIntegrityCheck`, `NoHttpLogging`, `FailOnPlayIntegrity` and `BodyIntegrityCheck`.

**Remaining evidence gaps**

- Exact first-party onboarding request DTO `jnb0`, its body schema, server challenge transitions and exact interceptor/header behavior remain unexported. Run #21 did not include `jnb0`.
- Usage response serializer `roe1`, nested types `jne1`/`nle1`/`bpe1`, field semantics and the final UI caller remain unexported.
- The current findings are static source evidence only. No live login, token exchange, Free plan attribution, inference, streaming, cancellation or DSH adapter runtime has been verified.


## 2026-12-16T19:46Z — Full caller export #15 and DPoP helper export #21

### Run #15 — full per-DEX caller/source export
Evidence repo run `49880064056`, artifact `17039468587`, ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`; base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. The export covered 11 DEX files and 89,554 Java source outputs. JADX exited 3 for 9 DEX (2,536 reported decompilation errors) and 0 for 2 DEX; therefore this is a partial decompilation, not a clean all-class decompile. The selected index contains 6,247 source files (priority 100: 198; 80: 133; 70: 3,326; 50: 2,590); all 6,247 hashes matched, zero mismatches. Local redaction scan found no JWT literals, long Bearer literals, or access/refresh-token assignments.

### Confirmed caller semantics
- `zne1.b` calls `yrp(byte 4)`, which explicitly sets GET for `/backend-api/wham/usage`; no request body is assigned. The response is `soe1`, wrapped with a timestamp and previous value into cached `kqe1`; it refreshes when missing or forced. The response serializer `roe1` and nested DTOs were not exported, so JSON field names and detailed quota semantics remain unresolved.
- `ytj0.O` calls `u7y(byte 3)`, which explicitly sets POST for `/backend-api/wham/rate-limit-reset-credits/consume`. Body mapping is `redeemRequestId=bvt0.b`, `creditId=bvt0.a`; run #17 `wle1` confirms those JSON names and nullable `creditId`. Response enum strings are `reset`, `nothing_to_reset`, `no_credit`, `already_redeemed`, `unknown`; `ytj0.L` maps them to distinct UI/state outcomes. Other `u7y` callers use different switch cases: `nh71` websites, `q8y` image-gen delayed accept, and `lhi0` favorites; they are not quota-consume callers. The earlier GET-with-body conclusion remains superseded.

### Run #21 — DPoP helper export
Evidence repo run `49884093134`, artifact `17041272137`, ZIP SHA-256 `308ede7d008c38ce18ddc8e62c143e7e890425a241491988a7f5661a3a367cdc`; base APK hash matched. Seventeen selected source files were exported and all 17 hashes matched; callgraph exit 0. Combined with indexed run #15 sources:
- `gax` creates/retrieves EC secp256r1 keys in AndroidKeyStore; `py2` loads or generates the DPoP keypair; `ci8` persists the alias under the `openai.login.dpop.` prefix and credential key `key_pair_alias`.
- `hc3` signs using `SHA256withECDSA`. `vk1.L` builds the DPoP signing input from HTTP method (default POST), normalized target URL without query/fragment, random JTI, optional SHA-256 access-token hash, issue time, and EC public JWK. `l171` forms the compact signing input/result; `oy2` obtains the signature; `k68` attaches the `DPoP` header. `tnw` carries proof plus timestamp; `vnw` supplies clock offset; `j68` reads adjusted time. `p68` can retry refresh after correcting timestamp when server errors/time drift indicate DPoP/refresh problems; it recognizes `invalid_dpop_proof`, `refresh_token_reused`, and `token_expired`, and separately inspects `invalid_grant` in that clock-correction path.
- `oy2.c` validates a 32-byte Base64URL *lookup-key nonce* and signs a proof. Its caller `gaz.a` and response DTO `eaz` were not exported. This is not yet proof of the standard HTTP `DPoP-Nonce` header flow; that transport remains unresolved. DPoP payload/JWK serializers `tby0/qby0` and wrapper `p171` are also still missing.

### Integrity mechanisms are distinct
- `dgt` is a feature-gated `ConversationIntegrityTokenGenerator`; `u4t.U0` invokes it with conversation-related values. It serializes a `kk11` payload, includes device ID/context, calls the Play Integrity Standard API through `tyu0`, and caches the result. Exact serializer fields and every downstream attachment point remain unresolved.
- `p8e.h` separately requests an integrity token using a `b5e` payload and `p8e.e` attaches `X-Sentinel-Payload`; on failure it sends `oai-android-play-integrity-token-failed`. Its exact endpoint/callsite mapping remains unresolved.
- `com.openai.valdi.integrity.b` performs a separate device-integrity handshake: POST `/backend-api/sentinel/chat-requirements`, request a Play Integrity Standard API token, then POST `/backend-api/playintegrity` with package name `com.openai.chatgpt.internal`, nonce, integrity token and device ID. It uses bearer/account/device headers. `vmd` contains protected conversation/sentinel paths and the `_playintegrity` cookie policy; `y33` emits Android package/device and sentinel headers. These are confirmed client-side flows; server-side enforcement for every endpoint is not independently proven.

### Next targeted export
Missing classes to resolve before closing the static audit: `gaz`, `eaz`, `qby0`, `tby0`, `p171`, `jnb0`, `roe1`, `bpe1`, `nle1`, `jne1`, `ame1`, `zle1`, `kk11`, `ik11`, `b5e`, `a5e`, `xft`, `fgt`, `hhc1`, `n4e`, `j2e`, `n8e`, `e7v`, `pfq`, `p3b`, `r3b`. This is a static-only export; no live auth probe, app-identity spoofing, DSH source change, or device/account change.


### DPoP refresh clock-skew recovery — exact condition verified (2026-12-16 22:50+03:00)

- `hc3` signs the compact DPoP input using Java `Signature.getInstance("SHA256withECDSA")` and the private key returned by the app crypto bridge.
- `k68` constructs the protected request with `DPoP: {proof}`, `oai-uit: True`, optional `ChatGPT-Account-ID`, the target URI/body, and request-policy attributes. This is direct header-attachment evidence, not merely a serializer observation.
- `p68` reads the HTTP `Date` response header and parses it to epoch seconds. Its refresh retry path compares the server date to the local proof timestamp. It only considers the timestamp correction when the absolute skew crosses the asymmetric bounds (>30 seconds server-ahead or >300 seconds local-ahead) and the response is one of `invalid_dpop_proof`, `refresh_token_reused`, or `token_expired`; HTTP 400 `invalid_grant` is handled separately and is not automatically retried unless it also matches the recognized skew/error conditions. The server offset is applied to `vnw` and the refresh request is retried once.
- DSH implication: maintain an independent DPoP clock offset from trusted HTTP `Date`, use epoch seconds in `iat`, and keep refresh retry bounded/error-classified. Do not change Android timezone/region or device clock as a workaround. This is an implementation requirement inferred from the official client, not a confirmed root cause of DSH's earlier SIWC `invalid_grant`.
- Source hashes: `hc3.java` 98240094d79fb40ad106cb51b75538fd470de99f710556a961de29f8ec51ebfb; `k68.java` cd8142e030b692ff44a027772f52e6266948998f1aed444ff4be6fc61ef13cef; `p68.java` 79593adce70fed16b0fc2ffe1f72a07706137b2112f7bc523b228763c27bae36; `c68.java` a40b5027eaa8af39a132d20bdbbba09d19500ecf3fde62beb6e3dd5d893dafcd.


## 2026-12-16T19:58Z — Public Google Play package acquisition started (verification pending)

The 2026-12-16 integration decision requires auditing the public package `com.openai.chatgpt`; the internal `com.openai.chatgpt.internal` build is not the implementation target. Located a public candidate on APKPure: version `1.2026.342`, versionCode `2634224`, XAPK 143.3 MB, reported XAPK SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`, reported signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. APKMirror's older public `1.2026.328` page reports the same signer SHA-1 and certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`; this is corroboration, not proof for 1.2026.342.

Created read-only evidence workflow `.github/workflows/chatgpt-public-apk-acquisition.yml` in `webmany1985-a11y/telefon-kanal`, commit `4ded9af2b5aa93091e93c8a7c5ba199178eb14e1`; run `49888299556` is in progress. It downloads the pinned XAPK (versionCode URL, latest fallback), records SHA-256, extracts all splits, checks package/version, verifies every split with apksigner against the reported certificate fingerprints, enumerates DEX files, and uploads an artifact. No device installation or DSH source changes. Status remains pending until artifact and signatures are inspected.


### Public release acquisition and source-identity gate — 2026-12-16T19:49Z

- Public APKPure XAPK acquisition run `49888299556` succeeded. Artifact `17041219962` SHA-256 `080fc1e38cd3f5a3a3e4d2310940d3df25252d9330f21d12b9ffdd9f2bd69332`; embedded XAPK SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11` matched. Package/version verified as `com.openai.chatgpt` / `1.2026.342` / `2634224`; 20/20 split APK signatures valid and match the expected signer SHA-1/SHA-256; 11 DEX in base APK.
- Public XAPK base APK SHA-256 is `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`. Earlier DEX runs #14/#15/#21 used base SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Package/version/signer metadata match, but base bytes do not. This does not prove DEX differs, but prevents assuming the earlier source exports are from the public package.
- Corrected read-only comparison workflow `chatgpt-public-dex-compare.yml` commit `22452497ce7f8f0f389f86074626b829be93fcb3`, run `49889565637` pending at last poll; it downloads the verified acquisition artifact and compares all 11 DEX hashes between the two bases. First workflow version commit `cfb1771eb51b17f0a966c077b49199764976910d`, run `49889456961`, was superseded by artifact-path and certificate-digest parser fixes.
- Prior OAuth/DPoP/quota/first-party/integrity findings remain **conditional on DEX identity** until run `49889565637` proves all 11 DEX payloads identical. Run #22 `49887375620` also analyzes the prior base `99dd...`; do not treat it as public-release evidence unless DEX identity is confirmed. If any DEX differ, decompile and compare the public APK's changed DEX before relying on old source facts.


### Public APK DEX identity confirmed — prior static audit applies (2026-12-16T19:52Z)

- Corrected comparison run `49889565637` / job `153746760353` completed SUCCESS. Artifact `17043790330` ZIP SHA-256 `0322825b827d0b13f134bc771cd6fe560150b41b918becdfda939856bf27afc0`.
- Independently inspected artifact `dex-comparison.json`: old base `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, public base `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`; package/version/versionCode and signer match. All 11 DEX hashes are identical: `identical=11, different=0, missing=0, status=same_dex_payloads`.
- This closes the source-identity gate: all run #14/#15/#21 DEX source findings apply to the verified public release `1.2026.342`, despite different base APK container hashes. Run #22's targeted export from the old base is also applicable to the public APK's DEX.
- Failed first comparison run `49889456961` / job `153746199197` is fully classified: the actions/download-artifact step had already extracted the artifact, but workflow code searched for an outer `*.zip`; `test -n "$OUTER_ZIP"` failed before public XAPK verification/DEX comparison. Corrected workflow searches for `*.xapk` directly and normalizes colon-separated apksigner digest output; corrected run passed. The failed run did not compare any DEX and must not be used as evidence.
- Remaining work is now the missing-class export (#22) and the conversation inference/stream/cancel protocol map; no need to re-decompile all 11 public DEX solely because the APK container SHA differs.


### Conversation streaming architecture — partial source map (2026-12-16T19:58Z)

- DEX strings and selected source identify `ConversationCoordinator` (`u4t`) methods `createRequest`, `steerTurn`, `streamConversation`, `initializePolling`, `pollConversation`, `writeMessagesToDb` and stream-completion/failure handling. `k1t` is a coroutine state machine for the stream path. `u4t` cancels/replaces an existing local coroutine job when a new stream is started; this is local cancellation evidence, not a confirmed remote cancel API.
- DEX strings identify `/backend-api/conversation`, `/backend-api/f/conversation`, `/backend-api/f/conversation/prepare`, `/backend-api/f/conversation/resume` and `/backend-api/f/conversation/steer`. `w4k0` location-cookie initialization explicitly covers `/backend-api/f/conversation` and `/prepare` (plus anonymous variants); `vmd` marks `/backend-api/conversation` and `/f/conversation` as trusted paths alongside `/sentinel/chat-requirements`. Do not infer which endpoint is the actual generation POST until the request service/DTO is exported.
- SSE is directly evidenced by `ConversationDetailsTag receive conversation_detail from SSE` and event strings such as `ConversationMessagesCompleteEvent`, `ConversationResponseNode` and `ConversationBazaarResponse`. A separate Conduit path is evidenced by `Conduit prepare completed`, `Conduit token resolved for dispatch`, `conduitToken`, `x-conduit-token` and `conduit_prewarmed`. The exact relationship between SSE, Conduit and HTTP streaming is not yet resolved; no WebSocket claim.
- `ConversationStreamingService` has `onCreate`, `onStartCommand`, `onDestroy` and failsafe-timeout strings; `k1t` starts the Android service during streaming and `f0t` stops it after stream completion. This is a local background-stream lifecycle, not a remote cancel endpoint.
- `x9e` request/response interceptor adds `OAI-client-session` under origin/redirect conditions, preserves/removes `ChatGPT-Account-ID` and `ChatGPT-Residency-Region` depending on allowed origin, sets internal managed-redirect metadata, and reads `x-oai-response-observed-at` / `x-oai-network-transport`. This is separate from the DPoP auth interceptor.
- DEX strings include `stop_conversation` as an analytics event and `Cancelling polling job for conversation`; neither proves a server-side cancellation route. The source export does not yet include the `cpu` conversation service interface, its implementation, the first-party request builder/stream parser, or the `ConversationStreamingService` class itself.
- Source hashes: `u4t.java` a734b617d5e0294c6caef5a48d7bf24e6e933e1c8a84dae32e7c6f1e7d7f873d; `x9e.java` b5d932b93b81ba1fb9d3d182833a1c9295d09799d72752a2f11aff1d2a0648e5; `w4k0.java` f1188b2ed5ac31aa6aea5c75e771d4aa35a8073adb0d170bc047b837cb11a936; `vmd.java` 2794e04efaf89a1659e9294c3c314215db74ce89058096fe3bf4fd554e0f42ad; `k1t.java` c7c4d7b827a30a9598afd4998eb8a405f0ddb1c6cb0bcfc322162d4311e92277; `j5n0.java` d430bb0f0c3569202bf59ee0c47417b4b18373ec88c521de8bb70380b9fe864e; `p5k1.java` 6cfd9442f7e712c04d2b5a4acb1c026ca3e1b886ae9341821d483d18019804e4.
- Next source targets should include `cpu`, `vav`, `f1t`, `lmc`, `ConversationStreamingService` and any associated request/response/event DTOs. Current run #22 is still in progress; add these only after inspecting its artifact to avoid duplicate work.


### Run #22 targeted export reviewed — corrections and remaining DTOs (2026-12-16T20:05Z)

**Artifact integrity**

- Run `49887375620` / job `153738834868` completed SUCCESS. Artifact `17042277095`, ZIP SHA-256 `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; base APK hash matched prior base `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Targeted export: 31/31 source files hash-verified; callgraph exit 0; secret scan found zero JWT-shaped strings, bearer values, token literals or API-key literals. Fourteen class decompilations exited 3 but emitted source; seventeen exited 0. Treat the emitted source as inspectable but not fully decompiler-clean.

**Important corrections**

- `jnb0` is **not** the first-party request DTO. It is a synthetic coroutine lambda with three unrelated branches; its onboarding branch calls `gcp0` with `rg8`, `gg8` and `oy2`, then creates `np`/ `dw` request work. The actual request DTO/body and challenge mapping remain missing.
- `mte1` is a serialized data model with nine fields and identity/profile comparison helpers; its role in the first-party authorize body is not established. Do not label it as the request DTO.
- `gy2` is a time-source/clock-offset helper using `nw41`; it is not the signer. `iy2` is the signing coroutine; it calls `jan1.n` on the signing input and keypair. `jy2` orchestrates the signer/time source; `j6w0` is a generic callback wrapper.
- `roe1` is only a wrapper returning serializer `qoe1`; the actual usage serializer is still missing. `jne1`, `nle1` and `bpe1` model classes were exported, but their serializer descriptors and nested `zme1`/ `ine1` field names remain missing. Quota field semantics remain unknown.

**New confirmed DPoP details**

- `qby0` fixes the protected JWS header values `typ=dpop+jwt`, `alg=ES256`, plus the public JWK.
- `tby0` constructor callsite maps fields to method, normalized URL, epoch `iat`, random `jti`, and optional access-token hash `ath`; serializer `sby0`/descriptor `rby0` still needed to verify exact JSON field names.
- `jan1.m` signs with `SHA256withECDSA`; `jan1.n` converts the DER ECDSA signature to JOSE raw R||S before compact JWS assembly. It also verifies a newly generated keypair by signing/verifying a fixed app-auth challenge. `iy2` handles invalid-key/signature failures and retry telemetry. Source hashes: `jan1.java` d4cfa21f695dd848f95cfac35a170c914d2431e4f8025ba36d6da320e2af23e3; `jy2.java` 6581ea30c29f7eead6210c3435d5c7686a84c008aef7566f3527c7a2d84d7351; run #22 hashes: `qby0.java` c0cd9fd34af08b9b9de1d2b1c84546d7d8661ce49b34ec9035ea4bdedea213fa; `tby0.java` 028be26736b77f8445e48ce7063f246574b586966566b6a63e5a1c45d7c6ee93; `iy2.java` 60c88e9223cb466f05cb5dda2f69995b519611b2a05c0520faa451cb6a0dafca; `gy2.java` 768c56f1816353e93346f6d1393115dab976281ef790eb30982c3186ecee6da1.

**First-party lookup-key and auth-method details**

- `gaz.a(eaz, oy2)` checks the challenge string against `[A-Za-z0-9_-]{43}`, then calls `oy2.c`; `oy2.c` separately decodes/validates exactly 32 bytes and performs the DPoP-key-bound lookup-key nonce operation. Result is combined with fields from `eaz` into `axk0`. `eaz`, `fxk0`, `axk0` and their serializers remain unexported.
- `ki8` enumerates Email, Google, Phone, Apple and Microsoft. `gg8` is a sealed serializable auth-method type; its subtype/serializer implementation (`fg8`/ `eg8`) remains unexported. This is not enough to reconstruct the full first-party body.
- Remaining next targets: `eaz`, `fxk0`, `axk0`, `np`, `dw`, `p171`, `pby0`, `oby0`, `sby0`, `rby0`, `qoe1`, `bne1`, `lle1`, `ape1`, `zme1`, `ine1`, `kte1`, `lte1`, `jte1`, `fg8`, `eg8`, plus conversation network/service classes `cpu`, `vav`, `f1t`, `lmc`, `com.openai.feature.conversations.impl.coordinator.ConversationStreamingService`, and remaining integrity payload classes. Do not re-run the 31 already verified targets.


### DSH adapter and shared-tool integration decision — 2026-12-16T22:13+03:00

- Official Android consumer API base: `https://android.chat.openai.com`; OAuth token host: `https://auth.openai.com`. Do not reuse the Codex/web `chatgpt.com` host.
- DSH hand-declared custom-provider profiles only cover OpenAI Completions, OpenAI Responses and Anthropic Messages; they lack consumer-session lifecycle, DPoP, Sentinel, account state and custom streaming. The pinned DSH Host has a separate `LlmAdapter` seam: `providerInfo/listModels/resolveModel/prepareCall/stream`, registered with `llm.registerAdapter`. Existing `openai-codex` is Codex, not ChatGPT consumer.
- Inspected Android conversation request builder sends user messages/model/parent/primary-assistant mode/stream and optional DIL settings; no DSH tools/function schema. Its event decoder suppresses tool-role and internal recipient-directed assistant messages rather than emitting generic external tool-call events. Native DSH tool-call parity is unproven.
- Absence of native tool-call events is **not a hard blocker** under the owner-approved controlled-orchestration direction. Candidate: bounded prompt/parse/dispatch/follow-up through the existing shared Host tool registry. Require strict tool-name/schema/permission validation, no arbitrary model-text execution, preserve canonical conversation history and tool-result provenance, and test role/history fidelity with mock-only tests before enabling. Do not report orchestrated tool execution as native function calling.
- Patch 0117's current `ModelCapabilities.toolCalling` only supports supported/unsupported/unknown; it cannot distinguish native from DSH-orchestrated. If orchestration is adopted, extend the capability contract/UI with an explicit mode such as `native|orchestrated|unsupported|unknown`. This remains a design candidate, not an implemented adapter.

### 2026-12-16 follow-up: secure vault and truthful adapter identity

- The pinned upstream baseline contains a working SIWC-specific Android secure-store bridge (`SiwcStoreBridge.kt` + `auth/siwc/store.mjs`) using AndroidKeyStore AES-GCM, an atomic no-backup grant file, a same-UID abstract Unix socket, per-launch HMAC-SHA256 authentication, bounded requests and zeroization. `DshProcess` redacts secret-like environment values; the Node client removes the socket secret from `process.env`. This is a storage-transport reference only: do not re-enable SIWC or reuse its grant namespace/key alias.
- Proposed ChatGPT path: a separate ChatGPT vault/socket/env/key namespace; encrypted access/refresh grant; non-exportable AndroidKeyStore EC P-256 DPoP key with narrowly scoped public-JWK and sign-proof operations. Host `credentials-local` YAML should contain marker metadata only, never ChatGPT refresh tokens. The existing bridge does not itself implement DPoP EC signing, and same-UID plugins in the same Host process are not isolated by the socket.
- The Host `LlmAdapter` contract requires `attributionHeaders()` on provider requests. Use genuine DSH identity/User-Agent; acceptance by the Android consumer backend is unknown and must be validated. Do not spoof ChatGPT app identity or User-Agent.
- Product direction is a DSH-owned Android client using the official Android consumer backend with truthful DSH identity. Package/installer/signing/data-migration details remain unresolved; do not infer them or change device state.
- Run #23 (`49892544896`) remains in progress at targeted decompilation. Run #24 (`49896080851`) is queued and targets only 19 missing auth/DPoP/usage classes; it does not repeat run #23's targets. Remaining integrity classes are reserved for a later non-overlapping run.

### Public APK Valdi protocol and manifest audit — run #16

- **Confirmed public package identity:** `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, minSdk 32, targetSdk 37. Manifest and base APK hashes are recorded in `docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md`. This supersedes older uncertainty about whether the audited APK was an internal package.
- **Confirmed model/catalog flow:** GET `/backend-api/models` with `iim=false` and `supports_model_picker_upgrade_presets=true`; resolve account-visible model slugs and intelligence presets. If parent ID is absent for an existing conversation, GET `/backend-api/conversation/{id}` and read `current_node`.
- **Confirmed generation path:** POST `/backend-api/f/conversation` (not a generic POST to `/backend-api/conversation`). Confirmed fields include `action:"next"`, optional `conversation_id`, `conversation_mode.kind:"primary_assistant"`, `history_and_training_disabled:false`, latest user message with text/multimodal parts and optional attachment metadata, `model`, `parent_message_id`, optional model-written DIL flags, `stream:true`, and `timezone_offset_min`. The privacy flag is hard-coded false in this observed client; DSH should not silently add an unchangeable setting if it exposes user privacy controls.
- **Confirmed requirements fallback:** POST `/backend-api/sentinel/chat-requirements`; if no turnstile/proof-of-work/`so` challenge is required, use `OpenAI-Sentinel-Chat-Requirements-Token`. If a challenge is required and no supported first-party provider exists, the fallback throws. Do not bypass.
- **Internal native integrity is not reusable:** the bundled native service explicitly requires package `com.openai.chatgpt.internal` and an official-debug-signed internal app. The audited public manifest is `com.openai.chatgpt`. Whether the public runtime has a native provider instance is not fully established; DSH must use truthful DSH identity and stop/seek enrollment if first-party attestation is required.
- **Confirmed SSE resume:** direct POST SSE has reconnect disabled; `stream_handoff` resumes with POST `{endpoint}/resume`, body `{conversation_id, model, offset, stream:true}`, header `x-conduit-token`, maximum three handoffs. `subscribe_ws_topic` and native authenticated WebSocket interfaces are present, but the main-stream WS transition and remote cancellation remain unproven pending run #23.
- **Confirmed event decoding:** delta encoding plus JSON-patch-like Add/Append/Patch/Remove/Replace/Truncate; message/stream-complete/handoff; conversation and parent IDs, text, reasoning, DIL and entity references. Tool-role and internal recipient-directed messages are filtered, so native external tool-call parity is absent.
- **Confirmed attachment flow:** POST `/backend-api/files`, upload to a signed URL restricted to blob/S3/OAI host suffixes, POST `/backend-api/files/process_upload_stream`, then use `file-service://{fileId}` in message parts/metadata. Implement a strict host allowlist; never follow arbitrary upload URLs.
- **Confirmed optional history endpoints:** GET conversations/list and conversation detail; pins, rename/hide and file download routes. Initial DSH adapter may preserve DSH canonical history without implementing the full remote history UI.
- **Host-side mapping:** `OAIAPIService` has cancellable send/stream tasks; authenticated account service exposes WebSocket connect/revalidate. Host `LlmAdapter` lifecycle/event vocabulary is documented separately; map ChatGPT events to Host events, do not copy SIWC protocol.
- Remaining open items: public runtime native-integrity provider availability; server challenge behavior for a genuine Free account; exact `subscribe_ws_topic`/Conduit WS lifecycle; remote cancellation; `useSheepGateway` callsites; usage serializer fields; remaining integrity payload serializers; complete attachment type coverage.

### Shared identity-header injector and current log blocker

- DEX `r50` is a shared request interceptor: it adds `User-Agent` and `OAI-Package-Name` from `t651` app configuration, then any extra-header map (empty in this audited configuration). `t651` embeds package/version `com.openai.chatgpt` / `1.2026.342` / 2634224; the runtime value passed to the `OAI-Package-Name` field was not traced. DSH must send truthful DSH package/User-Agent; acceptance is unknown.
- Native integrity failure paths include `oai-android-play-integrity-token-failed` and `X-Sentinel-Payload`; do not synthesize them.
- Run #23 log retrieval retried at 20:41:40Z and again returned Azure `BlobNotFound` while the job was still in progress. No job failure or class-level result can be inferred.


## Run #23 targeted DEX audit — 2026-12-16T20:51:43.561Z

Artifact `17046997135` from evidence run `49892544896` downloaded to `chatgpt-run23-targeted.zip`. ZIP SHA-256 `4a90b9cc2d76b0f83cdd25e18a145fdfc11211d8e13f1fcd604a46cfd1e1ce6b`; ZIP integrity passed. Base APK expected=actual SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. All 46 targeted classes emitted one Java file; 19 JADX exits 0 and 27 exits 3 with output. Corrected source-index mapping (strip `audit/`) verifies **46/46 SHA-256 matches**, zero missing/mismatch. Independent conservative secret scan: zero JWT-shaped literals, zero bearer-token literals, zero access/refresh assignment literals. Workflow redaction validation passed.

Callgraph step succeeded (exit 0). DOT graph is non-empty: 306,823 nodes and 1,075,859 edges; target-edge list 4,067 lines. `callgraph-jadx.log` reports progress 0/0, but the produced DOT is populated; treat the progress line as a logging anomaly, not an empty graph. The callgraph has useful qgu/u4t/ConversationStreamingService edges.

### New confirmed findings
- `ConversationStreamingService` is an Android keepalive/watchdog service. `onStartCommand` returns START_STICKY and schedules a local stop after 20 minutes. It is not a remote conversation-cancel endpoint.
- `u4t` is the large conversation coordinator. It handles submit/steer/queue/interrupt state, stream-status/resume checks and local `ConversationTerminatedException`; a `canceled` analytics event is visible. No remote cancel endpoint was surfaced in these sources. Remote server cancellation remains **unconfirmed**.
- `u4t.z0(conversationId, ...)` logs “Initial fetch stream status”, checks local streaming state and invokes the status/resume fallback. JADX failed to reconstruct this method due type-inference overflow (`updateSeq=11281`); debug bytecode is present, but its method body is not reliable source. This is a concrete remaining decompilation gap.
- `vav` is the generic native API transport. It restricts requests to HTTPS port 443 on `android.chat.openai.com` and paths under `/backend-api` or `/backend-anon`. It attaches `oai-session-id`, `x-oai-convo-session-id` and `x-oai-turn-trace-id` through its header helper. This is the app transport allowlist, not proof of any particular endpoint body.
- `gcp0` constructs the relative route `api/first_party_authorize/next`; `np` builds a `td8` body from the `rg8` auth stage and `gg8` method and attaches DPoP material via `oy2`. `rcp0` is part of the stage controller. `rg8` includes lookup_key_authentication, login_or_signup_start, create_account_password, email_otp_verification, contact_verification, about_you, workspace and push_auth_verification. `td8` itself and its serializer are still missing and must be exported.
- `qoe1` is the usage response serializer. Confirmed top-level keys: `rateLimit`, `codeReviewRateLimit`, `additionalRateLimits`, `credits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown`, `showUnifiedUsageInSettings`. Nested serializers/types are still incomplete; run #24 targets them. Do not infer the usage endpoint path from these DTO names.
- Callgraph maps `q1f.invokeSuspend` into `woe1.O(soe1, ...)`; the usage request/mapping classes `q1f` and `woe1` were not exported. The conversation coordinator `u4t` uses concrete repository `qgu`; its callgraph methods delegate into `gyw` network operations and `cpu`. These are still missing from the source export.

### Remaining export plan
Run #24 `49896080851` is now in progress, targeting 19 non-overlapping auth/DPoP/usage classes. After it completes, the next custom targeted export should include at least `qgu`, `gyw`, `hos`, `td8`, `woe1`, `q1f`, and the relevant serializer/request wrapper discovered from the callgraph; combine with the reserved integrity classes only if the total remains within the workflow budget. Keep `u4t.z0` on a separate debug/re-decompile target list because standard JADX output failed. No live auth/generation, DSH source/device/account changes.


## Addendum — app-specific authorize identity and pending evidence run (2026-12-16T21:03Z)

Official DEX source call path is now confirmed: gcp0 invokes the ysq0 authorization builder in app-specific mode. zsq0 reads the installed package name and signing certificate through PackageManager/SigningInfo and conditionally adds app_hash derived from those installed identity inputs. Source-index hashes verified: zsq0 26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b; x1c0  a1d80d9f7e0c7e4c361769496cb6c6fcda2046fbf9843e4c8ec0db22363ef812; gcp0 8fb328dea3fb45555f17c2e54888d5644fc0dfa5026c1892882a58856c729781. This proves a local package/signing-certificate binding in that first-party authorization mode, not server-side enforcement or a requirement for every route. DSH must not copy/synthesize the official package's value; legitimate enrollment/authorization remains unproven.

Run #24 (49896080851), job 153787528530, was still in_progress at step 6 at 21:03Z; no artifact was available. Steps 1–5 passed; callgraph/redaction/upload steps pending. Job-log retrieval returned Azure BlobNotFound HTTP 404. Do not treat this as workflow failure and do not duplicate the active export. Run #23 artifact was independently downloaded and ZIP-validated; direct source review confirms no remote-cancel endpoint yet. Usage serializer qoe1 references nested serializer classes whose semantics remain open pending run #24.


## Addendum — run #24 validated (2026-12-16T21:06Z)

Run #24 (49896080851 / job 153787528530 / artifact 17048827034) succeeded. ZIP SHA-256 5a41b21503c99d039b1cb63cc099376c83623c677f2bef530b4e8c7468d6dbc3; APK base hash expected=actual 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; 11 DEX. Source index 19/19 hashes match. JADX: 14 exit0, 5 exit3 with output (dw, rby0, bne1, lle1, kte1). Callgraph exit0 (306,823 nodes / 1,075,859 edges / 5,129 target-edge lines). Redaction self-test 6/6; 46 files redacted; independent JWT/Bearer/token-literal scan zero hits.

Auth gap narrowed: DEVICE_KEY is an AuthStepData subtype (axk0). eaz checks the DEVICE_KEY challenge; gaz validates it, calls oy2 to derive a P-256 public JWK and signed proof from the lookup-key nonce, then returns axk0 with JWK/challenge/proof. DPoP header qby0 has typ/alg/jwk; payload tby0 has htm/htu/iat/jti and optional ath. p171 stores the KeyPair and signature result. This confirms client-side flow shape, not backend enforcement or an independently authorized DSH enrollment path. Missing: daz DTO/baz serializer, z9z eaz serializer and exact server-side transition/transport.

Quota gap narrowed: qoe1/soe1 fields are rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell, premiumExhaustedAt, premiumExhaustionStateKnown, showUnifiedUsageInSettings. Credits are unlimited + optional balance (nle1). Upsell DTO jne1 contains banner/title/description/CTAs/markdown/new-chat-label/resetAt/presentation/modelSlug/dismissalPolicy/requestUrl. premiumExhaustedAt is Instant. Rate-limit windows are bpe1 -> zme1, but zme1's three field semantics remain unresolved. No live values or Free entitlement attribution verified.

Next export: qgu, gyw, hos, td8, daz, baz, z9z, xme1, gne1, woe1, yoe1, cpm0, bc8. Already exported: q1f, o3e1, wgf0, rg8, gg8, g150, qby0, tby0, p171 and related DPoP helpers. Avoid duplicates. The DSH branch currently equals c5540fa4c9ed07911be6707217d38888d3383ec9; latest DSH changes are documentation-only.


## Addendum — alternate official browser OAuth branch (2026-12-16T21:12Z)

Source-confirmed separate branch: k5j1 calls ysq0 with app-specific=false and hands the resulting parameter map to m5j1, which launches WebAuthenticationActivity through an installed browser; the callback's authorization code/state/PKCE verifier are passed to p68 token exchange. zsq0(false) builds authorization-code + PKCE S256, state, nonce, openid scope, public client_id, redirect_uri, app-version metadata, locale, Android device ID and workspace-selection flag. It omits app_hash, issuer, ccaps, screen_hint and hydra_flow. z68 derives redirect_uri from the installed package as packageName://auth.openai.com/android/packageName/callback. This is separate from the app-bound gcp0 true branch and separate from SIWC/Anonymous/Codex.

Potential official consumer OAuth candidate for DSH, but not yet usable: DSH package-derived callback registration/allowlist acceptance by the official client ID is unknown. Previous loopback authorize probe was not equivalent and does not settle it. No further live authorize probes or package-identity spoofing. Status: client-side flow confirmed; server redirect acceptance blocked/unknown pending official allowance or registration.


## Precedence correction — 2026-12-16T21:16Z

The official browser OAuth-code flow (k5j1/m5j1, app-specific=false) is confirmed source behavior only. It is not an approved DSH integration route. The canonical 2026-12-16 integration decision section 4 excludes generic browser OAuth as an active solution unless a future evidence-backed owner decision selects it. Do not implement or resume live probes. Retain the package-derived callback and PKCE observations as static reference only; DSH callback acceptance remains unknown. SIWC and generic browser OAuth are historical/excluded as active routes under the current owner-approved decision.


## 2026-12-16T21:22Z — Run #25 validated: challenge, usage-window and conversation data findings

Run #25 artifact `17049212866` (workflow `49905613167`, job `153804461569`) passed artifact digest, ZIP, base APK identity, 13/13 source hashes, callgraph, redaction and secret-scan checks. The exact evidence and per-class JADX statuses are in `docs/session-log/2026-12-17-chatgpt-run25-and-api-audit.md` and the append-only ledger continuation `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`.

| Area | Additional source-confirmed evidence | Updated status / remaining gap |
|---|---|---|
| First-party DEVICE_KEY challenge | `daz` fields: challengeId, challenge, purpose, issuedAt, expiresAt, signature; `z9z` envelope: type, purpose, data. Combined with Run #24, `eaz` accepts DEVICE_KEY only and validates nonempty ID/signature, issuedAt < expiresAt and challenge syntax. | Client-side challenge DTO and validation now mapped. DSH enrollment, server acceptance, challenge request/response transport and proof endpoint remain unproven. No proof fabrication or app-identity substitution. |
| Usage / rate windows | `xme1`: optional usedPercent, limitWindowSeconds, resetAfterSeconds. `woe1` computes remaining percentage and reset time; groups primary/secondary, additional and code-review windows. | Client DTO and UI mapping substantially mapped. Live Free values, plan identity, exact server attribution and reset behavior remain unverified. |
| Conversation model/cache | `qgu` ConversationRepository; `gyw` ConversationCache; `hos` Conversation model; `cpm0` Message model. qgu delegates remote operations to cpu.c/m/n and v771. | Local repository/cache and model layer partly mapped. Concrete CPU service API, request/response DTOs and remote cancellation still require source export. |

JADX caveat: qgu, gyw, hos, xme1, woe1 and cpm0 exited 3 in auto mode but emitted one source file each; alternative fallback decompilation is running. Seven other targets exited 0. The source index matched 13/13 final files; redaction self-test 6/6; 34 files redacted; independent token scan 0 hits. Do not describe the six partial outputs as clean decompilations.

Next evidence runs: fallback decompilation `49908465279` / job `153814740353` (six incomplete classes); conversation API export `49908886244` / job `153816261412` (cpu, vav, qx9, request/result helpers). Both were in progress at the last poll. No live consumer account or generation tests.

## 2026-12-16T21:28Z — fallback-mode source reconstruction for six classes

Fallback workflow `49908465279` / job `153814740353` succeeded; artifact `17049014373`, SHA-256 `8b4677d8ab4373dc1d940a0295d7dfc6e57295fa74ffb58f3ccde13eebe7051f`. Base APK identity, ZIP, six source hashes, redaction 6/6 and independent secret scan (0 hits) validated.

The six Run #25 auto-mode exit-3 classes (qgu, gyw, hos, xme1, woe1, cpm0) all re-decompiled in fallback mode with exit 0 and one output each. This improves the available control-flow evidence, especially for the Conversation model and Message model. The fallback format is low-level register-style pseudocode, not clean Java; do not treat exit 0 as semantic proof. The six source files have no literal decompiler stub markers, but static initializer placeholders require callsite cross-check.

Remaining gap is no longer missing class output: it is mapping the concrete remote service contract behind `qgu` → `cpu.c/m/n` and `v771`. Conversation API export run `49908886244` / job `153816261412` is active. It targets cpu, vav, qx9, request/result helpers and related service types. Remote cancel, generation streaming, account/plan and live Free quota remain unverified.


## 2026-12-16T21:35Z — Conversation/Message serializer wrappers and repository action continuations

Run #27 `49909960132` / job `153820157957` SUCCESS; artifact `17051421396`, digest `464813b29e7639f1aa0f2a30a01f048eea5ab2143e38a2667de37cc951871f35`; 5/5 source hashes, ZIP/base APK, redaction and secret scan verified.

| Area | Confirmed source | Remaining gap |
|---|---|---|
| Conversation serializer | `aos.serializer() → zns.a` | Actual descriptor is in `zns`; Run #28 export active. |
| Message serializer | `zom0.serializer() → yom0.a` | Actual descriptor is in `yom0`; Run #28 export active. |
| Remote fetch lifecycle | `qgu.B` wraps request state, active-request tracking and cleanup; `qgu.h` passes `bo8` through `v771`; `bo8` default continuation is `yfu`. | Actual request builder/API endpoint/response mapping pending Run #26 CPU service export and Run #28 fallback/action exports. |
| Remote delete lifecycle | `qgu.f` uses `kco` case1 and passes `xfu/j2b` into `qgu.B(..., true, ...)`. | Concrete server delete request and remote cancel endpoint are not established. |
| Archive action | `qgu.y` uses `kgu` case0 and updates `hrt0` through `jgu`. | Local archive-state update does not prove a remote archive endpoint. |

Run #28 `49910948996` / job (ID pending re-read) exports zns/yom0 and fallback variants for kco/kgu/bo8; in progress. Run #26 `49908886244` / job `153816261412` remains in API class export. No live consumer login/generation or quota test.


## 2026-12-16T21:39Z — Conversation API client and local cancellation mapped

Run #26 `49908886244` / job `153816261412` SUCCESS; artifact `17050503324`, digest `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`; 14/14 source hashes, ZIP/base APK, redaction and secret scan verified.

| Area | Confirmed source | Remaining gap |
|---|---|---|
| Native API host | `vav.j` accepts HTTPS/443 to `android.chat.openai.com` for `/backend-api` or `/backend-anon`. | This is a host/path filter; concrete route paths and bodies remain in request builders. |
| Conversation API wrapper | `cpu` is used by qgu.c/j/k via cpu.c/m/n. Direct chains: cpu.c→abb/qao/m9v; cpu.m→we1/jw; cpu.n→dv90/h6/av. | Request URLs, methods, headers, body schemas and response parser remain pending Run #29. |
| Typed history fetch | `v771.c` registers a typed `p771` request with `q771` serializer/type descriptor and callback. | Underlying `nhv/ahv/slo0` service path still to be exported. |
| Local cancellation | `v771.a` cancels one registered request; `v771.b` cancels all; `qx9.l/m` catch cancellation and clean up request state. | No server-side cancellation endpoint proven; remote cancel remains open. |
| History repository | `p4c0` is HistoryRepository and depends on cpu/cache/state. | Exact endpoint mapping and history pagination remain pending. |

Run #29 `49911778723` / job `153826652670` is active, exporting direct request builders and fallback versions of five partial classes. Run #28 `49910948996` / job `153823703406` is active for serializers and repository action fallbacks. No live consumer login/generation test.


## 2026-12-16T21:44Z — serializer descriptors exported; native API export #26 and serializer export #28 validated

Run #28 `49910948996` / job `153823703406` SUCCESS; artifact `17052476481`, SHA-256 `06661180b878452c19f3bfd3808e86236cb5b92862f39d451cd726e0ab3b93eb`; ZIP/base APK verified. Generated serializer descriptors are now concrete:

| Schema | Descriptor | Confirmed fields | Status |
|---|---|---|---|
| Conversation | `zns.a`, 29 fields | shared id, remoteId, creationDate, modificationDate, currentLeafNodeId, title, defaultModelSlug, conversationOrigin, gizmoId/type, owner, isReadOnly, isStarred, isArchived, pinnedTime, isHiddenFromHistory | Confirmed serialization schema; full model/field type semantics still need cross-check. |
| Message | `yom0.a`, 187 fields | shared id, parentId, streamingParentId/revision, conversationId, groupId, role/realRole, content, model, channel, recipient, finishType, attachments, sendStatus, endTurn, responseMessageId, remoteMessageId, isStream, asyncCompletionId, turnId, turnExchangeId, conversationStreamIndex, workingTurnId, serviceTier | Confirmed serialization schema; not equivalent to generation POST body. |

Fallback decompilation for `kco/kgu/bo8` exits0 but is register-style pseudo-Java; it improves constructor/coroutine flow only. Exact server-side delete/archive/fetch behavior remains unproven.

Run #26 `49908886244` / job `153816261412` SUCCESS; artifact `17050503324`, SHA-256 `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`; 14/14 hashes and APK identity verified. `vav.j` restricts traffic to `android.chat.openai.com:443` under `/backend-api` or `/backend-anon`. CPU wrapper paths and typed local request cancellation are mapped above. Run #29 `49911778723` / job `153826652670` remains active for concrete HTTP request builders and executors.

Repository tree was obtained via Git Trees API at prior branch SHA `ab0c27996a2a1b5497820ebab3fb5825ba42cced`, 389 entries, not truncated. The qwen repo contains patch/evidence integration material and a minimal workflow app fixture, not the full pinned upstream DSH source tree. Previous fetch_file 404s were guessed-path errors, not a repository outage. The upstream source is separately referenced in `dsh-go-russian/README.md`.

Still unverified: exact HTTP route/body for native methods, Free account entitlement and quota attribution, credential/session lifecycle, remote cancellation, challenge/integrity behavior for the public package, live generation and streaming parity. No provider source implementation or live account test.

## Run #29 — native HTTP transport evidence (2026-12-17)

Run `49911778723` / job `153826652670` completed SUCCESS. Artifact `17051459677`; SHA-256 `797f9dff7fb76a3ee259c5a1fdbaf94e171456f13a837d512542ae033aa7f258`. Independent ZIP digest, ZIP integrity, base APK identity, 18/18 source-index entries/hashes, redaction self-test 6/6 and independent secret scan passed.

| Area | Newly confirmed static evidence | Updated gap |
|---|---|---|
| Native API origin filter | `vav.j`: HTTPS `android.chat.openai.com:443`; first path segment `/backend-api` or `/backend-anon`. | Confirms allowed origin/path family only. Exact request routes, methods and bodies remain open. `/backend-anon` is not an approved DSH route. |
| Conversation/session headers | `vav.a`: `oai-session-id`, `x-oai-convo-session-id`, `x-oai-turn-trace-id` are conditionally attached. | Header names and conditions mapped; source of IDs, requiredness and server acceptance for DSH remain open. |
| Ktor request construction | `vav.b`: initializes request builder, invokes header interceptor, conditionally sets `Priority`, `x-openai-web-sse-compression`, `debug=true`, then delegates through `plc0`. | Transport wrapper mapped; request-specific lambda supplies endpoint/body and is targeted by Run #30. |
| SSE eligibility | `qx9.c`: checks GET/POST, `X-OpenAI-Target-Path`, a non-excluded request attribute and `Accept` containing SSE media type. | Client predicate mapped; actual chat stream route, event parser, continuation and cancellation remain open. |
| Auth telemetry | `qx9` classifies Authorization as absent, DPoP, Bearer or other and records request path/method, transport, durations/status. | Confirms supported auth header categories in the generic stack, not which scheme or grant a consumer Free request uses. |

Run #30 `49973061368` is active. It exports request lambdas/builders and transport wrappers referenced by `cpu`/`vav`. Until that artifact is verified, no exact chat endpoint or request JSON schema is claimed. No live consumer account or DSH runtime tests.

## 2026-12-17T08:30+03:00 — Request builders exported; helper enum audit pending

Run #30 49973061368 / job 154035794522 SUCCESS. Artifact 17082508007 (440,987 bytes), SHA-256 630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875. ZIP, APK identity and 78/78 source-index hashes verified. Redaction 6/6; 160 files processed. 45 target classes exported; 12 auto mode success, 33 fallback sources generated (fallback output is pseudocode).

| Area | Confirmed static evidence | Remaining gap |
|---|---|---|
| Conversation history/list | u9v builds conversations with nested messages, before/after, num_turns; optional Chatgpt-Project-ID and Chatgpt-Conv-Owner-ID headers. | zic0.b HTTP verb and helper path resolution pending. This is history/list, not generation. |
| Conversation metadata/update | nor builds a conversations request with serialized iut payload and 30s timeout; c20 builds conversation rename using qde1; dav/nav have conversation and tbo operations. | Exact method mapping, path expansion, request semantics and response DTO need helper review. |
| Product browse | vdb builds search/browse_turn_products with conversation_id, message_id, offset and optional filters. | Not a generation endpoint; not needed for core chat adapter. |
| Explore | c20/i33 build explore/interactions; hr0 reports failures under /backend-api/explore/interactions. | Feature/telemetry only; not chat generation. |
| Codex | p4 uses /v1/threads and sets X-OpenAI-Product-Sku: codex. | Explicitly excluded from ChatGPT consumer adapter. |
| Message send/generation | No ordinary consumer message-send endpoint was identified in Run #30 targets. | Critical open gap: exact path, verb, complete body, response/stream mapping and server cancellation. Run #32 targets m9v/qao and request helpers. |
| HTTP method/path helpers | Run #32 49983682021 targets zic0/rjc0/vjc0/wrr/br6 and related classes. | Await corrected workflow result before assigning HTTP verbs or full URL semantics. |

Run #31 failed before decompilation due an over-escaped dex-file grep in the newly added audit workflow; APK hash and ZIP integrity passed. Corrected workflow commit 6eec4f00465b659bf3c3605bb68a677d1b51ef12 uses corrected escaping and a 240-second per-class timeout. Run #32 was in progress at last poll. No DSH app source/runtime/device/account changes or live ChatGPT auth/generation.


## 2026-12-17 — Run #32 helper audit and method mapping

- Run #32 `49983682021` completed successfully (job `154070559241`). Artifact `17083868508`, SHA-256 `5cbf4349cf121ac9d1f623cb67efe73b95ef1790c54e7e9532bd3fc95230fcc0`; local ZIP SHA-256 matched, ZIP integrity passed, original APK SHA-256 matched expected `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 29 source-index entries exist after accounting for the archive's stripped `audit/request-helpers/` prefix, and all 29 SHA-256 values match.
- `zic0` maps `b=GET`, `c=POST`, `d=PUT`, `e=PATCH`, `f=DELETE`; it also defines HEAD/OPTIONS/TRACE/QUERY constants. This is a confirmed enum mapping, not by itself endpoint evidence.
- Run #30 builders must now be interpreted with the mapping: `u9v` conversations history/list and `nor` serialized conversations request both use `zic0.b=GET`; `c20` conversation rename builder uses `zic0.e=PATCH`. Therefore these are not POST message-generation evidence. Earlier tentative wording that treated the `conversation` route as a POST/generation candidate is superseded and withdrawn.
- `m9v` is a generic coroutine request executor around a supplied `qao` callback and transport `qx9`; `qao` is a synthetic multi-branch coroutine class, not an identified message payload DTO. Their appearance in `cpu.c` does not identify a generation route or request body.
- `rjc0` is a mutable Ktor request-builder/configuration object defaulting to GET; `vjc0` applies URL/configuration attributes. `br6.g` creates/configures `rjc0` through `vjc0`; it is a helper, not the specific chat endpoint.
- `wrr` exposes native network/auth attributes including NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, ConversationRequestId, ProjectRequestId and BodyIntegrityCheck. These show framework capabilities/options, not which grant/flow is used by a particular consumer request.
- The ordinary consumer ChatGPT message-send/generation endpoint, complete request DTO/body, response DTO/SSE event mapping, entitlement/quota behavior and remote cancellation remain unidentified. Run #3 is a narrow follow-up export of `abb`, `m0u`, `ezg`, and `nrt0` to investigate payload-model linkage.
- Independent local scan of the redacted Run #32 text: zero Bearer credential-value hits and zero OpenAI-key-like hits. Ten broad three-segment/JWT-regex hits were manually inspected and were false positives from dotted Java type names and method signatures; do not report the broad regex as zero-hit.
- No DSH app source/runtime, device, account or settings changes; no live ChatGPT auth or generation.


## 2026-12-17 — Run #3 candidate call-chain lead (unconfirmed)

- Run #32 fallback output for `cpu.c(oms, String, String, boolean)` shows construction of `abb(String, String, boolean)`, wrapped in `qao` and dispatched via generic executor `m9v`. The success path unwraps `dbb`, obtains `zgu`, maps data through `uym1.l(...).j(...)`, then creates `dos` and returns `mod1`.
- This is a concrete candidate call chain for a message/conversation operation, not proof of message generation. The output is JADX fallback register-style pseudocode; no URL, HTTP method, request schema, response DTO semantics, or stream mapping can be assigned from it yet.
- Run #3 exports `abb`, `m0u`, `ezg`, and `nrt0` to resolve the candidate. At the latest poll run `49986438681` / job `154079515867` remained in progress at step 6; no artifact was available. Continue polling and validate evidence before updating the generation row.
- The critical message-send/generation contract gap remains open.


## 2026-12-17 — Run #3 identifies native POST conversation request

- Run #3 `49986438681` SUCCESS; artifact `17085104754`; SHA-256 `e6a7c8998ab2be9d440123abbeabf7db5fb2a2240bb8953db343c7b60f5d95b7`. ZIP integrity and original APK identity passed; 35/35 source-index hashes match. Redaction self-test 6/6 PASS; 74 text files redacted; independent strict scan found no Bearer credential-value, OpenAI-key-like or JWT header/payload/signature patterns.
- `qao` branch 2 constructs request builder `rjc0`, sets method `zic0.c=POST`, appends relative route segment `conversation`, attaches serialized `abb` body, and returns a `plc0` request wrapper. Serializer is resolved for `abb.class` via `wuz0` and attached by `nrt0.w`.
- `abb` data class: two required strings and one optional/default-false boolean. Generated serializer `yab.a`. Exact serialized property names and meanings unresolved.
- `cpu.c` constructs `abb(str3,str4,z)`, dispatches via `m9v/qao`, and processes successful `dbb.a()` → `zgu` result into a conversation-like object and `dos`. This strongly links the POST to conversation creation/update, but does not yet prove the full generation request/stream contract.
- Combined with Run #29 host/path filter (`android.chat.openai.com:443`, path prefix `/backend-api` or `/backend-anon`), likely route is `/backend-api/conversation`; direct base URL/path assembly remains to be verified.
- Optional caller string is associated with `wrr.j = ConversationRequestId` request attribute; do not describe it as a raw HTTP header. `m0u(2)` calls `py61.g(..., ["new_branch"], false)`; query serialization/semantics pending.
- Run #4 follow-up workflow commit `8fc8e2f81df7d72df742bbd3cb2a8f4e9d474ebd`, run `49996361698` queued; targets `yab`, `py61`, `dbb`, `zgu`, `dos`, `mou`, `f7p0`, `e7p0`, `z6p0` to identify payload property names and response mapping.
- Open gaps: consumer auth/credential grant and integrity challenge; exact serialized JSON keys/semantics; base URL assembly; response DTO/event/SSE framing; entitlement/Free quota; remote cancellation; live generation.


## 2026-12-17 — Separate cpu.g / s9v / hz6 path may be the actual generation call

- Run #3 `cpu.java` also contains `cpu.g(...)`, which dispatches `s9v(hz6(...))` through `p5k1` and maps successful `zgu` response data via `uym1.k(...)`. This is a separate candidate path from `cpu.c` → `m9v/qao` → POST `conversation`.
- Hypothesis: `cpu.g/s9v/hz6` may be the ordinary message-send/streaming request. Not confirmed until `hz6` and `s9v` are exported and their request builder/stream response are inspected.
- Therefore POST `conversation` + `abb` is confirmed as a native conversation operation, but not yet identified as the full message-generation endpoint.
- Run #4 remains active at last poll, exporting `yab`, `py61`, `dbb`, `zgu`, `dos`, `mou`, `f7p0`, `e7p0`, `z6p0`. After validation, target `hz6`, `s9v`, `uym1` and related response/stream helpers.


## 2026-12-17 — Corrected cpu.g route and new vav.e orchestration lead

- Run #30 `hz6` / `s9v` artifacts were reused and inspected; ZIP SHA-256 `630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875` and ZIP integrity match prior validation.
- Correction: `cpu.g → s9v → hz6` is a GET on relative route `conversation`, with 45-second timeout and optional `Chatgpt-Project-ID` header; it reads/maps a conversation. `s9v` is a generic request executor, not proof of generation streaming. The earlier hypothesis that this could be the send path is withdrawn.
- New unconfirmed lead: `vav.e(...)` orchestrates `kvu`, `b0x0`, `pdd0`, and `lic` with cancellation and lifecycle cleanup. Need inspect its callback/request builder and support classes to identify whether this is the actual chat turn path and where the endpoint/body are built.
- Run #4 serializer/response audit remains in progress at last poll; job logs could not be fetched (HTTP 404 BlobNotFound), which does not establish run failure.


## 2026-12-17 — Run #5 queued to resolve vav request callback

- Run #4 remains active at last poll, export step 6; no artifact yet.
- Run #5 `49997726662` queued on workflow commit `7831cf127ec3206543a07fc07a92fd8c2ef03a5c`, behind Run #4 under concurrency group with cancellation disabled.
- Its 22 additional targets cover `vav.e`/ `vav.b`/ `vav.c` callback, operation and stream lifecycle types. Goal is to identify the request-builder callback and actual send/stream endpoint/body; no semantics assumed before artifact validation.

## 2026-12-17 — Run #4 closes the POST conversation/new_branch ambiguity

- Run #4 49996361698 SUCCESS; artifact 17090791417; digest/local ZIP SHA-256 5226894156246fadd013bf503eb0b659f3af1d2a10b7412e2e1ffe8326a4f94b. ZIP integrity and original APK identity passed; 45/45 source-index paths/hashes match. Redaction succeeded; independent strict scan across 94 text/source/log files found zero JWT, Bearer credential-value or OpenAI API-key-like patterns.
- Generated serializer yab identifies abb properties as conversationId, messageId, and optional/default-false isContextTruncationContinuation.
- qao branch 2 is POST with serialized abb; m0u(2) invokes py61.g(..., [new_branch], false). Inspection of py61.g/f/e shows path-segment appending, not query construction. Relative path is conversation/new_branch.
- This is a conversation branch-creation operation anchored by conversation/message IDs, not the ordinary chat message-send/generation operation. The earlier unresolved-candidate status is closed and the route must not be used as the consumer generation endpoint.
- dbb wraps zgu; serializer ugu was not exported, so zgu property names remain unresolved. Generic success/error wrappers do not resolve response streaming.
- Run #5 49997726662 / job 154122980220 is in progress at export step 6; 22 targets cover vav turn/stream orchestration. No artifact yet.
- Ordinary consumer generation endpoint/body, response DTO/SSE mapping, consumer auth/credential lifecycle and integrity challenge, Free entitlement/quota, remote cancellation and live generation remain open.
- No DSH source/runtime/device/account/settings changes; static APK analysis only.
## 2026-12-17 — vav POST executor exposes a streaming-capable response channel

- Run #4 vav.b sets POST and delegates request-specific path/body construction to a caller-supplied Function1 over rjc0. It also applies interceptors, optional Priority and x-openai-web-sse-compression, timeout and optional debug flag, then dispatches through plc0.
- Reused validated Run #30 c20 mode 12 shows response bodyAsChannel is passed to a caller Function5 with response metadata and RTT/TTFB metrics. This establishes a streaming-capable transport path, but does not identify SSE framing, message event mapping, endpoint or body.
- vav.e orchestrates kvu emission, caller callback to lic, pdd0 stream/lifecycle handling and cleanup. The request-specific callback remains under investigation in Run #5.
- Run #5 49997726662 / job 154122980220 is in progress at export step 6; no artifact yet. Generation route/body remains unconfirmed.
## 2026-12-17 — vav call-flow narrowed to injected request callback

- Direct inspection of validated Run #4 vav.java: vav.e emits kvu, invokes a caller Function1, casts its result to lic, and hands lic to pdd0.B; it then releases lic. This identifies the unresolved callback as the actual request/stream boundary.
- vav.b takes a separate request-builder Function1 and response-consumer Function5, builds POST and dispatches via plc0. The request-specific route/body are not in vav.b itself.
- vav.f is retry/resume and vav.k/l/m are recovery/error paths, not primary endpoint evidence.
- Run #5 49997726662 / job 154122980220 is in progress at export step 6. Job-log retrieval returned HTTP 404 BlobNotFound; run/job status polling remains available. No artifact yet.

### 2026-12-17 — Added DEX call-site xref audit

- Created a separate read-only workflow in evidence repo `webmany1985-a11y/telefon-kanal`: `.github/workflows/chatgpt-apk-dex-callsite-audit.yml`. It assembles the pinned official APK, verifies SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, checks all 11 DEX files, installs pinned Androguard 4.1.3, and resolves DEX cross-references/callers for `Ldefpackage/vav;->e` and `->b`, including caller instruction listings. This is static APK analysis only; no runtime or device changes.
- Initial workflow commit `ede7560fae18a275baaa5523d51dfc5f9f74e5da`, run `50006268597`, job `154144423390`; at last poll it was in progress at checkout. The first workflow revision had over-escaped newline delimiters in its report formatting.
- Corrected the report newline escaping in commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`; readback verified the corrected Python output line. Corrected workflow run `50006290243` was pending at last poll. Prefer its artifact for formatted output; first run remains separate evidence and must be interpreted cautiously.
- Existing Run #5 JADX export `49997726662` / job `154122980220` remained in progress at step 6 with no artifact. Neither audit has yet established a message-generation route/body.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Next: poll both audits, validate artifact hashes/source or DEX coverage/redaction, inspect exact callers, then append evidence and corrections to the three qwen documents.


### 2026-12-17 — Run #5 callback/lifecycle export validated

- Run #5 workflow `49997726662`, job `154122980220`, completed SUCCESS. Artifact `17094400454`, GitHub digest SHA-256 `dcd9b0d5b8593e431969899a55ac59953aa780fc8085921925f25535c8843f09`; independently downloaded ZIP SHA-256 matches, `unzip -t` passed. Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Artifact has 160 files; source index has 78 entries, all 78 paths exist after accounting for stripped `audit/request-helpers/` prefix and all 78 source hashes match. Redaction self-test completed in workflow; independent strict scan across 160 text/log/source files: zero JWT header/payload/signature patterns, zero Bearer credential-value patterns, zero OpenAI-key-like patterns.
- Auto JADX source for `vav` confirms `vav.e(..., Function1 function1, ...)` creates a `kvu` lifecycle event, invokes the supplied callback (`function2.invoke(z9vVar2)`), casts the returned value to `lic`, hands it to `pdd0.B(lic,...)`, and releases it via `lic.b(null)` on completion/error paths. Thus the request/stream implementation remains injected through the callback; `vav.e` itself does not reveal route/body.
- `lic` is a stream/lifecycle interface with `b(Throwable)`, `c()`, `f()`, suspend `g(int,...)`, and `h()`. `pdd0.B` delegates it to `u9g0.e(lic, listener, continuation)`; this is lifecycle orchestration, not a network route.
- `kvu` is lifecycle metadata with fields boolean, two strings, optional `b821`, optional `j5u`; `j5u` holds three optional doubles. No endpoint/body semantics established from these DTOs.
- Additional call-flow: `vav.h(..., Function5)` returns coroutine backed by `mav`; `mav` invokes `vav.c(..., lav, mav)`. `vav.c` orchestrates `ta21.r0` with `gcr/z7f/q9v/lav/mav`. `lav` creates `kav` and calls the injected Function5 with `b0x0`, `txu`, `gxg0`, `kav`, and continuation. This is a separate callback chain associated with the `vav.c` path; do not conflate it with `vav.e`'s Function1 callback or assert the Function5's concrete implementation before caller/xref evidence.
- DEX call-site workflow initial run `50006268597` completed SUCCESS, but its 611-byte report exposed a target lookup defect: Androguard's `analysis.get_internal_methods()` scan reported zero overloads for `Ldefpackage/vav;->e` and `->b`, despite JADX source confirming those methods exist. This is a tooling/lookup failure, not evidence that the methods/callers are absent. Do not treat the initial report as a successful xref result.
- Corrected workflow run `50006290243` (commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`) passed APK verification and pinned Androguard installation; DEX analysis step was still in progress at last poll, no artifact yet. It remains to be validated; if it repeats the zero-target result or stalls, switch to direct DEX method/instruction scanning rather than the same internal-method lookup.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Main message-send route/body, response DTO/SSE framing, entitlement/quota and remote cancellation remain unconfirmed.


### 2026-12-17 — DEX scanner iteration defect and corrected rerun

- Direct DEX scan workflow commit `1cb0b0d964dfa609c00408bcb06cc3a266df322b`, run `50015652608`, job `154176029034` failed at step 6 after APK SHA-256 and ZIP checks passed and Androguard 4.1.3 installed. Exact Python error from job log: `ValueError: too many values to unpack (expected 2)` at `for dex_name, dex_bytes in dex_pairs`; `APK.get_all_dex()` returns DEX byte arrays, not name/bytes pairs. This is a scanner implementation defect, not APK evidence failure. Redaction self-test still passed (6/6); uploaded artifact contains only base verification and DEX list, no call-site evidence. Artifact `17098130921`, digest `8cc6004e975abd21d60fc7441bfbd9acf1e6a63e24043d5dd4f0027dc344a52b`; downloaded ZIP SHA-256 matched and ZIP integrity passed.
- Corrected iteration to `enumerate(dex_pairs)` and derive canonical DEX names (`classes.dex`, `classes2.dex`, …) in workflow commit `37a47180fcac7687fbd6e69ee3edd27ccda40d9f`. Corrected run `50015781654` was in progress at checkout at last poll; no result/artifact yet.
- Expanded JADX target list in commit `aadcfd332c3a169618e43254a4319dd6bcb89f5e` to include `kav`, `jav`, `oav`, `v9v`, `u9v` (in addition to existing helper/coroutine targets); run `50015718094` in progress at export step 6, no artifact yet. These classes are leads from vav.c/vav.g and adjacent coroutine chains, not confirmed vav.e callers.
- Corrected Androguard xref run `50006290243` still in progress at DEX analysis step 6 at last poll. Initial xref run `50006268597` did finish but reported zero target overloads despite JADX definitions; its result is a lookup defect and must not be interpreted as no callers.


### 2026-12-17 — Direct DEX scanner generator correction

- Corrected direct scanner run `50015781654`, job `154176600183`, failed at scan step 6 after APK verification and Androguard install passed. Exact Python exception from job log: `TypeError: object of type 'generator' has no len()` at `len(dex_pairs)`; in Androguard 4.1.3, `APK.get_all_dex()` yields a generator. This followed the prior unpacking defect; it is a second scanner implementation issue, not APK corruption or DEX parse failure. The artifact `17096993661` (digest `43477106e54f5cd84b3716c95350509ab0179d439a4d7324f713d6707488b513`) contains only the base verification and DEX list, no call-site evidence; ZIP digest validation still pending because the report was not used for conclusions.
- Fixed by materializing the generator with `dex_pairs = list(apk.get_all_dex())` in commit `76a12f3aebb49d4678db1f4b3145760f1250c6fe`; rerun `50016289467` queued at last poll. Direct scanner remains read-only and will not alter the APK.
- Expanded JADX run `50015718094` remains in progress at export step 6; job log retrieval for job `154176248656` returned exact HTTP 404 `BlobNotFound`. Status/artifact polling remains available; no export result yet.
- Corrected xref workflow run `50006290243` remains in progress at step 6 in the last status response. Do not treat either earlier xref run's zero-target report as absence of callers.


### 2026-12-17 — Direct DEX scan result is inconclusive; descriptor debug rerun

- Direct DEX scanner run `50016289467`, job `154178138432`, completed SUCCESS after the generator fix. Artifact `17098066894`, GitHub digest SHA-256 `a1af2ac6b1aaa7c0c72d7eed96b4594298bb8f0663356ae6f6b311f40d31705f`; downloaded ZIP SHA-256 matched and `unzip -t` passed. APK base hash matched and all 11 DEX files were enumerated. However, the report showed no `TARGET_DEF` rows and zero callsites for both `Ldefpackage/vav;->e` and `->b`. Because JADX source proves the methods exist, this is an unresolved Androguard direct-DEX descriptor/instruction lookup issue, not proof of no callers. Do not rely on the zero-callsite result.
- Added debug output for per-DEX class counts/sample descriptors, any class name containing `vav`, and instruction output/operands mentioning `vav` in workflow commit `8572e251b6eb6c80139b2c92a88bdab557cc70c6`. Debug run `50016812407` was in progress at the raw DEX scan step 6 at last poll; no artifact yet.
- Expanded JADX target run `50015718094` still in progress at export step 6; no artifact. Corrected Androguard xref run `50006290243` still in progress at analysis step 6; no artifact. These slow jobs remain under polling; the direct debug scan is the next quickest evidence path.


### 2026-12-17 — Corrected DEX descriptor and verified vav call sites

- Re-established qwen branch HEAD before documentation update: `0ae376771e70e4f639b6def4a4a924e58f09b0c6`. Evidence repository `webmany1985-a11y/telefon-kanal` is separate; no DSH source/runtime, device, account, app, network, region, time, VPN or settings changes were made.
- Debug DEX run `50016812407`, job `154179916884`, SUCCESS; artifact `17098970753`, SHA-256 `1709bd6265b8c2e00012212ed04a25861104cd98ed79dc02dee697c10b0e9f9b`. Its report enumerated all 11 DEX and established that the obfuscated class descriptor is `Lvav;`, not `Ldefpackage/vav;`. The previous zero-target report was caused by the incorrect descriptor; it was not evidence that the methods had no callers.
- Corrected the read-only workflow `.github/workflows/chatgpt-apk-dex-direct-callsite-audit.yml` to search `Lvav;->e(` and `Lvav;->b(`. Evidence-repository commit `99264f686fa652e38b5fc6a7403a37c72c9ee40b`; readback verified the exact target strings.
- Corrected DEX scan run `50017908434`, job `154183609278`, completed SUCCESS. Artifact `17098557218`, SHA-256 `efd3c8af39509843f6805f22d9b312acb4f7e5859cecad830a8a3e33f6dcdcb6`; downloaded ZIP SHA-256 matched; `unzip -t` passed. APK base SHA-256 expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX were scanned.
- Confirmed direct call sites: `Lvav;->e(` has 2 matches — `kav.invokeSuspend` in `classes8.dex` at code offset 186, and `z9v.invokeSuspend` at offset 46 (the coroutine continuation/resume path). The actionable caller is `kav.invokeSuspend`. `Lvav;->b(` has 3 matches — `fav.invokeSuspend` at offset 136, `jav.invokeSuspend` at offset 800, and `qav.invokeSuspend` at offset 434, all in `classes8.dex`.
- Source review of `vav.e` confirms it emits turn lifecycle metadata, invokes an injected `Function1` to obtain a `lic` stream/lifecycle object, passes it to `pdd0.B`, and performs cancellation/error cleanup. It does not itself establish the HTTP endpoint or request body. The next step is to inspect `kav` and identify the concrete callback supplied to `vav.e`.
- Existing JADX export run `50015718094`, job `154176248656`, was still in progress at export step 6 at the time of this entry; its target list includes `kav` and `jav` plus previously missing helper classes. No artifact yet. Inspect and validate it before queuing any further class export; then target only the callback/request classes revealed by `kav`.
- The older Analysis/xref run `50006290243` still uses the incorrect `Ldefpackage/vav;` descriptor and is not authoritative. Do not rely on its zero-target output. No live consumer login, generation, streaming, cancellation, Free entitlement or quota attribution has been tested.


### 2026-12-17 — Focused kav decompilation launched; broad export still stalled

- Rechecked actual qwen branch HEAD before this append: `1990fdb0e2487d3089c1fb9eba7be0e1bcf02efb`. This supersedes older ledger entries that name `0a27cb449c63bcc39a0368570c865d65dbc8594e`; that older value was an intermediate HEAD, not the current branch tip.
- Evidence repo `webmany1985-a11y/telefon-kanal`: broad JADX export run `50015718094`, job `154176248656`, is still `in_progress` at export step 6; artifacts list is empty. Job log retrieval returns Azure `BlobNotFound` HTTP 404, so no class output can be recovered from that route. It has not been declared failed.
- To avoid waiting on the oversized 57-class export, narrowed the same read-only workflow to only `defpackage.kav` and assigned a separate concurrency group so it can run independently. Evidence-repo commit `549c2660aaebc517aec7311b636b287ed3b3d9ae`; readback verified target list and concurrency group. Focused run `50020147199`, job `154191242344`, passed APK assembly/hash, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 setup; class export step 6 is `in_progress`; no artifact yet. Its live job-log endpoint also returns Azure `BlobNotFound` HTTP 404. Poll status/artifacts; do not treat as decompilation success until a validated artifact exists.
- Static evidence still identifies `kav.invokeSuspend` as a direct caller of `Lvav;->e(` in `classes8.dex`; this only prioritizes the class. The exact callback, route, body, response/stream mapping and server cancellation remain unconfirmed until `kav` source and linked classes are inspected.
- No DSH source/build/runtime files, device, app, account, settings, network, region, time or VPN were changed. No live ChatGPT auth or generation was attempted. This checkpoint records analysis/CI orchestration only; no DSH CI validation is claimed.


### 2026-12-17 — Focused kav source validated; next trace is vav.h caller

- Focused read-only JADX run `50020147199`, job `154191242344`, completed SUCCESS. Artifact `17100215992`, GitHub digest and downloaded ZIP SHA-256 both `b52c55cd30d4016810e4bfd6fe89d3d2d668fa37710b2bce4f277f82b686b690`; `unzip -t` passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. One class exported: `defpackage.kav`; auto JADX exit 3 with one Java output (type-inference warnings), fallback exit 0. Both source outputs exist and match their `source-index.txt` hashes: auto `9170706fbec6a9dcf2dc05233db73b2d880d99cd99539fe0a6f24a9390bc12cd`; fallback `232a55ed5e63750e0b2ad1eac0bf55f593dab89901059b18c2d4619da094d836`. Strict independent scan of the ZIP contents found no JWT-like token, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- Confirmed in `kav.invokeSuspend`: it invokes `vav.e(b0x0, String, String, boolean, Function1, String, j5u, String, String, txu, gxg0, continuation)`. The `Function1` is injected into `kav` through its `Function5.G` call; `kav` does not itself construct an HTTP URL or JSON body. Auto and fallback outputs both show the same `vav.e` call; DEX xref from the earlier validated all-11-DEX scan independently identifies `kav.invokeSuspend` as a direct caller.
- Previously validated `lav.java` shows `lav` constructs `kav` and passes it as the fourth argument to an outer injected `Function5`. `vav.h(..., Function5)` wraps that function in `mav`; `mav` then invokes `vav.c(..., lav, ...)`. This establishes the next trace target: find direct DEX callers of `Lvav;->h(` (and `->c(`) to identify the outer callback implementation that supplies the request/stream Function1. Do not equate this orchestration with a confirmed generation route.
- Started expanded raw DEX scan workflow after adding `Lvav;->h(` and `Lvav;->c(` to the existing `e/b` targets. Evidence-repo commit `cc2d984428cc846c1d04587705b587c07b3918e7`; readback verified all four descriptors. Run `50020675213`, job `154193045778`, passed APK assembly/hash, 11-DEX inventory and Python setup; pinned Androguard install is `in_progress`, scan not yet run, no artifact yet.
- Broad export `50015718094` remains `in_progress` at JADX export step 6 with no artifact; job log endpoint returns HTTP 404 `BlobNotFound`. It is superseded for the immediate next step by the validated focused `kav` export plus targeted DEX xref. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes or live ChatGPT auth/generation.


### 2026-12-17 — ZIP-order DEX scan corrects DEX filename attribution; vav.h callers confirmed

- Replaced the raw DEX scanner's `APK.get_all_dex()` enumeration-derived filenames with direct `zipfile.ZipFile` reads of actual `classes*.dex` entry names; pinned Androguard 4.1.3 now parses the exact named entry bytes. The earlier direct scan's class/callsite identities and offsets were right, but its `classes8.dex` labels were incorrect because enumeration order was not ZIP entry order. Do not retain those old DEX filenames.
- Corrected ZIP-order scan run `50021222940`, job `154194924177`, SUCCESS. Artifact `17100481926`, GitHub digest and downloaded ZIP SHA-256 both `c8a6ef5fd63d285ef81ce453715315382d4128697bedc7c36e4f4666f7949659`; `unzip -t` passed. APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX entries were parsed.
- Correct DEX locations/callers: `Lvav;->e(` — `kav.invokeSuspend` and `z9v.invokeSuspend`, both `classes6.dex`; `Lvav;->b(` — `fav.invokeSuspend`, `jav.invokeSuspend`, `qav.invokeSuspend`, all `classes6.dex`; `Lvav;->h(` — `b3t.invokeSuspend` and `l9c.invoke`, both `classes6.dex`; `Lvav;->c(` — `mav.invokeSuspend`, `classes6.dex`. This reconciles the DEX xref with JADX's `kav.java` header (`classes6.dex`). The authoritative caller offsets are in artifact `17100481926`.
- Focused JADX export for `defpackage.b3t` and `defpackage.l9c` is run `50021322922`, job `154195260914`; APK/JADX setup passed, class export step 6 remains `in_progress`, no artifact yet. Its purpose is to identify which outer Function5 callback invokes `kav` and supplies the inner Function1 request/stream factory.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send route/body and response/SSE semantics remain unconfirmed.


### 2026-12-17 — vav.h outer callers decompiled; request callback classes queued

- Focused JADX run `50021322922`, job `154195260914`, completed SUCCESS. Artifact `17101175394`, GitHub digest and downloaded ZIP SHA-256 both `aeaff031622580e2a4eab36798957e5d8716821fccf83b6c18e7dabbd7c1c08d`; `unzip -t` passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Two classes exported: `defpackage.b3t` and `defpackage.l9c`; auto JADX exit 3 with output and fallback exit 0 for each. All four source outputs match their source-index SHA-256 values (b3t auto `9f3f215aeb128b8fbe0dc471f689702eacd7985b5849a4764e26b0b290b0eb8d`, b3t fallback `c53b203ecd9e86f87344ac8992e08d844631af59fc0ffc58d870a58534821485`, l9c auto `743e35c1e2de86fc46e0db27fb2c504b8b098e04d2215ca5641472adf24a868c`, l9c fallback `b99443b8d27595960f7e9c50deb01b56623950dac3a341bb11aaca5dd4200f44`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `b3t.invokeSuspend` is a coroutine lambda owned by `u4t`; it reads a model slug from `hos.k` (defaults to `gpt-5`), then calls `vav.h(vav, model, null, null, null, new gav(vav, ...))`. It wraps the returned flow with `vdf/ab8/s2t/t2t`. This is a strong conversation-turn/streaming candidate, but the route/body still resides in the injected `gav` callback and is not yet proven.
- `l9c.invoke` is a synthetic multi-branch lambda; case 4 calls `vav.h` from a `j5n0` holder and supplies a `fav` callback. The other switch cases are unrelated UI/state work. Do not equate this second caller with ordinary chat generation until `fav` is inspected.
- Focused next export launched: `gav` and `fav`, evidence-repo commit `1638127975f2fab52344d009332ccebe1e683a24`, run `50021958625`, job `154197425965`; APK/JADX setup passed and class export step 6 is `in_progress`, no artifact yet. Goal: follow `gav/fav` into `kav.G`, identify the actual Function1 request/stream factory, then export only its concrete builder/DTO/parser dependencies.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send URL/body and response/SSE event contract remain unconfirmed.


### 2026-12-17 — fav resolves vav.b POST callback; txq is the request builder

- Focused JADX run `50021958625`, job `154197425965`, completed SUCCESS. Artifact `17099759400`, GitHub digest and downloaded ZIP SHA-256 both `1f268dd681375bc55c9cc0c012148b0ffcadba014101ab932f9777faa2635704`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both targets `gav` and `fav` exported; auto JADX exit 3 with source output, fallback exit 0. All four source-index hashes match (fav auto `7ea4fbafc058fa3829a34df8d250582a2f9abe24800fd1b85a29283c8c1ce669`, fav fallback `70cf930c5a4d9ac5ea5ef050fe825f43196c07afe602ae4095e5ccc38e259bfb`, gav auto `309ee135b93626b5b0d8846cb55db8bd4346578ba899bdc57f65121339fa3692`, gav fallback `fd9c95a056f624da333844f23bf4d9aee0874ffa5a55d930f6fcd59a0ce79044`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `fav` is the Function5 callback supplied by the `l9c` caller of `vav.h`. Its `invokeSuspend` calls `vav.b(b0x0, txu, this.w, this.v-or-null, this.x, this.y, awg0, function5, new txq(vav, whu), continuation)`. In `vav.b`, the Function1 mutates the Ktor request builder and the Function5 consumes response channel/metadata. This confirms the concrete POST transport path and narrows the request URL/body builder to `txq` with `whu` configuration. It does not yet prove that this particular `fav` call is the ordinary user message-send route.
- `gav`, supplied by `b3t` from `u4t`, instead calls `vav.f(..., true)`; this is the retry/resume path, not the primary request. Keep it separate from `fav`/POST.
- Follow-up export for `txq` and `whu` is run `50022600424`, job `154199607863`; APK/JADX setup is pending/in progress at checkout, no artifact yet. Next inspect route/path assembly, query/body serialization, and callback dependencies; then identify response DTO/SSE parser. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Direct POST callers separated: jav is resume; qav is primary-send candidate

- Focused JADX run `50023255942`, job `154201856510`, completed SUCCESS. Artifact `17100093991`, GitHub digest and downloaded ZIP SHA-256 both `2a6a7eab5d561b7c06731c75b6b3d09ca106ce8f0e25a6c849bc5080637d1350`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both classes `jav` and `qav` exported; auto JADX exit 3 with output, fallback exit 0. Source-index hashes verified for all four outputs (jav auto `089da833cb0709899c2edc58e1407fed9f52a722a66c3dc32a22b3e8eda082f4`, jav fallback `47d8cd3261243beb2da6e817877dd34002ac1e824b9ac8c30e967dc68e0c46aa`, qav auto `21b1d700cb512d0bd2e82a3695911b32301985466e34e0e5bba17c15b21ce768`, qav fallback `c778ab146d8b3bca3d8f0a23f7ec46ed0ee092adb16d95692acdd84a339d5cf7`). Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `jav.invokeSuspend` is another `vav.b` caller, but it constructs `whu` and passes `new txq(vav, whu)`; txq appends `f/conversation/resume` and a JSON body with `stream:true`. This is a confirmed resume/continuation request, not the initial user-message send. It is now separated from the primary-send search.
- `qav` is the remaining direct `vav.b` caller using a different Function1 request builder: `new hy(vav, fxuVarA, fxuVarA.j0, 19)`. It operates on an `fxu` payload/list and an optional `xl0` attachment/upload state before dispatching. This is the strongest current primary-send candidate, but endpoint and serialized body are not confirmed until `hy`/ `fxu` are inspected.
- Follow-up focused export `hy` and `fxu` launched at evidence-repo commit `64a1fb2f0a60763a5af2059d36c7230eb74f8463`, run `50023804599`; currently queued, no artifact yet. Next inspect route segments, payload serialization, upload dependencies and response consumer; then inspect any DTO/serializer/parser directly referenced by `hy`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav/hy identifies the primary conversation request path and body container

- Focused JADX run `50023804599`, job `154203722022`, completed SUCCESS. Artifact `17102555037`, GitHub digest and downloaded ZIP SHA-256 both `5c15d85392642741065b2d9acaf5db1f6b6fcf6c2f9716d13eb0388d01cdc083`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `fxu` auto JADX exit 0; `hy` auto exit 3 with output and fallback exit 0. Source-index hashes verified: fxu auto `0f3bc9b91b58b09d786f03c21bb763dec3320850a46c3b6debb5a29ff402f2d1`, hy auto `e8510bfeb6b5defde4a69216df6b7f94e24871aa588ca7023332917ae01b0223`, hy fallback `2ffb9d25053a318f7d3dc0a474b8074e21c79dbf1a7342bced08bed03cfbb748`. Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `qav.invokeSuspend` is a direct caller of `vav.b` and supplies `new hy(vav, fxuVarA, fxuVarA.j0, 19)` as the Function1 request builder. `hy` case 19 adds path segments `f/conversation` and applies `wrr.a(..., "/f/conversation")`; it builds JSON from `fxu.Companion.serializer()`, adds `"stream": true`, and assigns it as the request body. This is the primary conversation-send candidate, distinct from the already identified `/f/conversation/resume` request.
- The builder has conditional branches for a submission-check hook (`fxu.k0`), attachment approval context (`fxu.d`), optional upload state (`xl0`), the `x-openai-beacon-google-auth: 2` header under a specific auth implementation, and query values derived from `fxu.a` and `fxu.r`. Exact host/base prefix, HTTP method enum value `zic0.c`, query-key names, and serialized `fxu` field names remain under verification; do not infer them from obfuscated member names.
- Focused serializer/method/helper export is run `50024619631`, job `154206512305`, targets `exu`, `dxu`, `zic0`, `ezg`, `py61`; export step 6 remains `in_progress`, no artifact yet. A previous 5-target run `50024407842` is also still in progress and has no artifact; the prioritized 3-target run is authoritative when complete.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Request contract is static APK evidence only; no consumer request has been replayed.


### 2026-12-17 — Conversation POST method and 61-field JSON schema verified

- Focused schema/HTTP run `50024619631`, job `154206512305`, completed SUCCESS. Artifact `17102301119`, GitHub digest and downloaded ZIP SHA-256 both `634fd12b16e25072ae45c7af7ec7a0942eb3382cf2b6c4d89fa5579dcfb34639`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `exu` serializer accessor auto exit 0; `dxu` auto exit 3 with output and fallback 0; `zic0` auto exit 3 with output and fallback 0. Source-index hashes verified for all five outputs; strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- HTTP method confirmed: `zic0.c` is exactly `POST`; `vav.b` assigns it to the request builder before invoking the supplied Function1. The main conversation route therefore uses POST.
- Path helper verified: `py61.g(wwd1, String[], false)` splits and appends the provided path segments to the URL builder. `hy` supplies `f` and `conversation`, plus `wrr.a(..., "/f/conversation")`. Query helper `ezg.z` inserts a query parameter into `jw7` using the supplied key constant; the concrete key is still being resolved from `wrr`.
- Serializer descriptor `dxu` declares exactly 61 JSON fields for `fxu`. Non-optional fields: `conversationId`, `action`, `messages`, `model`, `timezone`, `timezoneOffsetMin`. Optional fields: `parentMessageId`, `attachmentMimeTypes`, `modelSelection`, `historyAndTrainingDisabled`, `temporaryChatRequestsPersonalization`, `forceDisableFeatures`, `consumerLockdownModeDisabled`, `conversationOrigin`, `continueFromSharedConversationId`, `continueFromSharedPostId`, `forkFromSharedPost`, `continueFromSharedProjectConversationId`, `sharedProjectConversationOwnerId`, `conversationMode`, `suggestions`, `enableMessageFollowups`, `forceUseSse`, `forceUseSearch`, `clientReportedSearchSource`, `forceParagen`, `paragenUiTreatmentOverride`, `editParagenGenerationModeOverride`, `editParagenPromptTemplateOverride`, `variantPurpose`, `rewriteSourceMessageId`, `supportedEncodings`, `acceptedVoiceNoteAudioFormats`, `supportsBuffering`, `supportsWalletEnrollment`, `systemHints`, `mapSearchParams`, `isOnboardingConversation`, `isReasoningSkipped`, `noAuthAdPreferences`, `adsSignals`, `forceAdCreativeIds`, `adsDebug`, `skillsSettingsOverrides`, `branchingFromConversationId`, `branchingFromMessageId`, `isContextTruncationContinuation`, `thinkingEffort`, `serviceTier`, `cyberAccessProgram`, `suggestedAutomationType`, `chosenSuggestion`, `oneOffModelOverride`, `clientPrepareState`, `clientPrepareDispatch`, `clientPrepareSource`, `clientContextualInfo`, `localFunctionNames`, `tppWorkHandoffConversion`, `businessAgentContext`, `genuiStateSnapshots`.
- These 61 serializer fields align in declaration/constructor order with `fxu.a` through `fxu.i0`; `fxu.j0` (upload state) and `fxu.k0` (custom submission hook) are local-only and are not serialized. The request body is this serialized object plus `stream: true`. The message-list element type and action enum values are still being traced from `zs4`/`ixu`.
- Query/base/JSON-helper export run `50025573001`, job `154209760361`, targets `wrr`, `l7g0`, `h7g0`, `lnb`; export step 6 remains `in_progress`, no artifact yet. A separate raw DEX xref run `50025670897` adds the exact `qav` constructor callsite target and is scanning; it will identify the caller that constructs `fxu`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Conversation query flags and request headers traced

- Query/base helper run `50025573001`, job `154209760361`, completed SUCCESS. Artifact `17101777397`, GitHub digest and downloaded ZIP SHA-256 both `641cbc6724d307ae6a300ddfbf29653a10564c46fb6ec7086ed62a59381005fa`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `wrr`, `l7g0`, `h7g0` auto exit 0; `lnb` auto exit 3 with output and fallback exit 0. Source-index hashes verified for all five source files; strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `wrr.j` is the typed `ConversationRequestId` query/feature key object; `wrr.k` is `ProjectRequestId`. `ezg.z(value, jw7, key)` inserts a typed query parameter using that key object. Exact wire query-name mapping is pending `nv7/jw7` inspection. `wrr.a(jw7, route)` marks the request as `SensitiveFileRequestRoute` and disables HTTP logging; it is not the path appender. `py61.g` appends path segments to the URL builder. `wrr.r` allowlists `openai.com`, `chatgpt.com`, `chatgpt-staging.com`, `api.openai.org`, and `api.openai-staging.com`; this is host validation, not proof of the selected base host.
- `lnb` case 3 is the common request-header mutator used by `vav.b`. It sets `Cache-Control: no-cache`, `Connection: keep-alive`, optional `X-Sentinel-Payload`, optional `x-conduit-token`, then calls `vav.a` to set `oai-session-id`, `x-oai-convo-session-id`, and `x-oai-turn-trace-id`. It also adds `OAI-Echo-Logs` from the last ten internal echo-log entries. For the `qav` call, the four string arguments to `vav.b` map respectively to sentinel payload, conduit token, session ID, and turn-trace ID. Exact origin of these four values remains to be traced from the `qav` constructor caller.
- Main request contract is now: HTTP `POST`; URL path segments `f/conversation`; body is the 61-field serialized `fxu` DTO plus `stream: true`; query parameter is typed as ConversationRequestId; session/sentinel/conduit headers are injected by `lnb`; optional ProjectRequestId and auth/attachment-specific hooks exist. Exact base host/prefix and query wire name remain open.
- Message/action serializer export run `50026726563`, targets `xs4`, `ys4`, `hxu`, `gxu`, queued; raw DEX qav constructor-xref run `50026469148` is scanning. These will map message fields/action enum and trace the origin of `fxu` plus sentinel/session inputs.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav constructor caller traced to rav; exact-signature xref failure corrected

- Raw DEX run `50026469148`, job `154212926675`, completed SUCCESS. Artifact `17102503799`, GitHub digest and downloaded ZIP SHA-256 both `fa93e44ed9a05778db4538bbe5fa1242dc004b1d60b9ff11e3d49592de5f4479`; ZIP integrity passed and APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- First xref attempt used a fully qualified qav constructor descriptor and returned CALLSITE_COUNT=0. Diagnosis: Androguard's formatted method reference inserts spaces between descriptor tokens, so the exact contiguous string did not match. Changed target to prefix `Lqav;-><init>(`; corrected run `50026469148` returns 2 callsites, proving the class and constructor exist. One is the expected self-copy in `qav.G` at offset 58; the external constructor call is `rav.invokeSuspend` in `classes6.dex` at offset 1404. Do not treat the first zero as evidence of no callers.
- The next upstream owner of the serialized `fxu` payload and four transport strings is therefore `rav.invokeSuspend`. Focused JADX export for `rav` is run `50027135402`, job `154215171461`, currently at checkout/setup, no artifact yet. Inspect it to map the `fxu` construction, message/action values, sentinel payload, conduit token, session ID and turn-trace ID.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — rav launcher and serialized message schema verified; upstream caller scan underway

- JADX focused run `50027135402`, job `154215171461`, completed SUCCESS. Artifact `17103375321`; ZIP SHA-256 `97f5130b16d409986ccbf4b758a2b68b168c90c15075760d4a188a6824718d5b`, matching GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Source-index hashes for both `rav.java` exports independently verified: auto `9889a5cc1d23edc97c9696d499d4db29f45e88df5b5c2d12f11837face17706b`, fallback `588bcca92553393698e4b2b87979bc22f3e8da24bac8c76d23b0a5db3e0c0b77`. Auto JADX exit 3 with output; fallback exit 0. Strict independent scan of both source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rav.invokeSuspend` is the external caller constructing `qav` and `mav`. It receives an already-built `fxu` DTO, `vav` transport, and four String arguments plus `tyw`; it constructs `kpz0` from coroutine state and passes `fxu`, request state, `tyw`, `vav`, and the four strings to `qav`. The external DEX constructor xref is run `50026469148`, artifact `17102503799`, with exactly two qav-constructor hits: expected self-copy in `qav.G` and external construction in `rav.invokeSuspend` (classes6.dex, offset 1404). Initial fully-qualified-descriptor xref returned zero because Androguard output separates descriptor tokens; prefix matching fixed it.
- `rav` also derives three booleans from `fxu`: whether the request is a particular conversation mode with a first user message whose metadata flag is not true; whether a custom submission hook `fxu.k0` exists; and a mode/attachment condition based on `fxu.C`, `fxu.j0`, and `fxu.l == "tpp"`. These are passed to `mav` with the qav callback. Their product meaning is not inferred beyond the source logic.
- Message serializer `xs4` (auto export failed with partial source; fallback succeeded) confirms each `zs4` message serializes 10 fields: `id` (through `wwm0.a`), required `author` (`ct4`), optional `user` (`xt4`), optional `content` (`yr4`), optional `createTime` (`wgf0`), `status` (`ut4`), optional `endTurn` (Boolean), optional `channel` (String), optional `recipient` (String), and `metadata` (`rt4`). Exact nested field schemas and action enum values remain to be extracted.
- Request-context key class `wrr` confirms typed keys `ConversationRequestId` (value type `uet`), `ProjectRequestId` (value type `pux0`), and `SensitiveFileRequestRoute` (String); it also defines auth/integrity flags `NoAuth`, `DisableDPoP`, `RequestAccessToken`, `ManualUnauthorizedHandling`, `RetryExpiredAccessToken`, `MixedAuth`, `NoAccountId`, `NoIntegrityCheck`, `NoHttpLogging`, `FailOnPlayIntegrity`, and `BodyIntegrityCheck`. These are typed request-context attributes, not proven URL query-string parameter names. `wrr.r` allowlists the five OpenAI/ChatGPT production and staging domains already recorded above; this does not establish which host is selected for a given request.
- New raw DEX caller scan run `50029518986`, job `154223335640`, is still in progress at the invoke scan; it adds `Lrav;-><init>(` to the earlier vav/qav targets to identify the UI/orchestration method constructing `rav`. New JADX pipeline run `50029544417`, job `154223422148`, is still exporting `fxu`, `qav`, and `mav`; no artifact yet. Both workflows had passed checkout, original APK assembly/hash validation, and pinned tool setup before their active analysis steps.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. This remains static inspection of the original APK and its request pipeline.


### 2026-12-17 — qav/mav request preparation and fxu field mapping verified

- Focused JADX run `50029544417`, job `154223422148`, completed SUCCESS. Artifact `17103976700`; ZIP SHA-256 `dafb2f0319a02d0796ff63b8cfc5883f5704abaa79f9dcedfa4861d30eabc6d7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All five source-index hashes independently verified. Strict secret scan of source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals. `fxu` auto exit 0; `qav` and `mav` auto exit 3 with source output and fallback exit 0.
- `qav` is the Function5 callback that prepares the final `fxu` payload and invokes `vav.b`. When `fxu.j0` upload state exists, it awaits upload/attachment handling via `xl0.c` for an already-known message or `xl0.a` for the first message; it then reduces the outgoing message list to the returned `zs4` message. It invokes the supplied callback, creates a copy of `fxu` with the selected message list, and calls `vav.b` with the original request context, `txu`, four String parameters, `awg0`, a Function5 callback, and `hy` case 19 as the final JSON body builder. Without upload state, it still invokes the callback and sends the original message list. This confirms attachment processing is upstream of the final `POST /f/conversation` serialization.
- `mav` is the orchestration wrapper around the send callback. It looks up model metadata using the model string (`fxu.f`); selects a request timeout using typed constants `wrr.p` (1 minute) or `wrr.q` (14 minutes), and creates a `txu` with that duration and a model eligibility boolean. It then prepares preflight/callback state and invokes `vav.c` before/around the Function5 send callback. The source establishes the timeout values and model lookup branch, but the complete business meaning of the booleans and preflight subcomponents is still under analysis.
- Raw DEX xref run `50029518986`, job `154223335640`, completed SUCCESS. Artifact `17104242977`; ZIP SHA-256 `5493a7f97799e14e157fafcadb91761f25d41245f5afb8f67facfcbb36f99bad`, matching GitHub digest; ZIP integrity passed. It scanned all 11 DEX files from the verified original APK. Exact external constructor caller for the conversation-send `rav(fxu, vav, ...)` is `f5n0.invoke` in classes6.dex, offset `0x530` (decimal 1328). Other hits include `v2n1.s` constructing a different `rav` overload and `np.invokeSuspend` constructing a list/export overload; those are not the conversation-send caller. The next focused JADX run is `50030236174` targeting `f5n0`.
- `fxu` JSON serializer `dxu` maps its 61 JSON fields in order to the Kotlin data object's fields `a` through `i0`: conversationId→a, action→b, parentMessageId→c, messages→d, attachmentMimeTypes→e, model→f, modelSelection→g, historyAndTrainingDisabled→h, temporaryChatRequestsPersonalization→i, forceDisableFeatures→j, consumerLockdownModeDisabled→k, conversationOrigin→l, continueFromSharedConversationId→m, continueFromSharedPostId→n, forkFromSharedPost→o, continueFromSharedProjectConversationId→p, sharedProjectConversationOwnerId→q, conversationMode→r, suggestions→s, enableMessageFollowups→t, forceUseSse→u, forceUseSearch→v, clientReportedSearchSource→w, forceParagen→x, paragenUiTreatmentOverride→y, editParagenGenerationModeOverride→z, editParagenPromptTemplateOverride→A, variantPurpose→B, rewriteSourceMessageId→C, supportedEncodings→D, acceptedVoiceNoteAudioFormats→E, supportsBuffering→F, supportsWalletEnrollment→G, timezone→H, timezoneOffsetMin→I, systemHints→J, mapSearchParams→K, isOnboardingConversation→L, isReasoningSkipped→M, noAuthAdPreferences→N, adsSignals→O, forceAdCreativeIds→P, adsDebug→Q, skillsSettingsOverrides→R, branchingFromConversationId→S, branchingFromMessageId→T, isContextTruncationContinuation→U, thinkingEffort→V, serviceTier→W, cyberAccessProgram→X, suggestedAutomationType→Y, chosenSuggestion→Z, oneOffModelOverride→a0, clientPrepareState→b0, clientPrepareDispatch→c0, clientPrepareSource→d0, clientContextualInfo→e0, localFunctionNames→f0, tppWorkHandoffConversion→g0, businessAgentContext→h0, genuiStateSnapshots→i0. The upload state `j0` and custom submission hook `k0` are local-only and are not among the 61 serialized fields.
- New follow-up runs: nested message DTO export `50029966775` is still in progress (targets `zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`); `f5n0` export `50030236174` is still in progress; transport class export `1f8a450b2060168aeadfc4aff7811c9270997793` has been committed and its workflow dispatch is pending confirmation (targets `vav`, `hy`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — f5n0 request-input adapter and complete top-level message DTO structure

- Focused JADX run `50030236174`, job `154225818476`, completed SUCCESS. Artifact `17103567424`; ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `8279ef5552b35814225cb990e33902405f06b105ae425dc17f64ae51dd051e82`, fallback `69241feeeb68a67042831f1245ad74f0d50ff4de3b99e85d81d2dfeb9cf36f79)); auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0.invoke` is the adapter that creates the conversation-send `rav`. It obtains `fxu` after client-prepare bookkeeping, updates the DTO with client prepare state/dispatch/source, calls a callback with the updated DTO and a Boolean, obtains display-density context, and constructs `rav` with `vav`, three captured String values, a fourth String supplied to its Function1 invocation, a `tyw` callback, and `dau.b`. The resulting mapping to the four `vav.b` header parameters is: parameter 1 = the String supplied to `f5n0.invoke`; parameter 2 = `dau.b`; parameter 3 = `f5n0.d`; parameter 4 = `f5n0.c`. Based on the already verified `lnb` mutator, these are respectively sentinel payload, conduit token, session ID, and turn-trace ID. The upstream origin/creation of these four values remains to be traced; do not treat their semantic names as evidence of how they are produced.
- The `f5n0` adapter uses a `lau` preparation registry and `cau`/ `bau`/ `p9u` state, records prepare telemetry through `t9u.a(...)`, then updates `fxu` through its copy helper before sending. This is a separate client-prepare layer, not proof of server-side entitlement or successful authorization. Next targeted export is `dau`, `lau`, `j5n0`, and `qq0`; DEX xref run `50030711922` adds `Lf5n0;-><init>(` to identify its construction site.
- Nested message DTO export run `50029966775`, job `154224891458`, completed SUCCESS. Artifact `17105275200`; ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matching GitHub digest; ZIP integrity passed; all nine source-index hashes independently verified. All nine targets (`zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`) decompiled with auto exit 0. Strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like, or access/refresh-token assignment literal.
- Message `zs4` structure is confirmed: `id` is typed `wwm0` (wire string wrapper); `author` is required `ct4` (role enum `ht4` plus optional author string and optional `ft4`); optional `user` is `xt4` (one String); `content` is a polymorphic `yr4`; `createTime` is `wgf0` (seconds+nanos instant); `status` is `ut4` with values `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; optional `endTurn` Boolean; optional `channel` and `recipient` Strings; `metadata` is `rt4` (large structured object, detailed schema pending). Action enum `ixu` has exactly `Next`, `Variant`, `Continue`. This refines the earlier 10-field schema without changing its wire field names.
- Transport export `50030399696` (targets `vav`, `hy`) remains in progress at JADX export. The new DEX xref run `50030711922` and prepare-state export run associated with commit `ee456012b0ab9486f24b0fff2de9c08dd84fa09d` have been dispatched/queued; confirm exact run IDs/status before treating them as running.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — vav transport and hy conversation body-builder contract verified

- Transport JADX run `50030399696`, job `154226367860`, completed SUCCESS. Artifact `17103084311`; ZIP SHA-256 `1b81259cfbae84dafa3edcca0b0b990dbcb4b52abcc0ab0ae356cc4705797882`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All four source-index hashes independently verified. `vav` and `hy` auto JADX exit 3 with output and fallback exit 0. Strict secret scan of all exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `vav.b` constructs the request builder with HTTP method `POST`, sets typed request-context attribute `MixedAuth` (`wrr.f`), invokes the supplied Function1 body builder, applies common request plugins, optionally adds `Priority`, optionally adds `x-openai-web-sse-compression` based on client capability and the supplied `awg0` state, then applies the four custom header values via `lnb`. It stores the `txu` timeout in the request builder and conditionally adds `debug=true`; it executes through `plc0.b`. This is the concrete transport implementation behind the previously confirmed POST.
- Exact four-header mapping is now cross-checked from both `vav.b` and `lnb`: parameter 1 → `X-Sentinel-Payload`; parameter 2 → `x-conduit-token`; parameter 3 → both `oai-session-id` and `x-oai-convo-session-id`; parameter 4 → `x-oai-turn-trace-id`. The mutator also adds `Cache-Control: no-cache`, `Connection: keep-alive`, and `OAI-Echo-Logs` (the last ten internal echo-log entries joined with commas). `vav.a` is the exact session/turn header setter.
- `hy` case 19 builds path segments `f/conversation`; marks `SensitiveFileRequestRoute="/f/conversation"` and `NoHttpLogging`; conditionally adds `x-openai-beacon-google-auth: 2` for a specific client implementation; enforces the custom submission-check service when `fxu.k0` exists, otherwise verifies that each outgoing message has the required approval context; and, when upload state exists, attaches either `RetryExpiredAccessToken` for conversation origin `tpp` or `ManualUnauthorizedHandling` for other origins. It serializes the 61-field `fxu` object, adds `stream: true`, and stores the JSON body in the request builder.
- The conversation ID (`fxu.a`) is inserted into the typed `ConversationRequestId` context key (`wrr.j`); if `fxu.r` is a project conversation, its project ID is inserted into typed `ProjectRequestId` (`wrr.k`). These are request-context attributes in the client builder, not proven URL query-string names. Their downstream transport/interceptor mapping remains to be traced. The base host/prefix is also still open; do not infer it from the host allowlist.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced conduit UUID extraction and f5n0 construction xref

- DEX xref run `50031227743`, job `154229201349`, completed SUCCESS. Artifact `17103947956`; ZIP SHA-256 `2667bacdea6170953efcae1f176c9a5f9ba9a255d9065a175b6398566a85ab9c`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It enumerated all 11 DEX files (classes.dex through classes11.dex) and traced 5 typed request-context fields. `Lf5n0;-><init>(Lj5n0; String; String; Lfxu; String; Lay0; Lqq0;)` has exactly two callsites: unrelated UI/layout lambda `v8n1.F` and conversation-send creator `h1t.invokeSuspend` (classes6.dex, offset 504). The latter is the only constructor overload used for the request pipeline. `ConversationRequestId` (`wrr.j`) has 36 references; `ProjectRequestId` (`wrr.k`) 12; `MixedAuth` (`wrr.f`) 96; `NoHttpLogging` (`wrr.i`) 39; `SensitiveFileRequestRoute` (`wrr.m`) 8. The request ID attributes are consumed across request middleware and conversation routes; exact network serialization is still being traced.
- Prepare-state JADX run `50030755760`, job `154227576370`, completed SUCCESS. Artifact `17104599369`; ZIP SHA-256 `5d757cd668ab78da2249859806c41a42af5252df29f3224e2271ef6e929a7f34`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `dau` auto exit 0; `lau`, `j5n0`, `qq0` auto exit 3 with output and fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `lau.d(String)` splits a token-shaped string, Base64URL-decodes its JWT payload segment, parses the JSON, and extracts the `conduit_uuid` claim. `lau.m(bau, ...)` invokes this extractor on `bau.a` and places the resulting string into `cau.a`; `lau.l(eau, fxu, ...)` validates prepare/completion reservation and message context before producing that `cau`. In `f5n0.invoke`, `cau.a` becomes `dau.b`, which is passed as `vav.b` parameter 2 and therefore becomes the `x-conduit-token` header. Thus the header value is the extracted `conduit_uuid` claim, not the complete token string. The exact upstream issuer/prepare endpoint and token validation path remain open; the extraction method alone does not establish signature verification.
- `lau` records client-side conduit prepare attempts/results, token-returned state, attempt IDs and durations; it tracks consumed/available prepare reservations and rejects context mismatches, missing prepare/completion, unavailable reservations and already-consumed values. This is a separate per-conversation prepare mechanism, not the ChatGPT account access-token refresh flow.
- Next source targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` are queued in run `50031967021`; these will establish the caller arguments and the conduit token object structure. The HTTP client/base/executor export `50031293439` (targets `rgc0`, `plc0`, `p5k1`, `c30`) remains in progress; no artifact yet.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — reconcile current request trace with previously verified public-app base URL and SSE handoff

- Correction/precedence note: the earlier statement in the 2026-12-17 vav section that the base host/prefix remained open is superseded by already verified public-release Valdi/DEX evidence in the canonical active task. The native API base is `https://android.chat.openai.com`; the primary conversation route is `POST /backend-api/f/conversation`. Current `hy` case 19 appends relative path segments `f/conversation`; the base client supplies the `/backend-api` prefix. The current `rgc0/plc0` export is to trace base configuration and request-context middleware, not to rediscover the already-confirmed host.
- Previously verified streaming contract remains applicable to the public release (11/11 DEX hashes identical): native direct worker uses SSE with reconnect disabled; `stream_handoff` resumes by POST to the supplied path plus `/resume`, carrying `conversation_id`, `model`, `offset`, `stream: true`, and `x-conduit-token`; at most three handoffs are supported. The present conduit analysis now explains that the `x-conduit-token` header value is sourced from the `conduit_uuid` claim extracted from the prepare result. Remote cancellation, authenticated WebSocket use in the main stream, and exact downstream request-context mapping remain separate open questions.
- This is a reconciliation of prior verified evidence, not a new inference from the `vav.j` SSE-compression host check. No change to DSH source/runtime/device/account/settings or live requests.


### 2026-12-17 — h1t caller narrows all four conversation header inputs

- Focused JADX run `50032462127`, job `154233482054`, completed SUCCESS. Artifact `17104628109`; ZIP SHA-256 `09bce20c6c7d03d0f4751326ca8041dff95156c4480007b914c1ea9a40b8871b`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `bbc1bbb46ed5daf830d1a49ac514edf36ff9210c3f702601d486864eab8a7d20`, fallback `79bf9b35878e9677ea28b4b226a405cf7b1499dbb34fe6917d474f8b7f4e49b7`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX xref already located the conversation-send constructor call in `h1t.invokeSuspend`; source now confirms it. `h1t` registers the active `eau/p9u` prepare state under a captured string in `lau`, awaits `w5y.E` to obtain the updated `fxu`, applies the attachment/custom-submission callback state, then constructs `f5n0` and wraps it in `dnd` with the conversation ID and parent-message ID. This is the UI/orchestration entry into the lower-level send pipeline.
- The four custom header values are now traced back one level: (1) `X-Sentinel-Payload` is the String passed at runtime to `f5n0.invoke(Object)`; its producer is still unknown. (2) `x-conduit-token` is `dau.b`, normally the `conduit_uuid` extracted by `lau` from the prepare result; if that extraction is null, `f5n0` falls back to the captured `h1t.X` String. (3) `oai-session-id` and `x-oai-convo-session-id` receive captured `h1t.Y` (stored as `f5n0.d`). (4) `x-oai-turn-trace-id` receives captured `h1t.u` (stored as `f5n0.c`). The `h1t.u` value is also used as the key/context for Conduit prepare bookkeeping and the callback objects `ay0/qq0`; exact semantic identity beyond those callsites is not assumed.
- `h1t` creates `dnd(j5n0, f5n0, qq0, fxu.conversationId, fxu.parentMessageId)`; the next target is `dnd` to trace the runtime String supplied to `f5n0.invoke` and therefore the source of `X-Sentinel-Payload`. Also inspect `v6p`, `w5y`, `u4t`, `ay0`, and `qq0` only if required by that call chain.
- The HTTP client/base/executor export `50031293439`, job `154229430156`, completed SUCCESS. Artifact `17103034958`; ZIP SHA-256 `f9e90b55bea4ec969f714e8ae5ad6e90351928acb328fdfcbb28374363542e35`, matching GitHub digest; ZIP integrity passed. Targets `rgc0`, `plc0`, `p5k1`, `c30`: `rgc0` and `plc0` auto exit 3 with output/fallback 0; `p5k1` and `c30` auto exit 0. `rgc0` is the configured Ktor HttpClient with installed plugins; `plc0` adapts `rjc0` to the client request executor; `p5k1` wraps that HttpClient plus app service/config dependencies. `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it is not itself proof of the ChatGPT account credential. The host remains the already verified `https://android.chat.openai.com` from the public-release audit.
- The new HTTP client/session config export run `50032925181` is queued (targets `qx9`, `wbr`, `k90`, `n90`, `xf8`, `c751`); the multi-target Conduit prepare export `50031967021` remains in progress (targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — conduit prepare token object and client-side validity window verified

- Conduit prepare JADX run `50031967021`, job `154231803443`, completed SUCCESS. Artifact `17105707269`; ZIP SHA-256 `403203a9e23e2b76fe9b6a1acce0423845eabc1bb11781915595f8eb06cc5bcb`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 10 source-index hashes independently verified. `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` auto exit 0; `h1t` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `bau` is the stored prepare-token record: `a` token string, `b` associated `fxu` request context, `c` attempt identifier, `d/e` time bounds. `eau` records a prepare attempt sequence/time and optional `bau`; `cau` records the extracted `conduit_uuid`, result metadata, original `bau`, and prepare outcome. `lau.d` extracts `conduit_uuid` from the JWT payload; `lau.m` performs consumption tracking and produces the `cau`; `lau.l` enforces context/reservation matching before completion.
- `lau.a` parses the prepare token payload's `iat` and `exp` claims and derives a bounded local validity window; the configured maximum is 60 seconds, with a 5-second safety margin in the time-bound calculation. It associates the token with the exact `fxu` context and a sequence/session attempt ID. The inspected method does not perform JWT signature verification; this is a statement about `lau.a` only, not a conclusion that no other component validates the token.
- Client-side prepare outcomes explicitly distinguish `fallback`, `context_mismatch`, `no_prepare`, `no_completion`, `reservation_unavailable`, `success_without_token`, `prepare_failed`, and `already_consumed`. These are internal prepare-state results, not HTTP status codes or account-entitlement outcomes. `s9u` telemetry names the operation `fast_conversation_prepare`, tracks `conversation_session_id`, model ID, whether a conduit token was returned, prepare count, request path `f`, and prepare/round-trip timing. This confirms Conduit Prepare is a short-lived per-conversation request-preparation mechanism, distinct from ChatGPT account OAuth refresh.
- The source confirms that the value passed as `x-conduit-token` is a `conduit_uuid` claim, with a fallback string if prepare does not yield one. The producer of `X-Sentinel-Payload` is still unknown; `dnd` is the next focused target because `h1t` passes the `f5n0` callback into that worker.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced X-Sentinel-Payload to the conversation integrity-token provider

- Focused DND JADX run `50033262928`, job `154236219533`, completed SUCCESS. Artifact `17105762531`; ZIP SHA-256 `97b3f9c2fd57a7aa3adcebb0e91be401e5bb3a06a203c4da00d67c601b05293d`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `e38fd78f3ef620130dd795862085af5d5ddfc36b61d5287c5760be04f6190c2a`, fallback `b981215dc515855d155bb9705b75666a86df61b85423720b55d0983765eed44f`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `dnd` is the coroutine worker created by `h1t`; it receives `f5n0` as a Function1 callback plus `qq0`, conversation ID, and parent-message ID. In the normal conversation-send branch it checks feature flag `kbv.s0`. When the flag is false, it signals `px91.IntegrityToken` through the state callback, calls `dgt.c(conversationId, parentMessageId)`, and converts the result into the String passed to `f5n0.invoke`. This is the previously unknown producer path for header parameter 1 / `X-Sentinel-Payload`.
- On integrity-token success (`e7p0` containing `uft`), `dnd` serializes a `p3b` containing the two strings returned by `uft.a()` and `uft.b()`, wrapped in `r3b`, using the `q3b` serializer. On provider failure (`z6p0`), it serializes an `l3b` error object instead. If `kbv.s0` is true, it passes null to `f5n0` without calling `dgt.c`. Thus `X-Sentinel-Payload` is a serialized client integrity result/error envelope, not the Conduit JWT or ChatGPT account access token. Exact JSON property names and newline semantics remain pending serializer export.
- The canonical active task already records `dgt` as the app's conversation integrity-token provider using Play Integrity Standard API with cached/refreshable tokens. This callsite now proves that provider is wired into the main `POST /backend-api/f/conversation` send path. No attestation bypass, identity substitution, or live integrity request was performed.
- Next focused serializer run `50033773358` targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, and `kbv`; this will map the exact payload schema and the controlling feature flag.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — HTTP requester diagnostics and session identity config mapped

- HTTP client/session config JADX run `50032925181`, job `154235045152`, completed SUCCESS. Artifact `17106450013`; ZIP SHA-256 `e5ccf8951082175a3dc83c6890b06aa7aafbe78498014c51acb3c26359030625`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `qx9` auto exit 3 with output/fallback 0; `wbr`, `k90`, `n90`, `xf8`, `c751` auto exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rgc0` is the configured Ktor HttpClient and plugin registry; `plc0` adapts `rjc0` request-builder state into `rgc0.c` execution; `p5k1` is the app request wrapper over that client. The already confirmed base remains `https://android.chat.openai.com/backend-api`; this export does not alter that conclusion.
- `qx9` common requester records structured request diagnostics: `server_request_id`, `http_status_code`, `api_error_code`, request path/method, queue duration, request duration, transport, and request outcome. On failures it walks wrapped causes to identify Ktor `ResponseException` and OpenAI `ApiServiceError`; it separately captures whether a DPoP header was present and whether Authorization used `DPoP`, `Bearer`, another scheme, or was absent. It also distinguishes cancellation, prefetch suppression, other result wrappers and HTTP/API errors. This supports separating authorization, API, network and streaming failures rather than treating every HTTP error as `invalid_grant`.
- `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it carries a `k90` identity/profile plus session metadata. `k90` wraps profile/account state and app identity; `n90.a` combines the identity prefix and session identifier with `__` only when its Boolean mode is enabled. These classes describe client session identity; they do not themselves expose the account access token or prove a successful authorization.
- The next auth-context export is run `50034136555` (targets `z9k0`, `qdx`, `ibk0`, `xkc0`, `wkc0`), focused on the `ConversationRequestId`/`ProjectRequestId` middleware consumers and their interaction with `MixedAuth`. The integrity-payload schema export `50033773358` (targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) remains in progress; the raw DEX xref update `50034287977` adds `h1t`, `dnd`, and `dgt.c` callsites and is in progress.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — integrity payload model and feature gate verified

- Integrity payload JADX run `50033773358`, job `154237990824`, completed SUCCESS. Artifact `17106955081`; ZIP SHA-256 `ff95f2545acd3e84e5c183395a13ca418c4021d6b99d4a14461b0551ca81aa92`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All six source-index hashes independently verified; every target (`uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) auto JADX exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Success payload structure: `uft` exposes two Strings through `a()` and `b()`; `p3b` stores those two optional Strings; `r3b` wraps `p3b`; the wrapper is serialized by `q3b`. Exact JSON property names are defined in serializer descriptor classes `n3b/m3b`, not yet exported, so they remain open rather than guessed.
- Failure payload structure: `l3b` wraps `j3b`, containing exception message and stack-trace text. The client truncates the stack-trace text to 1,000 characters before serialization. Thus the `X-Sentinel-Payload` value can be a serialized error envelope when the integrity-token provider fails, rather than an absent header. Exact error JSON property names are still pending descriptor export.
- Event enum `px91` has `IntegrityToken("integrity_token")` and `RequestSse("request_sse")`; the send worker emits the integrity-token event to its callback before calling the provider.
- The controlling `kbv.s0` feature flag is not a descriptive named flag in this APK: it is registered by opaque remote-config identifier `3594657685`. Source proves the branch behavior only: when `kbv.s0` is false, call `dgt.c(conversationId,parentMessageId)` and serialize its success/error result; when true, skip the provider call and pass null to the header builder. Do not invent a friendly flag name or assume its default value.
- Next serializer-descriptor export should target `n3b`, `m3b`, `k3b`, `g3b`, and `j3b` to resolve exact JSON keys. Auth-context export `50034136555` remains in progress; DEX xref `50034287977` remains in progress with h1t/dnd/dgt callsites.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or integrity requests.


### 2026-12-17 — raw DEX xrefs identify u4t as the conversation orchestration entry

- Raw DEX xref run `50034287977`, job `154239748637`, completed SUCCESS. Artifact `17106555772`; ZIP SHA-256 `f6ce7de02c9a2221a17c291007dbf2b86cd2966bec3dc3d7a2414d17e68ab61f`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It scanned all 11 DEX files.
- `h1t.<init>` has two callsites: its generated `create` copy and the real external constructor call in `u4t.H0` (classes.dex, offset 1362). `u4t.H0` has a long parameter list containing the strings later captured by `h1t`; this is the next high-level orchestration method to decompile to identify the origin/meaning of the session, turn-trace and conduit-fallback strings.
- `dnd.<init>` has 12 callsites across unrelated coroutine variants; the conversation-send construction is `h1t.invokeSuspend` (classes6.dex, offset 534). `dgt.c` has two callsites: the main conversation-send worker `dnd.invokeSuspend` (classes5.dex, offset 190) and a second integrity-token caller `agt.invokeSuspend` (classes5.dex, offset 24). The latter is a separate path and should be inspected only after the main send path is complete.
- The next focused JADX run `50035050022` targets `u4t`; it is in progress at checkout/setup. No live integrity request or DSH runtime change.


### 2026-12-17 — request-context validation middleware distinguished from wire serialization

- Auth/context JADX run `50034136555`, job `154239227973`, completed SUCCESS. Artifact `17105934800`; ZIP SHA-256 `9e37b8c51309d53b1870b3adc021824efd21bee626dbc1d0fca357b056095008`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All eight source-index hashes independently verified. `ibk0`, `wkc0` auto exit 0; `z9k0`, `qdx`, `xkc0` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `z9k0.b(rjc0, ibk0)` is a request-context/path consistency validator. It checks that a supplied conversation ID agrees with the typed `ConversationRequestId` and/or URL `conversation_id` path segment; for project requests it checks the typed `ProjectRequestId`, `Chatgpt-Project-ID` header, URL `project_id`, or `gizmo_id` path segment. It returns an allow/deny Boolean for the plugin. This confirms these typed attributes are used to validate request-target context; it does not establish that they become URL query parameters or headers on the wire.
- `qdx` implements `AuthenticatedValdiApiService`, a separate Valdi API bridge rather than the native conversation sender. It conditionally sets `MixedAuth` on certain Valdi POST requests, applies route-specific timeout and sensitive-route context, and for `/backend-api/widget_server_action` extracts a project/request ID from the request body and stores it in the typed `ConversationRequestId` context. Do not conflate this Valdi bridge with the native `vav.b` conversation request.
- `xkc0` defines request retry metadata: `RequestRetryPolicy`, `RequestRetryObserver`, and `RequestBodyReplayAllowed`. `wkc0` has `None`, `Standard`, and `NonIdempotentConservative` policies. The effective retry policy selected for the main conversation POST is still unverified; do not assume POST is retried.
- This resolves one earlier open point: `ConversationRequestId` and `ProjectRequestId` are definitely consumed for context/path consistency and Valdi bridging, but their exact downstream representation in the native `vav.b` request remains open. Next focus is `u4t.H0` (the sole real caller of `h1t`) and the native auth/client plugin path, not further repeated analysis of `z9k0`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — original APK submit-preparation callback and nested message DTO export verified

- Completed JADX run `50030236174`, job `154225818476`, SUCCESS. Artifact `17103567424` (`chatgpt-request-helpers-8320712b098bb1c1600473e90a1efedb81dc79c5`), ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matches GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both JADX outputs for `f5n0` were retained; auto JADX exited 3 with partial Java source and fallback exited 0. Both source-index hashes independently verified. Strict secret scan across both Java exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Completed nested message DTO run `50029966775`, job `154224891458`, SUCCESS. Artifact `17105275200` (`chatgpt-request-helpers-c33f85e07ef32626273216a7f64cc3418dbba728`), ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matches GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matches `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All nine source-index hashes verified. All nine targets exported successfully (JADX exit 0). Strict secret scan across source files found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0` branch 0 is a submit-preparation/orchestration callback, not the HTTP serializer itself. It takes a `j5n0` owner, two String identifiers, an `fxu` request, another String, `ay0`, and `qq0`; removes pending preparation state from a synchronized map; merges/derives a prepared request context; emits preparation telemetry; updates `fxu` via copy with a prepared state value; invokes a callback with the updated `fxu` and a Boolean; reads Android display density relative to stable density; adds the resulting density value to another `fxu` copy; constructs `rav` with that request and transport. The path catches ordinary exceptions and serialization/timeout errors into typed results, while cancellation is rethrown. Exact semantics of the two String IDs and the prepared state remain open pending `j5n0`/owner inspection. `f5n0` has a second synthetic lambda branch for layout/scroll work; do not confuse it with branch 0's conversation submit-preparation path.
- `zs4` is the serialized message DTO with ten properties. Confirmed fields/types/defaults from constructor: required `id: String`, required `author: ct4`, optional `user: xt4`, `content: yr4` defaults to an empty/sentinel `i46.INSTANCE`, optional `create_time: wgf0`, `status: ut4` defaults to `FinishedSuccessfully`, optional `end_turn: Boolean`, optional `channel: String`, optional `recipient: String`, and `metadata: rt4` defaults to an all-null/default instance. The earlier label `InProgress`/other status enum names were corrected: `ut4` values are `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; default is `FinishedSuccessfully`.
- `ct4` author DTO contains required `ht4` author enum plus optional String and optional `ft4` field. `xt4` is a one-String user DTO. `yr4` is a content interface with a polymorphic serializer (`xr4`), so its concrete content variants are not yet identified. `wgf0` is a seconds+nanos timestamp value type. `wwm0` wraps a MessageId String. `ixu` is an enum with `Next`, `Variant`, `Continue`; exact containing field/property still to be mapped. `rt4` is a large metadata DTO (many typed optional fields); exact JSON names/types require its serializer companion `qt4` and related serializers.
- Current follow-up JADX workflow run `50036583300`, job `154247661891`, was observed in progress after workflow commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; it targets `j5n0`, `ay0`, `qq0`, `qt4`, `ys4`, `wt4`, `tt4`, `gxu`, `ht4`, `ft4`, `wr4`. No artifact was available at the time of this record. An attempted exact target-list replacement expected a prior `vav/hy` list but the live workflow had already moved to `ix61`; no write was made by that failed attempt. Re-fetched the current file, confirmed its actual target list, then updated it with a new distinct concurrency group and the above focused targets.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Work remains static analysis of the verified original APK.


### 2026-12-17 — UUID helper inspected; do not equate UUID utility with session-ID provenance

- Successful JADX run `50036295541`, job `154246667922`, artifact `17107811318` (`chatgpt-request-helpers-1d5ece50350220b82bfbae0ba549ee1affb4be3e`). Artifact ZIP SHA-256 `5a0f5159840b3611c79d924f62bf32d7b95e1337db2d803873d890504378d5e7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Strict secret scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Class `ix61` is a general utility, not yet proven to be a ChatGPT conversation/session ID generator. Its method `g()` creates a random UUID v4 from 16 random bytes; `j(String)` parses a UUID; `h(String)` lowercases a string; other methods handle unrelated layout, byte conversion, logging-route checks, and utility operations. The run/workflow label mentioning session-ID generation is not evidence that `ix61.g()` supplies the conversation session ID. Caller xrefs for `ix61.g()` and `ix61.j()` are now a follow-up requirement before attributing any generated UUID to session/request identifiers.
- Raw DEX scan run `50036915780`, job `154248822374`, is active on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`; checkout, APK assembly/hash verification, Python 3.11 and pinned Androguard 4.1.3 setup passed; scanning all 11 DEX files for qav/rav/f5n0/j5n0 and transport/request-context callers is in progress. JADX run `50036583300`, job `154247661891`, is active on commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; checkout, APK verification, Java 17 and pinned JADX 1.5.7 setup passed; focused export of submit owner, message serializers, metadata serializer and related enums is in progress. No artifacts yet for either active run. A direct attempt to fetch logs before job completion returned GitHub `404 BlobNotFound`; job-step summaries remain available, so this is a log-access limitation, not evidence of job failure.
- Next DEX targets include the `f5n0` and `j5n0` constructors; add `ix61.g()` and `ix61.j()` caller scans on the next DEX pass. Next serializer pass should inspect `xr4/zr4` (polymorphic message content), `at4/bt4` (author serializer), and concrete content implementations after identifying them.


### 2026-12-17 — direct DEX caller chain for submit-preparation callback confirmed

- Raw DEX workflow run `50036915780`, job `154248822374`, completed SUCCESS on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`. Artifact `17107777687` (`chatgpt-dex-direct-callsite-44a25ef505209a6d339a6726cab9230ebaf5638b`), GitHub digest and downloaded ZIP SHA-256 both `012caf5c44d57e04ad402b54c21b65ab62be4476d055e15928c31fb4afeb5e4b`; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 11 DEX files scanned. Strict scan of the redacted evidence found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX callsite counts: `qav.<init>` 2; `rav.<init>` 6 (three overload families); `f5n0.<init>` 2; `j5n0.<init>` 1; `h1t.<init>` 2; `dnd` method `c` 12; `vav.b` 3; `vav.e` 2; `vav.h` 2; `vav.c` 1; request-context typed key field refs `wrr.j/k/f/i/m` respectively 36/12/96/39/8.
- The conversation-specific `f5n0` constructor callsite is `h1t.invokeSuspend` in classes6.dex, offset `0x1f8` (decimal 504), descriptor `f5n0(j5n0, String, String, fxu, String, ay0, qq0)`. The other `f5n0` constructor callsite is a separate Compose/layout callback in `v8n1.F`; do not conflate it with conversation submission.
- `f5n0.invoke` constructs the conversation `rav(fxu, vav, ...)` coroutine at classes6.dex offset `0x530` (decimal 1328). Its outer owner `j5n0` is constructed at the only `j5n0.<init>` callsite, `k5n0.invoke` in classes.dex offset `0xd0`, with dependencies `vav`, Android `Application`, `dgt`, `lau`, `bs60`, and `yk91`. This is now the next source-level branch to inspect: `h1t` input construction and `k5n0/j5n0` ownership/state.
- `qav.<init>` remains constructed in two places: the self-copy inside `qav.G` and the real conversation caller `rav.invokeSuspend` in classes6.dex offset `0x57c` (decimal 1404). This confirms the end-to-end caller chain `h1t -> f5n0 -> rav -> qav -> vav.b` from DEX references, while the corresponding Java sources separately confirm request preparation and final HTTP serialization.
- The DEX workflow's next run `50037361196` (run #17) adds `ix61.g()` and `ix61.j()` caller scans to verify whether the generic UUID helper participates in any session/request ID path; it was queued after run #16 because both use the same concurrency group. A separate JADX run `50036583300` (run #36) remains in progress on the `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4` target set. Follow-up helper runs are being queued for alternate send paths/content serializers and then `h1t/k5n0/v8n1/dnd` preparation ownership.
- Two tooling errors were handled without changing project source: the first helper workflow edit failed because the update call omitted the required current blob SHA; re-fetched the file and retried with the exact SHA successfully. An earlier attempt to fetch logs for an active GitHub job returned `404 BlobNotFound`; job-step summaries and final run status were available and the DEX run ultimately passed.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — ConversationCoordinator session/turn IDs traced to concrete fields and callsites

- Successful JADX run `50035050022`, job `154242374315`, artifact `17105328850` (`chatgpt-request-helpers-bbcbbae8b5d8d6d8abfbfc0e97fa5e7eb53c8a88`). ZIP SHA-256 `d1517ed806e210193d50eb8cf39ba238a0e3090815746a565f25d2d25b927213`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Auto JADX exit 3 with output; fallback exit 0. Strict secret scan of both source exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `u4t` is the official app's `ConversationCoordinator` implementation. Its constructor assigns final field `Z1 = ix61.g().toString()`; interface method `w()` returns `Z1`. Within this class, `Z1` is used as the conversation-level session ID, including an explicit analytics `session_id` property and calls into `lpd1.g`.
- The same coordinator has a separate turn ID state in field `a2`. Method `S()` (interface `c0t.S`) returns the current `a2`, creating a UUID with `ix61.g()` when absent and logging `ensureTurnId new_turn_session_id=`. Method `b0()` begins/rotates a turn ID, reusing a prepared turn ID when appropriate or generating a new UUID; logs distinguish `beginTurnId`, `rotated_turn_session_id`, and `reusing_prepared_turn_session_id`. These are different scopes: `Z1` is the conversation session ID, `a2` is the turn session ID. Do not call both simply "session ID" in the adapter contract.
- In `u4t.H0`, the conversation session ID `Z1` is passed as an explicit argument into the `h1t` submit callback. The method also prepares a turn identifier and writes `turn_trace_id` into analytics metadata. The exact mapping of `a2`/turn ID, the other three String values, and Sentinel/conduit values into `h1t -> f5n0 -> rav -> vav.b` arguments and final headers is still pending the active `h1t` source export. This confirms the origin of the conversation session ID but does not yet prove every HTTP header value.
- Raw DEX workflow run `50037361196`, job `154250343681`, completed SUCCESS. Artifact `17107961358`, GitHub digest and downloaded ZIP SHA-256 both `2cf2081f5c772cfec837b270fdad7258f16a5b0a66f763c9b4971cad2df82b3d`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX files scanned; strict scan found no JWT-like, Bearer credential, OpenAI-key-like or access/refresh-token assignment literals. `ix61.g()` has 600 callsites across the APK and `ix61.j(String)` has 10; this high count confirms `ix61` is a generic UUID utility, not a session-specific API. The source-level `u4t` references above identify the concrete conversation/turn-ID uses. `ix61.j` is used for parsing/validation in assorted UUID consumers; it is not itself the source of IDs.
- Current follow-up JADX runs `50036583300` (#36), `50037508146` (#37), and `50037672159` (#38) are still in progress at the export step. Run #36 targets `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4`; #37 targets alternate send paths and polymorphic content serializers; #38 targets `h1t/k5n0/v8n1/dnd/tyw/dau/eau/bau/cau/z9u`. No artifacts yet. These overlapping evidence-only runs do not change DSH source or the phone.
- The previous note that `ix61` was not yet proven to participate in session IDs is superseded by this source evidence; the generic UUID utility itself is not session-specific, but `u4t` uses it for both conversation and turn session IDs. Earlier history is retained unchanged.


### 2026-12-17 — j5n0 service role and message serializer enums clarified

- Completed JADX run #36 50036583300, job 154247661891, SUCCESS. Artifact 17106424762 (chatgpt-request-helpers-26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5), GitHub digest and downloaded ZIP SHA-256 both b41d44d06fe17ea43bff0c8f4fdc72a3444028e007be764943255ab1e8d8832f; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. j5n0/ay0/qq0 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- j5n0 is a ConversationCoordinator dependency/service, not the owner of the conversation session ID. It stores vav, Application, dgt, lau, bs60 and yk91 dependencies; its methods perform message lookup/retrieval operations through the conversation API. The actual conversation/session state owner is u4t (ConversationCoordinator), whose Z1/a2 fields were established above. DEX shows k5n0.invoke constructs j5n0 once; u4t receives it as a dependency. This corrects the earlier shorthand calling j5n0 the outer owner; retain the old wording only as history, not as the current interpretation.
- Message author enum ht4 values include user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card and unknown. ft4 is a nested optional author field containing an optional ht4 plus a Boolean; exact JSON property names still require its serializer companion. Message status ut4 values are InProgress, FinishedSuccessfully and FinishedPartialCompletion; default is FinishedSuccessfully. The ixu enum's JSON values are next, variant and continue (confirmed in gxu case 0); these are not the same as message status values.
- Serializer companions still need one level deeper: qt4.serializer() returns pt4 for rt4 metadata; ys4.serializer() returns xs4 for zs4 message; wt4 returns vt4 for xt4 user; tt4 returns ut4 for status. Author ct4 requires at4/bt4/kt4/et4 and polymorphic content yr4 requires xr4/zr4 plus concrete implementations. wr4 is a two-property DTO (List and sr4) not yet mapped to a semantic name. These serializer targets are in the next focused pass.
- Current follow-up JADX runs #37 50037508146 and #38 50037672159 remain in the export step with no artifacts. #37 targets alternate send paths and polymorphic content serializers; #38 targets h1t/k5n0/v8n1/dnd/tyw and preparation-state classes. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — alternate send entry points and polymorphic message-content discriminator decoded

- Completed JADX run #37 50037508146, job 154250829530, SUCCESS. Artifact 17108292130 (chatgpt-request-helpers-49d5e3dfda8f03f2ee5e2cae468b474c5326883f), GitHub digest and downloaded ZIP SHA-256 both bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. fav/jav/kav/at4 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Author DTO ct4 serializer at4 confirms JSON keys: required role (ht4 enum), optional name (String), optional metadata (ft4). ht4 role values: user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card, unknown. ft4 has an optional ht4 and Boolean; its JSON keys are still pending et4 serializer export.
- Message content yr4 is polymorphic. zr4 selects the concrete serializer using the JSON discriminator content_type: text -> m46; error -> t05; execution_output -> z05; code or tether_browsing_code -> im4; multimodal_text -> wg5; system_error -> i46; user_editable_context -> w66; model_editable_context -> bg5; thoughts -> s46; reasoning_recap -> zv5; developer_content -> px4; computer_output -> wp4; unrecognized/default -> s56. i46 is an empty system_error content singleton. Concrete payload property names/types remain to be exported.
- DEX callsite evidence confirms three distinct direct callers of vav.b: fav.invokeSuspend, jav.invokeSuspend and qav.invokeSuspend. qav is the already-established main conversation send path; fav/jav are additional callers whose business meaning remains unassigned. vav.e has two direct callers, kav.invokeSuspend and z9v.invokeSuspend. Do not assume these alternate paths are equivalent to normal message submission until their owner and payloads are mapped.
- The current follow-up JADX run #38 50037672159/job 154251397483 remains at the export step, targeting h1t/k5n0/v8n1/dnd/tyw and preparation-state classes; no artifact yet. Its purpose is to map the conversation/session, turn-trace, Sentinel and conduit strings passed into rav/vav.b.


### 2026-12-17 — nested message serializers and 239-field metadata inventory committed

- Completed JADX run #40 50039340845, job 154257133531, SUCCESS. Artifact 17108576543 (chatgpt-request-helpers-792ab5c3fa2a31a95205fea324e54604fbce78e2), GitHub digest and downloaded ZIP SHA-256 both 6d0de871797efde020eb6a5076c59964fe54589785e8664e9aa4ac3fca2e86e2; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. pt4 and xs4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- xs4 message serializer confirms the exact 10 JSON keys: id, author, user, content, createTime, status, endTurn, channel, recipient, metadata. id uses the MessageId wrapper; author uses ct4; user uses xt4; content uses polymorphic yr4; createTime uses timestamp p95; status uses ut4; metadata uses rt4. xt4 user serializer vt4 confirms required JSON key name. ut4 values/default are InProgress, FinishedSuccessfully (default), FinishedPartialCompletion. ct4 serializer at4 confirms role/name/metadata.
- pt4 is the rt4 metadata serializer with exactly 239 optional JSON properties. The complete ordered property-name inventory is now committed separately at docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md (commit 14149125a4021e5b50d762141182903eae0a4ae6). This is optional message metadata, not a second set of top-level fxu request fields; the default all-null rt4 is omitted by xs4. The inventory intentionally records names/optionality, not all nested runtime types. ft4's dt4 serializer and author enum fallback still await a focused pass.
- New follow-up evidence runs: #38 50037672159 succeeded, artifact 17108042541, and was analyzed to map h1t/f5n0; #39 50039327465 remains in export for 12 concrete content types; #41 50040021133 remains in export for Sentinel/conduit origin; DEX #18 50040044143 remains scanning u4t.Z0/dgt.c callsites; #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These runs all assemble and verify the same original APK hash before analysis.
- No DSH source/build/runtime or device/account/settings changes. Header mapping is now source-confirmed: vav.b's four string arguments flow to X-Sentinel-Payload, x-conduit-token, oai-session-id plus x-oai-convo-session-id, and x-oai-turn-trace-id respectively. Exact token value origins are being documented in the next entry from h1t/f5n0/dnd source.


### 2026-12-17 — HTTP header argument values traced through h1t/f5n0/lnb

- Completed JADX run #38 50037672159, job 154251397483, SUCCESS. Artifact 17108042541 (chatgpt-request-helpers-2e522422ba428dd8822572fc70f2dee6504d1a40), GitHub digest and downloaded ZIP SHA-256 both d85e6b9a29359b0d9b383b9f5ec81f77b319031358182d779e564065f81ea383; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 15 source-index hashes verified. h1t/k5n0/v8n1/dnd/tyw auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Source-level parameter mapping is now closed across vav.b -> lnb case 3 -> f5n0 -> rav -> qav:
  1. qav first string (from rav.s, the Function1 argument supplied by dnd) is written to HTTP header X-Sentinel-Payload. dnd passes a serialized result from j5n0.dgt.c(conversationId, parentMessageId) into f5n0; the call is tagged with px91.IntegrityToken telemetry. This is the app's integrity/sentinel payload path, not an OAuth access token.
  2. qav second string (rav.v, from dau.b) is written to x-conduit-token. f5n0 takes it from the prepared conversation state cau.a, falling back to the H0 str15 value when no tracked preparation exists. h1t stores pending eau/p9u preparation state in lau.l keyed by the H0 first string, then f5n0 consumes it and updates fxu.clientPrepareDispatch separately. Exact token internals still await s9u/lau/dgt serializers.
  3. qav third string (rav.t) is the H0 second String argument, which the callsite passes as u4t.Z1. This is the ConversationCoordinator's conversation-session UUID; vav.a writes it to both oai-session-id and x-oai-convo-session-id.
  4. qav fourth string (rav.u) is the H0 first String argument. H0 passes this through h1t and f5n0 to vav.a as x-oai-turn-trace-id. H0 is called from u4t.Z0; the exact upstream source of Z0's str4 is the remaining DEX #18 caller-trace task.
- Keep these identifiers distinct: u4t.Z1 = conversation session ID; u4t.a2 = turn-session ID maintained/rotated by ConversationCoordinator; H0's first String = x-oai-turn-trace-id header value. No source evidence equates the turn-session ID a2 with the turn-trace header value.
- f5n0 consumes the dnd-generated integrity payload and the prepared-state/conduit string, constructs rav, and passes the four strings to qav. qav calls vav.b; vav.b constructs lnb case 3, which writes Cache-Control no-cache, Connection keep-alive, X-Sentinel-Payload, x-conduit-token, both session headers, x-oai-turn-trace-id, and OAI-Echo-Logs (last ten internal echo entries). This exact header mapping supersedes earlier uncertainty about the four string arguments.
- Remaining verification runs: #39 50039327465 still exports concrete message content types; #41 50040021133 still exports dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes; DEX #18 50040044143 scans u4t.Z0 and dgt.c callers; #42 is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These are evidence-only jobs. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — concrete message content classes exported; turn-trace callsites confirmed

- Completed JADX run #39 50039327465, job 154257091151, SUCCESS. Artifact 17109401709 (chatgpt-request-helpers-e18763eeadca8a6fe21e2c3401d19bfec6289fa3), GitHub digest and downloaded ZIP SHA-256 both fe261e03436088d14fa4a89c339fa3e2d43cb6aa227a97f942eb73539571b05c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 12 source-index hashes verified. All 12 content classes exported with JADX exit 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Concrete yr4 content classes are now source-confirmed: m46(text) carries List<String> parts; im4(code/tether_browsing_code) carries two String properties; z05(execution_output) carries two Strings; wg5(multimodal_text) carries a list; w66(user_editable_context) carries three optional Strings; px4(developer_content) carries a list; s46(thoughts) carries a list; zv5(reasoning_recap) carries a String plus type; wp4(computer_output) carries required ffd0 and optional up4; t05(error) is a structured object; bg5(model_editable_context), i46(system_error), and s56(unknown/default) are singleton/sentinel variants. Exact JSON property names for each nontrivial variant are still pending their companion serializers (k46/gm4/y05/vg5/v66/etc.).
- DEX workflow run #18 50040044143, job 154259546291, completed SUCCESS. Artifact 17108982391, GitHub digest and downloaded ZIP SHA-256 both a57b206a2686747dc40ad02d61901c6a7b5b3a6f64bfe65fab4a11dfcfb255dd; ZIP integrity passed; original APK expected/actual SHA-256 matched 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; all 11 DEX files scanned. Strict scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX confirms u4t.Z0 has two callsites: u4t.Y0 (normal coordinator submit method) and w2t.invokeSuspend (a separate coroutine path). Z0's H0 call passes its argument str4 as the x-oai-turn-trace-id source; u4t.Z1 remains the conversation session ID. Next inspect w2t and trace the Y0 caller to determine how str4 is produced. dgt.c has four DEX callsites across dnd.invokeSuspend (the conversation submit path) and agt.invokeSuspend (another path); the two conversation-specific dnd callsites pass fxu.conversationId and fxu.parentMessageId to the integrity provider.
- Current evidence run #41 50040021133 remains exporting dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes. Run #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. Follow-up run #43 will export content serializer companions and w2t/agt to finish field and caller mapping.
- No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — nested author metadata and timestamp/message-ID wire encodings confirmed

- Completed JADX run #42 50040290701, job 154260401412, SUCCESS. Artifact 17108148776 (chatgpt-request-helpers-f7593778980cf98b1f1d128658739dc3c42346af), GitHub digest and downloaded ZIP SHA-256 both 013299d46cfd7b988698963670497bd3692953c0401f368ec4e6fcabf2c2e01c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. dt4 and st4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Nested author metadata ft4 JSON keys are realAuthor (optional ht4 enum) and isSystemInitiatedConversation (optional Boolean, default false). ct4 remains role/name/metadata. This completes the message author nested schema.
- Message timestamp p95 serializes wgf0 Instant as a numeric Unix timestamp in seconds (not an object with seconds/nanos). MessageId wrapper wwm0 is serialized as a primitive JSON string; uwm0's internal descriptor name value does not mean the wire form is an object.
- lt4 is the polymorphic content serializer wrapper for yr4, with JSON property content and default singleton i46. The inner content object uses its own content_type discriminator. st4 is a custom rt4 metadata serializer: it normalizes special object-valued parent_id/async_completion_id cases and handles elicitation_metadata.plugin_data separately before returning the metadata object. The full 239 optional metadata property names remain inventoried in docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md.
- kt4/jt4 implement special author-enum deserialization normalization for one enum ordinal. JADX reports an enum visitor error and labels Critic as a fake field, so do not infer which semantic role that ordinal maps to without a raw bytecode check; the visible role names are known, but that one normalization edge is not yet resolved.
- Follow-up runs: #41 50040021133 remains exporting Sentinel/conduit helpers; #43 50041315370 is exporting concrete content serializer companions plus w2t/agt; DEX #19 was just queued to trace u4t.Y0/w2t entrypoint callers. No DSH source/build/runtime or device/account/settings changes.


---

## 2026-12-17T12:57Z — verified integrity, Conduit and content-schema increment

| Area | Current evidence | Status / remaining gap |
|---|---|---|
| Play Integrity | `dgt` uses Play Integrity Standard API; main conversation submit passes conversation ID and parent-message ID into token generation; cache/refresh path mapped. | **Client integration confirmed.** `kk11` request DTO schema still unexported; backend enforcement per endpoint and legitimate DSH enrollment remain unproven. |
| Conduit prepare/handoff | `lau` parses JWT payload claims `conduit_uuid`, `iat`, `exp`; tracks context-bound token, prepare attempt, expiry and single-use consumption; completion/fallback selection is context/reservation guarded. | **Client lifecycle confirmed.** Exact `ldc1` network path, request/response DTO and token minting endpoint remain unknown. |
| Conversation/message content | `zs4` message envelope and all listed content serializer fields are now source-confirmed; `content_type` is the polymorphic discriminator. | **Static schema substantially mapped.** Remaining nested payload types, uncommon fields and stream event DTOs still need mapping. |
| Turn/session identity | Conversation session ID, turn-session ID and turn-trace header are distinct; `w2t` alternate coroutine calls `u4t.Z0`. | **Partial.** Need trace caller(s) of `u4t.Y0` and exact origin of the turn-trace String. |
| DSH adapter seam | Existing custom `llm-pi-ai` profiles support API-compatible OpenAI/Anthropic protocols; existing `appAuth` ChatGPT route is `openai-codex` SIWC. | **Not a consumer ChatGPT adapter.** A separate Host `LlmAdapter` and secure provider-specific grant store are still required; no source implementation started. |

Evidence: run #41 `50040021133` / artifact `17109975565`; run #43 `50041315370` / artifact `17109518387`; both validated against APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, with 15/15 and 25/25 source-index hashes respectively and zero sensitive-pattern hits in independent scans. The next targeted export is run `50058962564` (job `154324434103`), in progress at the time of this update.

### 2026-12-17T13:18Z — Host seam / credential storage evidence

- **Adapter API boundary — source-confirmed:** pinned upstream `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` historical SIWC adapter shows the `LlmAdapter` lifecycle (`providerInfo`, `listModels`, `resolveModel`, `prepareCall`, `stream`) and `llm.registerAdapter` registration. Use only as a Host extension-contract reference; SIWC remains excluded as an active ChatGPT route.
- **Credential persistence — blocker confirmed:** `appAuth` bridge documents the generic `credentials-local` grant record in `$DSH_HOME/.credentials.yaml`; the Android Keystore-backed `provider_key_<id>` vault stores only a recovery copy of custom API keys. Neither provides an approved secure persistence path for a ChatGPT consumer refresh token. Implement and test a provider-specific secure grant backend before login/token persistence.
- **DEX submit callsite — partial:** revalidated run #18 artifact #17108982391; `u4t.Y0` calls `u4t.Z0`, while `w2t.invokeSuspend` is a distinct second caller. Need run #44's `u4t` export for the Y0 body and argument mapping.

## 2026-12-17 — Run #44 validated; Conduit request boundary correction

- Run #44 `50058962564` / artifact `17120396721` was independently downloaded and checked. ZIP SHA-256 matches the GitHub digest; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files are present; all 18/18 source-index hashes match; redaction self-test passed and 44 text files were redacted.
- `u4t.Y0` auto decompilation is incomplete (JADX type-inference overflow); its DEX callers are `e3t.invokeSuspend`, `u4t.b` and `v2t.invokeSuspend`. Fallback output is pending in Run #45.
- **Correction:** `ldc1` is not a Conduit network service. It supplies `unp` monotonic time marks; `lau` uses these for elapsed-time calculations. Previous note describing `ldc1` as a possible network boundary is superseded.
- `lau.a(w9u,int,String)` parses the returned token's JWT payload (`iat`, `exp`) and constructs prepare state. `lau.e` reserves state; `lau.l` validates reservation/context and records outcomes; `s9u` records telemetry. This is state handling, not the token-minting request.
- DEX points to `vav.e` (callers `kav.invokeSuspend` and generated continuation `z9v.invokeSuspend`) and `mnw0.invokeSuspend` (calls `lau.a`, `lau.h`, `s9u.a`) as the leading Conduit prepare path. This remains a **candidate**, not a confirmed endpoint: URL, HTTP method, request DTO, response DTO and exact arguments remain open.
- Run #45 `50067663497` / job `154354549809` is still in focused fallback export after APK hash/DEX inventory/Java/JADX setup passed. No artifact yet. Active-job log retrieval returned Azure `BlobNotFound` 404; not a workflow failure. Run #45 includes redundant `j5n0/ay0/qq0` targets already covered by Run #36; use prior evidence for those classes.
- Next: verify Run #45 artifact; inspect fallback `u4t/e3t/v2t/f5n0/ik11`; then target `vav/mnw0/m1t/dxu/zom0` and relevant request/response types. No ChatGPT consumer adapter implementation or live account inference is complete.


## 2026-12-17 — Run #45: coordinator caller, integrity DTO and Conduit handoff

- Run #45 `50067663497` / artifact `17124087417` is validated: GitHub digest matches downloaded ZIP SHA-256 `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f`; ZIP integrity passed; original APK hash matched; 11 DEX; 8/8 source-index hashes; all eight fallback exports exited 0; independent secret-pattern scan had zero hits.
- **Normal submit caller confirmed:** `e3t` variant 0 receives the `cpm0` message and `u4t` ConversationCoordinator, then calls `u4t.Y0`. `u4t.b` delegates to `Y0`; `v2t` is the generated continuation. The restored `Y0` source processes the message/history and proceeds to `Z0`, then `H0/I0` request/stream setup.
- **Play Integrity DTO now confirmed:** serializer `ik11` for `kk11` has JSON keys `accountId`, `conversationId`, `deviceId`, `parentMessageId`. `dgt.a` serializes and base64-encodes this DTO and passes it to the Play Integrity Standard API provider `tyu0.a`; `dgt.c` handles cache validation/refresh. This confirms client-side request-hash inputs, not server enforcement or DSH acceptance.
- **Conduit handoff clarified:** `f5n0` consumes state from `lau.l`, validates/consumes the reservation, extracts the prepared Conduit token, updates the `fxu` request object and creates `rav` for `vav.b`. It does not mint the token. Keep Play Integrity `X-Sentinel-Payload` separate from `x-conduit-token`.
- **Still open:** `ldc1` is a monotonic clock provider, not a network client. The DEX candidate for prepare remains `vav.e` with `kav/z9v`; `mnw0` processes the result and calls `lau.a`. Do not claim a concrete endpoint until `vav.e` source confirms URL/method/body/response.
- Run #46 `50069310758` / job `154360303154` is active. Evidence workflow commit `a96803419b01811fef907dde24e44c894acca30b`; targets `vav/mnw0/zbt/m1t/dxu/zom0/pdd0/txu/b0x0/w9u`. Next: validate the artifact and map the Conduit prepare API plus `fxu/cpm0` serialization. No ChatGPT consumer adapter or live inference has been completed.
## 2026-12-17T14:10Z — Run #46 source findings; prepare endpoint still open

- **Host filter — source-confirmed:** `vav.j` matches HTTPS port 443, host `android.chat.openai.com`, and URL paths `/backend-api` or `/backend-anon`. This is a shared route filter, not proof of any individual endpoint.
- **Conversation request — source-confirmed:** `vav.b`/`zbt` send the `fxu` conversation request and conditionally attach `x-conduit-token`; the request serializer `dxu` contains `clientPrepareState`, `clientPrepareDispatch`, and `clientPrepareSource` metadata fields.
- **Prepare response handling — source-confirmed:** `mnw0` routes the returned string into `lau.a` and updates prepare state/reservation telemetry. This confirms downstream handling only.
- **Prepare endpoint — unresolved:** Run #46's `vav.e` is coroutine orchestration and callback dispatch, not the concrete URL/method/body contract. The exact prepare request caller and dispatch types are being exported in Run #47 `50073002686` / job `154373195880` (evidence commit `a243e698e68b6c74c3d50e32bc03bcf08f7cf834`).
- No inference, account login, quota test, DSH source change, APK build/install or device mutation occurred in this stage.



## Addendum — existing Android secure OAuth-grant vault found in pinned Host source (2026-12-17)

- Read-only audit of pinned Host source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` found a native AndroidKeyStore-backed grant vault that was not represented in the earlier “secure grant backend missing” summary.
- `SiwcStoreBridge.kt` (blob `f08ef37ae536e481248d8c3b302acd6a4afccf28`) uses a same-UID abstract local socket, per-launch random endpoint secret, HMAC-SHA256 challenge-response, bounded 64 KiB grant payloads, and native AES-256-GCM encryption with a key in AndroidKeyStore. Ciphertext is stored with `AtomicFile` under `context.noBackupFilesDir`; clear deletes both ciphertext and the key alias. The Node side (`store.mjs`, blob `c7275b74b5dd146395a90052a9cb24f0483c24bb`) validates the launch endpoint, removes the secret from its environment, and exposes load/save/clear with bounded data and acknowledgement-loss readback.
- `RuntimeController.kt` (blob `1df1a0e50f1bf790111946ab5aaaea51893f98a5`) starts this bridge only when the normal-mode `appAuth` overlay and SIWC guest files are successfully written; it publishes the endpoint only for that engine launch and closes the bridge on process exit/start failure. `AppAuthGuest.kt` (blob `9fc751c2068f87368b491e066847eaf99a43df8c`) confirms the SIWC modules are optional and separately installed.
- **Correction / precise status:** DSH does have an AndroidKeyStore-backed secure OAuth-grant storage implementation, but it is hard-coded to one SIWC grant (`openai-siwc.grant`, alias `dsh-app.openai-siwc.v1`, endpoint namespace `dsh-app.siwc.*`) and is mounted only with the SIWC route. It is not currently a generic ChatGPT consumer grant store and must not silently activate SIWC OAuth as the inference route.
- **Promising reuse candidate:** extract/generalize the native vault and socket protocol into a provider-scoped grant store (atomic per-provider records, independent namespaces, explicit logout/rotation, bounded payload, lifecycle/readback tests), then let the separate ChatGPT consumer adapter use that store. This is a design option, not implemented or tested for the target route. Do not write a ChatGPT refresh token into the plaintext `$DSH_HOME/.credentials.yaml` generic grant store.
- No DSH source/runtime changes or live account operations were made during this audit.


### Scope clarification — pinned Host source vs DSH patch workspace

The AndroidKeyStore SIWC vault findings above are from the pinned upstream Host source commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442 in ccch1mneyyy/dsh-go. The active webmany1985-a11y/qwen repository is a DSH patch/workflow workspace and its current tree does not contain those base app source paths. Therefore this is confirmed in the pinned upstream source reference, not yet independently verified in a built APK from the current qwen branch. Reuse requires checking the exact base revision used by the target DSH build and adapting the patch workflow; do not assume the vault is present in every installed/current build.


## 2026-12-17 — Run #47 caller/dispatch export validated; Run #48 callback implementation export active

- Run #37 `50037508146` / job `154250829530` was independently re-downloaded and validated: artifact `17108292130`, GitHub digest and ZIP SHA-256 `bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 13/13 source-index hashes matched; independent sensitive-pattern scan found 0 JWT/Bearer/OpenAI-key/access-refresh-token assignment matches. Existing `kav` source was already in this artifact; no need to repeat its export.
- Run #47 `50073002686` / job `154373195880` SUCCESS; artifact `17127080620`, GitHub digest and downloaded ZIP SHA-256 `0736467c2888f50005b081a70785667ff1c5769d118ee5263b2304c6cede72a2`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 10/10 source-index hashes matched; all 10 fallback JADX exports exited 0; redaction self-test 6/6 passed; 24 text files redacted; independent sensitive-pattern scan 0 hits.
- `kav` fallback source confirms it is a Function5 coroutine wrapper around `vav.e`; it forwards an external Function1 callback and does not contain an HTTP endpoint.
- `xzb` is an internal coroutine channel, not the HTTP client. `kvu` is a serialized internal data object with a boolean, two strings, `b821`, and `j5u`; `vav.e` sends it through the channel, then invokes Function1 to obtain `lic` and calls `lic.B`. This identifies the next concrete missing layer: the callback/function implementation and `lic` type.
- `t651` is a configuration/context object. Its constructor carries `com.openai.chatgpt`, app version `1.2026.342`, Build.DEVICE and the string `android.chat.openai.com/ces/v1`. This is not proven to be the Conduit prepare endpoint; do not infer URL/method from it.
- `kow0.M` builds `mnw0`, which creates the `zbt` conversation-send lambda and uses `vav.b`; this is the normal conversation send path, not proof of the prepare endpoint. `fau` pairs `w9u`/`q9u`; `rau` contains a returned string used in downstream token/state handling.
- The first active-job log retrieval for Run #47 returned HTTP 404 Azure BlobNotFound; after the job completed, the same log endpoint became available and confirmed all fallback exports, redaction self-test and artifact upload succeeded. Record the transient failure; do not repeat it.
- Run #48 workflow added to `telefon-kanal`: commit `1b789e35fbd542e022235ac0352b18093487a365`; run `50074626077`, job `154378889918`, in progress at fallback export. Targets: `mav`, `lic`, `kpz0`, `b821`, `mk1`, `fwu`, `gcr`.
- Next: validate Run #48 artifact and inspect `mav`/`lic` callback implementation. The Conduit URL, HTTP method, request body and response DTO remain unresolved. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — New HTTP-dispatch branch identified; Run #49 queued

- Re-read Run #46 vav source around static method d: it constructs u9v and v9v, then dispatches them through p5k1.l. Unlike vav.e (coroutine/channel/callback orchestration), this is a direct HTTP-client execution branch candidate. The endpoint and purpose are not yet established; this is a hypothesis requiring u9v/v9v/p5k1 source inspection.
- Added read-only evidence workflow in telefon-kanal: .github/workflows/chatgpt-apk-conduit-http-dispatch-audit.yml; workflow commit 271eeb1c52ab00d73ac9cf2b0dcf8aa7dfda016b; Run #49 50075331488 is queued. Targets: u9v, v9v, p5k1, plc0, lnb, c20, xsu, n9a, uav.
- Run #48 50074626077 / job 154378889918 remains in fallback export for mav/lic/kpz0/b821/mk1/fwu/gcr. Run #49 is separate and read-only; no DSH source/build/runtime or device/account/settings changes.
- Next: validate Run #48 when complete; inspect mav/lic for the vav.e callback path. Then validate Run #49 and inspect u9v/v9v for the direct HTTP request path. Keep both endpoint hypotheses open until concrete URL, method, body and response types are proven.


## 2026-12-17 — Run #48 callback implementation validated

- Run #48 50074626077 / job 154378889918 SUCCESS; artifact 17126831747; GitHub digest and downloaded ZIP SHA-256 `5604d98d04dfb38562f6d66b7ff5f0aa451239725e4044188d193766f8e4ca7b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 7/7 source-index hashes matched; all 7 fallback JADX exports exited 0; redaction self-test 6/6 passed; 18 text files redacted; independent sensitive-pattern scan 0 hits.
- `lic` is a stream/control interface (Throwable/cancel/error state, `czb`, suspend `g(int, ...)`, boolean state), not an HTTP endpoint. `pdd0.B(lic, b0x0, continuation)` delegates to `u9g0.e` with a `com.openai.feature.conversations.impl.conversation.stream.a` consumer; this is stream consumption, not the Conduit URL.
- `mav` is a coroutine wrapper that constructs `lav` and calls `vav.c`; it does not expose a URL/method/body. `kav` remains a wrapper around `vav.e`, and `vav.e` sends `kvu` to the internal `xzb` channel before calling the external callback. This callback branch is orchestration/stream handling, not yet the HTTP prepare request.
- Run #49 50075331488 / job 154381368606 remains in fallback export for `u9v`, `v9v`, `p5k1`, `plc0`, `lnb`, `c20`, `xsu`, `n9a`, `uav`. This is the more direct HTTP-client candidate because `vav.d` constructs `u9v`/`v9v` and calls `p5k1.l`; still only a hypothesis pending source.
- Next: validate Run #49 artifact and trace its concrete URL/method/body/response. No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #49 slow; isolated request-builder fallback Run #50 queued

- Run #49 50075331488 / job 154381368606 remains in fallback JADX step 6 with no artifact. A single attempt to fetch its active job log returned HTTP 404 Azure BlobNotFound at 2026-12-17T14:29:51.2745486Z. As with Run #47, this is log availability, not workflow failure. Do not retry the active log endpoint; poll job/artifact.
- To avoid waiting on unrelated large helper classes, created a smaller read-only isolation workflow targeting only u9v and v9v: workflow commit daa394c3bad417e46d2b81dfb7f27f0e5c417a6f; Run #50 50076524657 / job 154385575442 queued. This is a reduced-scope fallback, not a replacement for the broader Run #49 evidence.
- No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.
- Next: collect Run #50 request-builder sources first if it finishes earlier; continue Run #49 independently and validate whichever artifacts arrive. Do not claim a Conduit endpoint until source proves URL, method, body and response.


## 2026-12-17 — Run #49 conversation-create branch excluded; Run #51 stream trace active

- Run #49 50075331488 / job 154381368606 SUCCESS; artifact 17127806606; GitHub digest and downloaded ZIP SHA-256 `7c6c2ea680d614d1d89d647dc3c09fcaa014e87ea22ce052ac5438a4de26cd52`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 9/9 source-index hashes matched; all 9 fallback JADX exports exited 0; redaction self-test 6/6 passed; 22 text files redacted; independent secret-pattern scan 0 hits.
- `u9v` constructs a Ktor request whose relative route is `conversations`; it adds `Chatgpt-Project-ID` and `Chatgpt-Conv-Owner-ID` headers. `v9v` executes the request through the `qx9`/`p5k1` Ktor client wrapper and records timing/response details. This is conversation creation, not the Conduit token mint/prepare endpoint; the host/base path is not proven by this export.
- `uav` is a continuation that calls `vav.m`; `vav.m` delegates to `vav.g` and handles the `persisted_final_available` error. `xsu` is an internal stream loop. No Conduit token-minting route was found in these classes.
- Run #50 50076524657 / job 154385575442 SUCCESS; artifact 17127571162; downloaded ZIP SHA-256 `3af5ce533b073f86525e9cc732aec571ef796f924c70649e3c6e97bf869b6a76`; ZIP integrity passed; original APK hash matched; 2/2 source-index hashes matched; both fallback exports exited 0; independent secret-pattern scan 0 hits. It duplicates Run #49's u9v/v9v sources and adds no new findings; no repeated analysis needed.
- Re-downloaded prior Run #44 artifact 17120396721: ZIP digest `b4a8710ad66cc58724772d12c9ad6b78b269645f57f8b656da6f8a51de383a0a` verified; 18/18 source hashes, APK hash and ZIP integrity matched; independent sensitive-pattern scan 0 hits. Three auto JADX classes had exit 3 as already recorded; Run #45 fallback restored u4t and f5n0 successfully.
- Re-downloaded prior Run #45 artifact 17124087417: ZIP digest `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f` verified; 8/8 source hashes, APK hash and ZIP integrity matched; all 8 fallback exports exited 0; independent sensitive-pattern scan 0 hits.
- Run #51 stream preparation trace workflow commit `e270dbca8c7ea4f6bcb60adc11f294227aa43d99`; run `50077448660`, job `154388805889`, in progress at private evidence checkout. Targets: `lav`, `q9v`, `z7f`, `ta1`, `u93`, `qau`, `jvu`, `mod1`, `w031`. This traces vav.c's stream/callback path and response serializers, the next candidate for the token-bearing response.
- Run #49 active-log fetch had returned HTTP 404 Azure BlobNotFound at 14:29:51.2745486Z while running; after completion, log retrieval succeeded and confirmed all 9 exports, redaction self-test and artifact upload. No need to retry.
- Current open items: identify where the initial/rotated Conduit token is minted or emitted; confirm the exact request URL, method, body, response DTO/event and token rotation semantics. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #51 slow; smaller stream-callback isolation Run #52 queued

- Run #51 50077448660 / job 154388805889 has completed APK assembly/hash verification, DEX inventory, Java 17 and JADX 1.5.7 setup, but remains in fallback decompilation step 6 with no artifact yet. No failure conclusion; continue polling.
- Added reduced-scope read-only workflow to isolate the highest-value stream callback and token response classes: commit `09a2f392f6f6044c607a76e34bcbb7e8d0c9c268`; Run #52 `50077987974` queued. Targets: `lav`, `q9v`, `mod1`, `qau`. This is a focused alternative while Run #51 continues, not a replacement.
- Next: validate whichever artifact completes first; inspect `lav/q9v` callback path and `mod1/qau` response schema. Determine whether the token is returned as a stream event or minted by a separate request. Exact endpoint URL/method/body remains unresolved.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #53 token-response DTO isolation queued

- Run #51 `50077448660` / job `154388805889` and Run #52 `50077987974` / job `154390711585` both remain in fallback decompilation step 6 after APK/JADX setup; neither has uploaded an artifact yet. No failure conclusion; keep polling.
- Added a smaller DTO-only read-only workflow to bypass potentially large stream classes and identify the response field name: commit `2c4e500d3f16bdeec28e78bd3847a15661b534c4`; Run #53 `50078552519` queued; targets `mod1` and `qau` (the response wrapper and serializer for the one-string `rau` value handled by mnw0).
- This is a focused isolation while Runs #51/#52 continue. It is intended to determine whether the returned string is explicitly named as a Conduit token in the response schema; it does not by itself prove a separate prepare endpoint.
- Next: validate Run #53 artifact first if it finishes earlier; inspect serializer descriptors. Continue Runs #51/#52 and inspect lav/q9v for the callback path. Keep token issuance/rotation semantics unresolved until source confirms them.


## 2026-12-17 — Stream retry/callback path mapped; factory callers queued for export

- Run #51 `50077448660` / job `154388805889` SUCCESS; artifact `17126979199`, digest/ZIP SHA-256 `e955a39ae6bbe5461550f0f8e71498737dd98db24f980ba6ea514a8a9206f38d`; ZIP integrity, APK SHA-256, 9/9 source-index hashes and all 9 fallback exports verified; redaction self-test 6/6; 22 text files redacted; independent secret-pattern scan 0 hits.
- Run #52 `50077987974` / job `154390711585` SUCCESS; artifact `17127464941`, digest/ZIP SHA-256 `1f2b7723e0825dc979f0b6c23650d59de4046b468036619557f552739d37c22c`; ZIP integrity, APK SHA-256, 4/4 source-index hashes and all 4 fallback exports verified; redaction self-test 6/6; 12 text files redacted; independent secret-pattern scan 0 hits. It duplicates Run #51's lav/q9v/mod1/qau sources; no second analysis required.
- `lav` creates `kav` and invokes an externally supplied Function5 callback. `q9v` is retry orchestration: increments attempt count, invokes `l0u` and `lav`, and on exceptions sends a `kyu` retry/error event through the internal `xzb` channel. Neither is the HTTP request itself.
- `mod1` is a generic success wrapper containing an Object; `qau.serializer()` returns `pau`, so the actual serialized field names for `rau` are not in qau. `jvu.serializer()` returns `ivu`, so the kvu field names are likewise not in jvu. Run #53 isolated mod1/qau but did not expose the serializer descriptor.
- DEX callgraph from Run #44 resolves the two callers of `vav.h`: `b3t.invokeSuspend` and `l9c.invoke`. These are the next factory callers to inspect because vav.h accepts the Function5 callback that lav invokes. Run #55 targets these classes.
- Run #53 `50078552519` / job `154392704714` SUCCESS; artifact `17127584538`, digest/ZIP SHA-256 `fcfe75f572299530846e8772060482eacb0a5ba1bd51c8bbad42e1786a3fb926`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits. It confirmed mod1 is generic and qau is only the serializer provider.
- Run #54 serializer isolation commit `ec76fc761aeb4167177d809f35114b9b8c60b41f`; run `50078847105`, job `154393752149`, in progress at fallback export; targets `pau` and `ivu` to expose actual serialized field names.
- Run #55 callback factory audit commit `3686499348d11c263ce25078d2f1369fca5ba54c`; run `50079177664` queued; targets `b3t` and `l9c` to identify the Function5 callback implementations supplied to vav.h.
- Current conclusion: no confirmed Conduit token mint endpoint yet. vav.d is conversation creation (`conversations`); vav.b/zbt is conversation send with optional x-conduit-token; vav.c/e/lav/q9v are stream/callback/retry orchestration. The exact Function5 callback and token response serializer remain open.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Token response schema confirmed; stream-resume path distinguished

- Run #54 `50078847105` / job `154393752149` SUCCESS; artifact `17127929501`, GitHub digest/ZIP SHA-256 `9a5063677ffefcd14b312e1b9fd1c03a161ef3f7e2d747f8968221990edf1f84`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- `pau` serializer definitively maps the `rau` string to JSON property `conduitToken`. `mnw0` extracts `rau.a` from the successful result wrapper and passes it to `lau.a`; `zbt` attaches the stored value as `x-conduit-token` on the next conversation send. This strongly supports a response-token rotation flow; the exact route/method still needs confirmation.
- `ivu` serializer definitively maps `kvu` to fields `isResume`, `modelSlug`, `requestId`, `resumeTransport`, and `networkTimings`; `resumeTransport` uses the `b821` enum values WebSocket/Sse. Therefore the earlier vav.e/kvu branch is stream-resume metadata, not a Conduit prepare request body. `jvu`/`qau` are only serializer providers; `ivu`/`pau` contain the actual descriptors.
- Run #55 `50079177664` / job `154394919816` SUCCESS; artifact `17129335757`, GitHub digest/ZIP SHA-256 `ca918f4685e43139a5d6d787610106044ccacddd1f52d39615feb77f7cd58aea`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- Run #55 shows `b3t` constructs `gav` and calls `vav.h`; `l9c` variant 4 constructs `fav` and calls `vav.h`. These are the two callback factories supplying the Function5 callback. Run #57 exports `gav`/`fav` plus their helper closures.
- Run #56 HTTP method/route audit commit `7705fef6bea03b03c17805da130b3826e932522e`; run `50079711174`, job `154396805086`, in progress at fallback export. Targets `wrr`, `sf9`, `vjc0`, `aq91`, `rjc0`; intended to prove method and route builder for vav.b's `f` request.
- Run #57 callback implementation audit commit `29976328cf36777592c7ef47f03c43ecf22bf2e4`; run `50079919024`, job `154397550605`, in progress/checkout. Targets `gav`, `fav`, `e510`, `whu`, `hos`.
- Strong working model (not yet final): the conversation-send response contains `conduitToken`, which is stored and reused in the next request's `x-conduit-token` header. No separate token-mint endpoint is currently evidenced. Need confirm vav.b's HTTP method, full base URL/path, request/response semantics, and how the first response issues the token.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Conversation prepare route path decoded; scheme/method still under verification

- Run #56 `50079711174` / job `154396805086` SUCCESS; artifact `17128283640`, GitHub digest/ZIP SHA-256 `d1655b4f71c329d97a428aab4e7b30091f6bfbbf275f1dba1aa1e528231027e2`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 10 text files redacted; independent secret-pattern scan 0 hits.
- `wrr.f` is the `MixedAuth` request feature flag, not an HTTP method. `rjc0.b` is a `zic0` method field; `vav.b` sets it to `zic0.c`. Method value remains pending Run #59.
- `zbt` calls `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends the `f` path segment; because mask `7` omits the optional scheme override, it leaves the existing request-builder scheme unchanged. `sf9.g` appends path segments `conversation` and `prepare`. Confirmed relative route: `/f/conversation/prepare`.
- The full base prefix/host is not yet fixed by this callsite. `vav.j` checks requests for host `android.chat.openai.com`, port 443, and base path `/backend-api` or `/backend-anon`; this establishes the accepted base prefixes but not which one the active client selects. Do not yet write a definitive `wss://` URL or assume a WebSocket handshake.
- Run #57 `50079919024` / job `154397550605` SUCCESS; artifact `17129020971`, GitHub digest/ZIP SHA-256 `9c742115b3243fcfdddb35886b590e51b8614b5ea852ab7ea4311b640ff0b41d`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- Run #57 shows `fav` invokes `vav.b` (the send/prepare route with the `x-conduit-token` header), while `gav` invokes `vav.f` (the separate resume path). This aligns `kvu`'s `isResume`/`resumeTransport` metadata with stream resume, not token issuance.
- Run #58 WebSocket scheme/base URL audit commit `7c8ce4a192a96ffc0c5d9f3236b013bb44f60ed4`; run `50080685882`, job `154400301514`, in progress at fallback export. Targets `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`.
- Run #59 request method enum audit commit `dddc5b8ca185743cd7eb18e236c597430c93c565`; run `50081004557`, job `154401431633`, in progress at checkout. Target `zic0` to decode `zic0.c`.
- Current strongest model: request path `/f/conversation/prepare`; request builder sets `x-conduit-token` from stored state; successful response carries JSON field `conduitToken`, which `mnw0` stores for the next send. The path is confirmed, but scheme, HTTP method/upgrade semantics, selected base prefix and exact response event framing remain pending.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — POST method confirmed for conversation prepare route

- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits.
- `zic0` is the HTTP method value class; static field `zic0.c` is explicitly `POST`. `vav.b` assigns `rjc0.b = zic0.c`, confirming POST for the `vav.b` request.
- `zbt` invokes `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends `f`; `sf9.g` appends `conversation` then `prepare`. Combined with `zic0.c=POST`, the source-confirmed request is **POST `/f/conversation/prepare`**. The body is the `fxu` conversation request; the optional `x-conduit-token` header is attached by `zbt`.
- The response path yields `rau` whose serializer field is `conduitToken`; `mnw0` extracts it from the successful result and stores it in `lau`, and `f5n0` retrieves that stored value for the next send. This is a source-confirmed token return/store/reuse cycle. No separate token-mint endpoint is evidenced.
- `vjc0.b` call mask 7 leaves the request-builder scheme unchanged; `wrr.f` is MixedAuth, not a method. Therefore scheme and selected base prefix still require Run #58. `vav.j` checks `android.chat.openai.com:443` with base prefixes `/backend-api` or `/backend-anon`; do not claim a definitive full URL until the base client is inspected.
- Run #58 `50080685882` / job `154400301514` remains in fallback export for `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`; it should resolve scheme/base URL selection.
- Validation note: one local optional secret-regex scan command had a Python quoting SyntaxError; it was rerun with simpler patterns. ZIP integrity, APK hash, source-index hash and the corrected JWT/Bearer/OpenAI-key scan all passed (0 matches). No source-analysis result was affected.
- Current protocol model: POST `/f/conversation/prepare` (full base URL pending), `fxu` body, optional `x-conduit-token` header; streamed/structured response contains `conduitToken`; persist per conversation and send it on the next request. Exact base URL scheme/prefix and first-request/no-token behavior remain to be verified.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — HTTPS POST confirmed; WebSocket interpretation rejected

- Run #58 `50080685882` / job `154400301514` SUCCESS; artifact `17127749883`, GitHub digest/ZIP SHA-256 `02d204bbe3ff3a6109aa69a78bdcf1d393154bc60ea6cc17e16aa2eaa3af690c`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- `ywd1` explicitly maps `http`→80, `https`→443, `ws`→80, `wss`→443. `vav.j` compares the request scheme with `ywd1.d` (HTTPS), requires port 443 and host `android.chat.openai.com`, and accepts base paths `/backend-api` or `/backend-anon`.
- This rejects the earlier WebSocket interpretation for the prepare call: `vjc0.b` is invoked with mask 7, so it leaves the existing scheme unchanged; `vav.j`'s matching scheme is HTTPS. Combined with `zic0.c=POST`, the supported protocol is HTTPS POST, not a WebSocket handshake. The stream response is consumed by the Ktor HTTP client path.
- `wwd1` is the Ktor URL builder and defaults to `http://localhost` when unconfigured; `rgc0` is the Ktor client wrapper. These files do not themselves hardcode the final service base URL. The exact selected base prefix remains pending the DefaultRequest/client configuration audit in Run #60.
- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits. `zic0.c` is explicitly `POST`.
- Confirmed route/method at this stage: HTTPS POST `/f/conversation/prepare`, host filter `android.chat.openai.com:443`, base prefix accepted as `/backend-api` or `/backend-anon`. The authenticated consumer route is expected to use `/backend-api`, but the actual selected prefix has not yet been confirmed from the client default URL config.
- Run #60 default client base URL audit `a1933f3acf9ddb77fa20447d45048aa0a7312617`; run `50081785211`, job `154404217355`, in progress at private evidence checkout. Targets `xgc0`, `yjc0`, `qkc0`, `flc0`, `kjc0`, `cke1` to identify the base URL and prefix selection.
- Correction: earlier partial wording described the route as WebSocket. That was premature; source now supports HTTPS POST with streamed response. Keep SSE/stream framing distinct from WebSocket resume metadata (`kvu.resumeTransport`).
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17T15:11Z — cancellation boundary and Conduit preparation distinction

- Run #23 `49892544896` / job `153757087883`, artifact `17046997135`, ZIP SHA-256 `e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8`: ZIP/APK identity, 11-DEX inventory, 46/46 source-index hashes and independent strict secret scan passed.
- `u4t.I0` cancels/replaces the prior local `ConversationCoordinator/streamConversation` coroutine job by invoking `j(null)` before assigning the new stream job. Other coordinator lifecycle methods cancel current stream/steer jobs when stopping or replacing work. This confirms client-side job cancellation, not a separate remote cancellation endpoint.
- `ConversationStreamingService` schedules a 20-minute keepalive/failsafe in `onStartCommand`, removes it in `onDestroy`, and is stopped by the coordinator after stream completion. This is Android background lifecycle management, not server-side cancellation.
- No explicit remote cancel route was identified in the inspected `u4t`, `k1t` and service exports. **Still open:** trace cancellation through `h1t` → `pdd0.B` / `lic` → Ktor request/task to establish whether coroutine cancellation closes the in-flight HTTP/SSE request and whether any separate remote cancel API exists.
- Clarification: `POST /f/conversation/prepare` with `fxu` and the `conduitToken` response is a short-lived per-conversation preparation/token-reservation flow (`fast_conversation_prepare`), not account OAuth refresh and not the main `POST /backend-api/f/conversation` message-generation route. Do not merge these contracts in the adapter.
- Run #60 `50081785211` / job `154404217355`, artifact `17129077260`, ZIP SHA-256 `b1bbe65bcd172fe17e573307e7d2b26307399f32843c9ed2aec0320260d2ce4f`: APK identity, ZIP, 6/6 source hashes, redaction and strict secret scan passed. Targets were tracing registry/span classes plus a Ktor URL value class; no DefaultRequest config was found. The audit is complete but non-decisive; do not repeat the same targets. The native host and `/backend-api` prefix remain supported by the separate OAIAuthenticationController/base-client evidence.
- Full append-only checkpoint: `docs/session-log/2026-12-17-chatgpt-continuation-151114Z.md`. No DSH source/runtime/device/account/settings changes or live ChatGPT requests.


## 2026-12-17T15:23Z — SSE parser and local cancellation propagation

- Run #61 `50085819548` / job `154418455987` FAILURE is isolated to the evidence workflow: `f0t` is marked DONT_GENERATE; the script then ran `find` on a nonexistent output directory under `set -euo pipefail` and exited before `z7f/k1t` and source-index creation. Artifact `17130904299` still uploaded. APK hash and ZIP integrity passed; redaction 6/6 and independent strict secret scan passed; three source hashes were independently verified. Do not treat this as an APK or DSH failure.
- `pdd0.B(lic,...)` delegates to `u9g0.e`; `u9g0.g`'s bytecode-oriented decompilation shows a line-based SSE loop: it reads until `lic.h()`, captures `event:`, parses `data:`, recognizes `data: [DONE]`, decodes ordinary JSON and delta-encoded payloads, then checks `lic.c()` for terminal error at EOF. The method is only partially decompiled because JADX RegionMakerVisitor hit StackOverflowError; do not treat the pseudo-control-flow as a clean source reconstruction.
- Run #49 `plc0` executes the HTTP request via `rgc0.c` in a coroutine and rethrows cancellation. Completion cleanup cancels the coroutine Job, obtains the stream/control object from `ikc0.b()`, then invokes `jcr.l(lic)`; callgraph shows `jcr.l` invokes `lic.b(Throwable)`. Exact cleanup helper and Ktor wrapper are pending Run #62.
- This supports local coroutine/request/stream cancellation and SSE completion handling. It does **not** prove a separate server-side cancellation endpoint or that the remote server stops processing after local abort.
- Run #62 `50087018628` / job `154423233413` is exporting `jcr`, `ikc0`, `czb`, `tgc0`, `rgc0`; Run #63 `50087457395` is queued for remaining `z7f`, `k1t` after the workflow script fix.
- Full evidence: `docs/session-log/2026-12-17-chatgpt-stream-cancel-152330Z.md`. No DSH source/build/runtime/device/account/settings changes or live ChatGPT requests.


## 2026-12-17T15:26Z — Ktor cancellation boundary proven locally

- Run #62 `50087018628` / job `154423233413` SUCCESS; artifact `17133321134`, ZIP SHA-256 `de0ae8d9ae11e1ebc6bc1fbcc734ea01ed77200fffc094a0b568970bdc5aa5c1`; original APK hash matched, 11 DEX, 5/5 source-index hashes verified, redaction self-test 6/6, 14 text files redacted, independent strict scan 0 JWT/Bearer/OpenAI-key patterns.
- `ikc0` is the Ktor HttpResponse abstraction; `tgc0` is HttpClientCall; `rgc0` is HttpClient pipeline. `plc0` executes the request in a coroutine; on cancellation it cancels the Job and calls `jcr.l(lic)`. Exact implementation: `jcr.l` invokes `lic.b(new IOException("Channel was cancelled"))`. `u9g0.g` reads the SSE stream via `lic` and checks terminal error at EOF.
- Confirmed: local coroutine → Ktor request/response context → stream-channel cancellation. This is client-side transport/stream cancellation. No separate remote/server cancel endpoint was found in the traced path; whether the server stops generation after disconnect remains unproven.
- Run #63 `50087457395` / job `154426558450` is still exporting `z7f/k1t`; remaining callback/cleanup path awaits artifact.
- Full details: `docs/session-log/2026-12-17-chatgpt-ktor-cancel-152656Z.md`. No DSH source/build/runtime/device/account/settings changes or live ChatGPT requests.


## 2026-12-17T15:46Z — Conduit prepare caller-chain continuation

Full source and artifact verification: `docs/session-log/2026-12-17-chatgpt-conduit-prepare-callsite-1546Z.md`.

- Re-read the approved provider roadmap, ChatGPT execution plan, active task, integration decision, gap matrix, continuation ledger and provider progress. Continued only the ChatGPT token/auth source audit; did not inspect the pending cancellation auxiliary artifact or switch provider.
- Revalidated source artifacts #38/#41/#45/#46/#47/#55. ZIP integrity and pinned APK identity passed. Selected source-index hashes for `h1t`, `lau`, `f5n0`, `mnw0`, and `zbt` independently match their indexes.
- Confirmed `kow0.Q` calls `lau.p(fxu,...)` to reserve a local prepare attempt; when a `fau` reservation is returned it calls `kow0.M`, which constructs and executes `mnw0`.
- `mnw0` builds `zbt`; `zbt` is the request builder for HTTPS POST `/f/conversation/prepare` with `fxu` body and optional existing `x-conduit-token`. Successful response `rau` serializes its string as `conduitToken`; `mnw0` passes that string to `lau.a` to complete the reservation.
- `h1t` registers pending `eau/p9u` state for the main submission. `f5n0` consumes it through `lau.l`; context and reservation are checked, and `lau.m` extracts `conduit_uuid` from the returned JWT. Single-use duplicate use is rejected. The header value is the extracted UUID, not the complete JWT. If no tracked prepare is available, the main callsite uses its explicit fallback string.
- The prepare endpoint is separate from main generation `POST /backend-api/f/conversation`. Conduit state is not OAuth access/refresh state and is not DPoP.
- New evidence workflow in `webmany1985-a11y/telefon-kanal`: file `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml`; commits `4b5e8b11135b3d185cc82d3ca5b12f52bf223d6b` and `e24a52ba56f9a1e1c9005ca14d079993012462bb`. Run `50092613515` / job `154442562345` has passed APK verification, DEX inventory, Python and Androguard setup; xref analysis is still in progress. Duplicate run `50092689063` is pending; do not repeat analysis.
- Next exact step: validate the DEX xrefs for `kow0.Q/M` and `lau.p/e/j/l/m/k/q` to identify the actual prepare trigger and its order relative to main submission. Then proceed to the separate account OAuth/DPoP token chain. No DSH implementation/build/runtime, device/account/settings, or live ChatGPT requests changed.


## 2026-12-17 — OAuth/DPoP refresh evidence update

Run #25 `50137938608`, artifact `17154789520`, SHA-256 `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1`: ZIP/APK/DEX/source-index checks passed; 16/16 hashes match; redaction self-test 6/6; independent secret scan 0 hits; callgraph exit 0.

**Confirmed:** DPoP signing coroutine `iy2`; signer `jan1.n`; keypair/signing input wrapper `p171`; compact signed-value construction `l171`; header defaults `qby0.typ=dpop+jwt`, `qby0.alg=ES256`; refresh request model/serializer `zvz0`/`xvz0`; refresh POST to `https://auth.openai.com/oauth/token`; bounded HTTP-Date correction in `p68.i`; DPoP key-load error mapping in `z5j1`.

**Correction:** HTTP 400 `invalid_grant` is not categorically excluded from the Date-skew retry: if Date skew crosses the threshold, the code can retry after adjusting DPoP clock offset. This remains a retry rule, not evidence that a specific invalid_grant was caused by clock skew.

**Open:** `oby0`/`rby0` serializer property names; `py2`/`gax`/`oy2` key lifecycle; `yhc1`/ `zp` revoke semantics; auth-code and token-response serializers; refresh-token rotation/concurrency; account middleware and live entitlement/runtime tests. No DSH source changes.


### DPoP key lifecycle and revoke-path callgraph update (2026-12-17)

**Callgraph-confirmed:** `py2.b` invokes `gax.d/f/e` for key load/generation/deletion, `jan1.u` for key self-check and constructs `oy2`; `py2.a` deletes through `gax.e`; `ci8.g(Set)` invokes `py2.a` for account-related identifiers. `oy2.a` invokes `jy2.a` and `l171.b`; `oy2.c` invokes `jan1.r` for public JWK construction.

**Revoke candidate, not closed:** `p68.c(zp,...)` is called by `com.openai.feature.auth.impl.b.a`; `zp` is constructed by `com.openai.feature.auth.impl.a.G(ob8)`. Need direct source to prove route, method, payload and logout semantics. `yhc1` serializes `aic1`; it is not proven to be the `zp` request serializer.

Follow-up 22-class source export is prepared but not executed because no workflow-dispatch action is available through the connected GitHub tools. Direct source confirmation remains open.


## 2026-12-17 — Full auth/storage/revocation evidence

**Confirmed:**
- Native first-party auth: `POST /api/accounts/authorize/native` (`un8`/`mte1`) and `POST /api/first_party_authorize/next` (`gcp0/rcp0`, `rg8` steps). `mte1` supports Password, OTP, Passkey, Google, Microsoft, Apple, SAML, OIDC, SSO and LookupKey methods; serializer property names still pending.
- DPoP private key lifecycle: AndroidKeyStore EC P-256; `gax.d/f/e` create/load/delete; `py2.b/c/a` load-or-create/load-only/delete; `ci8` account alias association/cleanup; `nve1/jy2/oy2` signer; `jan1.n` converts DER ECDSA to raw 64-byte ES256 R||S.
- Refresh revoke: `POST https://auth.openai.com/oauth/revoke`, JSON `{clientId,token}`, `aic1/yhc1`; `nf8` persists logout and pending refresh-token revocations, dispatching through `de` to `p68.h`.
- Correction: `p68.c` is workspace-token switching, not revoke. `yhc1` is the serializer for the revoke request DTO `aic1`.
- Official token store uses app-private SharedPreferences mode 0 (`bg8/zf8`) with no encryption wrapper at that layer; DSH must use encrypted storage.
- DSH package ID is `io.github.ccch1mneyyy.dsh_app`. Official first-party auth conditionally derives `app_hash` from actual package/signing identity; no impersonation. Server-side validation remains unknown.

**Still open:** `mte1`/first-party response serializers, `thk0` state, DPoP `oby0/rby0`, main conversation sentinel source/SSE parser, `wham/usage` nested quota serializers and model catalog. `/backend-api/sentinel/chat-requirements` is internal-only evidence, not a public route.


## 2026-12-17 — Host integration and delivery path

- qwen contains 118 ordered patches; apply workflow hardcodes 0001–0118. New consumer route should be delivered as patch 0119+ and validated with `[runtime-only]` first.
- Existing `appAuth` supports `openai-codex` and `anthropic`; SIWC is separate `openai-siwc`. Neither is consumer ChatGPT. New route ID proposed `openai-chatgpt-consumer`.
- Existing `SubscriptionBackend` begin/poll/answer/cancel/signOut and `AppAuthGuest` overlay/RuntimeController bridge lifecycle are reusable UI/host seams, not existing consumer implementation.
- Codex usage is `chatgpt.com/backend-api/wham/usage`; official Android consumer usage is `android.chat.openai.com/backend-api/wham/usage` plus `OAI-App-Brand: chatgpt`.
- The workflow always applies the legacy `chatgpt-anon` overlay; it is not the Free-account solution. Do not reuse its anonymous route.
- Follow-up evidence run `50148131423` / job `154638197361` is in progress at single-class decompilation; no artifact yet. Do not duplicate.
- Exact app-substitution mechanism is not present in the accessible project notes; do not invent package/signing/installer changes.


## 2026-12-17 — Subscription UI and prompt safety

- New consumer route needs a distinct openai-chatgpt-consumer wire ID; existing Codex/SIWC wires are not consumer ChatGPT.
- Existing subscription API supports begin/poll/answer/cancel/signOut. Current LoginStep has no secret flag and prompt TextField is unmasked; do not collect passwords until the UI is made secure. Prefer OTP first.
- planEnabled is SIWC-specific entitlement metadata and must not gate a real Free consumer account.
- Existing SIWC provider tests are harness examples only; do not copy Responses API protocol.


## 2026-12-17 — Play Integrity and model picker gaps

- Public auth uses Standard Integrity cloudProjectNumber 4906872596, a Play Integrity token requestHash and a cookie exchange via playintegrity/preauth_playintegrity; returned preauth_cookie is attached to authorization. Full base URL still unknown (un6 missing).
- DSH package identity differs from official ChatGPT. Never reuse OpenAI's project number or spoof package/signature; backend acceptance of DSH's own linked project is unknown.
- ModelPickerViewModel aqf0 uses missing y3u/e3u model-picker data; exact catalog endpoint/schema remains open. Add y3u/e3u/d2o0/n3u to next targeted export.


## 2026-12-17 — Remaining integrity and model catalog gaps

- Standard Integrity requestHash is not generated by tyu0; it passes the caller's string unchanged. Its origin flows through z5j1 and missing pf91/o7j1/lnk0 classes. Do not guess or send PII as requestHash.
- Model picker aqf0 uses missing y3u/e3u data; /backend-api/models remains unconfirmed.
- After current run, target y3u/e3u/d2o0/n3u/pf91/o7j1/lnk0 and related models.


## 2026-12-17 — DPoP serializers and main conversation header gap

- Run #26 artifact verified (17161542784; ZIP SHA-256 d7e9f80e7dbff5c9cb0141e2d795274d6126e07ef8c0426b641fcca8739f37d9; 31/31 source hashes; 11 DEX; redaction self-test 6/6; independent secret scan 0 hits).
- DPoP header serializer `oby0`: typ/alg/jwk, defaults dpop+jwt/ES256. JWK model `g150`: EC/P-256 public coordinates. Proof payload serializer `rby0`: htm/htu/iat/jti/optional ath. These DTO field names are source-confirmed.
- Conduit prepare request lambda `zbt` adds optional `x-conduit-token`; `vav.a` adds oai-session-id, x-oai-convo-session-id and x-oai-turn-trace-id. `vav.b` is the HTTP/SSE transport wrapper and conditionally adds Priority and x-openai-web-sse-compression.
- `vav.b` main request callbacks include `fav`, `jav`, `qav`; fav/jav pass `txq(vav, whu)` as a header callback. `txq`/whu are not yet exported. X-Sentinel-Payload is not present in the current targeted source set; its producer/header integration remains unresolved.
- Callgraph validity correction: direct DOT parse shows 306,823 nodes / 1,075,859 edges. The log line `0 of 0` is progress output, not proof of an empty graph.
- JADX auto decompilation exited 3 for 15/31 classes while emitting partial Java. Current fallback condition only checks missing source files; later evidence workflow must run fallback for nonzero auto exits too.
- Run #27 targets the remaining onboarding, usage/quota, model-picker and integrity classes; no conclusion until artifact and source hashes are verified.


## 2026-12-17 — Sentinel and Play Integrity chain expanded

- Run #15 artifact 17039468587 was re-downloaded and validated: SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf; ZIP test passed; 6,247/6,247 indexed Java source hashes match.
- Confirmed main HTTP request header injection: `lnb` case 3 sets X-Sentinel-Payload from its first string and x-conduit-token from its second, plus no-cache/keep-alive/session/trace/OAI-Echo-Logs. `vav.b` callers are fav/jav/qav. The higher-level argument source for the main request is not yet confirmed.
- `fav` is constructed by `l9c`; `jav` is constructed by `wt11`; both use `txq(vav, whu)` as an additional callback. Target these classes next.
- Standard Play Integrity generator `com.openai.integrity.impl.g` returns hhc1(package, requestHash, integrity token, metadata); provider initialization uses hardcoded OpenAI project number 4906872596. tyu0.a passes requestHash unchanged; cnf0 sends qyu0 through playintegrity/preauth_playintegrity and obtains the cookie.
- p8e/zxl attach X-Sentinel-Payload from hhc1.c; failure path explicitly uses oai-android-play-integrity-token-failed. This confirms a token-to-header path but not yet the exact main-conversation argument mapping.
- Separate Valdi DeviceIntegrityService requires `com.openai.chatgpt.internal` and uses OpenAI's project number; classify as internal-only, not public consumer integration.
- DSH-owned package/project acceptance remains unknown; do not spoof OpenAI identity or project.


## 2026-12-17 — Conversation requestHash schema closed

- Status: CONFIRMED for the conversation-specific `dgt` flow. `kk11` fields are `accountId`, `conversationId`, `deviceId`, `parentMessageId`; JSON is SHA-256 hashed over UTF-8 and formatted as hex by `pnb1.Q`. `dgt.a` passes the hash unchanged to `tyu0.a` (source=4).
- `fgt/xft` implement `uft`: `a()` = Play Integrity token `hhc1.c`; `xft.b()` = optional cached `qdh.a` while `qdh.b` is valid. `lnb` case 3 maps the corresponding first/second strings to X-Sentinel-Payload/x-conduit-token. Direct main-send forwarding through `l9c/wt11` still requires source export.
- The auth/first-party requestHash chain via `z5j1/pf91/o7j1/lnk0` is a separate gap and remains open for Run #27.
- Standard Integrity provider uses OpenAI project number 4906872596. DSH-owned package/project acceptance remains unknown.
- Evidence: `docs/session-log/2026-12-17-chatgpt-conversation-integrity-requesthash-2115Z.md`.


## 2026-12-17 — Run #27 auth, quota and model-picker status

- Evidence artifact 17165421824 verified (SHA-256 7a4a2bd53b2d1cf120d55ee31a9aa7c14df33be95c6ec8be4f300e3ec63c622a; 33/33 source hashes; 306,823 nodes/1,075,859 edges; redaction 6/6; secret scan 0). Job failed only due an over-escaped callgraph validation regex; corrected run 50155596550 pending. 13/33 classes auto_exit=3 need fallback.
- Auth route distinction confirmed: GET /api/accounts/authorize default email/OTP; POST /api/accounts/authorize/native is Google social-token exchange; POST /api/first_party_authorize/next advances first-party step state machine. PKCE/app_hash fields mapped. cf-mitigated challenge is an interactive gate.
- Auth challenge model eaz(type,purpose,data), nested daz(challengeId,challenge,purpose,issuedAt,expiresAt,signature); AuthStepData types include axk0 (JWK+challenge+string) and kg81 (Google subject token/type). td8/axk0 serializers remain open.
- Usage DTO soe1 fields mapped. Credits = unlimited/balance; upsell metadata fields mapped. Rate-window nested serializer and Free plan attribution remain open; no plan_type in soe1.
- Model picker aqf0/y3u/e3u uses model config + tbh plan type + selected model. d2o0 instruments ModelsRepository/fetchModelData and models data key; service endpoint and model serializers remain open.
- Detailed record: docs/session-log/2026-12-17-chatgpt-run27-auth-quota-model-findings-2130Z.md.


## 2026-12-17 — Native auth entry route and WebLogin distinction

- Confirmed default email/OTP request is GET `/api/accounts/authorize` (`vn8`).
- POST `/api/accounts/authorize/native` (`un8`, `mte1`) is used after `rg8.SocialTokenExchange` for Google login, not default email login.
- POST `/api/first_party_authorize/next` advances the `rg8/gg8` step machine.
- `tn8` carries polymorphic `ug8`, PKCE verifier/nonce-like values and optional `eaz`; final token/code mapping and `ug8` registry remain open.
- `vdp0/p68/o7j1/pf91/z5j1` is a separate WebLogin token exchange branch, not yet linked to `gcp0`; do not use as primary or fallback.
- Evidence: `docs/session-log/2026-12-17-chatgpt-native-auth-route-classification-2145Z.md`.

## 2026-12-17T22:00Z — Corrected evidence and patch 0119

- Run 50155596550 completed successfully; artifact 17167051275 verified locally (SHA-256 06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad, unzip test passed). Callgraph 306,823/1,075,859, usable.
- 13/33 JADX auto_exit=3 remain partial; fallback priority: np,qoe1,bne1,lle1,aqf0,y3u,d2o0.
- Patch 0119 failed once due missing Russian promptTitle context; follow-up commit d86498868a952021c5d9baaff442ddd0c528b775 fixed context. Current runtime-only run 50166007221 applied all 119 patches; Kotlin compilation in progress; tests/runtime smoke pending; no APK packaging.
- Details: docs/session-log/2026-12-17-chatgpt-run27-corrected-patch119-status-2200Z.md.

## 2026-12-18 — execution and delivery status correction

| Area | Current status | Evidence / next step |
|---|---|---|
| Secret login prompt UI | Applied as patch 0119; tests not yet run | Run #1538 stopped before test steps; verify in run #1539. Not a consumer provider implementation. |
| DSH runtime-only CI | Run #1538 failed before Kotlin compilation due HTTP 502 from Aliyun Google Maven while resolving Gson 2.13.2; 38 similar dependency failures | Central-first mirrors + bounded network retry committed as c65f8c7; verify run #1539. |
| Official ChatGPT DEX export | Run #27 artifact verified, graph usable; 13 classes had partial auto output | Evidence run #9 applies fallback on every nonzero exit and targets 38 classes; include `vdi1` next if still open. |
| Consumer adapter/storage | Not implemented | Continue static closure, then implement distinct provider and separate encrypted AndroidKeyStore bridge. |
| DSH APK | Not built with consumer provider | `[runtime-only]` skips APK packaging. Full APK only after adapter/tests pass. |
| App substitution | Unresolved product/technical mechanism | DSH package `io.github.ccch1mneyyy.dsh_app` differs from ChatGPT `com.openai.chatgpt`; do not infer package/signature/data migration. |

Full record: `docs/session-log/2026-12-18-chatgpt-continuation.md`.


## 2026-12-20 — Run #27 evidence and consumer vault patch 0125

| Area | Status | Evidence / remaining work |
|---|---|---|
| Official APK evidence | **Confirmed** | Run #27 `50662254071` / job `156327458871` / source `d47ee7741e25aacbea8dc183a6bff07b5747c911`; artifact `17382053270`, SHA-256 `bab237abbb10b78d55514c4fa63be37f5d8b99aaf605f8223d32b9d66a95daf0`. Base APK hash and 11 DEX match; 46/46 source hashes; redaction self-test 6/6; independent secret scan 0. |
| First-party stage callsite | **Partially confirmed** | Run #27 `jnb0` dispatches through `gcp0` with `rg8` stage and `gg8` auth method; coroutine wrappers `np`/`dw` are targeted in Run #28. Exact request DTO, serializer field mapping and response transition map remain open. |
| Auth-step hierarchy | **Partially confirmed** | `ug8` is polymorphic auth-step base annotated with `wg8`; nested challenge metadata `eaz/daz` and DEVICE_KEY/P-256 handling are already identified in prior static evidence. Run #28 must close concrete serializer registry/payload mappings; no challenge bypass. |
| Google social-token exchange | **Confirmed separate route** | `POST /api/accounts/authorize/native` is entered only after `rg8.SocialTokenExchange`; it is not the default email/OTP path. Keep it separate from `GET /api/accounts/authorize` and the `/api/first_party_authorize/next` stage machine. |
| DPoP AndroidKeyStore primitives | **Implemented and previously CI-tested** | P-256 per-account key/JWK/signing primitives and proof builder are patches 0122–0124; run #1592 includes passing DPoP self-check/proof-builder tests. Exact official htm/htu/iat/jti/ath values and production request callsite remain open. |
| Consumer credential vault bridge | **Implemented in patch 0125; CI pending** | Separate AES-GCM AndroidKeyStore grant vault, host ID, same-UID local socket/HMAC, public JWK/proof/key-delete operations and Node client. No SIWC storage reuse. Runtime start is gated on `chatgpt-consumer/provider.mjs`, which is not yet present; bridge is dormant. Run #1598 applies all 125 patches and is at Kotlin compilation. |
| Consumer store protocol tests | **Local pass; CI pending** | Node 22 local protocol suite 6/6; Kotlin syntax compile with Android stubs and minimal-fixture patch apply-check pass. Run #1598 Node 22/24 and Android Kotlin results still pending; no real AndroidKeyStore/device proof. |
| Conversation integrity | **DTO shape confirmed; semantics incomplete** | `ik11` serializes a four-field `kk11` object; field names and server semantics require callsite/serializer context. Auth requestHash, Play Integrity binding, Sentinel and final header attachment remain separate open gaps. |
| Usage, quota and model catalogue | **Open** | Run #28 targets quota/model/plan classes; no current verified consumer Free-plan entitlement or model catalogue mapping. SIWC Free consent denial does not prove the separate native consumer route is unavailable. |
| Conversation send/stream/cancel | **Open** | No consumer request body, endpoint, SSE framing, tool-call event map, cancellation or retry contract has been proven for the DSH provider. |
| Reported DSH chat freeze | **Root cause unknown** | Run #1592 runtime smoke exercised Codex and Anthropic, not the consumer ChatGPT provider. CI logs do not establish the reported hang's cause; no physical-device reproduction yet. |

Run #28 `50667613971` was IN_PROGRESS at targeted decompilation step 7 (78 auth/quota classes) when this section was written. Do not duplicate its target set. Detailed artifact digests and command results are in `DSH-SESSION-LEDGER.md` and `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`.


## 2026-12-20 — DSH Host/provider integration contract

| Area | Status | Evidence / remaining work |
|---|---|---|
| Custom authorization-flow seam | **Confirmed** | Pinned upstream supports `ctx.authorization.registerFlow({key,label,methods,run(session)})`; synthetic Host/RPC test proves notify/prompt/commit and appAuth begin/poll/answer/cancel. This proves the extension seam only, not the real OpenAI flow. |
| Direct LLM adapter seam | **Confirmed** | `ctx.llm.registerAdapter([providerId], adapter)` with a custom `LlmAdapter.stream(options)`; the DSH event contract includes text/reasoning/tool deltas, block-end, usage and finish. Use the SIWC adapter only as a generic DSH stream-interface reference, never its auth/token/endpoint path. |
| AuthBridge direct-adapter support | **Open** | Current `AuthBridge` assumes `llm-pi-ai` settings routes and `credentials` grants. A direct consumer adapter needs explicit `directAdapter` handling: skip pi-ai route ensure/remove, read signed-in status from secure store, and clear the native vault on sign-out. Do not store tokens in default YAML credentials. |
| App subscription UI | **Open** | Client enum currently recognizes `openai-codex`, `anthropic`, `openai-siwc`; add a distinct consumer wire ID and update exhaustive label/letter switches, provider/subscription pages and tests. The direct adapter has no `llm-pi-ai` route profile, so current subscription-page profile assumptions need adjustment. |

Architecture sources and exact files are listed in section 24 of `docs/DSH-CHATGPT-CONSUMER-IMPLEMENTATION-DESIGN-2026-12-17.md`. Real auth UI/flow implementation remains blocked on Run #28's verified first-party serializer/callsite evidence.


## 2026-12-20 — patch 0125 CI failure and correction

- Run #1598 confirmed **Android Kotlin compile PASS** and **DPoP self-check/proof-builder PASS**. Its Node 22 step failed only because six new tests imported `./store.mjs` from the test directory; the module is under `app/assets/engine/auth/chatgpt-consumer/store.mjs`. The other 88 tests passed; Node 24 and downstream steps were skipped.
- Patch 0125 now imports `../../assets/engine/auth/chatgpt-consumer/store.mjs`. Local Node 22 test run in a mirrored app directory tree: 6/6 PASS. Corrected patch blob SHA `4d54f9284aa6431962d3260a5b3763daf5dd0770`.
- Run #1599 `50671184652` validates the corrected patch; all 125 patches applied and resource validation passed. Final Node 22/24 and runtime results remain pending.


## 2026-12-20 — correction: consumer conversation transport is partially mapped

The earlier row “Conversation send/stream/cancel — Open” is too broad. Public-app static evidence now confirms the client request and stream shape:

| Area | Status | Evidence / remaining work |
|---|---|---|
| Model discovery | **Confirmed static route/body** | `GET /backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`; account-specific catalog/default-model validation still needs live/mock contract tests. |
| Parent resolution | **Confirmed static route** | `GET /backend-api/conversation/{id}`, reading `current_node`; live continuity still untested. |
| Requirements/sentinel | **Confirmed static route; challenge handling open** | `POST /backend-api/sentinel/chat-requirements`; sentinel-only fallback may proceed only if no turnstile/proof-of-work/device challenge is returned. No challenge bypass or fabricated attestation. |
| Generation request | **Confirmed static route/body shape** | `POST /backend-api/f/conversation`, latest user turn plus server conversation/parent IDs, model, primary-assistant mode, stream and timezone offset. Exact runtime acceptance and account entitlement remain unverified. |
| SSE and handoff | **Confirmed client algorithm** | POST SSE, reconnect disabled; JSON-patch-like deltas; `stream_handoff` resumes at supplied `/resume` path with conversation/model/offset/conduit token, max three handoffs. Need mock tests and server/runtime validation. |
| Event decoding | **Confirmed static behavior** | Extracts assistant text/reasoning/conversation IDs/DIL/entity refs; filters tool-role and internal recipient-directed assistant messages. No generic external tool-call event is surfaced. |
| Cancellation | **Partially confirmed** | Local request cancellation/close confirmed; remote server cancellation and WebSocket/conduit relation to the main SSE stream remain open. |
| Attachments/history | **Partially confirmed** | File create/upload/process routes and strict signed-host allowlist identified; optional history/library routes known. Initial DSH adapter may defer full history UI while preserving DSH canonical sessions. |
| Tool orchestration | **Candidate, not implemented** | Owner-approved bounded DSH orchestration via shared Host tool registry; strict allowlist, schema/permission checks, canonical history and tool-result provenance required. Do not call it native function calling. |
| Integrity boundary | **Confirmed limitation** | Sentinel-only path is safe only when no challenge is required. Bundled native DeviceIntegrity is internal-only and not reusable by DSH. If a challenge is required without supported first-party provider, fail explicitly; do not forge package identity or attestation. |

See design section 26 and `docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md`. These are static public-client findings, not proof of Free-plan entitlement or live DSH server acceptance.


## 2026-12-20 — build infrastructure: Gradle Plugin Portal resolution

Run #1599 failed before source compilation because the effective plugin repository list omitted Gradle Plugin Portal. Google Storage/Aliyun Central returned Resource missing for org.gradle.kotlin.kotlin-dsl.gradle.plugin:6.4.2; Maven Central returned HTTP 429. Workflow commit a576901c247d063faa34a83b1193931da19bf001 adds an explicit https://plugins.gradle.org/m2 repository plus Aliyun public and repo1.maven.org mirrors. Run #1601 50671731285 is pending; do not mark this resolved until the corrected run passes Kotlin compile and downstream tests.


Run #1601 status update: patch application and all setup steps passed; Kotlin compile step 18 remains IN_PROGRESS. Active job log retrieval returned Azure BlobNotFound 404 at 2026-12-20T19:52:54Z (RequestId 735aa31b-401e-001b-10bb-90cc6c000000). Continue via job-step status; do not retry unchanged log retrieval while active. Gradle Plugin Portal fix is still pending validation.


## Run #16 Valdi index re-verification — 2026-12-20

Re-downloaded artifact 17044819774 (run 49898494157, source SHA 134e892aaee475087cbefd6c588802ea4fc9181a), verified SHA-256 fb3615017c05c5fe8648a1178b296238bc0ea14a6995dfcf935b0c8fb40ab57d and ZIP integrity. The embedded module index contains 119 Valdi modules and 477,543 string rows; complete conservative secret scan returned zero token-like hits. Package metadata re-confirms com.openai.chatgpt 1.2026.342 / code 2634224 / minSdk32 / targetSdk37.

New exact integrity details from the public Valdi string index: ChatGPTRequirementsIntegrityProvider calls getChatRequirements({}); if turnstile.required, proofofwork.required or so.required is true, it fails closed. Otherwise it emits OpenAI-Sentinel-Chat-Requirements-Token. If OAIDeviceIntegrity is available, the device-integrity provider receives accessToken, accountId, baseUrl and optional conversation/parent IDs. Its bodyPatchJson is accepted only as a one-key JSON object containing non-empty app_attest_challenge. DSH must not fabricate this challenge or reuse the internal-only integrity service.

Error mapping is explicit: 401 expired session, 403 first-party integrity requirement, 429 rate limited. The direct client cancels preparation/upload/request handles and closes its local SSE stream; no separate remote cancellation endpoint was found in this index. Resume body is conversation_id + optional model + offset + stream:true and x-conduit-token is only on /resume. The model response consumes default_model_slug, models[].slug and versions[].intelligence_presets[].model_slug. These details refine, not replace, the existing Run #16 public protocol section.

No /backend-api/wham/usage or /backend-api/usage string was found in the 119-module index; this is a bounded negative search, not proof of absence. DEX quota DTO/caller work remains open. OAIBearerAPIService conditionally adds x-openai-use-sheep:1 at runtime version >=117 when useSheepGateway is enabled; the enabling callsite remains open. Full extraction notes are in docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md.

## 2026-12-20T20:09:32.059Z — Official APK Run #28 verified; native first-party auth flow mapped

### Artifact integrity and evidence
- Evidence repo `webmany1985-a11y/telefon-kanal`, Run #28 `50667613971`, job `156344186624`, source commit `ad8adabf7121c543d51060b43ed9171e8e71e3b0`; terminal conclusion SUCCESS. Artifact `17384379181`, downloaded as `chatgpt-targeted-analysis-run28.zip`; SHA-256 `89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527`; ZIP integrity passed.
- Base APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files. 78 unique targets; 50 JADX auto runs exit 0, 28 exit 3 but each fallback run exit 0 and emitted one Java file. Source index has 106 rows; independently verified 106/106 hashes, zero missing/mismatch. DEX callgraph exit 0. Job log: redaction self-test 6/6 and 227 text files redacted. Independent scan of 106 Java files: zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals.

### Confirmed native login / device-key facts
- `gcp0` is the native first-party authorization next-step client. Its path is `api/first_party_authorize/next`. It builds the request state through `ysq0`, executes through `ytp0`, parses a `ro8` response containing `ug8` step data and optional `qo8` challenge/error data, and decodes `qo8.a` as `eaz`. It returns a `tn8` carrying the next step, OAuth state/nonce data and optional device-key challenge.
- The `gcp0` allowlist includes `LookupKeyAuthentication`, `CombinedStart`, `CreateAccountPassword`, `EmailVerification`, `PhoneNumberVerification`, `AboutYou`, `Workspace` and `PushAuthVerification`. The `rg8` enum also documents login/password, contact/identity verification, MFA, passkey, external URL, social-token exchange, token exchange/response, reset and terminal/error states. These are distinct state types; do not conflate email/OTP with Google/SocialTokenExchange.
- `eaz.a()` accepts only challenge type `DEVICE_KEY`; it requires non-empty challenge ID and signature, `issuedAt < expiresAt`, and a 43-character Base64URL challenge matching `[A-Za-z0-9_-]{43}`. `gaz` rejects an invalid challenge and delegates to `oy2.c`.
- `oy2.c` decodes the lookup-key nonce, requires exactly 32 bytes and canonical unpadded Base64URL re-encoding, constructs a public EC JWK, and delegates signing. The resulting `fxk0` is wrapped into `axk0`, whose fields are JWK (`g150`), original challenge metadata (`daz`) and signature/proof string. `g150` serializes `kty=EC`, `crv=P-256`, `x`, `y`.
- The `baz` serializer shows `daz` fields: `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`. The data class itself was not emitted by Runs 15/24/27/28 and is added to Run #29.
- DPoP is separate from the lookup-key nonce proof. `vk1.L` builds a JWK-bearing header and claims; `qby0` defaults `typ=dpop+jwt`, `alg=ES256`, and carries `jwk`; `tby0` carries `htm`, `htu`, `iat`, `jti`, optional `ath`. `jan1.n` converts ECDSA DER signatures to JOSE raw R||S. `p171` is the signing input wrapper (KeyPair, bytes, context).
- The official lookup-key signing key is generated/loaded through AndroidKeyStore: `gax.d` creates an EC `secp256r1` key with SHA-256; `py2.b` creates if absent and self-checks, while `py2.c` only loads an existing key. `ci8` stores a key-pair alias with user/session metadata and pending-deletion state; `sh8` verifies user ID/session association and deletion state before loading. `bik0` manages the login-signing-key lease and has explicit reauthentication/account-selection constraints. Separately, `gax.c` defines an AES/GCM key requiring user authentication and invalidation on biometric enrollment; its caller/purpose is not yet traced, so do not equate it with the DPoP key or ChatGPT refresh-token store.
- `ysq0` builds an app-bound authorization request with audience, scope, public client ID, package-derived redirect URI, PKCE S256, state, nonce, app version, locale, Android device ID and workspace-selection flag. In its app-specific mode it additionally derives `app_hash` from package name plus signing-certificate data and adds issuer, client capabilities, `screen_hint=login_or_signup` and `hydra_flow=condense`. `gcp0` calls this builder with app-specific mode enabled. DSH package/hash acceptance by the service remains UNKNOWN; do not spoof package/signature identity or infer registration.

### Remaining gaps and Run #29
- Run #28 plus earlier verified artifacts still lack the `daz`, `xwk0`, `wwk0`, `uwk0`, `ey`, `osb0` and `n10` sources. `swk0` indicates `xwk0` carries `type`, `payload` and optional `errors`; `wwk0` is its payload. The `gcp0` constructor references the native-login HTTP client registration/interceptor, while `ey` is the next-step request lambda. These are high-value missing DTO/request/header pieces.
- Run #29 was prepared in evidence repo commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; run `50673756148`, job `156363491176`, started on main. Its 21 unique targets are `daz,xwk0,wwk0,uwk0,ey,osb0,n10,bpe1,nle1,jne1,noe1,y3u,e3u,d2o0,n3u,l9c,wt11,txq,whu,uhu,vdi1`. The 7 auth additions close the lookup-key DTO and HTTP request/interceptor gaps; the remaining 14 cover usage/quota, model picker, conversation transport and integrity. At last poll the run was at target decompilation step 7.
- Still unproven: backend acceptance of DSH package identity/app_hash, successful real login/token exchange, Free entitlement attribution, model catalog, generation, streaming, cancellation, quota/reset behavior, server-side challenge acceptance and physical-device/AndroidKeyStore behavior. No live request or login was performed.


## 2026-12-20T20:15:52.369Z — Exact caller confirmed for POST /api/accounts/authorize/native

- The earlier checkpoint statement that this endpoint follows `rg8.SocialTokenExchange` is now directly verified in the decompiled caller, not merely inferred from the endpoint allowlist.
- In `com.openai.feature.onboarding.impl.next.repository.a.d(String)`, the code first obtains `rg8.SocialTokenExchange` via `i(...)`, then constructs `new un8(str, (mte1) objI)`. `un8.getMethod()` returns POST and `un8.i()` returns `api/accounts/authorize/native`; the method then passes this request into the common `a.c(...)` path.
- In `a.a(...)`, the `un8` branch acquires the login signing-key lease through `whk0`, builds the request coroutine `kcp0`, and passes it through the common API client. `kcp0` calls `gcp0.a(..., this.p, ...)`; `gcp0` builds the URL from `wn8Var.i()`, so it sends the `un8` path rather than always using only its default `api/first_party_authorize/next` path. Its default path remains `api/first_party_authorize/next` for other next-step states.
- The actual request lambda `ey`, HTTP interceptor `osb0`, and named native-login client registration `n10` remain missing and are included in Run #29. This is why exact headers/body and server acceptance are still open.
- Separate flow warning: `rj60` also triggers `SocialTokenExchange`, but then `vdp0` proceeds through `oauth/token` with `rg8.TokenExchange`. Do not conflate that path with the `un8` native-authorize path.
- A guessed patch path `dsh-go-russian/patches/0123-chatgpt-dpop-keystore.patch` returned GitHub 404; fetching a directory path via `fetch_file` returned UNKNOWN. No source was assumed from either failed lookup; continue with exact known patch paths/artifacts.


## 2026-12-20T19:28:00Z — Device-key challenge signing bridge primitive implemented; CI pending

Run28 official source confirms lookup_key_authentication / DEVICE_KEY: a 43-character canonical base64url challenge decodes to 32 bytes; the per-account AndroidKeyStore P-256 key signs those bytes with SHA256withECDSA; DER is converted to 64-byte JOSE R||S and base64url-encoded without padding. oy2.c returns the public JWK plus signature (fxk0), and axk0 carries the lookup-key-authentication request. This is distinct from DPoP compact JWT.

Patch0126 adds native DEVICE_KEY_PROOF=8, strict Kotlin challenge/signature encoding helpers, and Node dpop.signDeviceChallenge. It reuses the per-account AndroidKeyStore key and never exports private material. Run #1606 has successfully applied 126 patches; Kotlin compilation and tests are pending. The Node/Kotlin tests cover wire contract, canonical challenge and signature width, but not AndroidKeyStore hardware.

Still open: exact axk0 serializer fields (ywk0/zwk0), provider wiring to the new operation, native authorize request headers/body, DSH package/app_hash acceptance, real login/token exchange, Free entitlement, catalog/generation/streaming/cancel/quota, and device validation. Run #29 is currently decompiling daz,xwk0,wwk0,uwk0,ey,osb0,n10 plus quota/model/conversation classes; wait for its artifact before choosing the next targets.


## 2026-12-20T20:32:21.668Z — Run #1602 terminal evidence; patch #0126 test/DTO gaps identified

### Run #1602 final result
- Corrected workflow run `50672694514`, job `156360159456`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`: terminal SUCCESS. Kotlin compile, DPoP keystore/proof tests, metadata, route-scope, Node22/24 OAuth/SIWC, subscription API contracts, browser-attempt, secret-prompt, provider diagnostics, localization, same-session model switching and provider capability checks passed. Runtime build completed: ARM64 `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, zero wrong-architecture objects, zero warnings; upgrade-path contract and host auth-bridge smoke passed. APK steps 43–50 were skipped by `[runtime-only]`; no APK packaged.
- Kotlin compile log contained transient Maven Aliyun HTTP 502 failures on earlier attempts; retry logic recovered and the final compile step passed. This was not a runtime-build failure.
- Full subscription UI diagnostic step27 reported 36 passed / 6 failed. The six failures are the official OpenAI UI cases: local Android OpenAI row/shared sheet; three previous-registration actions (cancel/original account/other account); official catalog/no pi-ai overrides; disabled-plan/revocation state. The step is `continue-on-error`, so the overall run can succeed despite these failures.
- Likely test-fixture cause (not yet verified): `providerOverrides` pins a fake local `activeConnectionProvider` but does not pin `activeHostProvider`; `ActiveHostController` asynchronously restores the saved host from SharedPreferences. If a remote host is restored, `readListConnection` rejects the fake local connection and `officialChatGptStatusProvider` hides the OpenAI row. A targeted patch should pin `activeHostProvider` to `HostRef.local` using existing `FixedActiveHost`, then rerun the suite. Do not mark this as root cause until the rerun proves it.

### Patch #0126 — Device-key bridge and verification gap
- Patch `0126-chatgpt-device-key-challenge-proof-bridge.patch` adds bridge operation 8 (`DEVICE_KEY_PROOF`), strict canonical 43-character Base64URL/32-byte challenge validation, JWK and 64-byte JOSE signature encoding, Node-side account/challenge validation, and Node bridge tests. Run #1606 applied all 126 patches; Kotlin compilation and step19 passed; Node22/24 suites passed.
- Important coverage gap: workflow step19 currently runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; it does NOT run the new `ChatGptDeviceKeyProofTest`. Add that class to step19 before claiming its Kotlin unit tests passed.
- The bridge method returns JWK + signature only. Official `axk0` is serializable and contains three fields: `g150` JWK, `daz` challenge metadata, and signature. `axk0.Companion` references missing serializer classes `zwk0/ywk0`. The Node provider must validate the full `eaz` DEVICE_KEY challenge object and combine the unchanged `daz` metadata with the bridge's JWK/signature; exact JSON keys/order are still unknown until `zwk0/ywk0` are decompiled. Add `ywk0` and `zwk0` to a later non-overlapping Run #30 if Run #29 does not cover them.

### Current parallel runs
- Run #1606 `50674813706`, job `156366811018`, source patch #0126: 126 patches applied; Kotlin compile, DPoP tests, metadata, route scope, Node22/24, API and provider regressions passed. ARM64 runtime step38 passed; step39 Android/runtime upgrade contract is IN_PROGRESS; host smoke and runtime-only APK-skip confirmation remain pending.
- Official APK Run #29 `50673756148`, job `156363491176`: 21-class target decompilation step7 remains IN_PROGRESS; no artifact yet.
- Planned next patch #0127 after Run #1606 terminates: pin provider test active host to local via `FixedActiveHost`, and add `ChatGptDeviceKeyProofTest` to workflow step19. Keep the UI suite diagnostic until a clean rerun confirms all tests pass.


## 2026-12-20T20:33:43.899Z — Run #1606 terminal SUCCESS; patch0126 coverage clarified

- Run #1606 `50674813706`, job `156366811018`, source includes patch0126 and 126 active patches: terminal SUCCESS. Step18 Kotlin compile passed; step19 DPoP keystore/proof tests passed; Node22/24, metadata, route-scope, API/provider regressions passed. ARM64 runtime completed at `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, 0 wrong-arch, 0 warnings; runtime upgrade-path contract and host auth-bridge smoke passed. APK steps skipped by `[runtime-only]`.
- Important precision: the test source list contains `ChatGptDeviceKeyProofTest.kt`, but workflow step19 command runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; the new Kotlin device-key test class was NOT executed. Step18 compiles main Kotlin source; Node22/24 bridge tests exercise the Node operation. Add `ChatGptDeviceKeyProofTest` explicitly to step19 in next workflow update.
- Step27 full subscription UI diagnostic again reports 36 passed / 6 failed, same official OpenAI UI cases listed above. The step remains non-blocking; test fixture active-host hypothesis is still unproven.
- Host auth-bridge smoke logs `[dsh-app auth] OpenAI channel initialization failed` but the host smoke tests themselves report zero failures. This is expected with no ChatGPT consumer provider module yet; it is not evidence of a working ChatGPT login/generation path.
- Official APK Run #29 `50673756148` / job `156363491176`: target decompilation and callgraph passed; redaction/validation step9 is IN_PROGRESS. No final artifact yet.


## 2026-12-21 — Run #30 verified; CI #1607 terminal; legacy SIWC fixture correction

### Official APK Run #30 (independent verification)
- Evidence repository run `50783685320`, job `156716223050`, source SHA `9e16989ab2c0265b7984792e87942ac788022196`, terminal SUCCESS. Artifact `17430828988`, 8,390,610 bytes, SHA-256 `4009f65ed76610178ca43f8da5f592b28fcd53a43a6013eeadf475910095071d`; downloaded locally, digest matched, ZIP integrity passed.
- Original APK SHA-256 matched expected `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. 43 source-index entries independently matched 43/43; callgraph exit0; redaction self-test 6/6; 101 text files redacted. Independent conservative scan of 43 Java outputs found zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals (pattern scan only).
- DEVICE_KEY: `eaz` is a DEVICE_KEY AuthStepData subtype with nested challenge validation; response subtype `axk0` serializer `ywk0` requires `publicKey`, `challenge`, `deviceSignature`. AuthStepData serializer `fg8` is polymorphic/write-only. Nested challenge serializer `baz` and subtype serializer `z9z` remain missing.
- DPoP: JWK header serializer `oby0`: optional `typ` (default `dpop+jwt`), optional `alg` (default `ES256`), required `jwk`. Claims serializer `rby0`: required `htm`, `htu`, `iat`, `jti`, optional `ath`. This closes the serialized field shape, not per-endpoint header attachment or server acceptance.
- Usage: credits serializer `lle1` for `nle1` has required `unlimited` boolean and optional `balance` string. `bne1` is the upsell/banner serializer for `jne1`, not a rate-limit serializer. `ine1` is its string dismissal policy. `zme1` has nullable Double plus two ints; `xme1` serializer remains missing, so exact names/semantics and Free remaining/reset mapping remain open.
- Streaming: stream coroutine recognizes `resume_sse_endpoint` and `subscribe_ws_topic`, records handoff metadata and throws `StreamHandoffException` under handoff conditions. This does not prove complete SSE/WS transport, remote cancellation or terminal semantics. Generic Ktor `rgc0`/`rjc0` are HttpClient/request-builder primitives, not the concrete OpenAI executor.
- Next static targets: `baz/caz/z9z`, `xme1/yme1`, `zoe1`, `gne1/hne1`, and conversation request/event types `j5n0`, `kvu`, `pdd0`, `b0x0`, `mwu`, `jwu`, `ciu`. Run #31 is active against these non-overlapping targets.

### DSH CI #1607 and evidence scope
- Run `50783763673`, job `156716500521`, source SHA `7d4df643e57813098091fecfcbd5a2ca7c5379dd`, terminal SUCCESS. All 126 patches applied; Kotlin compilation, DPoP keystore/proof JVM tests including `ChatGptDeviceKeyProofTest`, Node22/24 regressions, API contract, ARM64 runtime build and runtime upgrade contract passed. APK/release steps skipped; no APK artifact, signing, install or device operation.
- The 48 passing Node tests are the existing OpenAI subscription/SIWC Responses-adapter regression suite. It is the legacy `openai-siwc` path and is excluded as the Free-account solution; it does not validate the Android ChatGPT consumer endpoint or a separate consumer adapter.
- Host smoke used a seeded fake grant and exercised `openai-codex` and Anthropic only. The `OpenAI channel initialization failed` log is emitted by the legacy SIWC initializer in `auth/index.mjs` (`openSiwcStore` → `createSiwcOAuth` → `registerSiwcProvider`); it is not evidence that a consumer adapter was initialized or failed. No live consumer login or inference was performed.
- Patch 0125's native consumer grant/DPoP bridge and patch 0126's DEVICE_KEY proof primitive compile and their selected tests pass, but bridge activation is conditional on `chatgpt-consumer/provider.mjs`. That provider file remains absent. No finished ChatGPT consumer adapter exists.

### Correction: six subscription UI diagnostic failures are legacy SIWC fixtures
The 36/42 diagnostic result is not six regressions in the active ChatGPT consumer UI. The six failing tests in `app/test/providers/subscriptions_test.dart` use the fixture `_officialProfile` whose route is explicitly `openai-siwc`, and an `_officialCatalog` containing the same route. They cover the SIWC sign-in sheet, previous-registration dialog actions, SIWC catalog/override behavior and disabled-plan/revocation state. The route is inactive under the current owner-approved decision. This supersedes the earlier unverified hypothesis that the failures were caused by an asynchronously restored active host; do not implement an active-host pin as a presumed fix for these legacy SIWC cases. The diagnostic remains continue-on-error, and active consumer UI still lacks end-to-end coverage.

### Current boundary
No provider implementation source, live OpenAI request, real consumer login/grant, APK package/signing/install, device operation or account/settings change was performed. Next: finish Run #31, close the serializer/callsite map, then implement a mock-tested direct consumer adapter using the existing native secure store bridge and DSH LlmAdapter contract. Keep live account and device actions gated.


## 2026-12-21 — consumer transport foundation (mock-only)

- Added `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/transport.mjs` with the verified Android model catalog route, account headers, conditional DPoP proof, conversation `current_node` lookup, and a fail-closed requirements/challenge gate. No login, generation or live request is performed by this module.
- Added `sse.mjs` as a bounded SSE frame reader with chunk handling and AbortSignal support. It does not decode message deltas or claim WebSocket/remote-cancel support.
- Added mock-only transport/SSE tests and expanded the consumer Node workflow. Run `50812546174` / job `156814078074`, source `f72f4d94b3ec500029804f4d9622b68718560201`, terminal SUCCESS: 23/23 tests passed, 0 failed.
- Full scope and test history: `docs/session-log/2026-12-21-chatgpt-consumer-transport-foundation.md`.
- These are qwen research-branch modules only. `provider.mjs`, first-party login/refresh, generation request construction, Conduit/Sentinel header pipeline, message-event decoding and production auth lifecycle remain unimplemented. No live OpenAI request, APK, device or account operation.


## 2026-12-21 correction — verified consumer usage transport / patch 0127

- The first transport draft's `/backend-api/models`, `/backend-api/sentinel/chat-requirements`, generic `ChatGPT-Account-Id` header and conversation lookup were unverified and have been removed. Do not rely on the earlier draft/report text describing them.
- Current transport exposes only the source-confirmed Android consumer usage route `GET https://android.chat.openai.com/backend-api/wham/usage` with `OAI-App-Brand: chatgpt`; it returns raw DTO data and does not infer Free limits or reset semantics. The confirmed nested window serializer is insufficient to map full `soe1` entitlement semantics.
- SSE framing remains bounded and tested but is not a message-delta decoder or WebSocket implementation.
- Consumer mock CI Run #11 `50813438464`, job `156817202570`: SUCCESS, 17 passed, 0 failed.
- Ordered patch 0127 adds the confirmed usage transport/test; the apply workflow now expects 127 patches. Main workflow Run #1609 `50813581450` was started with `[runtime-only]` for patch/runtime validation, without APK packaging/install intent.
- Still no `provider.mjs`, first-party auth coordinator, proven token exchange/refresh sequence, complete conversation body/Conduit/Sentinel pipeline, delta decoder or remote cancellation. No live OpenAI requests or device/account changes.
- Full corrected checkpoint: `docs/session-log/2026-12-21-chatgpt-consumer-transport-foundation.md`.


## 2026-12-21 — per-account encrypted consumer vault (patch 0128)

- The original patch 0125 had one encrypted grant file and one AES-GCM key, which would let one account overwrite another. Patch 0128 corrects this before provider activation: each stable account ID maps to a SHA-256-derived opaque filename and its own AndroidKeyStore AES-GCM key alias; the account ID is also AES-GCM AAD and is checked against the decrypted grant.
- Native LOAD and CLEAR now require an account selector; SAVE derives and validates accountId from the complete grant. The JS store API is `load(accountId)`, `save(grant)`, `clear(accountId)`. Lost SAVE acknowledgement still performs one account-scoped read-back and never replays the rotating-token write.
- Mock CI Run #13 `50814024713`, job `156819224743`: SUCCESS, 18 passed, 0 failed, including two-account coexistence/isolation and account-scoped clear.
- Ordered patch 0128 updates the Kotlin native bridge, JS client and store tests. The earlier attempt Run #1612 `50814302030` failed at patch application because the diff was generated against the pre-DEVICE_KEY (0125) files rather than the post-0126 state. That patch was regenerated against the exact post-0126 source; Run #1613 is the required strict-apply/Kotlin/runtime verification.
- No provider/login/live API/phone/APK work is claimed. Native vault remains dormant until the separate consumer provider is implemented.


## 2026-12-21 — strict usage-window decoder (patch 0129)

- Added `usage.mjs` to decode only the APK-confirmed `rateLimit` / `codeReviewRateLimit` window structures: nullable `primaryWindow`/`secondaryWindow`, nullable finite `usedPercent`, required integer `limitWindowSeconds` and `resetAfterSeconds`.
- It deliberately does not infer a Free plan, remaining messages, which window gates requests, or reset policy. The raw `/backend-api/wham/usage` DTO remains available unchanged from transport.
- Consumer mock CI Run #15 `50816234659`, job `156826829098`: SUCCESS, 22 passed, 0 failed. This includes secure-store/account isolation, confirmed usage endpoint, strict window decoder and bounded SSE framing.
- Patch 0129 adds `usage.mjs` and its test to the ordered patch series; count is now 129. Main runtime-only workflow Run #1618 `50816342940` is validating the 129-patch application and native/runtime checks. APK packaging/install remains skipped.


## 2026-12-21 correction — public Valdi route contract restored

- The public Valdi bundle audit (docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md; later consolidated in design checkpoint section 26) confirms GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, GET `/backend-api/conversation/{id}`, POST `/backend-api/sentinel/chat-requirements`, POST `/backend-api/f/conversation`, and GET `/backend-api/wham/usage` on `https://android.chat.openai.com`.
- The earlier transport-only-usage revision was over-restrictive and has been superseded. Current transport restores model discovery, current-node lookup and requirements-token retrieval. It sends `Authorization: Bearer` and `ChatGPT-Account-Id`; usage also sends `OAI-App-Brand: chatgpt`.
- Requirements flow is safe/fail-closed: return the sentinel token only when no `turnstile`, `proofofwork`, or `so` challenge is present; if a challenge or `cf-mitigated: challenge` appears, surface an explicit blocker. No challenge is solved, spoofed or bypassed. The internal-only `DeviceIntegrityService` for `com.openai.chatgpt.internal` is not copied.
- DPoP proof generation remains separate from consumer API transport until per-endpoint attachment and `ath` policy are source-confirmed. DSH sends truthful package/User-Agent identity only.
- The updated transport and tests are included in patch 0127; main runtime-only Run #1620 `50817829600` validates the refreshed 129-patch chain. The dedicated consumer mock suite for this exact revision is running separately.
- Generation body, Conduit/Sentinel header provenance, full SSE delta decoder, resume handoff and remote cancellation still require implementation/verification; no live ChatGPT request or APK/device operation is claimed.


## 2026-12-21 latest transport checkpoint — public Valdi routes restored

- Current `transport.mjs` now covers the Valdi-confirmed Android API surface needed for the first adapter slice: model catalog GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, existing-conversation GET `/backend-api/conversation/{id}` returning `current_node`, requirements POST `/backend-api/sentinel/chat-requirements`, and usage GET `/backend-api/wham/usage`.
- Requests use Bearer plus `ChatGPT-Account-Id`; usage adds `OAI-App-Brand: chatgpt`. The model response validates unique slugs and the default slug. The requirements response returns a token only when no `turnstile`, `proofofwork`, or `so` challenge is present; Cloudflare challenge headers also fail closed. No integrity challenge is solved, no OpenAI identity is spoofed, and the internal-only `DeviceIntegrityService` is not copied.
- Current transport tests CI Run #17 `50817731015`, job `156831999049`: SUCCESS, 28 passed, 0 failed. It covers model catalog, conversation parent lookup, requirements gate, usage DTO, error handling, store/account isolation and SSE framing.
- The 129-patch runtime-only Run #1616 `50815999971` has passed ordered patch application, Android Kotlin compilation and DPoP keystore/proof JVM tests; later regression/runtime steps are still running. Run #1618 `50816342940` and refreshed Run #1620 `50817829600` are also validating the latest 129-patch series. No APK packaging or device install.
- Public consumer conversation generation body, Conduit/Sentinel header provenance, full SSE delta decoding/resume and remote cancellation remain to implement. First-party auth/token exchange still needs exact DTOs and identity acceptance; no live ChatGPT login or inference is claimed.


## 2026-12-21 — text conversation request and SSE resume implementation

- Added `conversation.mjs`: the public Valdi text-only request body (`action=next`, primary-assistant mode, `history_and_training_disabled=false`, user message envelope, parent message ID, model slug, stream flag and timezone offset) plus a bounded delta-event decoder.
- `transport.streamConversation()` now resolves the selected model against the active account catalog, obtains the public requirements token, sends `POST /backend-api/f/conversation`, and emits text deltas plus conversation-state updates. It filters tool/visually-hidden/reasoning-only messages; attachments remain explicitly unsupported.
- The decoder handles delta-encoding metadata, message JSON-patch operations, terminal events, `resume_conversation_token`, and `stream_handoff`. Resume uses `/backend-api/f/conversation/resume`, `{conversation_id, model, offset, stream:true}` and the `x-conduit-token` header, with a maximum of three handoffs. Early SSE exit now cancels the local reader; this is not a claim of remote server cancellation.
- The requirements-token header is `OpenAI-Sentinel-Chat-Requirements-Token`; `x-conduit-token` is used only for the confirmed resume handoff. The internal-only Play Integrity provider and `X-Sentinel-Payload` generation remain excluded; challenge responses fail closed.
- Consumer mock CI Run #25 `50820196685`, job `156840452338`: SUCCESS, 37 passed, 0 failed. It covers the store, model catalog, conversation lookup, requirements gate, usage windows, text generation body, delta decoding, SSE framing and resume handoff.
- Patch 0130 adds the conversation body/decoder tests; patch 0127 carries the final direct transport and SSE implementation. Main runtime-only Run #1627 `50820583758` is validating the final 130-patch chain, Kotlin compilation, native tests and ARM64 runtime. No APK packaging/install or live OpenAI request.
- Remaining: first-party login/token exchange/refresh, approved app/device integrity enrollment, attachments, reasoning/tool/DIL event handling, complete cancellation semantics and real account/server acceptance.


## 2026-12-21 — Run #38 serializer audit closed; onboarding repository audit running

- Run #38 (`telefon-kanal`, `50815672049`) succeeded; artifact `17445772105`, SHA-256 `61aa2d0e16fdf0b835ab97d2d01d4f5ab3696e0450ee247d06f6a21b7c680f60`. Base APK hash matched; all 11 DEX files and call graph validated; 31 targets, 14 fallback decompilations.
- It reconfirmed DEVICE_KEY wrapper `eaz` and proof subtype `axk0` (JWK + challenge + device signature), and that `fg8`'s AuthStepData serializer cannot deserialize. DPoP header/claims DTOs are `oby0` (`typ`,`alg`,`jwk`) and `rby0` (`htm`,`htu`,`iat`,`jti`, optional `ath`).
- Usage root `qoe1` includes rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell and premium state fields. `zme1` confirms window fields; `lle1` credits `unlimited`/`balance`; `bne1` is upsell UI metadata. `ine1` exposes only `scope`, semantics unknown.
- Model picker `y3u` is UI/analytics and `d2o0` internal ModelsRepository; neither replaces the public Valdi `/backend-api/models` evidence. No new OAuth authorize/OTP/token-exchange sequence was established.
- Full report: `docs/session-log/2026-12-21-chatgpt-apk-run38-targeted-results.md`. Run #40 (`50821633606`) is targeting the actual onboarding repository `com.openai.feature.onboarding.impl.next.repository.a` and AuthStep state/data classes after Run #38's call graph identified those exact dependencies.


## 2026-12-21 — usage DTO decoder extended; mock CI Run #27 PASS

- `parseChatGptConsumerUsage()` now decodes the confirmed `credits.unlimited` boolean and optional string `credits.balance`, while preserving `additionalRateLimits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown` and `showUnifiedUsageInSettings` as source values. It still makes no Free-plan or remaining-message inference.
- Consumer mock CI Run #27 `50823635775`, job `156852384255`: **39 passed, 0 failed**.
- Patch 0129 has been refreshed to include the expanded credits/metadata decoder. The ordered patch count remains 130; the next runtime-only pass will validate this exact patch content.


## 2026-12-21 — direct LlmAdapter core added; CI Run #33 PASS

- Added `adapter-core.mjs`, a host-injected `LlmAdapter` implementation core. It reads the active account's grant from the Android-backed store, exposes text-only model metadata, and maps transport events to `block-start`, `text-delta`, `block-end` and `finish` chunks.
- Conversation continuity is durable: `finish.replayState.response` stores ChatGPT `conversationId`, `parentMessageId`, system-prompt hash and model; the next DSH turn recovers this from the prior assistant message's `source.replayState`. It refuses cross-provider transcripts, changed system prompts, tools, images/attachments and unsupported generation options rather than silently dropping them.
- The observed ChatGPT conversation endpoint has no native system-role slot in the public Valdi request builder; the adapter includes the leading DSH system prompt as an explicit text prefix on the first user turn and verifies it has not changed on later turns.
- `attributionHeaders()` is injected into the transport and invoked for every HTTP request, including resume requests. Mock CI Run #33 `50825448362`, job `156858701902`: **50 passed, 0 failed**.
- Patch 0131 adds the adapter core and its tests; the ordered chain now has 131 patches. Runtime-only Run #1632 `50825707620` is validating patch application and Android/Kotlin/runtime integration. No `provider.mjs` registration, first-party login, token exchange or live account request is claimed yet.


## 2026-12-21 — Run #44 evidence update; Run #45 in progress

### Newly source-confirmed
- Email OTP request serializer: `rm50` via generated serializer `pm50`; required JSON properties `code` and `intent`.
- Phone/contact OTP request serializer: `qeu0` via `oeu0`; required `code` and `intent`, optional `usernameKind`, with default `phone_number` omitted in compact serialization.
- Profile/onboarding DTO `mte1` via `kte1`; required `loginHint` and `providerConnection`; optional `providerConnectionType`, `pictureUrl`, `givenName`, `isIncompleteSignup`, `userId`, `name`, `lookupKeyAlias`.
- Auth-step enum `rg8` includes `token_exchange` and `token_response` among the serialized step strings.
- `oy2` is the login lookup-key/DPoP signing helper; its nonce path validates a canonical Base64URL 32-byte value and signs through the EC keypair. It is not the next-step response DTO. `bik0` manages the login signing-key lease/retry.
- `gcp0` builds requests to `/api/first_party_authorize/next` and parses a typed error payload on the error path. This does not reveal the success response or token DTO.

### Still open / not established
- Complete `tn8` transition DTO and `ug8` polymorphic state/subtype serializers, nested `mg8` state/error payload fields, DEVICE_KEY challenge/result serializers and request-state placement.
- Successful `token_exchange` / `token_response` request and response schemas, refresh-token lifecycle/rotation and exact credential acceptance.
- Exact HTTP success/error response wrappers, session headers/cookies, full transition graph and server-accepted ordering.
- No live authorization, token exchange, account identity/entitlement or consumer inference has been verified.

### Next evidence
- APK audit Run #45 `telefon-kanal` workflow `50833714186`, source `872bc93c7fad0edb221aa9f789d1ec29be8f854d`, targets `tn8`, `ug8`, `mg8`, `eaz`, `daz`, `gaz`, `axk0`, `ro8`, `qo8`, `dng`, `xep0`, `hvm1`. Inspect the terminal artifact before changing protocol implementation.
- Provider registration and first-party auth coordinator remain gated. Keep challenge handling fail-closed and do not fabricate app identity, integrity or proof data.
