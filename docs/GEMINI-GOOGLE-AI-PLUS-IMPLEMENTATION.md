# Gemini + Google AI Plus — implementation handoff

## CURRENT DECISION — 2026-12-10: Antigravity is not the target

**Status: BLOCKED.** The controlling requirement remains Google AI Plus/account-plan inference in DSH without Antigravity entitlement, Antigravity quota, or Antigravity-only location restrictions. Antigravity ACP/MCP is retained only as diagnostic history. Do not continue it as the selected Gemini provider implementation.

The earlier token-first research direction does **not** authorize extracting/reusing credentials from Antigravity or Gemini CLI, calling their private model endpoints, or reusing another partner's OAuth client. Only a Google-supported OAuth client + entitlement contract explicitly available to DSH and Google AI Plus would qualify. On 2026-12-10 no such route was identified:
- Antigravity ACP uses Antigravity's backend and was denied by server-side BY location eligibility (403); prompt attempts separately hit Individual quota reached (429).
- The discovered token store and HTTP 200 catalog were Antigravity-specific; currentTier/paidTier values were not obtained and no direct-token prompt was run.
- Google's AI Ultra third-party pilot excludes AI Plus/Pro and DSH; partner OAuth credentials are client/allowlist-specific.
- AI Studio plan linking does not expose AI Plus quota to external developer usage. Gemini API/Vertex are separate billing and are not substitutes.

Preserve prior ACP code, tests, CI and phone logs as historical evidence only. Do not restore the raw token proxy, bypass location gates, or build another APK for this route. Full evidence and contradiction audit: `docs/session-log/2026-12-10-gemini-antigravity-exclusion-correction.md`.


Last verified: 2026-12-10. This is the dedicated continuation note for the controlling DSH goal. Read together with `DSH-PROJECT-CONTEXT.md` and `DSH-SESSION-LEDGER.md` before any future work.

## Goal

## ГЛАВНАЯ ЦЕЛЬ DSH: авторизованный доступ Google AI Plus через самостоятельно используемые токены

**Единственная целевая задача этой ветки работ:** добиться, чтобы DSH использовал именно авторизованный доступ пользователя по его подписке **Google AI Plus**, а не entitlement, квоту, тарифную классификацию или региональные ограничения **Google Antigravity**.

**Предпочтительный технический способ, который уже выбран для исследования и реализации:** найти и безопасно извлечь OAuth-учётные данные уже авторизованной Google-сессии; определить фактический источник, формат, scopes/audience, срок действия и механизм refresh; затем самостоятельно передавать/использовать эти credentials внутри DSH через отдельный provider/runtime adapter, без обязательного запуска ACP и без привязки к Antigravity entitlement. Токены должны обрабатываться только локально и защищённо: не выводить, не логировать, не коммитить и не отправлять в диагностические отчёты их значения. В Git фиксировать только редактированные метаданные и результаты тестов.

**Критерий успеха:** DSH выполняет реальный Gemini-запрос с авторизованными полномочиями Google AI Plus, причём запрос не расходует Antigravity entitlement и не получает отказ из-за Antigravity-only региональной проверки. OAuth login, наличие токена, успешный refresh, HTTP 200 каталога моделей или сборка runtime сами по себе успехом не являются. Нужен подтверждённый inference в DSH; затем — реальный безопасный DSH MCP tool round-trip.

**Важное техническое разграничение:** наличие токена в Antigravity-хранилище ещё не доказывает, что он предоставляет доступ Google AI Plus вне Antigravity. Необходимо установить, какой именно credential/token нужен целевому сервису, его audience/scopes и endpoint. Если найденный токен обслуживает только Antigravity (daily-cloudcode-pa.googleapis.com, ideType: ANTIGRAVITY, loadCodeAssist/Antigravity model catalog), он не удовлетворяет цели, даже если его удалось извлечь и обновить. Это промежуточный источник/эксперимент, не конечное решение.

Не подменять эту задачу Gemini Developer API/AI Studio API key, Vertex AI billing, Antigravity ACP/CLI quota или другим платным тарифом. Не менять регион, VPN, сеть, настройки аккаунта/телефона; не устанавливать APK без отдельного согласия.

This document is controlled by the token-first objective above. The former Antigravity ACP integration and its quota/location results are retained as diagnostic history only; they are not the target entitlement path.

## Existing implementation to preserve
Repository: `webmany1985-a11y/qwen`; branch: `dsh-go-russian-integration`.
Current patcher blob last fetched: `dsh-go-russian/scripts/apply-antigravity-acp.py` SHA `5e0433bb04a2e9536c4d9b1ea56b871d061b4b6f`.

The patcher pins `dsh-antigravity-acp@0.3.8` upstream commit `62be14f86eef3f3805fdb1dee86072eec6faf5fa` and Google Antigravity CLI 1.5.27. It uses the official `agy acp` interface and has an explicit two-phase Android OAuth flow:
- `antigravity-login`, `antigravity-login-finish`, `antigravity-login-cancel` commands;
- ACP `authenticate` remains pending while the private browser URL is handed from PRoot to Flutter;
- only HTTPS `accounts.google.com` URLs are accepted; URL content is not logged; the private URL file is removed on reset;
- Flutter opens Custom Tabs/external browser and calls finish/cancel on the same temporary DSH session;
- ACP 0.3.8 `selectThinkingLevel` is retained and receives DSH `reasoningEffort`;
- `serviceAccessVerified` prevents provisional ACP model options from being advertised as usable before a successful `end_turn`;
- DSH tools are exposed through a loopback HTTP MCP bridge with a random bearer token, schema validation, exact hashed tool names and restricted custom ACP agents; native Antigravity tools are disabled for DSH tool sessions;
- official CLI binary/harness remains unmodified; customization is via supported custom agents/MCP and ACP.

## R34 evidence
R34 final APK workflow run ID: `48504639850`; source/trigger commit: `8bb2314c65fee5ade4010e1ee233bd70162ed7c7`; job ID: `149007282840`.
The workflow log confirms it checked out exactly that commit. All 48 job steps succeeded, including 113 source patches, ACP 0.3.8 integration, ARM64 runtime, packaged ACP verifier, Android browser-shim smoke, official CLI ACP initialize/OAuth URL handoff, host DSH auth bridge smoke, Android engine-upgrade tests, APK packaging and release.
Key markers: `ANTIGRAVITY_ACP_ROOTFS_OK package=0.3.8 cli=1.5.27 http_mcp=bridge`; `ANDROID_BROWSER_SHIM_SMOKE_OK private_file=0600 google_host_only=url_redacted binder=not_exposed`; `AGY_ACP_INITIALIZE_OK protocol=1 oauth-personal=true http-mcp=true`; `AGY_ACP_OAUTH_XDG_OPEN_OK`; `AGY_ACP_DSH_BRIDGE_AGENT_OK native_tools=none inherit_mcp=true http_mcp=true`; `ANTIGRAVITY_DSH_MCP_BRIDGE_OK transport=http auth=loopback tool_roundtrip=true`.
These are CI/source/package tests. They do not execute a real Google account login, do not consume/check the user's entitlement, and do not prove a live model-generated DSH tool call.

On the installed R34 device, ACP authenticated through the existing keyring (`authenticated via keyring`, `authenticated successfully`). Real `session/prompt` requests reached the Antigravity backend but failed with `ResourceExhausted / HTTP 429 / Individual quota reached`; the reported reset interval was about 116h52m at capture time. `tools/list=0`, `tools/call=0`: model execution stopped before tool selection. A separate raw Google FetchConfig response was `PERMISSION_DENIED (403): location not eligible`, detected location BY. These are two distinct backend blockers.

## What the current Google AI Plus entitlement actually provides
Official Google Antigravity Plans: https://antigravity.google/docs/plans/
Official Antigravity FAQ: https://antigravity.google/docs/faq/

- Google AI Plus users are grouped with users who are not AI Pro/Ultra: Antigravity baseline quota refreshes weekly. Pro/Ultra get higher quotas refreshed every five hours; only Pro/Ultra have the documented overage-credit path.
- Google FAQ explicitly says Free and Google AI Plus users must upgrade to AI Pro/Ultra for higher Antigravity quotas.
- Therefore R34's weekly-looking 429 is consistent with the shared Free/AI Plus Antigravity baseline. It may have been the account's AI Plus-backed Antigravity quota, but the 429 cannot distinguish whether the backend recognized Plus or Free because both share that quota cohort.
- The same FAQ documents supported ACP/CLI/custom-agent/MCP interfaces and states restrictions on directly using OAuth entitlements outside the official runtime, modifying/bypassing the harness, or using it as a raw model proxy. Treat these as Google's stated policy and a material risk to assess—not as a user instruction to abandon the direct OAuth-token route. Both supported ACP and authorized token-to-runtime approaches remain research candidates; compare feasibility, security, stability, and policy risk before choosing.
- Official ACP integration docs: https://antigravity.google/docs/ide/extensions/acp/.
- Google Antigravity's supported-country list does not include Belarus. Google AI Plus membership eligibility list also does not include Belarus: https://support.google.com/googleone/answer/16548195. This matches the R34 FetchConfig 403 detected BY. Do not spoof or bypass geographic eligibility; if Google is misclassifying the user's country, only official Google account/region review can resolve it.

## Other possible routes and their limits
1. **Official Antigravity ACP (current path):** only identified route that can consume Antigravity plan entitlement while presenting a supported ACP UI to DSH. Google AI Plus receives the lower weekly quota cohort, and current server-detected BY location is ineligible. Preserve this path and correct code defects, but no code change can remove a real server-side geo restriction or restore an exhausted weekly quota.
2. **Google AI Studio subscription allowance:** Google announcement https://blog.google/innovation-and-ai/technology/developers-tools/google-one-ai-studio/ says the increased AI Studio usage benefits are for Google AI Pro and Ultra, not AI Plus. The allowance is for the AI Studio web interface, not external apps.
3. **Gemini API key / Vertex AI:** supported programmatic APIs, but direct API requests are billed/managed through Google Cloud; they do not consume Google AI Plus subscription quota. Not an acceptable substitute for the user's stated objective unless the user later changes the requirement.
4. **Gemini CLI OAuth reuse in DSH:** Google Gemini CLI FAQ https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/faq.md warns that piggybacking Gemini CLI OAuth in third-party tools violates its terms. Do not use this as a workaround.
5. **Gemini web-app browser automation:** no established supported subscription API; Google Gemini Apps community response https://support.google.com/gemini/thread/474750546/can-an-ai-agent-operate-the-gemini-web-app-on-my-behalf-terms-vs-robots-txt says low-volume/user-directed automation does not itself establish permission. Treat as high-risk/unconfirmed and not production-ready.
6. **Google AI Ultra third-party participating apps:** Google documents this separately for Ultra; it is not an AI Plus entitlement and is not the current user's plan.

Google AI Developer forum answer on subscription quota vs Gemini API: https://discuss.ai.google.dev/t/question-official-way-for-a-third-party-desktop-app-to-use-a-users-google-ai-pro-ultra-subscription-with-gemini/199349.

## Next engineering work — token-first priority

1. Continue from the existing credential discovery. The phone confirmed a candidate file at ~/.gemini/antigravity-cli/antigravity-oauth-token (587 bytes, mode 0600); do not print its contents. Inspect only redacted structure/key names/types and expiry metadata. Compare it with OS keyring-backed credentials and any other authenticated Google stores actually present in the DSH runtime.
2. Identify the token's issuer, OAuth client, scopes, audience/resource, refresh grant and intended backend. A Google identity token or an Antigravity access token is not automatically an AI Plus inference credential.
3. Trace the target service independently of Antigravity. Reject any candidate route that calls daily-cloudcode-pa.googleapis.com, loadCodeAssist, Antigravity model catalog/generation methods, or sends ideType: ANTIGRAVITY as the supposed AI Plus route.
4. Implement a standalone DSH credential reader + refresh lifecycle + provider adapter only after the actual credential/backend contract is established. Keep secrets in protected local storage/in-memory only; redact all diagnostics.
5. Add regression tests for store parsing, token refresh/expiry/revocation, missing scopes/audience, endpoint routing, safe redaction and failure mapping. Run source validation and runtime-only CI; do not build diagnostic APKs.
6. Acceptance requires a real Gemini response in DSH using the Google AI Plus-authorized entitlement without consuming Antigravity quota or hitting Antigravity-only geo checks, followed by a real harmless DSH MCP tool round-trip.

The prior Antigravity ACP/CLI work remains in the repository as a separate experiment and diagnostic baseline. Do not describe it, or a direct token adapter that still targets Antigravity, as completion of the Google AI Plus objective.

## Non-negotiable continuation rules
- Never ask the user to repeat Google AI Plus, repo, branch, or architecture details already here.
- Never confuse AI Plus with AI Pro/Ultra, Google AI Studio API billing, ChatGPT Plus, or Qwen Plus.
- Never treat OAuth, model listing, a successful build, or bridge-only smoke as a working Gemini result.
- No diagnostic-only APKs/telemetry; no device/account/region/VPN changes without explicit permission.
- Append every meaningful action and exact result/commit/run/task ID to `DSH-SESSION-LEDGER.md`, and update `DSH-PROJECT-CONTEXT.md` when the controlling goal or architecture changes.


## Model access specifics for Google AI Plus
The current official Antigravity model table https://antigravity.google/docs/models/ says the Free & Google AI Plus cohort has Gemini 4 Hydrogen. Gemini 3.8 Flash was only available to that cohort until 30 November 2026 and is no longer included as of this handoff date (10 December 2026). Gemini 4 Neon and Gemini 4 Carbon require paid Google AI Pro or Ultra; Orchestrator is also unavailable on AI Plus. Plus and Free share the same weekly Antigravity quota; there is no Plus-specific five-hour refresh or overage-credit allowance. DSH should use server-default/Gemini 4 Hydrogen for AI Plus and must not expose Pro/Ultra-only models if the ACP catalogue unexpectedly includes them. First verify the actual pinned CLI/account model selector before implementing any filter; avoid hardcoding stale model names without tests.


## Earlier R30 live-device result (must not be lost)
The full-project handoff records a fresh user-initiated prompt on 2026-12-09 after the ACP SQLite ownership repair. All 87 conversation DBs were app-owned UID/GID 10406; DSH and ACP also ran as UID/GID 10406. The fresh ACP log `acp-server-20261209_093202-15412.log` confirmed initialize, authenticate, session/new and prompt submitted to Google (submit hook status OK), then generation failed with `HTTP 400 User location is not supported for the API use / FAILED_PRECONDITION`. Separate FetchConfig returned HTTP 403 `Your location is not eligible`, detected BY. No successful prompt_resolved occurred. Thus geo eligibility was already a proven prompt-time blocker before R34. R34 later added a second observed blocker: HTTP 429 Individual quota reached. Treat the location 400/403 and quota 429 as independent failures; do not reduce the R34 diagnosis to quota alone. The DB ownership issue had already been repaired and all 87 DBs were app-owned, so it is not the R34 cause.

The earlier R30 text-only setting was due to ACP 0.3.7 not advertising HTTP MCP. R34 moved to ACP 0.3.8 + official CLI 1.5.27; the R34 CI initialize smoke advertises HTTP MCP and validates the DSH bridge. Therefore the later `toolPolicy: bridge` migration is deliberate for the newer pinned stack, not an accidental reintroduction of the old 0.3.7 incompatibility. Current patcher still preserves exact DSH model IDs while routing unverified calls internally through `server-default`.


## 2026-12-10 — Safe backend error mapping added
The ACP 0.3.8 patcher now maps only explicit quota wording (`Individual quota reached`, quota/usage limit exhausted/reached/exceeded) to `ACP_QUOTA_EXHAUSTED`, and explicit location-ineligible/not-supported wording to `ACP_LOCATION_NOT_ELIGIBLE`. Generic `ResourceExhausted` without quota wording remains generic `ACP_RPC_ERROR` to avoid false positives. User-facing messages are safe summaries; raw RPC details, account identifiers, URLs and secrets are not surfaced. Regression test `dsh-go-russian/tests/smoke-antigravity-error-classification.mjs` covers quota, generic resource exhaustion, location, auth, generic errors and secret redaction.

Source validation CI run #88 / `48553240680` succeeded. Exact ACP 0.3.8 patch injection, smoke tests, OAuth parser/browser handoff, official CLI OAuth launch, Flutter source patching and Dart analyzer all passed (`No issues found!`). Patcher blob `c360da16146cdae1453d41f40ff6fb11075d477f`; test blob `559dd22eb5ec9639977cddcddcd288d8cd20efca`; workflow blob `4d10b5d5e92dfcfe226cd4b90ad5707e04d7dcd5`. No runtime or APK build occurred in this CI run and no device was changed. Next validation is a runtime-only build, no APK.


## Runtime-only integration validation in progress
ACP validation run #89 / `48553897246` completed SUCCESS after adding structured error-data tests. Runtime-only DSH integration run #714 / `48553897472` is running from test commit `74d47717c94693409c1ae6aeb7f873368d7629b3`. All 113 patches, exact-model regression, OAuth/SIWC tests, provider diagnostics and Russian localization tests have passed. It is currently building the ARM64 runtime (step 25). The `[runtime-only]` marker skips APK build/sign/package/release; no APK is being built or installed.


## 2026-12-10 — Direct OAuth credential path moved into implementation

The user reconfirmed that the intended direction is to make DSH use the already-authorized Google account through its OAuth credentials, rather than keep debating whether the direct-token approach should be considered. Treat direct OAuth credential handling as an active implementation workstream. Preserve the existing account session and refresh lifecycle; do not ask the user to repeat known project details. Never print or commit raw access/refresh tokens.

The pinned official Antigravity CLI 1.5.27 release changelog confirms that the CLI has both OS-keyring-backed OAuth credentials and a file-based fallback credential store. Public CLI issue evidence identifies the fallback file name as `~/.gemini/antigravity-cli/antigravity-oauth-token`, but that older issue is not sufficient to assume the current Android runtime uses this path or format. A read-only phone audit was queued to locate candidate stores and report only file metadata, JSON key names, token-field presence/types, and expiry metadata; it must not print credential values. Queue ID: `dsh-gemini-oauth-store-metadata-20261210-1349`; queue commit in `webmany1985-a11y/telefon-kanal`: `6b2159716c30b1c7665dfa1d033ba70625c2b4ef`. Await and verify the phone response before selecting the source adapter.

Runtime-only workflow #714 / run `48553897472` completed SUCCESS. ARM64 runtime build, packaged ACP provider verification, browser-shim smoke, official CLI ACP initialize and real DSH auth-bridge smoke all passed; APK build/sign/package/release steps were intentionally skipped. This validates the current R34-generation runtime integration, not the direct-token implementation or live Gemini generation.


## 2026-12-10 — Controlling objective clarified by user

The user explicitly stated that DSH must use the authorized Google AI Plus access—not Antigravity entitlement and not Antigravity's regional restrictions—and explicitly reaffirmed the method: extracting OAuth tokens and applying them independently inside DSH. This is now the primary project goal and implementation direction, not a secondary option.

The existing token file and successful Antigravity token refresh/catalog probes are only evidence that an Antigravity credential source can be read/refreshed. They do not prove that the same token is accepted by a non-Antigravity Google AI Plus inference service. The target backend, token audience/scopes and entitlement mapping still need to be discovered and demonstrated. Do not silently substitute Gemini Developer API/Vertex billing, AI Studio keys, Antigravity quota, or browser automation.


## 2026-12-10 — Официальная проверка возможности Google AI Plus в стороннем DSH

Проведена проверка актуальных первичных источников Google. Вывод для реализации: на 2026-12-10 нет опубликованного/поддерживаемого Google способа передавать entitlement потребительской подписки Google AI Plus стороннему приложению через извлечённый OAuth-токен.

1. Google Gemini CLI FAQ прямо запрещает стороннему ПО извлекать/переиспользовать OAuth-аутентификацию Gemini CLI для доступа к backend services; Google указывает, что это может привести к приостановке/закрытию аккаунта и рекомендует для сторонних агентов Gemini API key или Vertex AI key: https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/faq.md (раздел General issues, строки 203–205 при проверке 2026-12-10). Отдельная страница Terms подтверждает то же ограничение: https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/tos-privacy.md.
2. Google Antigravity FAQ запрещает использовать Antigravity entitlements/OAuth credentials непосредственно в стороннем ПО вне официального runtime, обходить/модифицировать runtime или превращать harness в raw model proxy. Разрешённый сценарий — неизменённый официальный runtime через поддерживаемые интерфейсы ACP/CLI/MCP/custom agents: https://antigravity.google/docs/faq/.
3. Google объявил 2026-12-09 пилот подключения потребительского плана к сторонним coding agents, но он распространяется только на Google AI Ultra и только на явно перечисленные приложения. В публикации прямо сказано, что Google AI Pro и Google AI Plus в пилоте не участвуют; для остальных планов предлагается Gemini API key: https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/ (пункты eligibility и terms, опубликовано 2026-12-09).
4. Ответ Google AI Developers Forum от 2026-11-16 на вопрос о стороннем приложении подтверждает отсутствие официального способа использовать quota Google AI Pro/Ultra из стороннего приложения; subscription allowance действует в AI Studio web UI, а прямые API вызовы обслуживаются Google Cloud: https://discuss.ai.google.dev/t/question-official-way-for-a-third-party-desktop-app-to-use-a-users-google-ai-pro-ultra-subscription-with-gemini/199349. Новый Ultra pilot от 2026-12-09 — ограниченное исключение для перечисленных приложений и Ultra; он не расширяет доступ на AI Plus.

Следствие: найденный DSH файл ~/.gemini/antigravity-cli/antigravity-oauth-token является credential Antigravity, а не универсальным токеном Google AI Plus. Его чтение/refresh доказаны только для Antigravity credential path. Текущий `antigravity-oauth-adapter.mjs` вызывает `loadCodeAssist` и `streamGenerateContent` на Antigravity endpoint, передаёт `ideType: ANTIGRAVITY`, а smoke test проверяет именно этот маршрут. Это не выполняет основную цель AI Plus и его нельзя выдавать за неё.

В связи с этим: не расширять извлечение/переиспользование токенов для raw third-party inference через Gemini CLI или Antigravity backend; не публиковать APK с этим экспериментом как AI Plus-интеграцию. Оставить его в Git только как исследовательский/отрицательный эксперимент до безопасного удаления/изоляции. Сохранить неизменённый официальный ACP/CLI path отдельно как диагностический baseline, но он по-прежнему подчиняется Antigravity entitlement и серверной региональной проверке.

Что может разблокировать исходную цель: Google официально запускает отдельную AI Plus partner OAuth/entitlement программу или расширяет текущий Ultra pilot на AI Plus/DSH; либо пользователь позже явно меняет требование и разрешает Gemini API/Vertex API key. До такого изменения не подменять AI Plus другим биллингом. Продолжить мониторить только официальные Google публикации/документацию и фиксировать изменения в ledger.

## Проверка runtime-only CI

Workflow #746 (`48566943184`, commit `9e423625b83b543fbef09af114384d184c3ac20c`) прошёл 131 upstream tests, затем упал при patching `RUNTIME_REVISION`: patcher сначала менял r15 на r18, после чего следующий шаг ожидал r17. Исправлено в commit `87e377293b7f8d9459c3856a9811eec56b76dedf`: первый переход теперь r15 -> r17, чтобы последующая последовательность r17 -> r18 -> ... -> r34 применялась по порядку. Повторные workflow runs #112/#113 запущены; итог будет дописан после завершения.


## 2026-12-10 — Уточнение пользователя: OAuth должен быть через существующий Google Account

Пользователь уточнил архитектурную формулировку: DSH не требует отдельного специализированного «Google AI Plus API/interface». Требуемый UX/механизм — стандартная авторизация Google OAuth через браузер, выбор уже существующего Google Account, в котором активна Google AI Plus подписка, и последующее использование доступа, который Google предоставляет этому account. Не просить пользователя создавать другой аккаунт, API key или отдельную подписку; не подменять account identity другой схемой.

Технически разделить три уровня:
1. Google OAuth identity/session: какой Google Account вошёл, какой OAuth client инициировал flow, какие scopes были одобрены.
2. Product entitlement: какой Google backend/service признаёт конкретную подписку этого account и какие планы он поддерживает.
3. Inference transport: какой endpoint/официальный runtime принимает авторизованный запрос и какой entitlement/quota фактически списывает.

Наличие Google OAuth access token или вход в тот же аккаунт не доказывает, что произвольный backend применит Google AI Plus. DSH должен сохранять обычный Google account OAuth UX, но нельзя подменять endpoint: Antigravity OAuth/endpoint остаётся Antigravity entitlement path. Прямое использование Gemini CLI OAuth для стороннего доступа к его backend также запрещено опубликованной FAQ Google. Официальный сторонний-agent pilot от 2026-12-09 использует Google Account OAuth, но доступен только Google AI Ultra account managers и перечисленным партнёрским приложениям; AI Plus исключён. Это подтверждает, что account-based OAuth — правильный тип UX, но не подтверждает eligibility AI Plus/DSH.

Источники: https://antigravity.google/docs/faq/ ; https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/ ; https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/faq.md ; https://developers.google.com/identity/protocols/oauth2 .

Следующая инженерная работа: исследовать официальные Google-account OAuth entrypoints и product entitlement mapping, а не искать отдельный API с названием AI Plus. Для каждого candidate flow фиксировать OAuth client, consent scopes, redirect/callback, account type eligibility, supported product, target backend, quota family, geo gate. Не извлекать/переиспользовать токены из чужого client/backend, если это нарушает условия; не использовать Antigravity token adapter как AI Plus решение. Любой candidate признаётся пригодным только после реального DSH inference и подтверждения, что расходуется entitlement нужного Google account, а не Antigravity/API billing.

Пользовательская controlling goal остаётся: обновлённый работоспособный DSH APK, авторизующийся через существующий Google account и использующий соответствующий подписочный доступ, без Antigravity-only региональных ограничений. Статус AI Plus entitlement routing пока не подтверждён; account OAuth login сам по себе acceptance не является.

## 2026-12-10 — Исследован реальный Google-account OAuth в пилоте сторонних coding agents

Проверен исходный код OpenCode (commit 3e3c22bd3a82545c5c2bc0479721a379bd9273d9), файл packages/core/src/plugin/provider/google-ai-plan.ts. Это подтверждает, что Google действительно реализовал account-based OAuth для consumer subscription quota — отдельный от Antigravity путь:
- OAuth Authorization Code + PKCE через accounts.google.com; scope включает openid email profile и https://www.googleapis.com/auth/generative-language.peruserquota.
- Token exchange/refresh через oauth2.googleapis.com/token, proof-of-possession DPoP, loopback callback, проверка id_token issuer/audience/nonce/expiry и email/sub.
- Inference идёт на generativelanguage.googleapis.com/v1beta/interactions:createPerUserQuota; токен передаётся как Bearer, не как API key. У провайдера есть свой ограниченный каталог Gemini 4 моделей, 60-минутные timeout, обработка 402/403/429 и refresh при 401.
- Ответ сервера явно классифицирует неeligible account как Your Google account doesn't have an eligible Google AI Ultra; нулевой quota для не включённой модели также возвращает upgrade/unavailable.

Это именно то, что имел в виду пользователь под «войти в Google-аккаунт, где уже есть подписка»: browser OAuth выбирает account, а backend определяет entitlement. Однако этот конкретный provider предназначен для Google AI Ultra pilot, а не для AI Plus. Google официально ограничивает pilot перечисленными apps и Ultra account managers; AI Plus/Pro исключены. Нельзя копировать/использовать OpenCode OAuth client ID/secret как DSH credentials, выдавать DSH за OpenCode или переносить этот allowlisted client в DSH: это client-specific partner integration, а не универсальный Google OAuth endpoint.

Текущая DSH реализация /antigravity-login вызывает oauth-personal в официальном Antigravity CLI ACP; это Google-account login, но product backend после него — Antigravity. Следовательно, DSH уже имеет account OAuth UI/Android browser callback, однако эта авторизация не превращается в Google AI Plus entitlement. Разделять в UI статусы «Google account authenticated» и «Gemini inference entitlement verified»; текущий патчер уже показывает предупреждение, что доступ к Gemini не подтверждён до первого реального inference.

Исходник для дальнейшей сверки: https://github.com/anomalyco/opencode/blob/3e3c22bd3a82545c5c2bc0479721a379bd9273d9/packages/core/src/plugin/provider/google-ai-plan.ts ; тесты: https://github.com/anomalyco/opencode/blob/3e3c22bd3a82545c5c2bc0479721a379bd9273d9/packages/core/test/plugin/provider-google-ai-plan.test.ts ; официальная eligibility: https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/ .

Engineering conclusion: не переписывать текущий Antigravity OAuth provider под Ultra endpoint и не использовать чужой partner client. Для DSH нужен собственный Google-approved partner OAuth client/allowlisting и Google entitlement approval; текущий опубликованный pilot не принимает AI Plus. Продолжить исследование официального расширения eligibility/партнёрства и поддерживаемого account OAuth для AI Plus. Существующий Android OAuth callback можно сохранить как reusable UI plumbing, но нельзя считать его backend entitlement adapter.

## 2026-12-10 — Дополнительная проверка: Google AI Plus и AI Studio plan linking

Проверены официальная страница тарифов и ответы Google AI Developers Forum. Google AI Plus увеличивает лимиты именно Gemini Apps (2x standard), но не включает Google AI Studio plan linking. На прямой вопрос о Plus/Pro linking представитель Google ответил: AI Studio plan linking доступен для Google AI Pro и Ultra, но не для Google AI Plus. Источник: https://discuss.ai.google.dev/t/clarification-needed-does-google-ai-studio-ai-plan-linking-include-plus-pro-subscribers-or-only-ultra/140762 (ответ Google 2026-04-21). Текущая официальная Google AI Plans page также перечисляет для Plus Gemini App, Flow, Notebook и storage, но не AI Studio higher developer quota: https://gemini.google/subscriptions/?web=1 .

Важное различие: Gemini Developer API имеет бесплатный tier для разработчиков, но он не является использованием AI Plus subscription entitlement; direct API calls/external apps управляются API key/project quota. Google AI Studio subscription benefits (там, где поддерживаются для Pro/Ultra) относятся к AI Studio web UI, а не произвольному стороннему inference endpoint. Официальный pricing: https://ai.google.dev/gemini-api/docs/pricing ; Google AI plans doc: https://ai.google.dev/gemini-api/docs/google-ai-plans ; официальный ответ Google на форуме: https://discuss.ai.google.dev/t/active-google-ai-pro-subscription-still-shows-unpaid-services-and-free-tier-limits-in-ai-studio-ai-dev/204792 .

Следовательно, OAuth Google Account для AI Plus не открывает поддерживаемый AI Studio developer entitlement: план AI Plus не включён в AI Studio plan linking, а Ultra partner pilot также исключает AI Plus. Бесплатный Gemini Developer API tier может работать через API key, но это отдельная квота и не засчитывается как использование подписки AI Plus; не включать этот вариант как эквивалент цели без явного изменения требований пользователя.


## 2026-12-10 — Прямая официальная документация AI Studio уточняет границу подписки

Открыта официальная документация Google AI Plans: https://ai.google.dev/gemini-api/docs/google-ai-plans . В ней прямо сказано: подписочные преимущества Google AI для developer usage доступны только в веб-интерфейсе Google AI Studio; прямое использование Gemini API, в том числе из внешних приложений, управляется отдельно через API keys/Cloud Billing. В таблице AI Studio subscription quota перечислены Free, AI Pro и AI Ultra; AI Plus не указан. Документация также говорит, что для API production usage нужны API keys и отдельное Cloud Billing. Это первичный источник, снимающий двусмысленность: обычный OAuth Google Account не переносит AI Studio/Gemini Apps subscription quota в DSH.


## 2026-12-10 — Google CLI account OAuth eligibility explicitly excludes AI Plus

Дополнительно сверены текущие официальные документы google-gemini/gemini-cli. Authentication guide перечисляет индивидуальные аккаунты и платные подписки Google AI Pro/Ultra, но не AI Plus. Quota/pricing page явно указывает: supported individual paid tiers — Google AI Pro и Ultra; tiers not listed, including Google AI Plus, are not supported. Источники: https://github.com/google-gemini/gemini-cli/blob/main/docs/get-started/authentication.mdx ; https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/quota-and-pricing.md . Текущий README дополнительно указывает, что с 18 июня 2026 индивидуальные аккаунты (Free/Pro/Ultra) переведены из Gemini CLI в Antigravity CLI; Gemini CLI теперь обслуживает Enterprise Code Assist и API-key routes: https://github.com/google-gemini/gemini-cli/blob/main/README.md .

Вывод: обычный OAuth Google Account не является универсальным переключателем entitlement. Официальные Google consumer coding-agent routes (Gemini CLI legacy/Antigravity CLI, AI Studio plan linking, Ultra third-party pilot) перечисляют поддерживаемые планы и исключают Google AI Plus. DSH уже реализует account OAuth через Antigravity ACP, но этот backend не принимает AI Plus как соответствующий developer subscription. Не пытаться переиспользовать token чужого client/backend; продолжить искать только официальное расширение AI Plus eligibility/partner support, иначе честно зафиксировать, что текущий план не предоставляет внешнего inference route.


## CORRECTION — Google AI Plus IS eligible for Antigravity's baseline weekly quota (2026-12-10)

A fresh review of current Google Antigravity Plans and FAQ found that earlier notes in this document saying AI Plus is not supported by Antigravity were too broad and are superseded. Current Antigravity Plans explicitly says Free and Google AI Plus users (not on Pro/Ultra) receive a meaningful weekly quota and weekly rate limit; the current model matrix lists Gemini 4 Hydrogen as available on Free & Google AI Plus. Official sources: https://antigravity.google/docs/plans/ (Google AI Plus baseline quota) and https://antigravity.google/docs/models/ (model availability matrix). The FAQ says Free or Google AI Plus users can sign in to Antigravity, while Pro/Ultra add higher quota entitlements; it also requires Antigravity country availability: https://antigravity.google/docs/faq/ .

Corrected interpretation of the user's existing DSH diagnostics: DSH's official Google-account OAuth through the unmodified Antigravity CLI/ACP is already the supported account-login route for Antigravity. With an AI Plus account, the service should provide the AI Plus baseline quota (weekly, Gemini 4 Hydrogen) when the account/location is eligible. The user's captured `Individual quota reached` event is consistent with exhaustion of that weekly baseline; the separate FetchConfig `PERMISSION_DENIED` / detected location BY is the blocking regional gate. We have not independently verified a live AI Plus tier field from the real account because the catalog probe did not return currentTier/paidTier fields; do not claim a live tier read.

This correction does NOT create a supported non-Antigravity route for AI Plus. Google's third-party coding-agent OAuth pilot remains Ultra-only and allowlisted; AI Studio plan linking remains Pro/Ultra web UI only; Gemini Developer API is separately managed. Direct reuse of Antigravity OAuth tokens or repurposing the Antigravity harness as a raw proxy remains disallowed by Google's FAQ. Therefore: retain the official unmodified ACP path as the only supported account-based subscription route for AI Plus; it is still subject to the Antigravity country/region gate. There is no supported method identified to carry the AI Plus quota into a different backend or bypass that location check. Do not modify region/VPN/network or attempt token/proxy bypass. The user's requirement to avoid Antigravity's region restriction remains unresolved.


## 2026-12-10 — Antigravity availability list confirms BY gate

Current official Google Antigravity FAQ says Antigravity is unavailable outside its published country list; Belarus is not listed among the supported European countries. The user's latest ACP FetchConfig response explicitly detected BY and returned `PERMISSION_DENIED / location not eligible`. This aligns the observed server refusal with the published country availability policy; it is not an OAuth account-selection problem. Source: https://antigravity.google/docs/faq/ (section “What is Google Antigravity’s geographical availability?”). Do not alter the user's region, VPN, network, or device settings; do not bypass the service gate. Only Google can change service availability or correct a mistaken account-country classification through its official support process.


## 2026-12-10 — Diagnostic APK build checkpoint

Runtime-only workflows #749 and #750 completed SUCCESS after removing the direct Antigravity token proxy from the packaged runtime; #751 also completed SUCCESS with the corrected AI Plus weekly-baseline UI description. All ARM64 runtime, ACP provider, Android browser handoff, official CLI initialization, and real DSH auth-bridge smoke checks passed. A diagnostic APK build is now requested to validate the complete Android Gradle/sign/package pipeline and provide a clean APK artifact. This diagnostic APK uses the official unmodified Antigravity CLI via ACP and Google-account OAuth; it does not bypass the published Antigravity regional gate. In regions where Antigravity is unavailable (including the BY classification observed in prior diagnostics), Gemini generation remains blocked. The build is not to be presented as a final solution for region-independent Google AI Plus use, and it is not to be installed without the user's explicit consent.
