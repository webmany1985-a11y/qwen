# ChatGPT — рабочая папка DSH

> **ИТОГ — направление закрыто 2026-12-27.** Consumer-маршрут через официальное Android-приложение остановлен на серверной аттестации устройства (first-party integrity / Play Integrity) и на привязке OAuth-callback к пакету и подписи OpenAI; легально обойти это сторонним приложением нельзя. Переупаковка/подмена официального приложения не делается. Что реализовано и проверено (73/73 теста consumer-слоя, патчи 0001–0136), что именно блокирует и какие официальные режимы использовать вместо этого — в [финальном вердикте](../../docs/DSH-CHATGPT-FINAL-CLOSEOUT-2026-12-27.md). Ниже — архив исследования, не новая задача.

> **Активное направление с 2026-12-16 (историческое):** исследование официального Android-приложения ChatGPT и перенос доказанных механизмов в отдельный DSH provider для настоящего consumer-аккаунта ChatGPT в обычном чате DSH. Начинать с [канонического решения](../../docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md) и [активной задачи](../../DSH-CHATGPT-ACTIVE-TASK.md), а не с исторических SIWC/Anonymous handoff.

## Актуальный статус — 2026-12-22

- Runs #1668 (`51018910181`) and #1669 (`51018967950`) completed SUCCESS with all 136 patches. Both passed Kotlin source compilation, DPoP tests, Node 22/24 OAuth/SIWC suites, subscription API, full subscription UI, retry/secret-prompt/provider diagnostics, localization, same-session switching, capability contract and real DSH AuthBridge smoke. Both were `[siwc-tests]` tests-only runs; no APK was built. Full audit: [consumer OAuth/serializer log](../../docs/session-log/2026-12-22-chatgpt-consumer-run1650-oauth-serializer-audit.md).
- Consumer adapter foundation существует в patches 0125–0133, но production provider registration и OAuth/session coordinator ещё отсутствуют. Живой ChatGPT login/inference не подтверждён.
- OAuth request JSON serializer fields теперь source-confirmed из verified public APK artifact Run #22: authorization code — `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, default `grantType=authorization_code`; refresh — `clientId`, `refreshToken`, default `grantType=refresh_token`; revoke — `clientId`, `token`. Exact class hashes и default-encoding behavior записаны в audit log.
- Run #46 recovered the exact lookup-key DEVICE_KEY DTO (`publicKey`, full signed `challenge` envelope, `deviceSignature`); patch 0134 builds and tests the response contract while preserving the server challenge. Run #50 further recovered the polymorphic onboarding envelope (`type`, `payload`, optional `errors`), `token_exchange` payload (`code`) and `token_response` wrapper (`tokenResponse`) with seven nested fields. Exact nested token-response wire names/semantics remain unresolved.
- Follow-up static APK evidence runs #57–#60 failed before runner allocation (no executed steps or log blob). This is GitHub infrastructure failure, not a decompilation result; retries are paused.
- Account-scoped encrypted vault patch 0128 supersedes initial patch 0125: per-account SHA-256 filenames, AndroidKeyStore AES-GCM keys, account ID as AAD, account-scoped clear; Node protocol tests cover coexistence.
- Remaining blockers: finish the public-app OAuth/client-identity and callback audit; determine whether a legitimate non-impersonating DSH auth route exists (do not reuse official client ID/callback, DCR, SIWC or generic browser OAuth); recover exact nested token-response serializer fields; wire the shared signer only into source-confirmed token/workspace exchange calls; establish JWT verification/trust boundary; verify key rotation, usage/quota semantics and real account inference. Never impersonate official package/signing identity or bypass first-party integrity challenges.
- The generic `OpenAI channel initialization failed` smoke log is from the legacy SIWC registration catch, not the Consumer adapter. The six old full subscription UI fixture failures were fixed by patch 0136's test-only live read-list connection override; the complete UI suite passed in Runs #1668 and #1669. Neither result proves live Consumer login/inference.

## Текущий маршрут

1. **Основной:** завершить read-only анализ официального APK/DEX, OAuth, account/session lifecycle, network protocol, streaming/cancellation и quota; сопоставить доказанные механизмы с DSH; затем реализовать независимый ChatGPT adapter для настоящего ChatGPT Free account в обычном DSH chat.
2. **Резервный:** если основной маршрут окажется неполным, исследовать клиентскую/протокольную совместимость только по наблюдаемым доказательствам. Не считать package name/User-Agent достаточной identity; не подделывать подпись/Play Integrity/attestation и не обходить login, security или entitlement gates.
3. **Не активны:** SIWC/DCR/browser OAuth, Anonymous/guest/WebView, Codex/Codex quota, OpenAI API key/billing и generic cookie transfer. Это исторические эксперименты, не замена настоящему ChatGPT consumer account.

DSH остаётся универсальным multi-provider workspace: один DSH-owned conversation, переключение provider/model/account в той же сессии, общий Context Manager и Tool Gateway, отдельные provider adapters и происхождение каждого результата. ChatGPT — первая активная задача, а не архитектурное ограничение всего приложения.

## Текущий статус аудита — 2026-12-16

- Официальный APK: package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- Подтверждённая сборка base APK: SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; ZIP integrity прошла; извлечено 11 DEX.
- Per-DEX JADX run #2 `49786349784` завершился успешно и сгенерировал 89,554 Java source files. Первые девять DEX завершились с JADX errors, но источники были выгружены; декомпиляция широкая, но не безошибочная.
- Первый экспорт исходников оказался ограничен ошибочным выбором первых 600 совпадений; его нельзя считать приоритетным полным набором auth/network классов. Run #5 `49790003646` завершился failure после успешной декомпиляции всех 11 DEX: Python SyntaxError в redaction helper остановил priority extraction до копирования источников и пропустил upload. Исправленный redaction helper — commit `129cc519973389259deb0ac86ca8badb64278812`; шесть локальных тестов redaction прошли. Workflow path filter обновлён commit `cc5203cdb06ca398b9d1c39512acd166dd3befb6`. Corrected run #6 `49795475164` на момент последней проверки был in progress на per-DEX JADX; extraction, redaction и artifact upload ещё не подтверждены.
- Предварительно найден `ConversationIntegrityTokenGenerator` с вызовом Play Integrity Standard API. Точная привязка token к endpoint и server-side enforcement пока не доказаны.
- Пока не подтверждены: точный ChatGPT OAuth client ID и его callsite, полный PKCE/callback/token lifecycle, secure credential storage/refresh/revoke/logout, consumer inference endpoint/schema, SSE/WebSocket/cancel, quota attribution и точная роль attestation.
- Подробная append-only история: [PROGRESS.md](PROGRESS.md). Полный сквозной журнал: [DSH-SESSION-LEDGER.md](../../DSH-SESSION-LEDGER.md).

## Существующая DSH основа

- DSH уже имеет session-scoped model switching и общий durable conversation; параллельный чат UI создавать не нужно.
- Shared tool registry/dispatch уже существует в DSH Host. Нужна проверка provider/model capabilities и round-trip на реальном адаптере, а не второй Tool Gateway.
- Patch 0116 — синтетический A→B→C→A тест выбора модели в той же сессии; он не доказывает live inference или передачу контекста.
- Patch 0117 добавляет client-side `ModelCapabilities` DTO/parser. Подтверждённого Host-side capability emitter пока нет.
- Текущий OpenAI subscription route называется `openai-codex` и явно помечен как **Codex**; workflow запрещает считать его прямым ChatGPT Free route.
- Папка `providers/chatgpt` содержит документацию и журнал; завершённого официального consumer-account adapter здесь пока нет. Старый `chatgpt-anon` — отдельная историческая реализация и не является активным маршрутом.

## Канонические документы

- [Решение по интеграции ChatGPT от 2026-12-16](../../docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md)
- [Активная задача](../../DSH-CHATGPT-ACTIVE-TASK.md)
- [Мульти-provider архитектурное решение](../../docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md)
- [Source architecture audit](../../docs/DSH-UNIFIED-MULTI-MODEL-SOURCE-AUDIT-2026-12-15.md)
- [Tool Gateway audit](../../docs/DSH-UNIFIED-MULTI-MODEL-TOOL-GATEWAY-AUDIT-2026-12-16.md)
- [Official APK audit checkpoint](../../docs/session-log/2026-12-16-chatgpt-official-apk-audit.md)
- [Provider × plan matrix](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)
- [Historical SIWC technical closeout](../../docs/session-log/2026-12-10-chatgpt-siwc-technical-closeout.md)

## Исторические SIWC результаты — не активный маршрут

- Ранее существовали SIWC/AuthBridge source implementation и regression tests.
- На устройстве наблюдался token endpoint HTTP 400 `invalid_grant`; точная причина не классифицирована.
- Eligibility blocker для ChatGPT Free на старом SIWC route и HTTP 400 `invalid_grant` — разные вопросы. Не объяснять 400 отсутствием Free entitlement.
- Старые Plus/Pro SIWC inference и quota attribution не подтверждены.
- Эти результаты сохранены для истории; не возобновлять SIWC без нового owner-approved решения и существенно новых доказательств.

## Правила работы

- Все новые действия фиксировать в [PROGRESS.md](PROGRESS.md) и общем [session ledger](../../DSH-SESSION-LEDGER.md).
- Разделять APK analysis, source tests, CI, APK packaging, Android runtime и live consumer inference. Один уровень не доказывает другой.
- Не записывать токены, cookies, пароли, authorization codes, PKCE verifier или другие секреты.
- Не устанавливать APK и не менять устройство, аккаунт, сеть, регион, время или настройки без прямого указания владельца.
- Не объявлять ChatGPT готовым до подтверждения login, account/plan, models, real prompt, streaming, cancellation, continuity, credential lifecycle и quota attribution.


## Latest audit status — 2026-12-16

The corrected per-DEX APK audit run #6 completed successfully. Artifact 17000352607 (4,250,846 bytes; SHA-256 1752bfbd28450507e48ca6ac865a5f65057c283bab427983161fc93f8983b267) contains 2,760 redacted priority Java sources from 11 DEX. All 2,760 source-index hashes match. JADX emitted 89,554 sources, but the first nine DEX returned nonzero exit codes; treat this as broad, imperfect decompilation.

Confirmed leads now include the package-derived OAuth callback and conditional app_hash, authorization-code + PKCE/state/nonce construction, oauth/token exchange and ID-token validation, Auth0 credential/DPoP storage structures, two distinct Play Integrity paths, redirect header sanitization, and SSE-to-WebSocket handoff metadata. Exact OAuth client ID, token request serializer, credential backend, main conversation request schema, integrity-token transport, cancellation and quota attribution remain unresolved. Details and source hashes are in docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.

Expanded dependency-aware run #7 is in progress in the evidence repository (run 49803958202, job 153443036248). It is intended to include the missing config, token/network, storage, integrity and conversation dependencies. Do not start provider implementation until that evidence and the Official App → DSH gap matrix are complete. No ChatGPT consumer adapter exists yet.


## Run #7 / run #8 correction — 2026-12-16

The previous paragraph saying run #7 was in progress is superseded. Run #7 (49803958202) completed FAILURE after decompiling all 11 DEX: the dependency exporter attempted to unpack a 2-tuple into three variables. Its 13,126-byte artifact is diagnostics only and contains no priority source export. The exact traceback and artifact digest are in the append-only audit checkpoint.

The exporter was fixed in evidence repository commit 1674c0b6db0f46fd54ee0371167adf9020e688da. Run #8 (49811473424) is running on that SHA. APK reconstruction/hash/ZIP and Java/JADX setup passed; per-DEX decompilation is still running. No ChatGPT provider source implementation or live consumer inference has been completed.


## Current continuation checkpoint — 2026-12-16T14:37Z

The latest source review has moved beyond the earlier OAuth/token callsite notes. The official app's OAI platform interfaces now confirm Browser/Codex auth method declarations, renewable-session callbacks, authenticated account-scoped API/WebSocket contracts, cancellable streaming requests, and an SSE→WebSocket handoff trigger. These are native bridge contracts; concrete Valdi callbacks and their relation to consumer ChatGPT inference are still unproven.

The updated evidence-based DSH gap matrix is [here](../../docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md). Current active evidence workflow: run #12, ID 49819133967, in webmany1985-a11y/telefon-kanal at exact SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25; APK/hash/ZIP, Java 17 and JADX verification passed, DEX decompilation remains in progress, no artifact yet. After that run finishes, extend the read-only export to inventory/extract bounded embedded JS/JSON/config assets; DEX-only export does not contain the concrete Valdi callbacks.

No authenticated ChatGPT consumer adapter or live Free inference exists yet. Do not treat Browser auth, Codex, Anonymous, SIWC, or interface signatures as proof of the required consumer account route.


## Latest official APK / Valdi audit checkpoint — 2026-12-16T16:44Z

The embedded APK audit succeeded on evidence repo run #12 (49848248026, SHA 7df39c2e2e8c91a817d5bc1ff75c674394a11f14); artifact SHA-256 54e0140990d1195271203f2d75f453f462c6e3b98678c863728705a1d56df0a1. Confirmed account-check route, session credential recovery categories, native renewable-auth bridge, native API send/stream, SSE and WebSocket lifecycle contracts. Full details and unresolved gaps are in the active task checkpoint, gap matrix, and APK audit log.

The 500,000-string export ceiling was reached and complete source recovery is not claimed. Scanner refactor run #13 failed with an UnboundLocalError; the fix is evidence-repo commit a9d38a77c3c41785393ed065f1688441fb39d2c5. Run #14 49849716513 is the pending verification. No DSH provider runtime code or live account inference changed.


## Native API host and conversation streaming findings — 2026-12-16T16:47Z

The DEX audit identifies defpackage.qdx as the concrete AuthenticatedValdiApiService implementation. It validates safe relative /backend-api paths, applies host-side policy, maps OAIAPIRequest to the native HTTP stack and exposes unary/stream callbacks through ndx/pdx/mdx. The account-service contract exposes accountUserId, workspaceId, apiOrigin, scope, revalidate and authenticated WebSocket connect. Conversation stream handoff metadata recognizes resume_sse_endpoint and subscribe_ws_topic. DPoP-related local storage uses AndroidKeyStore AES/GCM and P-256 keys.

Important correction: dng is a synthetic multi-purpose dispatcher, not the API network wrapper. classes3.dex was partially decompiled (JADX OOM at 72%) but dng was exported; the overall per-DEX workflow passed while one DEX remained partial. Full source and evidence details are in the active task, gap matrix and audit log. Run #14 Valdi string inventory succeeded with 477,542 rows covering all 119 modules, but the compiled binary modules were not reconstructed into full JS source. No DSH provider runtime or live inference was changed.


## Native Browser authentication contract — 2026-12-16T16:53Z

The official app defines separate Browser and Codex authentication methods and capability flags. Browser sign-in and renewable session lifecycle are distinct native interfaces: signIn, restore(sessionId), accessToken(sessionId, rejectedAccessToken) and clear(..., revokeRefreshToken). The native AuthRepository persists credentials, binds tokens to user/account IDs, performs DPoP-aware refresh and workspace token exchange with an explicit chatgpt_account_id mismatch check. Endpoint strings found in the Sentry sanitizer are not active-call proof. Exact API method declarations remain pending the targeted ytp0 export. No DSH provider code or live account request changed.


## Consumer generation protocol and public-build distinction — 2026-12-16T17:02Z

The embedded ChatGPT client confirms GET /backend-api/models, POST /backend-api/sentinel/chat-requirements, POST /backend-api/f/conversation, Bearer + ChatGPT-Account-Id headers, primary_assistant message body, SSE streaming, resume token/stream_handoff handling and up to three resume handoffs. It also checks account model availability and maps 401/403/429 separately. Exact request and event schema are recorded in the active task and gap matrix.

Critical qualification: the analyzed APK's Android DeviceIntegrity implementation requires package com.openai.chatgpt.internal and an official-debug-signed internal build. Public Google Play package is com.openai.chatgpt. Internal attestation configuration must not be copied to DSH. The public package build has not yet been downloaded/audited; keep its auth/integrity behavior unconfirmed until that audit is done.



## Latest continuation checkpoint — 2026-12-16T22:02+03:00

The previous status blocks above are historical; this section is the current read-back:

- Verified public ChatGPT APK: package com.openai.chatgpt, version 1.2026.342 / 2634224, base SHA-256 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0, 11 DEX.
- Public OAuth auth-code/PKCE flow, package-derived callback, account-check, secure native session restore, bearer/account headers, token-expiry retry categories, model catalog, sentinel requirements, direct conversation POST, SSE resume, file upload/download and conversation history are now traced from the public DEX/Valdi source. Standard browser login does not include app_hash; that field is conditional to another first-party branch.
- Quota paths and methods are confirmed from yrp/u7y: GET /backend-api/wham/usage with OAI-App-Brand: chatgpt; POST /backend-api/wham/rate-limit-reset-credits/consume with body fields redeemRequestId (string) and creditId (nullable string). Usage response decoding, reset-credit response meaning and Free-plan eligibility remain unknown. Callgraph identifies the caller methods; run 15 reverse-reference source export is pending.
- Evidence DEX debug run 49873947466 / job 153691332849 completed per-DEX decompilation and source export; redaction/validation step 8 is in progress. No artifact is available yet. Earlier log retrieval failed with HTTP 404; this was a tool-observability error, not a workflow failure.
- DSH Host adapter extension point is confirmed through LlmAdapter and llm.registerAdapter. The SIWC provider is only a static design reference and remains inactive. Generic custom-provider settings support only OpenAI Completions/Responses and Anthropic Messages with static key references; they cannot implement consumer account/session lifecycle.
- The inspected public Android request has no external DSH tools schema, and the bounded search of all 119 Valdi modules plus the targeted DEX export found no tool_choice/tool_calls/function_call contract markers. The DSH goal allows controlled orchestration for providers without native tool calling; a prompt/parse/dispatch/follow-up candidate is documented but not implemented or verified.
- App replacement is a product delivery requirement, but the exact package/install/signing mechanism is not recorded in the current canonical files. Do not assume a same-package or separate-package solution, and do not change the device or package/signing configuration.
- No DSH provider runtime source, device, account or settings were changed; no live ChatGPT account request or generation was made.

Next: recover the DEX debug artifact; inspect p68.f and auth serializers; reverse-reference yrp/u7y and trace usage response; then design/test controlled orchestration against the shared DSH tool gateway before deciding the consumer adapter's final scope.



## Newer DEX debug checkpoint — 2026-12-16T22:06+03:00

Run 14 (49873947466) completed successfully, including per-DEX JADX debug dumps, source export, redaction and artifact upload. Artifact 17038290516 is SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06. Its recovered p68.f dump confirms the OAuth token endpoint and DPoP timestamp correction retry; p68.g refresh and p68.h revoke paths are identified, but generated serializer companions and the tp request-builder class were not included.

The evidence exporter was expanded in commit 134e892aaee475087cbefd6c588802ea4fc9181a to include those exact classes and reverse-reference callers for yrp/u7y. Run 15 (49880064056) is in progress. Do not treat run 14's missing serializer files as absent from the APK; they were not selected for export.



## 2026-12-16T22:13+03:00 — Corrected Android consumer API base host

The public APK's OAIAuthenticationController constructor defaults its baseUrl to https://android.chat.openai.com on native platforms and https://chatgpt.com on web platforms (unless an explicit baseUrl override is injected). It constructs the HTTPClient from that baseUrl. ChatGPTConversationApiClient/ChatGPTDirectResponseClient use the session apiService, so the inspected Android account-check, model catalog, sentinel requirements, conversation, history and file routes are relative to the native default host https://android.chat.openai.com. OAuth token exchange remains on https://auth.openai.com.

Do not copy the DSH openai-codex bridge's https://chatgpt.com host into the Android consumer adapter: that is the Codex/web route and is separate evidence. Also do not classify the separate android.chat.openai.com/ces/v1 string as an inference endpoint; its purpose remains unknown.



## 2026-12-16T22:13+03:00 — Capability contract needs native-versus-orchestrated tool distinction

Patch 0117 currently defines ModelCapabilities.toolCalling as supported/unsupported/unknown, alongside streaming, cancellation, imageInput, fileInput, reasoning and contextWindowTokens. It has no field describing whether tool execution is native model function-calling or DSH-controlled orchestration.

If the ChatGPT consumer adapter uses the approved prompt/parse/dispatch/follow-up orchestration candidate, do not report native toolCalling=supported. Keep native toolCalling unsupported (or unknown until verified) and extend the provider-neutral capability contract with an explicit mode/capability such as toolCallingMode=native|orchestrated|unsupported|unknown or toolOrchestration=CapabilitySupport. The UI can then truthfully distinguish model-native function calling from DSH-managed orchestration. This is a design requirement, not yet implemented.



## 2026-12-16T22:16+03:00 — Verified Auth0 DPoP key alias and Android Keystore lifecycle

The run-14 DEX source confirms the DPoP signing key is not stored as plaintext in either token cache or Valdi session record:
- Auth0 SDK token cache is Android SharedPreferences named com.auth0.authentication.storage. Its records include access_token, refresh_token, id_token, token_type, expires_at, scope, auth_session_logging_id, refresh bookkeeping and key_pair_alias.
- ci8.E reads the key_pair_alias from the Auth0 cache and calls py2.c(alias). py2.c retrieves the existing key pair through gax.f(alias), which loads an AndroidKeyStore PrivateKeyEntry.
- If a key pair must be created, py2.b calls gax.d(alias), which generates an EC key pair in provider AndroidKeyStore using secp256r1 and SHA-256. The private key remains in Android Keystore; only the alias is stored in the Auth0 cache. The key can be deleted through gax.e(alias).
- Separately, Valdi OAICredentialStore uses PersistentStore namespace com.openai.valdi.authenticated_session with enableEncryption=true, disableBatchWrites=true, userId and ForegroundOnly access policy. It stores a bootstrap record with nativeSessionId OR accessToken plus account/session metadata; web uses memory storage and Android fails closed when secure storage is unavailable.

These are two different storage systems. Do not describe the Auth0 SharedPreferences cache as the Valdi encrypted store. DSH must create and persist its own DPoP key and its own secure session; no official token or private key was copied or reused.



## 2026-12-16T22:17+03:00 — Historical SIWC invalid_grant is separate from ChatGPT refresh recovery

The historical HTTP 400 invalid_grant events in the DSH ledger belong to the earlier SIWC authorization-code exchange path. The newly recovered public Android ChatGPT DPoP clock-correction retry is explicitly limited to the refresh-token DTO zvz0 and depends on a server Date/DPoP timestamp skew; no equivalent automatic retry for the authorization-code DTO sn8 is confirmed. This finding does not explain or reclassify the old SIWC invalid_grant events. Do not attribute them to DPoP clock skew or Free entitlement without matching request type, DPoP iat, server Date and error evidence. Keep SIWC inactive.



## Latest evidence checkpoint — 2026-12-16T22:36+03:00

- Exact public Android OAuth client ID and package-derived callback are source-confirmed. The callback is internal to the official app; no exported token broker or credential-sharing service exists.
- A single non-interactive authorize probe returned HTTP 400 `invalid_authorize_request`, type `invalid_request_error`, with no `error.param`. It used a loopback redirect and did not reproduce the official package-derived callback/app metadata; it does not prove redirect rejection. No further live authorize probes are planned.
- Native Android consumer API base defaults to `https://android.chat.openai.com`; OAuth token exchange uses `https://auth.openai.com`. The web/Codex host `chatgpt.com` is separate.
- DPoP refresh recovery, P-256 Android Keystore key storage and request construction are traced. Exact signature algorithm and complete nonce challenge transport remain pending helper export.
- Quota methods are confirmed: GET `/backend-api/wham/usage` with `OAI-App-Brand: chatgpt`; POST `/backend-api/wham/rate-limit-reset-credits/consume` with `redeemRequestId` and nullable `creditId`. Response semantics and Free eligibility remain unknown.
- DSH Host grants are stored in plaintext `$DSH_HOME/.credentials.yaml` inside the app-private rootfs; Android `allowBackup=false` excludes rootfs from backup. This is not application-level encryption. The separate FlutterSecureStorage/ProviderKeyVault is a recovery copy for custom API keys. A ChatGPT provider needs a secure credential backend decision before persisting refresh tokens; DPoP private key stays in Android Keystore.
- The official OSS SIWC/dynamic-agent route is inactive for the current Free target: published eligibility names Plus/Pro and the route is Responses API plan usage, not ChatGPT conversation access. Historical SIWC failures remain separate.
- No native tool schema was found in the bounded APK audit. Controlled DSH tool orchestration remains a candidate; capability metadata must distinguish native tool calling from orchestrated execution.
- Evidence run 49880064056/job 153712938232 is in redaction step 8 after source export; targeted helper run 49884093134/job 153727227524 is in single-class debug step 6. Run 17 artifact 17038352455 confirms quota methods/DTOs and request attributes.
- No DSH provider runtime, device, account or settings were changed; no live ChatGPT account request or generation was performed.

Next: inspect run 15 caller-source artifact and run 18 DPoP helper output; complete DPoP signature/nonce and quota response/caller maps; then implement a mock-tested ChatGPT adapter against the existing DSH LlmAdapter and tool gateway.


## Current checkpoint — 2026-12-21

- Official APK audit Runs #23, #29 and #30 are terminal and their targeted artifacts have been independently verified. Run #30 adds concrete DEVICE_KEY response fields, DPoP JWS header/claim fields, credits serializer fields and SSE/WebSocket handoff metadata. The remaining exact serializer and conversation callsite gaps are tracked in [PROGRESS.md](PROGRESS.md) and the 2026-12-21 checkpoint.
- Official APK audit Run #31 is now running against only the remaining challenge/usage serializers and conversation request/event callsites; it does not repeat Run #30 targets.
- DSH CI #1607 completed successfully for runtime-only validation: all 126 patches applied, Kotlin compilation, DPoP/DEVICE_KEY JVM tests and ARM64 runtime build passed. Its 48 Node tests belong to the existing OpenAI subscription path (the current route scope is Codex/SIWC), not the separate Android ChatGPT consumer adapter. The host smoke used a synthetic grant, exercised Codex/Anthropic and logged that OpenAI channel initialization failed. No live consumer login or inference was performed.
- Patch 0125 provides a native AndroidKeyStore-backed consumer grant/DPoP bridge, and patch 0126 adds DEVICE_KEY proof primitives. These are storage/crypto primitives only. The runtime starts the consumer bridge only when `chatgpt-consumer/provider.mjs` exists; that provider file is still absent. No finished ChatGPT consumer adapter exists.
- The subscription UI diagnostic is continue-on-error. Its six failures are legacy `chatgptOfficial`/`openai-siwc` fixtures, not active consumer-adapter regressions. The current consumer UI has no end-to-end implementation test.
- No live OpenAI request, real consumer login, device operation, APK packaging/signing/install, or package identity change has been performed.

**Immediate next step:** complete and verify Run #31, then close the auth/quota/stream gap matrix before implementing a mock-tested `chatgpt-consumer/provider.mjs` against the native secure store bridge and existing DSH `LlmAdapter` contract.


- CI scope clarification: the 48 Node tests from CI #1607 are the existing OpenAI subscription/SIWC Responses-adapter suite, not the Android ChatGPT consumer adapter. The `OpenAI channel initialization failed` log is emitted by the legacy SIWC initializer in `auth/index.mjs` (`openSiwcStore` / `createSiwcOAuth` / `registerSiwcProvider`); it is not evidence that a consumer adapter was initialized or failed.


## Latest audit status — 2026-12-21 (supersedes older run checkpoints above)

The current official-APK investigation is recorded in `PROGRESS.md`. Run #49 (telefon-kanal 50866053478) completed successfully; its targeted artifact was digest-verified and recovered the polymorphic step mapping `token_exchange -> nhc1(mhc1)` and `token_response -> xhc1(thc1)`. The payload classes' serialized wire field names and token semantics are still unknown. The successful-response path parses a required `ug8` next-step state plus optional `eaz` additional data into `tn8`; this does not establish access/refresh token lifecycle.

Run #50 (telefon-kanal 50867776553) is currently IN_PROGRESS, expanding the static audit to `whc1`, serializer companions/descriptors, response-envelope types and `xep0`. No official consumer `provider.mjs` or auth coordinator is present in `providers/chatgpt`; `providers/chatgpt-anon` is a separate historical anonymous-protocol implementation and is not the active consumer-account route. No live login, token exchange, inference, APK install or device/account change has been performed.


### Latest validation — Run #1662 (2026-12-22)

Run [#1662](https://github.com/webmany1985-a11y/qwen/actions/runs/51012682295) completed with `success` on commit `3e2e68f254102f0c44c3fd3af1da15ff7ada59d9`. All 134 patches applied; Kotlin compile, DPoP key/proof tests, Node 22 and Node 24 OAuth/SIWC tests, subscription API contract, focused UI regressions, localization, same-session provider switching, client capability contract and real DSH AuthBridge smoke passed. DEVICE_KEY response DTO regression tests passed on both Node versions.

The full subscription UI diagnostic remains explicitly non-blocking and reported 36 passed / 6 failed. Those six failures are stale official-OpenAI UI fixtures that still expect the retired shared-sheet/catalog/plan presentation. The focused current ChatGPT retry and secret-prompt tests passed. The `[siwc-tests]` run skipped Android runtime packaging and all release steps; it did not produce an APK.


## Current checkpoint — 2026-12-22 (Run #1664 / patch 0136)

- Ordered patch chain is now 136 patches. Run [#1664](https://github.com/webmany1985-a11y/qwen/actions/runs/51014341781) succeeded with 135 patches: token request DTO builders/tests passed on Node 22 and Node 24 (combined 134 tests, 133 passed, 0 failed, 1 skipped). This is not a live token exchange.
- Patch 0135 adds pure authorization-code, refresh-token and revoke request DTO builders. The token endpoint is source-confirmed as `https://auth.openai.com/oauth/token`; official token requests add `oai-uit: True`, optional `DPoP`, and optional `ChatGPT-Account-ID`. The official client uses a refresh-only one-retry Date-based DPoP clock correction under bounded conditions; DSH's production token coordinator and this retry are not yet implemented.
- Full public-perdex source resolves the key-scope question: UUIDv4 is persisted in the account credential as a local AndroidKeyStore alias; the same P-256 signer is used for DPoP and DEVICE_KEY. DSH's account-scoped shared-key design is aligned. Credential replacement/rotation cleanup remains open.
- Patch 0136 repairs the legacy official-OpenAI UI test fixture by explicitly providing the live read-list connection required by `officialChatGptStatusProvider`. Run [#1667](https://github.com/webmany1985-a11y/qwen/actions/runs/51018094693) failed before tests because the first patch version targeted the wrong helper file; the corrected patch now applies successfully in Run [#1668](https://github.com/webmany1985-a11y/qwen/actions/runs/51018910181), which is still running. Do not mark the six UI diagnostic cases fixed until its test step is green.
- No production Consumer provider registration/auth coordinator, approved DSH OAuth client/callback, live ChatGPT login or inference is confirmed. No APK was built by these tests-only runs.


### Run #1668 — 2026-12-22 final validation

[Run #1668](https://github.com/webmany1985-a11y/qwen/actions/runs/51018910181) completed SUCCESS with all 136 ordered patches. Kotlin source compilation, DPoP key/proof tests, Node 22 and Node 24 OAuth/SIWC suites, subscription API contract, full subscription UI suite, retry/secret-prompt/provider diagnostics, Russian localization, same-session provider switching and capability contract all passed. Patch 0136 fixed the legacy UI test fixture by providing the live read-list connection required by official ChatGPT status resolution; the six prior UI diagnostic failures are resolved without changing runtime authorization.

This was a `[siwc-tests]` run: APK build, packaging, verification and release steps were skipped. No APK was produced. Production Consumer auth/session coordinator, approved DSH OAuth registration/callback, live ChatGPT login and inference remain unverified.


### 2026-12-22 — Run #50 token-response serializer audit and Run #60 runner outage

- Downloaded and inspected `telefon-kanal` Run #50 artifact `17467043951` (8.3 MB; artifact digest `sha256:85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`). Original base APK hash remains verified as `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Recovered additional native onboarding wire structure: polymorphic step envelope serializer has `type`, `payload`, optional `errors`. `token_exchange` maps to `nhc1` whose required payload object `mhc1` contains one required string `code`. `token_response` maps to `xhc1` whose required payload wrapper `thc1` contains nested `whc1` token-response data.
- The nested `whc1` DTO has seven serialized properties: two required strings, then optional string, optional integer, two optional strings, and optional long. The serializer companion `uhc1` (which defines their exact wire names and field-to-type mapping) was not included in the Run #50 artifact, so token/expiry field semantics and names remain unknown. Do not interpret these fields as access/refresh tokens or implement a guessed response parser.
- This confirms the Android app's internal first-party onboarding state machine, not a supported DSH third-party OAuth contract. DSH must not copy official package-bound client identity or assume that replaying these first-party steps is authorized.
- Targeted evidence Run #60 (`51025623283`) was triggered with the serializer/handler target list but failed before runner allocation; no steps/log blob were produced. This is the same infrastructure failure pattern as Runs #57–#59, not a source/decompilation failure. Stop automatic retries until runner allocation recovers.
- Run #1669 (`51018967950`) also completed SUCCESS with all 136 patches and the same tests-only gates as #1668; it is a repeat validation, not an APK build or a new production integration milestone.


### 2026-12-22 — DSH host registration boundary recovered

- Audited the pinned DSH source at `ccch1mneyyy/dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029`. `app/assets/engine/auth/index.mjs` constructs the existing `AuthBridge` and independently initializes only the SIWC OAuth/store/provider path. It does not open the new ChatGPT Consumer store or register `openai-chatgpt-consumer`.
- The existing `AuthBridge` `PROVIDERS` allowlist is specifically `openai-codex` and `anthropic`; those flows delegate to `ctx.authorization.begin` and the `llm-pi-ai` credential namespace. SIWC is a separate special case. Adding Consumer to this allowlist would incorrectly route it through a missing `llm-pi-ai/openai-chatgpt-consumer` flow and store, so do not do that.
- Patch 0125's native Consumer socket is intentionally mounted only when `chatgpt-consumer/provider.mjs` exists. Patch 0131's `adapter-core.mjs` already provides the LlmAdapter behavior but explicitly expects a host-specific registration module to inject `LlmAdapter`, `LlmError`, account selection and the native store. The missing integration point is therefore a distinct Consumer auth/registration path, not another Codex route.
- A valid implementation needs a separately authorized DSH OAuth client and redirect URI, a confirmed authorization URL/parameter contract, token response serializer field names/semantics, and an account selection/sign-out lifecycle. Official Android package-bound client identity and callbacks must not be copied. Without those inputs, wiring a guessed OAuth flow would be unsafe and likely fail at `invalid_grant`.
- Current source evidence is sufficient to specify the host registration seam, but not to implement or claim live Consumer login. Keep provider disabled/absent until the OAuth client registration and response contract are grounded.


### Route-decision precedence correction — do not revive DCR/browser OAuth

The host-registration audit above identifies the missing DSH seam; it does **not** authorize a new Dynamic Client Registration or generic browser-OAuth solution. The owner-approved decision in `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` explicitly excludes SIWC/DCR/browser OAuth as the active solution. The next research task is to finish the official public-app auth/client-identity and callback analysis, then establish whether there is a legitimate non-impersonating route for DSH. Do not reuse the official Android client ID, package-derived callback, signing identity or app-hash. If no supported route exists, record the exact blocker and proceed only with the reserved client/protocol compatibility investigation; do not silently substitute DCR. Token DTO builders remain isolated, tested building blocks and are not permission to send requests with an unapproved client identity.
