## Current override — 2026-12-10T21:54:52Z

This section supersedes older "next provider" notes below and follows the
uploaded controlling roadmap in this order: ChatGPT → Gemini → Qwen Chat →
Claude → DeepSeek.

| Provider | Current decision |
|---|---|
| ChatGPT / SIWC | **Blocked for Free-plan inference.** OpenAI's current Help Center lists Go, Plus, and Pro for plan use in participating apps; the open-source SIWC Quickstart specifically names eligible Plus and Pro users. Free can use identity sign-in, but not plan inference. DSH has no identity-only UI mode yet. R34's token-endpoint \`invalid_grant\` is a separate, still-unclassified OAuth failure, not proof of plan ineligibility. Paid inference remains unverified. Last green SIWC suite: #783; no APK/live inference in that run. |
| Gemini / Google AI Plus | **Documented blocker.** The current public independent consumer route is not established. The Antigravity route is region-gated and returns the documented BY-region restriction in the user's environment; do not bypass that gate or use hidden endpoints. |
| Qwen Chat | **Prototype source drafted, not live-verified.** Visible Android WebView + loopback OpenAI-compatible bridge, manual browser login, one current-UI model alias, text-only, no DSH external tools, no plan/quota attribution. It is parked until ChatGPT and Gemini blockers are recorded. Its transform and test are gated to commits containing \`[qwen-chat-tests]\`; normal builds do not integrate it. No successful Qwen CI or live account test yet. |
| Claude | Not started; wait until Qwen reaches a clear result or blocker. |
| DeepSeek | Not started; wait until Claude reaches a clear result or blocker. |

Official ChatGPT references:
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery

# UPDATE 2026-12-10 20:24Z — Qwen Chat Free route evidence

Official Qwen homepage confirms Qwen is free to use and open to all; API Platform is separately presented: https://qwen.ai/home. Public read-only catalog endpoints `/api/models` and `/api/v2/models` returned active model metadata, including `is_visitor_active: true`. This proves a public visitor catalog, not inference or account entitlement.

Official Qwen Code OAuth source uses device-code + PKCE, scope `openid profile email model.completion`, and token refresh; official docs say the account subscription route is for Qwen Code/Agent with Plus or Pro. The Qwen Code content generator sends requests through its DashScope-compatible provider using `resource_url`/DashScope. This is not Qwen Chat Free and is not counted as such.

DSH has no Qwen adapter/source/tests. No account credentials, cookies, tokens, device state, model prompt, or quota-consuming request were accessed. Unofficial reverse-engineered web-app flows are not a stable documented consumer inference contract; public model metadata alone is insufficient.

**Updated Qwen status:** Free Chat product exists; public visitor catalog exists; no DSH-compatible documented consumer Free inference/auth route is confirmed. Paid Qwen Code Plus/Pro OAuth is an adjacent product path, not Qwen Chat integration. Detailed audit: [docs/session-log/2026-12-10-qwen-chat-free-account-route-audit.md](session-log/2026-12-10-qwen-chat-free-account-route-audit.md).

---

# UPDATE 2026-12-10 20:17Z — Gemini route reclassification

Google's official consumer-account deprecation (effective 2026-06-18) states Gemini CLI and Gemini Code Assist stopped serving consumer Gemini Code Assist Individual, Google AI Pro and Google AI Ultra accounts, and Login with Google was removed; users are directed to Antigravity: https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals. The 2026-12-09 third-party coding-agent pilot is restricted to Google AI Ultra and named eligible apps; Google AI Plus and DSH are excluded: https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/.

**Updated Gemini status:** Free and AI Plus account-plan inference through Gemini CLI consumer OAuth is not a viable route after deprecation. AI Ultra partner pilot is not available to AI Plus and DSH is not an eligible app. Antigravity OAuth remains Antigravity entitlement/backend, not independent AI Plus. Gemini API key / Vertex remain separate developer billing and are not substitutes. **Independent Google AI Plus inference in DSH: technical blocker; no verified route.** Detailed audit: [docs/session-log/2026-12-10-gemini-consumer-route-deprecation-audit.md](session-log/2026-12-10-gemini-consumer-route-deprecation-audit.md).

---

# DSH — матрица провайдер × тариф
Дата базового среза: 2026-12-10
Рабочая ветка: `dsh-go-russian-integration`

> Это рабочая матрица доказательств, а не список обещанных возможностей. Статус относится к фактической интеграции DSH. «Не исследовано» не означает «невозможно». Сведения о consumer chat, provider-native account runtime и developer API разделяются; developer API / cloud billing не подменяют использование квоты consumer-плана.

## Шкала доказательств

- **Обнаружено** — план/продукт существует, но технический маршрут DSH не подтверждён.
- **Исследовано** — проверены источники или код, но end-to-end не подтверждён.
- **Запускается** — вход/каталог/локальный runtime работает; генерация ещё не доказана.
- **Генерация подтверждена** — реальный prompt дал ответ через DSH и подтверждены streaming/cancel/session и источник квоты.
- **Блокер подтверждён** — конкретный отказ или ограничение зафиксированы; не распространять его на другие планы/маршруты без доказательств.

## Сводная матрица

| Провайдер | Тариф / продукт | Вход и credential route | Каталог / entitlement | Inference и runtime | Квота / lifecycle | Текущий статус DSH |
|---|---|---|---|---|---|---|
| ChatGPT | Free | Официальный identity-only SIWC использует `openid profile email`; DSH сейчас всегда запрашивает полный plan scope set, а live callback дошёл до token exchange | Free identity-only sign-in поддерживается; Free plan-backed inference для OSS не указан как eligible | DSH device exchange вернул HTTP 400 `invalid_grant`; токен не получен. Identity-only flow в DSH отдельно не реализован/не проверен | Free inference quota отсутствует в подтверждённом DSH entitlement; lifecycle identity-only credentials не проверен | **Inference: подтверждённый eligibility blocker; identity-only: технический gap; 400: причина не установлена** |
| ChatGPT | Paid (Plus / Pro; Go и Business проверять отдельно) | Тот же SIWC flow; требуется фактически выданный `chatgpt.tokens.use.direct` | OSS SIWC docs описывают eligible Plus/Pro; фактический grant должен проверяться по scopes | Реальная paid-account генерация в DSH не проверена | Streaming/cancel/session и quota attribution не подтверждены | **Исследовано**; entitlement описан, end-to-end отсутствует |
| Gemini | Free Google account | Antigravity CLI/ACP OAuth исследован как диагностический route; это Antigravity runtime, не доказательство независимого Gemini account API | Free baseline Antigravity quota/model matrix описаны Google; live tier конкретного аккаунта не прочитан | На устройстве были location eligibility 403 и отдельный quota 429; целевая генерация Gemini в DSH не подтверждена | Antigravity weekly quota/reset наблюдались отдельно; refresh/revoke и quota ownership AI Plus не доказаны | **Исследовано / маршрут не соответствует целевому AI Plus path** |
| Gemini | Paid Google AI plans (AI Plus / AI Pro / Ultra — раздельные entitlement) | Account OAuth/CLI routes зависят от продукта; не объединять токены и backend | AI Plus, AI Pro и Ultra не считать взаимозаменяемыми. Для AI Plus независимый от Antigravity route не установлен; Ultra partner pilot не доказывает AI Plus/DSH access | Реальная генерация через целевой DSH account route не подтверждена | Плановая квота, reset, refresh/revoke должны подтверждаться для каждого tier отдельно | **Исследовано частично**; AI Plus target route остаётся открытой задачей |
| Qwen Chat | Free | Qwen Chat consumer account; DSH auth/credential route ещё не исследован | Free consumer tier существует; model catalog и account entitlement DSH не получены | Qwen Chat inference через DSH не исследован; Qwen Code/Serve не является заменой | Quota, limits/reset, refresh/revoke не исследованы | **Обнаружено**; техническое исследование именно Qwen Chat впереди |
| Qwen Chat | Paid consumer plans | Consumer login/credential route не исследован | Наличие и различия paid Chat tiers требуют проверки; Qwen Code subscription — отдельный продукт | DSH generation не исследована | Не исследовано | **Не исследовано** |
| Claude | Free Claude.ai | Consumer sign-in / account credentials DSH route не исследованы | Free chat plan существует; entitlement для внешнего inference через DSH не подтверждён | Текущий Anthropic/pi-ai путь не доказывает Claude Free account inference; реальная генерация не подтверждена | Quota/reset/refresh/revoke не исследованы | **Обнаружено / техническое исследование впереди** |
| Claude | Paid (Pro / Max / Team / Enterprise; Ultra если доступен в регионе) | Provider-native CLI/runtime и user-owned login — кандидат для исследования; текущий DSH launcher не является полноценным adapter | Проверять entitlement по каждому плану и seat; не выводить его из факта входа | Интегрированная DSH генерация, streaming/cancel/session не подтверждены | Quota attribution и refresh/revoke не подтверждены | **Исследовано частично**; рабочий adapter не готов |
| DeepSeek | Free consumer Chat | Consumer account route не подтверждён; имеющийся Harness/Open Platform path не эквивалентен consumer Chat Free | Бесплатный consumer catalog не отображается полно и не проверен; текущие 2 модели не считать полным каталогом | HTTP 403 на profile endpoint; реальная consumer Free генерация не подтверждена | Consumer quota/reset не установлены | **Исследовано частично / blocker discovery** |
| DeepSeek | Paid | Разделять consumer paid entitlement (если применим) и prepaid Open Platform balance | Harness route связан с Open Platform prepaid balance; это не доказательство consumer subscription entitlement | Полноценная DSH account generation и streaming не подтверждены | Platform balance/quota не переносить на consumer Chat; refresh/revoke отдельно | **Исследовано частично**; текущая модельная выборка неполна |


## Актуальное уточнение SIWC по официальным спецификациям (проверено 2026-12-10)

- OpenAI Quickstart разделяет identity-only и plan-use scopes: identity-only — `openid profile email`; ChatGPT plan usage требует отдельные Responses scopes. Для OSS Quickstart называет eligible ChatGPT Plus и Pro; Free identity sign-in не означает Free plan inference.
- Errors and recovery: если OAuth exchange успешен и ID token валиден, но `chatgpt.tokens.use.direct` не выдан, приложение должно сохранить identity sign-in и отключить ChatGPT plan inference. Не запускать inference на таком grant.
- Sign-in guide: при `invalid_grant` отбросить именно этот authorization code и начать новую authorization с сохранённым issued client ID. Текущий DSH retry path уже использует этот контракт; локальные тесты подтверждают новый state/nonce/verifier и отсутствие повторного использования code.
- Следствие: HTTP 400 `invalid_grant` в DSH нельзя автоматически объяснять отсутствием Free entitlement. Это не documented Free-denial response; причина остаётся unclassified. При этом даже успешный Free identity-only grant не дал бы plan-backed inference.
- Paid Plus/Pro: маршрут документирован, но реальная DSH generation и quota attribution не проверены на eligible paid account.

Official references:
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference

## Provider-specific доказательства и открытые задачи

### ChatGPT / SIWC — активный приоритет №1

Подтверждено по SIWC audit и phone-channel results:
- Effective source — pinned upstream DSH Go + 113 ordered patches + transforms `apply-siwc-token-diagnostics.py` и `apply-siwc-callback-trace.py`; читать именно transformed source.
- Dynamic registration, issued client ID, loopback callback, PKCE S256, exact redirect URI, resource и form-encoded token request сравнивались с OpenAI OSS DevKit; подтверждённого request-field mismatch не найдено.
- Callback/state/code acceptance и token exchange start наблюдались на устройстве. Token endpoint возвращал HTTP 400 `invalid_grant` без полезного description; access token/grant save не подтверждены.
- В effective transform уже добавлены сохранение issued client ID до exchange, reconnect ID-token hints, canonical `agent_name_hint=DSH Go`, безопасная диагностика и отображение `siwc_invalid_grant` через `describeFailure()`.
- Тесты-only workflow #591 ранее прошёл: SIWC/OAuth regression suite, provider diagnostics и localization tests; это mock/source evidence, не реальный OpenAI inference.
- ChatGPT Free: не обещать plan inference без фактически выданного `chatgpt.tokens.use.direct` и успешного Responses request. Paid Plus/Pro — документированный candidate route, но live generation пока не доказана.
- Codex не использовать и не расходовать его квоту.

Следующие технические проверки:
1. Перепроверить текущий HEAD, все SIWC patches/transforms и workflow test guards.
2. Найти непокрытые races/lifecycle edges в callback, token exchange, grant persistence, cancellation и retry.
3. Добавлять только тестируемые regression cases; запускать tests-only workflow, не APK build.
4. После source/test green — отдельно спланировать один controlled real-account attempt; не утверждать success до реального Responses output и quota evidence.

### Gemini

Старые Antigravity ACP probes — диагностические evidence Antigravity backend, а не подтверждение самостоятельного Gemini/AI Plus runtime. Зафиксированы отдельные location 403 и quota 429; они не должны сливаться в одну ошибку. Целевой account/plan route и фактическая квота остаются открытыми. Не использовать Gemini API key/Vertex billing как эквивалент consumer subscription.

### Qwen Chat

Qwen Chat Free существует. Не считать Qwen Code/Serve исследованием Qwen Chat. Отдельно изучить consumer login, browser/app session, credential lifecycle, catalog, generation и quota. API Platform — отдельный продукт и не заменяет consumer plan.

### Claude

Техническое исследование продолжить в утверждённой очереди; не использовать старые terms notes как технический verdict. Проверить официальный CLI/runtime, вход пользователя, доступные модели и фактический account inference. Не считать terminal launcher полноценной DSH интеграцией.

### DeepSeek

Проверить consumer Chat account отдельно от Open Platform/Harness. Текущие 2 модели и HTTP 403 profile endpoint не доказывают полноту каталога или отсутствие Free models. Цель — корректно показывать free и paid доступные модели и проверить реальный запрос.

## Обязательные поля при каждом обновлении строки

1. Точное имя плана и продукт (consumer chat vs coding agent vs developer platform).
2. Login route, OAuth client/audience/scopes и credential origin; секреты не записывать.
3. Credential storage, expiry, refresh, revoke и account-switch behavior.
4. Model catalog: endpoint/source, timestamp, free/paid labels и entitlement filtering.
5. Inference endpoint/runtime и доказательство реального prompt/response.
6. Streaming, cancellation, sessions/history.
7. Quota owner, limits, reset window и фактическая attribution.
8. Ошибки с HTTP/status/code и безопасной диагностикой.
9. Уровень evidence: обнаружено / исследовано / запускается / генерация подтверждена / блокер подтверждён.
10. Exact source paths, commit SHA, workflow run/task IDs и device evidence ID.

## Порядок работ

Матрица → ChatGPT SIWC до результата/ясного технического блокера → Gemini → Qwen Chat → Claude → DeepSeek → единый Account Runtime Gateway. Gateway проектировать после подтверждения provider-native routes, не навязывать всем провайдерам общий OAuth/token format.

Последнее обновление матрицы фиксировать в этой таблице и в `DSH-SESSION-LEDGER.md`. Не менять исторические evidence задним числом.


---

# UPDATE 2026-12-11 — Qwen Chat paid tiers and visible WebView route

The App Store listing "Qwen - Alibaba AI Assistant" (app id 6757738627) shows Free plus paid Lite/Plus/Pro tiers and describes 400/2,000/10,500 monthly credits. Treat this as evidence for the Qwen mobile app listing only; do not silently assume its exact plan entitlement and catalog are identical to the chat.qwen.ai web experience. The Qwen Code Plus/Pro OAuth route remains a separate Code/Agent product and is not counted as Qwen Chat integration.

A visible-browser candidate was inspected: yuga-hashimoto/qwen-chat-gateway main bb47eedfe97cb4590077c9ed02df00d592e782b2 (MIT, last commit 2026-06-02). It drives the Qwen Chat UI using a persistent browser profile and manual login, but its current source requires desktop Chrome/Edge, exposes a static model list, ignores the stream request flag, has no cancellation propagation, does not report account plan/quota, and does not prove current December 2026 selectors. It is a reference implementation, not a ready DSH adapter.

DSH Android already has webview_flutter, JavaScriptChannel support and an OpenAI-compatible custom-provider transport. A DSH-native WebView + loopback HTTP/SSE bridge is technically plausible, provided the WebView remains user-visible for sign-in/challenges, session cookies never leave the WebView, the local server binds only to 127.0.0.1 with a random local bearer, and no stealth/CAPTCHA/WAF bypass or private web API is used.

**Current Qwen evidence:** Free Chat product and a public visitor catalog snapshot are detected; paid mobile-app tiers are detected but web entitlement linkage is unverified; Qwen Chat DSH inference is not implemented. WebView bridge, live model picker, streaming, cancellation, session/history and quota attribution remain unverified. Full source audit: docs/session-log/2026-12-11-qwen-chat-webview-route-audit.md.


---

## 2026-12-11 — Gemini route correction and Qwen WebView candidate rejection

### Gemini
Google's 2026-12-09 support clarification distinguishes a permitted human-driven interactive ACP client from using Antigravity as a raw model gateway for an external agent loop. The existing DSH ACP integration keeps DSH as conversation/history owner, replays cross-provider history, and uses ACP as the DSH model backend; it is therefore not the route to ship as a DSH Gemini model provider. The official FAQ/Terms permit an unmodified ACP UI wrapper but prohibit the raw-model-proxy architecture.

The user's historical device evidence remains HTTP 403 PERMISSION_DENIED with detected location BY, plus a separate HTTP 429 Individual quota reached. Belarus is absent from the current Antigravity availability list. These results do not prove a successful generation and must not be bypassed by changing region/VPN/network/device settings.

Google AI Ultra has a separate third-party pilot, but only eligible named partner apps may use their own official sign-in. DSH is not listed, and another partner's OAuth client/credentials must not be reused. AI Plus/Pro are not eligible for this pilot. Gemini API keys/Vertex remain separate developer billing, not consumer-plan quota.

**Current DSH Gemini status:** no verified direct consumer-plan model provider; official Antigravity interactive ACP remains a distinct possible agent surface only in supported regions and under direct human control. The default release workflow has been corrected to exclude the Antigravity ACP provider and token adapter from production runtime packaging; a new CI run must pass before that exclusion is considered verified. Full audit: docs/session-log/2026-12-11-gemini-account-route-final-audit.md.

### Qwen Chat
The previously proposed Qwen WebView DOM/SSE bridge is now marked research-only and rejected for implementation: the inspected gateway automates the Qwen Chat UI and extracts model output, while Qwen's Usage Policy lists model scraping/reverse engineering as prohibited. Qwen Chat Free and paid mobile-app tiers remain detected, but the web entitlement linkage and a permitted DSH account-inference route remain unverified. Continue researching an authorized route; do not implement DOM scraping or private web inference calls.


## 2026-12-12T20:19:47.977Z — ChatGPT current Free-account route closeout

- Detailed closeout: `docs/session-log/2026-12-12-chatgpt-current-account-closeout.md` (created in commit `c8c99dc3f6b4453c0a5a245da1f2921c9a6e3251`).
- Current Free account evidence: 11-Dec screenshots show Free and the plan-use consent unavailable/Continue disabled. SIWC identity scopes and plan-use scopes are separate. Free identity-only is not plan inference.
- Phone evidence: `dsh-post-899-chatgpt-success-markers-20261212-1008.json` reports zero token_exchange_succeeded, identity_verified, grant_saved, model_catalog_loaded, generation_started and generation_succeeded markers in the captured log. The 15:00:59Z fast diagnostic reports 23 auth attempts, 12 token-exchange starts, 3 region-not-supported, 9 token-exchange failures and 20 timeouts. These are aggregate markers, not one root cause.
- The two 11-Dec `invalid_grant` exchanges remain unclassified (request IDs `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`, `d7864518-c2e9-4c52-94f4-ed92cd9e5123`). Do not attribute them to Free eligibility or conflate them with later region/timeout failures.
- SIWC tests-only run `49010659142` on `9ca4e823b652ca5bc08d272d80cd6dc873ff74c3`: SUCCESS; Node 22 and 24.22.1 each 89 tests, 88 pass, 0 fail, 1 skipped; provider diagnostics 48 pass; Flutter/localization and host auth bridge smoke steps succeeded. Compare to current HEAD showed no subsequent SIWC patch/script/workflow source changes.
- Diagnostic APK run `49011017735` built and uploaded an artifact; no phone installation or device/account/network/VPN/timezone change was performed.
- ChatGPT status: Free plan inference **blocked by current account eligibility**; paid Plus/Pro live route **unverified**; real inference/streaming/cancel/session/quota **not confirmed**. ChatGPT is not marked ready. The current Free route is closed to a clear blocker; next provider by approved sequence is Gemini, then Qwen Chat.
- Anonymous endpoint remains parser-only research; no transport, endpoint request, static attestation spoof, provider registration or live generation.


---

# UPDATE 2026-12-13 — SIWC fresh invalid_grant recovery source/tests green

- Current tested source HEAD: `bfe7f99405d4e63d284d59399f11ead7f542ef40`; tests-only workflow `49091361446` completed SUCCESS.
- DSH now has one bounded fresh-authorization retry after `invalid_grant`: discard the one-time code, retain the issued client ID, use fresh state/nonce/PKCE, and use the exact redirect URI for that attempt. Same-tab held-response retry has been removed.
- Node 22 and Node 24.22.1 OAuth/SIWC suites: each 89 tests, 88 pass, 0 fail, 1 skipped. Provider diagnostics 24 passed; anonymous bridge protocol/runtime compile 21 passed; localization 131 passed; host auth smoke 48 passed.
- The effective transform durably journals `pendingRegistration` with issued client ID before the first token exchange; regression tests cover successful persistence and fail-closed storage errors.
- Evidence remains source/CI only. The original device `invalid_grant` root cause is unclassified; Free plan inference is blocked by current eligibility; paid Plus/Pro live inference and streaming/cancel/session/quota are unverified. No APK was built/installed in this tests-only run.
- Next: diagnostic APK build and packaged source/manifest verification; no installation or device/account/network changes.

---

# OWNER PRIORITY OVERRIDE — 2026-12-16 — CHATGPT FREE / OFFICIAL ANDROID CLIENT

This addendum supersedes older instructions in this document to continue SIWC as the active implementation, use Anonymous/WebView guest as the ChatGPT solution, or move to another provider/Account Runtime Gateway. Those paths remain historical research only. The single active task is DSH-CHATGPT-ACTIVE-TASK.md.

Mandatory order: finish read-only audit of official ChatGPT Android APK (Manifest, every DEX, auth, exact client IDs, server communication, session lifecycle); compare verified findings with DSH source; then implement a genuine ChatGPT Free account route in ordinary DSH chat; validate live Free prompt, streaming, cancellation, continuity, refresh/logout and quota attribution. Do not substitute Codex, API billing, Anonymous guest or another provider.

Current evidence/limitations: package com.openai.chatgpt v1.2026.342; Manifest and v3 signer report extracted; auth URLs/scopes and serializer field names identified; Play Integrity references found but enforcement not proven. JADX stopped at ~35% with 110 errors. Raw APK/DEX are not currently in the analysis workspace; exact client ID, full session lifecycle and inference protocol remain unresolved. Details: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.

DSH branch dsh-go-russian-integration was at 06248a060fda0f3d91a06b6b62576a94a02236c2 before the documentation update. Workflow #1536 / run 49670323912 succeeded on that SHA; this is not live ChatGPT Free proof.

Investigate a genuine authorized account route. Do not forge package identity/signing/Play Integrity or bypass security/entitlement challenges. Presence of an SDK does not prove a server requirement.

Every new chat starts by opening DSH-CHATGPT-ACTIVE-TASK.md, then checking current HEAD and latest ledger entry. Do not ask the owner to restate the task.

---

## Superseding ChatGPT status — official Android account route (2026-12-16)

This section supersedes older ChatGPT/SIWC and Anonymous status as the current active engineering route. Those earlier conclusions remain historical evidence and must not be generalized to the selected official-app account route.

| Provider | Plan | Current route evidence | DSH status |
|---|---|---|---|
| ChatGPT | Free | Official Android APK static audit confirms OAuth/PKCE/token and account-session structures; exact OAuth client config, credential backend, main inference request and quota attribution remain unresolved. | Research in progress; no official consumer-account adapter or live prompt. |
| ChatGPT | Go | Not separately traced in the APK evidence; do not infer from Plus/Pro. | Not established. |
| ChatGPT | Plus | Same app route is under investigation; plan entitlement and real DSH inference not tested. | Not established. |
| ChatGPT | Pro | Same app route is under investigation; plan entitlement and real DSH inference not tested. | Not established. |
| ChatGPT | Business / Enterprise | Not tested; don't infer from personal account evidence. | Not established. |

Confirmed client-side observations so far: authorization-code flow with PKCE/state/nonce, package-derived callback and conditional app_hash, OAuth token exchange and ID-token claim validation, Auth0/DPoP credential structures, two Play Integrity-related paths, redirect header sanitation and SSE→WebSocket handoff metadata. A wham/usage callsite exists, but its response schema and relation to consumer-plan quota remain unresolved. None of these facts alone proves that an external client is entitled to call the same inference service or that server-side app/attestation checks are absent.

Current audit state: run #7 failed in the local source exporter after successful multidex decompilation; run #8 is executing with the tuple-key bug fixed. See docs/session-log/2026-12-16-chatgpt-official-apk-audit.md and the append-only ledger for exact run IDs and hashes.
