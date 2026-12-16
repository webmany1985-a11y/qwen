> **HISTORICAL PLAN — SUPERSEDED 2026-12-16.** This document records the earlier SIWC-first work sequence. Do not execute it as the active task. The owner-approved current route is defined by [DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md](../../docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md) and [DSH-CHATGPT-ACTIVE-TASK.md](../../DSH-CHATGPT-ACTIVE-TASK.md): complete read-only official Android APK/DEX/auth/session/network research, build the evidence-to-DSH gap matrix, then implement an independent adapter for a genuine ChatGPT consumer account. SIWC/Anonymous/Codex/API-key routes are not substitutes. Preserve the historical observations below as evidence only.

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

---

## 2026-12-16 — New owner priority and APK audit checkpoint

The active task is official ChatGPT Android APK/DEX research followed by genuine ChatGPT Free integration in ordinary DSH chat. Open DSH-CHATGPT-ACTIVE-TASK.md first in every new chat. This supersedes previous SIWC-as-active, Anonymous guest solution and next-provider/Gateway instructions. Parent branch SHA before docs update: 06248a060fda0f3d91a06b6b62576a94a02236c2; CI #1536 / run 49670323912 succeeded on that SHA. Detailed static evidence and limitations: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.