> **HISTORICAL PLAN — SUPERSEDED BY THE 2026-12-16 OWNER DECISION. DO NOT EXECUTE THE STEPS BELOW.** Current controlling documents: [canonical ChatGPT integration decision](DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md), [active ChatGPT task](../DSH-CHATGPT-ACTIVE-TASK.md), and [canonical multi-provider product decision](DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md).
>
> Current ChatGPT route: read-only official Android APK architecture/auth/session/network research, then reuse verified mechanisms in a separate ChatGPT consumer adapter inside DSH's ordinary chat. A client/protocol compatibility investigation is reserved only if evidence shows the primary path is incomplete. SIWC/DCR/browser OAuth, Anonymous/guest/WebView, Codex and API-key billing are historical, not active solutions. Do not follow old SIWC/invalid_grant steps below.
>
> Product delivery direction: DSH is intended to replace/substitute the official ChatGPT Android app, but the exact technical substitution mechanism remains unrecovered. Do not guess package/signing/install/update/data-migration details or change the device. DSH remains a universal multi-provider workspace with one canonical conversation and provider switching; ChatGPT is the only active provider task.
>
> Do not bypass login, CAPTCHA, Turnstile, Sentinel, PoW, integrity/attestation or entitlement gates; do not forge package/signature/attestation identity. This file is retained as historical evidence only.

---

# DSH — рабочий план закрытия ChatGPT

**Версия:** 1.0  
**Дата:** 11 декабря 2026 года  
**Репозиторий:** `webmany1985-a11y/qwen`  
**Рабочая ветка:** `dsh-go-russian-integration`  
**Ранее зафиксированный HEAD:** `6a7c8b9` — повторно проверить перед изменениями.  
**Последний ранее проверенный CI:** `#48712132692` — успешно завершился, но не подтверждает реальную работу ChatGPT.

---

## 1. Главное правило — очередность

**Сейчас единственная активная цель — ChatGPT.**

Пока ChatGPT полностью не закрыт, не начинать Gemini, Qwen Chat, Claude, DeepSeek, Account Runtime Gateway или другие следующие этапы. Не вести параллельную работу над другими провайдерами и не переключаться на них из-за сложностей с ChatGPT.

**Не подменять ChatGPT интеграцией Codex. Codex и его квоту не использовать.**

## 2. Текущее состояние ChatGPT

### Уже реализовано и покрыто тестами по имеющимся результатам
- SIWC — Sign in with ChatGPT через OAuth/AuthBridge.
- Dynamic Client Registration.
- PKCE S256.
- Авторизация через внешний браузер и локальный callback.
- Проверка OAuth state.
- Обмен authorization code на token.
- Сохранение выданного client ID.
- Обработка `invalid_grant` и безопасная диагностика.
- Защита от повторного callback/replay и повторного обмена кода.
- Восстановление незавершённой регистрации после перезапуска.
- Синхронизация provider route/grant и sign-out.

### Последний ранее известный CI
Workflow `48712132692` завершился успешно. В доступных на тот момент логах:
- Node 22: 87 passed, 0 failed, 1 skipped.
- Node 24: 24 tests passed.
- Flutter-проверки: 131 passed.
- SIWC `invalid_grant` и callback regression tests прошли.

**Ограничение доказательств:** CI подтверждает отдельные участки кода и регрессии, но не подтверждает реальный вход в ChatGPT, успешный token exchange с живым аккаунтом, доступ к inference, streaming, cancellation или работу на Android. APK/runtime проверки в этом CI не заменяют end-to-end проверку. Все эти сведения нужно повторно сверить с актуальным GitHub перед дальнейшими изменениями.

### Известная незакрытая проблема
Ранее на устройстве наблюдался сценарий: браузерная авторизация → возврат callback → принятие state/code → token exchange → HTTP 400 `invalid_grant`. Точная первопричина пока не установлена. Не считать проблему решённой только потому, что искусственные тесты проходят.

### Тарифы
- **Plus/Pro:** реальная consumer-plan генерация через SIWC пока не подтверждена.
- **Free:** отдельно установить eligibility и наличие допустимого рабочего маршрута. Успешный OAuth login сам по себе не доказывает право на inference. Не объявлять Free поддержанным без фактической генерации и подтверждения квоты.

## 3. Последовательность дальнейшей работы

### Этап A — восстановить точную исходную точку
1. Открыть этот план, `DSH-PROJECT-CONTEXT.md`, `DSH-SESSION-LEDGER.md` и `docs/session-log/2026-12-10-chatgpt-siwc-technical-closeout.md`.
2. Проверить фактические HEAD ветки, статус рабочей копии, последние коммиты и workflow runs. Не полагаться на SHA из старых сообщений, пока он не сверен с GitHub.
3. Зафиксировать UTC-время, HEAD, проверенные файлы и актуальные CI IDs в session ledger.
4. Не менять код, пока не восстановлена точная точка и не определён конкретный следующий дефект.

**Результат:** проверенная исходная точка с точным SHA и списком относящихся к ChatGPT файлов.

### Этап B — аудит SIWC и диагностика `invalid_grant`
1. Проследить полный путь: регистрация OAuth-клиента → authorize URL → PKCE/state → внешний браузер → callback listener/deep link → извлечение code → token request → сохранение grant → регистрация provider route.
2. Проверить соответствие `client_id`, `redirect_uri`, `code_verifier`, `code`, content type и параметров token request исходному authorize flow.
3. Проверить, не теряются ли байты authorization code, не происходит ли повторный обмен, не смешиваются ли попытки входа и callback от предыдущей попытки.
4. Сопоставить безопасные поля реального ответа token endpoint (HTTP status, OAuth error, request ID, время; без секретов) с локальными логами.
5. Проверить корректность регистрации OAuth-клиента и допустимость выбранного client registration flow для DSH. Не выдавать unit tests за подтверждение серверной регистрации.
6. Воспроизвести проблему контролируемо и локализовать точную причину. Если `invalid_grant` зависит от внешней серверной политики/регистрации, получить доказательство, а не гадать.
7. Исправлять только установленную причину; добавить regression test; выполнить целевые тесты и CI.

**Результат:** реальный успешный token exchange либо документированный воспроизводимый блокер с доказательствами и перечнем проверенных вариантов.

### Этап C — доказать Plus/Pro end-to-end
После успешного token exchange:
1. Установить, какой аккаунт/план распознан, не записывая чувствительные данные в логи.
2. Получить доступный каталог моделей и определить entitlement выбранной модели.
3. Отправить реальный короткий prompt через ChatGPT consumer-plan маршрут — не OpenAI API key и не Codex.
4. Подтвердить содержательный ответ и источник фактической квоты.
5. Проверить streaming: начало потока, последовательные события, завершение и обработку ошибки.
6. Проверить cancellation во время генерации.
7. Проверить повторный запрос, сохранение/восстановление сессии, sign-out и повторный sign-in.
8. Проверить refresh/expiry/revoke, если эти операции предусмотрены маршрутом.

**Результат:** доказанная работа Plus/Pro от входа до реальной генерации, со streaming, cancellation, session и quota attribution.

### Этап D — отдельно исследовать Free
1. Не переносить выводы Plus/Pro на Free.
2. Установить, допускает ли ChatGPT Free доступ к этому consumer inference маршруту и какие ограничения применяются.
3. Разделить OAuth identity/login, entitlement, model availability и право на inference.
4. Если Free не допускается этим маршрутом, зафиксировать точный подтверждённый предел. Исследовать только технически и политически допустимые альтернативы; не подменять ChatGPT API/Codex/Qwen.
5. Free считать поддержанным только после реального успешного prompt и проверки фактической квоты.

**Результат:** подтверждённый Free маршрут либо ясный доказанный статус «не поддерживается данным маршрутом» с причиной.

### Этап E — Android и регрессия
1. Сначала завершить source audit и локальные тесты.
2. Собрать APK только после согласованного пакета исправлений.
3. Не устанавливать APK и не выполнять изменяющие действия на телефоне без прямого согласия пользователя.
4. На устройстве проверить внешний браузер, возврат в DSH, callback, token exchange, статус подключения, реальную генерацию, streaming, cancellation и повторный вход.
5. При CAPTCHA/проверке безопасности остановиться и передать ручное действие пользователю. Не обходить CAPTCHA или защиту.
6. Повторить целевые тесты и CI после финальных изменений.

**Результат:** воспроизводимый Android end-to-end результат и регрессионный CI.

### Этап F — закрытие ChatGPT
ChatGPT можно пометить завершённым только когда:
- подтверждён реальный вход и сохранение credentials;
- Plus/Pro inference реально отвечает, если этот план заявляется поддержанным;
- Free проверен отдельно и его статус честно установлен;
- streaming, cancellation и session проверены;
- источник квоты и ограничения известны;
- Android-проверка выполнена там, где она необходима;
- CI зелёный после финального кода;
- ограничения и неподтверждённые возможности записаны в session ledger и closeout.

Если работа упирается в блокер, ChatGPT не объявлять готовым. Сначала завершить диагностику доступных вариантов и оформить доказательный closeout. Следующий провайдер не начинать без явного закрытия ChatGPT по критериям выше.

## 4. Постоянные рабочие правила
- Один активный провайдер: ChatGPT.
- Не менять утверждённую очередность и не вести параллельную реализацию других провайдеров.
- Не использовать Codex вместо ChatGPT и не расходовать Codex quota.
- Различать OAuth login, model catalog, CI, APK build и live inference — это разные уровни доказательств.
- Не выдумывать причины ошибок и не ставить статус «готово» по косвенным признакам.
- Не обходить CAPTCHA и защитные проверки; при их появлении остановиться для ручного действия пользователя.
- Не менять настройки телефона, региона, часового пояса, VPN или сети без прямого указания пользователя.
- Не устанавливать APK без прямого согласия пользователя.
- После каждого существенного действия записывать в GitHub session ledger: UTC timestamp, цель, точные пути, commit SHA, workflow/run IDs, команды/тесты, результаты, ошибки и следующий конкретный шаг.
- В каждом статусе отдельно указывать: **подтверждено**, **не подтверждено**, **следующий шаг**.

## 5. Формат следующего рабочего шага
Каждое продолжение начинать с короткой сверки:
1. Какой этап ChatGPT сейчас открыт?
2. Что последнее подтверждено фактическим источником?
3. Какой один конкретный следующий шаг закрывает текущий пробел?
4. Где будет зафиксирован результат?

Не задавать пользователю повторно вопросы, на которые уже есть ответ в проектных файлах. Не перескакивать на другую цель.

## 6. Команда восстановления контекста
> Продолжай строго по `docs/DSH-CHATGPT-EXECUTION-PLAN-2026-12-11.md`. Активная цель — только ChatGPT. Сверь GitHub HEAD и session ledger, затем выполни следующий незакрытый этап. Не переходи к другим провайдерам.


## 2026-12-12T20:19:47.977Z — ChatGPT current Free-account route closeout

- Detailed closeout: `docs/session-log/2026-12-12-chatgpt-current-account-closeout.md` (created in commit `c8c99dc3f6b4453c0a5a245da1f2921c9a6e3251`).
- Current Free account evidence: 11-Dec screenshots show Free and the plan-use consent unavailable/Continue disabled. SIWC identity scopes and plan-use scopes are separate. Free identity-only is not plan inference.
- Phone evidence: `dsh-post-899-chatgpt-success-markers-20261212-1008.json` reports zero token_exchange_succeeded, identity_verified, grant_saved, model_catalog_loaded, generation_started and generation_succeeded markers in the captured log. The 15:00:59Z fast diagnostic reports 23 auth attempts, 12 token-exchange starts, 3 region-not-supported, 9 token-exchange failures and 20 timeouts. These are aggregate markers, not one root cause.
- The two 11-Dec `invalid_grant` exchanges remain unclassified (request IDs `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`, `d7864518-c2e9-4c52-94f4-ed92cd9e5123`). Do not attribute them to Free eligibility or conflate them with later region/timeout failures.
- SIWC tests-only run `49010659142` on `9ca4e823b652ca5bc08d272d80cd6dc873ff74c3`: SUCCESS; Node 22 and 24.22.1 each 89 tests, 88 pass, 0 fail, 1 skipped; provider diagnostics 48 pass; Flutter/localization and host auth bridge smoke steps succeeded. Compare to current HEAD showed no subsequent SIWC patch/script/workflow source changes.
- Diagnostic APK run `49011017735` built and uploaded an artifact; no phone installation or device/account/network/VPN/timezone change was performed.
- ChatGPT status: Free plan inference **blocked by current account eligibility**; paid Plus/Pro live route **unverified**; real inference/streaming/cancel/session/quota **not confirmed**. ChatGPT is not marked ready. The current Free route is closed to a clear blocker; next provider by approved sequence is Gemini, then Qwen Chat.
- Anonymous endpoint remains parser-only research; no transport, endpoint request, static attestation spoof, provider registration or live generation.


## 2026-12-13 — SIWC bounded fresh-authorization retry: tests-only validation passed

- Source HEAD: `bfe7f99405d4e63d284d59399f11ead7f542ef40` on `dsh-go-russian-integration`.
- Workflow `49091361446` (workflow `433099624`, tests-only) completed SUCCESS against this exact SHA. Patch application and all 114 ordered patches passed; the SIWC diagnostic source guard passed.
- Node 22 OAuth bridge + SIWC suite: 89 tests, 88 passed, 0 failed, 1 skipped. Node 24.22.1 same suite: 89 tests, 88 passed, 0 failed, 1 skipped.
- Unified provider diagnostics: 24 passed. ChatGPT anonymous bridge protocol/runtime compile tests: 21 passed. Russian localization regression suite: 131 passed. Host DSH auth smoke suite: 48 passed.
- Anonymous catalogue/generation probes, Qwen Account tests, Qwen subscription model test, APK build, packaged APK checks, APK upload and device installation were skipped as intended in tests-only mode. No live ChatGPT OAuth or inference request was made by this run.
- Confirmed the effective SIWC transform already persists a minimal `pendingRegistration` containing the issued client ID before the first token exchange; tests include durable journal-before-exchange and fail-closed storage cases. On `invalid_grant`, exactly one fresh authorization uses the issued client ID and fresh state/nonce/PKCE; no same-tab held-response redirect remains.
- Remaining: original device HTTP 400 `invalid_grant` root cause is still unknown; Free plan inference remains blocked by account eligibility; paid Plus/Pro live inference, streaming, cancellation, session and quota attribution remain unverified.
- Next: build a diagnostic arm64 APK from this tested source, validate the packaged OAuth retry and `dshauth://return` manifest, upload the artifact only. Do not install it or change the device/account/network settings without explicit user consent.


## ОБЯЗАТЕЛЬНОЕ ОБНОВЛЕНИЕ ЦЕЛИ ВЛАДЕЛЬЦЕМ — 2026-12-14

Это обновление заменяет SIWC-центричные этапы и любые отклонения в сторону самостоятельного WebView-направления выше по тексту.

**Активная цель: ChatGPT Anonymous — и только он.** Довести Anonymous до реальной генерации непосредственно из обычного чата DSH, а не только отдельной provider-страницы или локального bridge. Проверить и подключить полный путь обычного composer → выбранная Anonymous-модель → runtime/provider → реальный ответ. Затем доказать streaming (если реально поддерживается), multi-turn session/history, cancellation, повторные запросы, обработку ошибок, доступность моделей и фактическую квоту/лимиты. Не объявлять готовым по mock/unit tests, model catalog, provider registration, CI или APK build.

SIWC сейчас не является основным маршрутом и не должен снова становиться активной задачей без нового прямого решения владельца. Не тратить работу на повторное развитие SIWC.

**WebView — не цель и не отдельная ветка проекта.** Уже имеющаяся WebView-заготовка — только экспериментальный транспортный кандидат внутри Anonymous. Приостановить её развитие. Возвращаться к ней только если конкретный аудит текущего Anonymous bridge покажет, что она технически необходима; до такого доказательства приоритет — аудит и доведение текущего Anonymous маршрута. Не путать исследование транспорта с готовой интеграцией и не позволять ему вытеснить основную задачу.

Другие провайдеры и Account Runtime Gateway не начинать до закрытия ChatGPT Anonymous. Codex не использовать вместо ChatGPT и не расходовать Codex quota. При каждом продолжении перечитывать это уточнение и сверять следующий шаг с ним.

## 2026-12-14 — Active Anonymous transport amendment

The SIWC-first text above is superseded by the Anonymous priority lock already appended. The WebView pause has now been lifted only because source research found the honest mobile anonymous route requires Play Integrity attestation and direct web clients use anti-abuse challenge machinery that DSH will not spoof or solve.

The existing isolated official ChatGPT guest page is now the selected transport **inside Anonymous**. It is not a new provider and does not change the main objective. Ordinary DSH chat continues through the local OpenAI-compatible provider bridge; the bridge drives the visible ChatGPT guest composer, forwards incremental DOM text, maps DSH session IDs to guest conversation URLs, and cancels through the page's visible stop control. Manual security checks remain user-completed.

Current honest limitations: only `auto` is exposed; structured guest quota is unavailable; browser conversation URL mapping is process-local (if unavailable after restart, full DSH history is resent); tools/multimodal are not supported by this bridge. Live Android generation is not yet confirmed. Do not copy or implement proof-of-work, Turnstile, Cloudflare or Sentinel solvers, or spoof mobile app identity/attestation.

---

# OWNER PRIORITY OVERRIDE — 2026-12-16 — CHATGPT FREE / OFFICIAL ANDROID CLIENT

This addendum supersedes older instructions in this document to continue SIWC as the active implementation, use Anonymous/WebView guest as the ChatGPT solution, or move to another provider/Account Runtime Gateway. Those paths remain historical research only. The single active task is DSH-CHATGPT-ACTIVE-TASK.md.

Mandatory order: finish read-only audit of official ChatGPT Android APK (Manifest, every DEX, auth, exact client IDs, server communication, session lifecycle); compare verified findings with DSH source; then implement a genuine ChatGPT Free account route in ordinary DSH chat; validate live Free prompt, streaming, cancellation, continuity, refresh/logout and quota attribution. Do not substitute Codex, API billing, Anonymous guest or another provider.

Current evidence/limitations: package com.openai.chatgpt v1.2026.342; Manifest and v3 signer report extracted; auth URLs/scopes and serializer field names identified; Play Integrity references found but enforcement not proven. JADX stopped at ~35% with 110 errors. Raw APK/DEX are not currently in the analysis workspace; exact client ID, full session lifecycle and inference protocol remain unresolved. Details: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.

DSH branch dsh-go-russian-integration was at 06248a060fda0f3d91a06b6b62576a94a02236c2 before the documentation update. Workflow #1536 / run 49670323912 succeeded on that SHA; this is not live ChatGPT Free proof.

Investigate a genuine authorized account route. Do not forge package identity/signing/Play Integrity or bypass security/entitlement challenges. Presence of an SDK does not prove a server requirement.

Every new chat starts by opening DSH-CHATGPT-ACTIVE-TASK.md, then checking current HEAD and latest ledger entry. Do not ask the owner to restate the task.