# DSH — АКТУАЛЬНЫЙ ПЛАН CHATGPT ANONYMOUS

**Версия:** 3.0  
**Дата:** 14 декабря 2026 года  
**Статус:** действующий приоритетный план, подтверждённый владельцем проекта  
**Репозиторий:** `webmany1985-a11y/qwen`  
**Рабочая ветка:** `dsh-go-russian-integration`

> **Этот документ — единственный актуальный план работ по ChatGPT.** Он заменяет прежнюю цель SIWC из плана от 11 декабря и любые решения ассистента о WebView. Если старые планы, checkpoints, заметки, CI-коммиты или сообщения противоречат этому документу, действуют правила здесь. Не восстанавливать старую цель по историческим файлам.

## 1. Цель проекта

Довести до реальной работы **ChatGPT Anonymous в обычном чате DSH**: пользователь открывает стандартный чат DSH, выбирает Anonymous-модель и получает ответ ChatGPT через интегрированный runtime.

Работать именно над Anonymous-маршрутом. Не подменять задачу авторизацией SIWC, браузерным входом или другой архитектурой.

## 2. Зафиксированные решения владельца — обязательны

1. **Anonymous — единственное активное направление ChatGPT.**
2. **WebView запрещён как транспорт и как архитектура решения.** Не добавлять, не подключать и не использовать WebView для загрузки ChatGPT, чтения DOM, передачи промптов или получения ответов. Если WebView-код обнаружится в ChatGPT-пути или его build path, считать его неутверждённым техдолгом и удалять; не использовать.
3. **SIWC/OAuth не является текущей целью.** Не возвращаться к login, DCR, PKCE, callback, token exchange и account-based ветке, если владелец отдельно не изменит приоритет.
4. Не использовать Codex и его квоту вместо ChatGPT.
5. Не начинать Gemini, Qwen Chat, Claude, DeepSeek или общий Gateway, пока владелец не закроет ChatGPT Anonymous либо не изменит очередность.
6. Не считать старые планы, автоматически созданные ассистентом WebView-коммиты и запущенные ими workflow разрешением на смену архитектуры.
7. Не повторять неизменённый запрос к старому endpoint после уже зафиксированного отказа. Любая новая проверка live inference должна отвечать на конкретную новую техническую гипотезу и иметь заранее определённый критерий остановки.
8. Не подменять исследование Anonymous другим провайдером или искусственным локальным mock. Mock-тесты проверяют DSH-код, но не доказывают доступность реальной генерации.

## 3. Текущее подтверждённое состояние на 2026-12-14

### 3.1 Подтверждено в текущей ветке

- Этапы A и B выполнены: активный ChatGPT runtime снова использует прямой `ChatGptAnonClient`; ChatGPT-specific WebView transport, guest Dart host/transport, JS driver и Android plugin удалены.
- Рекурсивное Git tree scan на SHA `5f200408f42f142822c55ff7d75ef6af2b603f75` не обнаружил ChatGPT guest/WebView transport файлов. Installer удаляет старые generated WebView файлы, импорты, asset и plugin registration из pinned DSH tree; workflow source gate проверяет отсутствие этих компонентов и наличие прямого клиента.
- Общая upstream-зависимость `webview_flutter` остаётся в приложении для других функций. Она не используется ChatGPT Anonymous и не должна удаляться в рамках этой задачи без отдельного основания.
- Runtime-only CI `49242585177` на точном SHA `5f200408f42f142822c55ff7d75ef6af2b603f75` завершился SUCCESS. Подтверждены installer/source gate, Android Kotlin compile, Node 22/24 regressions, DSH session-header seam, Flutter Anonymous protocol/runtime suite (26 tests), localization regression, ARM64 runtime build, runtime-upgrade contract и real DSH auth-bridge smoke. APK packaging/signing/hash/upload были SKIPPED.
- Новый прямой Sentinel requirements endpoint `POST https://chatgpt.com/backend-anon/sentinel/chat-requirements` принял один диагностический запрос с DSH UUID, truthful DSH User-Agent и `p:null`: HTTP 200, без Cloudflare mitigation; сервер вернул token и объекты PoW/Turnstile. Значения не логировались.
- Новый прямой conduit handshake `POST https://chatgpt.com/backend-anon/f/conversation/prepare` принял no-message запрос с DSH UUID, truthful DSH User-Agent и build ID: HTTP 200, без Cloudflare mitigation, выдал `conduit_token`. Токен не логировался и не сохранялся.
- Оба ответа доказывают доступность только соответствующих handshake endpoints. Они НЕ доказывают доступность inference.
- Отдельный legacy client всё ещё использует `android.chat.openai.com/backend-anon/models`, `/backend-anon/conversation/init` и старый `/backend-anon/conversation`. Единственный исторический generation POST к старому endpoint вернул HTTP 403 `Unusual activity`; этот неизменённый запрос не повторять.
- Известные reverse-engineered источники описывают новые прямые цепочки, но не являются официальным контрактом OpenAI. Их browser impersonation, TLS fingerprint spoofing, proxy rotation и challenge solvers не копируются.

### 3.2 Последние live diagnostics (2026-12-14)

- Run `49245721294` (SHA `7945271ff7c7aa7b03745bde09c108ad465edeba`) подтвердил: landing GET 200; `/backend-anon/sentinel/chat-requirements` 200; persona `chatgpt-noauth`; `force_login=true`; PoW, Turnstile и `so` имеют `required=true`; no-message `/backend-anon/f/conversation/prepare` вернул 200 и conduit token.
- Guarded direct generation run `49246151263` (SHA `1ed010c0370c4b9eb75fc799105e4b9b43153b83`) SUCCESS как диагностическая задача, но сама генерация **SKIPPED до отправки prompt**: challenge gate не пройден. Ни одного conversation POST не было.
- MWeb run `49246545057` (SHA `72fad82fcb8087b8668099729a1f59e1f7a8c5b8`) SUCCESS как диагностическая задача, но generation **SKIPPED**: finalize вернул persona `chatgpt-noauth`, `force_login=true`; prepare response пометил PoW, Turnstile и `so` как обязательные.
- No-context MWeb probe в run `49246625622` (SHA `bedcd38afbba5a6a74c7cdf8752b2a6770c85820`) подтвердил, что `POST /unauth-mweb/conversation/prepare` возвращает HTTP 200 и conduit token, если не отправлять `clientContextualInfo`. С DSH/native object в этом поле ранее был HTTP 400 `Invalid clientContextualInfo`.
- В том же no-prompt run `49246625622` MWeb `conversation/updates` после успешного prepare, но без поля `prompt`, вернул HTTP 409 без тела. Это только отказ пустого/no-prompt запроса; не доказывает результат реального сообщения и не является проверкой inference.
- Legacy direct Flutter client пока всё ещё использует `android.chat.openai.com/backend-anon/models`, `/conversation/init`, `/conversation`. Его единственный зафиксированный generation POST дал HTTP 403 `Unusual activity`; неизменённый запрос не повторять.
- Runtime-only run `49244757934` на SHA `1fcb7bea5f05ec08adefcac8863c70a0e183f348` завершился SUCCESS: Android Kotlin compile, Anonymous session-header seam, bridge protocol/integration compile, Sentinel requirements probe, localization regression, ARM64 runtime build, upgrade contract и real DSH auth-bridge smoke — SUCCESS; APK packaging/upload — SKIPPED. Sentinel probe подтвердил PoW/Turnstile/so required и `force_login=true`.
- Runtime-only runs `49244843683` (SHA `707dc088e78175517238bafcfc03050d0396624b`) и `49244933785` (SHA `7ad10df34982e3ab1291170867c27553453adc51`) завершились SUCCESS: Kotlin/Node/bridge/localization tests, ARM64 runtime build, upgrade contract и auth-bridge smoke — SUCCESS; MWeb requirements probe — SUCCESS; APK packaging/upload — SKIPPED. MWeb requirements prepare/finalize вернули 200, но не сняли challenge gate.
- Run `49245246102` на SHA `e23020bab6662eb1b5c428b273b7428629569e5a` завершился terminal SUCCESS: Sentinel probe SUCCESS, ARM64 runtime build, upgrade contract и auth-bridge smoke SUCCESS; generation probe SKIPPED; APK packaging/signing/hash/upload SKIPPED.

### 3.3 Пока НЕ подтверждено

- Реальная генерация ChatGPT Anonymous и содержательный ответ модели через новый direct/MWeb transport.
- Streaming, cancellation и session continuity на реальном upstream.
- Возможность DSH пройти текущий Sentinel gate без browser identity/challenge-solving: сервер сообщает `force_login=true` и обязательные PoW/Turnstile/`so`.
- Возможность использовать MWeb updates с честным DSH-клиентом: no-context prepare прошёл, но no-prompt updates ответил 409; реальный prompt не отправлялся из-за challenge gate.
- End-to-end работа обновлённого upstream в обычном DSH composer.
- Источник, лимиты и reset фактической Anonymous-квоты.
- Рабочая APK из финального Anonymous-only transport. APK packaging пока не запускался для текущего кода.

## 4. Порядок выполнения — не перескакивать

### Этап A. Восстановить чистую исходную точку — ВЫПОЛНЕН

Подтверждение: ветка и история проверены; прямой client/runtime сопоставлены с pre-WebView baseline; карта WebView-зависимых файлов составлена. Результат зафиксирован в текущем дереве и CI run `49242585177`.

1. Проверить ветку, HEAD, diff/рабочее дерево, последние коммиты и workflow runs.
2. Сверить текущие файлы с последним известным состоянием прямого Anonymous client до WebView-интеграции.
3. Составить точный список WebView-зависимых файлов, регистрации Android plugin, изменений DshFlutterEngine/DshApp, UI, installer и workflow.
4. Не делать массовый revert по диапазону коммитов: отделить WebView-изменения от независимых исправлений Anonymous bridge/runtime.
5. Зафиксировать baseline в append-only session ledger.

**Выход этапа:** карта изменений и безопасный план удаления неутверждённой ветки без потери полезных Anonymous-исправлений.

### Этап B. Вернуть Anonymous-only архитектуру — ВЫПОЛНЕН

Подтверждение: ChatGPT-specific WebView transport/host/driver/plugin удалены; installer очищает остатки и проверяет direct-only source gate; runtime снова вызывает прямой Anonymous client. CI run `49242585177` прошёл на SHA `5f200408f42f142822c55ff7d75ef6af2b603f75`.

1. Удалить WebView из активного runtime и обычного чата DSH.
2. Удалить неиспользуемые WebView host/plugin/controller/driver, Android registration, WebView-specific UI и installer mappings, если они не нужны другой утверждённой функции.
3. Вернуть прямой Anonymous client как единственный ChatGPT transport.
4. Сохранить полезные, не зависящие от WebView улучшения: session mapping, cancellation, lifecycle, error propagation, model/default selection, локальный bridge и mock integration tests — после проверки каждого diff.
5. Удалить вводящие в заблуждение подписи/статусы, представляющие WebView как Anonymous transport.
6. Проверить отсутствие WebView imports, plugin registration, WebView dependencies и browser DOM bridge в активном пути ChatGPT.
7. Не собирать APK до завершения этапов B–D.

**Выход этапа:** обычный DSH чат направляет ChatGPT-запросы только в утверждённый прямой Anonymous runtime; WebView не входит в build path.

### Этап C. Исследовать и реализовать жизнеспособный Anonymous transport

1. Провести аудит актуального прямого клиента: endpoint lifecycle, модели, init, request body, headers, response format, stream events, errors, sessions и cancellation.
2. Сопоставить его с актуальными публично доступными техническими сведениями о ChatGPT Anonymous. Отдельно помечать официальный контракт, наблюдаемое поведение и reverse-engineered сведения.
3. Проверять альтернативные Anonymous-маршруты как самостоятельные гипотезы: определить протокол, необходимые данные, допустимость прямого HTTP-клиента, формат ответа и возможность DSH-интеграции без WebView.
4. Не считать стороннюю реализацию доказательством доступности маршрута для DSH. Сначала статический анализ и локальные тесты; затем одна минимальная live-проверка только если она проверяет новую гипотезу.
5. Не подменять отсутствующие server-issued credentials/attestation выдуманными данными и не строить обход защитных проверок. Если endpoint требует недоступный DSH-клиенту механизм, зафиксировать точный технический предел и продолжить поиск другого Anonymous-маршрута.
6. Не повторять старый POST `/backend-anon/conversation` в прежнем виде: он уже дал 403 unusual activity.
7. Для каждого варианта фиксировать: источник сведений, точный endpoint/протокол, обязательные prerequisites, тест, результат, ошибки и решение — продолжать/отбросить.

**Выход этапа:** прямой Anonymous transport, который реально принимает запрос и возвращает ответ, либо доказательно установленный блокер по конкретным вариантам и следующий технически обоснованный вариант.

### Этап D. Полная проверка runtime и обычного чата

После появления жизнеспособного upstream:

1. Каталог моделей и выбор доступной Anonymous-модели.
2. Реальный prompt из стандартного DSH composer.
3. Содержательный ответ от ChatGPT.
4. Streaming: начало, дельты, завершение, ошибки и обрыв соединения.
5. Cancellation во время генерации.
6. Сессии: несколько сообщений, продолжение диалога, переключение сессий, восстановление после restart.
7. Ошибки 401/403/429/5xx, timeout, malformed stream и network loss.
8. Поведение при недоступном каталоге и изменении доступных моделей.
9. Фактическая квота: источник, лимит, reset и влияние запросов. Не придумывать quota metadata, если upstream её не предоставляет.
10. Проверить, что локальный bridge не раскрывает bearer key и не ломает обычные DSH providers.

**Выход этапа:** доказанная end-to-end работа в обычном DSH чате, а не только mock или отдельный probe.

### Этап E. Тесты, CI и APK

1. Запустить целевые Node/Flutter/Kotlin тесты для изменённых компонентов.
2. Выполнить installer idempotence и проверки, что WebView не возвращается в сборку.
3. Запустить runtime/ARM64 build на точном финальном SHA.
4. Только после прохождения source tests/runtime build собрать APK из утверждённого Anonymous-only кода.
5. Зафиксировать workflow run, source SHA, artifact ID, APK размер и SHA-256.
6. Проверить состав APK и отсутствие неутверждённого WebView transport.
7. Не устанавливать APK на телефон без отдельного прямого указания владельца.
8. Старые APK, включая артефакты от WebView-trigger workflow, не маркировать как рабочую Anonymous-сборку.

**Выход этапа:** проверяемый APK artifact, собранный из конкретного SHA с Anonymous-only транспортом.

### Этап F. Проверка на Android и закрытие

1. После сборки и явного согласия владельца провести read-only/ручную проверку на устройстве.
2. Проверить обычный DSH чат, Anonymous model, реальную генерацию, streaming, cancellation и сессии.
3. Не менять регион, часовой пояс, VPN, сеть, аккаунт или данные устройства без прямого указания.
4. Зафиксировать доказательства и ограничения.
5. ChatGPT Anonymous можно назвать рабочим только при подтверждённом ответе реального ChatGPT из обычного DSH чата и прохождении ключевых критериев runtime.
6. Если upstream остаётся заблокированным, статус — «не готово / технический блокер», с точными фактами и проверенными альтернативами. Не подменять его SIWC, WebView, Codex или другим provider.

## 5. Обязательные критерии готовности

- [ ] WebView отсутствует в активном ChatGPT runtime и build path.
- [ ] SIWC/OAuth не является обязательной частью Anonymous.
- [ ] Обычный DSH composer вызывает Anonymous runtime.
- [ ] Модельный каталог получен реальным Anonymous endpoint.
- [ ] Реальный prompt возвращает содержательный ответ ChatGPT.
- [ ] Streaming подтверждён на реальном ответе.
- [ ] Cancellation проверен.
- [ ] Session continuity проверена.
- [ ] Ошибки upstream передаются без подмены статуса.
- [ ] Квота описана только в пределах фактических данных.
- [ ] Целевые тесты и CI прошли на точном финальном SHA.
- [ ] APK собран из этого SHA, его hash и artifact ID записаны.
- [ ] Android end-to-end проверка выполнена после согласия владельца.

## 6. Правила ведения проекта

- Перед каждым этапом сверять актуальный HEAD, рабочее дерево, инструкции и журнал.
- Историю журнала не переписывать и не удалять; новые записи только append-only.
- Секреты, токены, cookies и персональные данные не записывать.
- Разделять факты, гипотезы и выводы; у каждого вывода указывать источник и SHA/run/task.
- Не объявлять тест успешным, если шаг был skipped; не переносить результат старого SHA на новый.
- Не повторять неизменённую неудачную попытку.
- Не делать несогласованные архитектурные миграции и не запускать APK packaging на гипотезах.
- Не задавать владельцу вопросы, ответы на которые уже есть в проекте.
- При препятствии продолжать независимую техническую работу.
- Каждый существенный шаг заканчивать обновлением session ledger и проверкой записи после commit.

## 7. Команда восстановления контекста

**Продолжай строго по `docs/DSH-CHATGPT-EXECUTION-PLAN-2026-12-14.md`. Единственная активная цель — ChatGPT Anonymous в обычном чате DSH. WebView запрещён. SIWC/OAuth не является текущей целью. Сначала сверяй HEAD и журнал, затем выполняй следующий незакрытый этап. Не возвращай старые цели из планов и checkpoints.**


## Состояние плана на 2026-12-14 — этапы A и B выполнены

- Проверенный HEAD с восстановленным прямым Anonymous runtime: `5f200408f42f142822c55ff7d75ef6af2b603f75`.
- Этапы A и B подтверждены исходниками и CI: WebView-транспорт ChatGPT, Dart host/transport, JS driver и Android plugin удалены; прямой `ChatGptAnonClient` подключён в runtime; installer удаляет старые generated WebView-файлы/регистрацию и содержит source gate. GitHub code search по `GuestWebView`, `chatgpt_anon_guest`, `guest_web_driver` вернул 0 совпадений. Общая зависимость `webview_flutter` в upstream DSH остаётся для посторонних функций и не используется ChatGPT Anonymous.
- CI run `49242585177`, SHA `5f200408f42f142822c55ff7d75ef6af2b603f75`: SUCCESS. Пройдены Kotlin compile, Node session-header tests (3/3), Flutter Anonymous protocol/runtime tests (26/26), localization tests, ARM64 runtime build и auth-bridge smoke. Source gate выполнился успешно. APK packaging, legacy models probe и legacy generation probe были SKIPPED.
- Новая одноразовая проверка `POST https://chatgpt.com/backend-anon/sentinel/chat-requirements` с `p:null` вернула HTTP 200; в ответе присутствовали token, proof-of-work object и turnstile object. Значения токенов/параметров не сохранялись. Это подтверждает доступность requirements endpoint, но НЕ подтверждает, что challenge необязателен или что генерация доступна.
- Диагностический скрипт расширен только безопасными boolean-флагами `required` и наличием challenge metadata, без записи секретных значений. Изменение SHA `1fcb7bea5f05ec08adefcac8863c70a0e183f348`; CI run `49244757934` выполняется. Дождаться его результата, прежде чем решать, возможно ли продолжить прямой HTTP без имитации browser identity.
- Этап C остаётся незавершённым: текущий Flutter client всё ещё использует старые `android.chat.openai.com/backend-anon/models`, `/conversation/init`, `/conversation`. Новый chatgpt.com Sentinel endpoint пока только исследован; conversation prepare/inference не проверялись. Реальная генерация не подтверждена.
- Отдельно: неутверждённый WebView APK artifact `16725788201`, run `49227665600`, SHA `42d8a4ddd23e0bbfe2567b6faf5066a8372504a5`, digest `sha256:99f6dbe2bb816efc63cb05760dff9667be361b8db3d136d1d96283121d51e344`. Не использовать, не распространять, не устанавливать как рабочую сборку.

**Следующий шаг:** завершить run `49244757934`; по boolean-результатам определить обязательность PoW/Turnstile/so. Затем исследовать прямой HTTP conversation prepare на новом Anonymous endpoint без challenge-solving, browser impersonation, proxy rotation или фальшивых client signals. Не отправлять conversation prompt до подтверждения, что prerequisites могут быть выполнены честным DSH-клиентом.


## Текущее состояние выполнения — 14 декабря 2026, 11:31 (+03)

- Этапы A и B завершены по исходникам: прямой `ChatGptAnonClient` восстановлен; ChatGPT-specific Guest WebView Dart/JS/Kotlin files, plugin registration, host wiring and driver удалены из активного пути; installer cleanup и direct-only source gate включены. Отдельная app-wide dependency `webview_flutter` и Qwen WebView module оставлены, потому что они не относятся к ChatGPT Anonymous.
- Подтверждение на исходном SHA `5f200408f42f142822c55ff7d75ef6af2b603f75`: workflow `49242585177` SUCCESS. 26 Flutter Anonymous protocol/runtime tests passed; Android Kotlin compile, Node 22/24 regressions, session-header seam, localization, ARM64 runtime build, runtime-upgrade contract and real DSH auth-bridge smoke passed. APK packaging/signing/hash/upload skipped intentionally.
- Live diagnostic: `GET https://chatgpt.com/` returned 200 and build ID. One `POST /backend-anon/sentinel/chat-requirements` with `p:null` and truthful DSH identity returned 200 and issued token + proof-of-work + Turnstile objects. Secret values were not logged. This proves requirements endpoint reachability only, not message access.
- Current research candidate: direct HTTP `/unauth-mweb/sentinel/chat-requirements/prepare` followed by one finalize request with only server-issued prepare token and no challenge data. Probe source `chatgpt_anon_mweb_probe.mjs` performs no conversation, no browser spoofing, no challenge solving and no retry. Runs `49244843683` (SHA `707dc088e78175517238bafcfc03050d0396624b`) and `49244933785` (SHA `7ad10df34982e3ab1291170867c27553453adc51`) are in progress; do not assume probe result until logs are read. A separate Sentinel metadata probe run `49244757934` (SHA `1fcb7bea5f05ec08adefcac8863c70a0e183f348`) is also in progress.
- Latest branch HEAD when this status was written: `2d0e44c27148bf3d49a88608d3a0ba1d941c7510`. Application runtime has not been changed by the probe additions. No current APK artifact exists; no APK was installed.
- Next: read the MWeb prepare/finalize response from the existing workflow run. If it requires proof-of-work/Turnstile/browser data, stop that route without synthesizing those values and continue researching a direct Anonymous path. If challenge-free finalize succeeds, assess the subsequent no-message conversation-prepare step and response format before integrating. Do not send a prompt until all no-challenge prerequisites are demonstrated.


## Дополнение — no-message Anonymous conduit prepare подтверждён

- Isolated probe workflow `49245032160`, source SHA `a9597355dfa97a815051ed4b1f73c4f9bdafebec`, completed SUCCESS: https://github.com/webmany1985-a11y/qwen/actions/runs/49245032160.
- Probe performed public landing GET (HTTP 200, build ID present), then one `POST /backend-anon/f/conversation/prepare` with a minimal no-message payload, truthful DSH User-Agent, DSH UUID and current build ID. No Sentinel, PoW, Turnstile, cookies, browser fingerprint, proxy, prompt, or conversation request was sent.
- Prepare response: HTTP 200, `cf_mitigated=none`, JSON, keys `conduit_token,status`, `conduit_token_present=true`. The conduit token was not logged or persisted.
- Confirmed: direct Anonymous conversation-prepare handshake is reachable without challenge values. Not confirmed: whether the final conversation endpoint accepts a request without PoW/Turnstile, and no inference/streaming has been tested.
- Latest branch HEAD before this documentation update: `f300e0654ea3310f0d829ca6440bbf5486653bf0`. Existing MWeb probes `49244843683` and `49244933785` and Sentinel-required-flags probe `49244757934` remain in progress; their results are still unknown. Do not send a prompt until required challenge flags and MWeb results are reviewed.


## 2026-12-14 — MWeb no-context handshake and challenge-gate update

- MWeb `conversation/prepare` succeeds without `clientContextualInfo` (HTTP 200, conduit token present); adding a DSH-native object to that field previously returned HTTP 400 `Invalid clientContextualInfo`. Do not fill the field with browser-like or invented values.
- MWeb requirements prepare/finalize return HTTP 200, but requirements still report PoW, Turnstile and `so` required, and finalize reports `force_login=true`. The guarded MWeb probe therefore stops before conversation preparation/updates and sends no prompt.
- A separate no-prompt updates probe, after a valid no-message prepare in the same session, returned HTTP 409 with no body. This does not establish how a valid prompt would be handled; do not treat it as a successful generation probe.
- Guarded MWeb script syntax issue: run `49246437466` failed at `chatgpt_anon_mweb_probe.mjs:183` with `SyntaxError: Invalid regular expression flags` due to double-escaped slash/backslash in the HTML block regex. Corrected regex and added explicit force-login/persona/PoW/Turnstile/so/Arkose gate in commit `72fad82fcb8087b8668099729a1f59e1f7a8c5b8`; syntax and guarded skip verified by run `49246545057`. Direct diagnostic run `49246463177` failed at the same syntax check; corrected and re-run as `49246625622` SUCCESS.
- Direct client/runtime/installer application source blobs are unchanged from the stage A/B validated baseline SHA `5f200408f42f142822c55ff7d75ef6af2b603f75`: client blob `3dc4e8241560e6660ce3ccc7ad5e7ba0341e86b6`, runtime blob `df904738104b450325f3e7806026bee4ddac14c4`, installer blob `d29880a4a2c372ada2bc74d72ce255590d637832`. No app runtime integration was changed in these probe commits.
- Latest checked branch HEAD before this plan append: `ba9bea7026b03e11e36e8fc29bbd3568dcfcb199`. No APK was packaged or installed.


## 2026-12-14 — Runtime-only CI completion update

- Runs `49244757934`, `49244843683` and `49244933785` are now confirmed terminal SUCCESS. Their exact job steps show Android Kotlin compile, Anonymous bridge/session tests, localization tests, ARM64 runtime build, runtime-upgrade contract and real DSH auth-bridge smoke passed. The relevant Sentinel/MWeb probes completed; APK packaging, signing, hash verification and upload were SKIPPED in all these runs.
- Run `49245246102` remains in progress at ARM64 runtime build on SHA `e23020bab6662eb1b5c428b273b7428629569e5a`; generation was skipped by gate. Recheck its terminal result separately.
- These runs validate source/runtime build on their own SHAs; they do not prove live Anonymous generation and do not produce a current APK.
- Latest checked branch HEAD before this plan append: `ca5b15903144316181900e95db737a2ee92e7d54`. Application client/runtime/installer source remains unchanged from baseline SHA `5f200408f42f142822c55ff7d75ef6af2b603f75`.


## 2026-12-14 — Physical Android network verification

- Phone-channel read-only task `dsh-anon-direct-http-phone-probe-20261214-0844` completed `ok` on the actual Android device network. Landing GET 200; `/backend-anon/sentinel/chat-requirements` 200; persona `chatgpt-noauth`; `force_login=true`; PoW, Turnstile and `so` all report `required=true`; direct no-message `/backend-anon/f/conversation/prepare` 200 with conduit token.
- The same phone task confirmed MWeb requirements prepare/finalize HTTP 200, persona `chatgpt-noauth`, `force_login=true`; MWeb no-context `conversation/prepare` HTTP 200 with conduit token. No prompt or challenge response was sent.
- Phone task `dsh-anon-mweb-device-updates-token-20261214-0844` completed `ok`: carried server-issued cookies in memory, prepared MWeb conversation, then called `conversation/updates` with no prompt and no challenge data; response was HTTP 409, empty body. No cookies/tokens were persisted or logged. A prior phone attempt `dsh-anon-mweb-device-no-prompt-updates-20261214-0843` failed before the request because Android `printf` hit `Argument list too long`; the later streaming/header-safe task superseded that failed attempt.
- Phone task `dsh-anon-legacy-models-init-phone-20261214-0845` completed `ok`: legacy Android model catalogue GET returned HTTP 200 with `gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, `auto`; legacy `conversation/init` POST returned HTTP 200 and a limits/metadata object. No generation POST was sent.
- Device inspection showed Android 13 / SDK 33, locale `ru_RU`; DSH process was running and official ChatGPT app was foregrounded. This was read-only inspection; no app launch, settings change, account change, or data deletion occurred.
- This confirms the same Anonymous Sentinel gate on the actual phone network, not only GitHub Actions: `force_login=true` plus required PoW/Turnstile/`so`. Do not send a prompt or add challenge-solving/browser impersonation. The no-prompt 409 does not establish how a valid prompt would be handled.


## 2026-12-14 — Model catalogue and no-prompt quota preflight

- Lightweight direct diagnostics run `49247428589` (SHA `4f281a5080247583c21ae9bd3f43129311659d67`) SUCCESS: current `https://chatgpt.com/backend-anon/models?iim=false&is_gizmo=false` and legacy `https://android.chat.openai.com/backend-anon/models` both returned HTTP 200 without a custom User-Agent. Both returned the same five slugs: `gpt-5-6`, `gpt-5-6-mini`, `gpt-6`, `gpt-6-mini`, `auto`. The current response model item has the exact fields consumed by `ChatGptAnonModel.fromJson` (`slug`, `title`, `max_tokens`, `reasoning_type`, `enabled_tools`, among others). No model-catalogue code change is needed.
- Lightweight direct diagnostics run `49247765385` (SHA `5588eaf5c89acffab27e914d30a2dbe54e179208`) SUCCESS: legacy `POST /backend-anon/conversation/init` with the exact current client body and no custom User-Agent returned HTTP 200; `default_model_slug=auto`, `model_limits_count=0`, `limits_progress_count=3`. This is preflight metadata, not generation.
- Physical-phone quota task `dsh-anon-limits-values-20261214-0849` returned: `blocked_features` includes `image_gen` with `limit=0` and reset in 4 weeks, and `deep_research` with `limit=null`; `limits_progress` reports `file_upload remaining=3` (reset 2026-12-15), `paste_text_to_file remaining=3` (reset 2026-12-15), and `dictation remaining=1` (reset 2026-12-21). Default/intended model is `auto`. These are non-chat feature limits; the response did not expose a text-chat remaining quota. Therefore the observed 403/unusual-activity and force-login gate are not established as chat-quota exhaustion.
- Run `49245246102` is terminal SUCCESS; its Android compile, Anonymous bridge/session tests, Sentinel probe, localization, ARM64 runtime build, upgrade contract and auth-bridge smoke passed. APK packaging and upload were SKIPPED.
- Latest checked branch HEAD before this plan append: `5588eaf5c89acffab27e914d30a2dbe54e179208`. Application client/runtime/installer code remains unchanged; no inference prompt was sent and no APK was packaged.


## 2026-12-14 — Model-picker semantics and legacy cookie hypothesis

- Run `49248490308` (SHA `5a602826072d030013b2835e683eb4ddb3ccea37`) compared both current and legacy catalogues. Both return the same five model records, each with `enable_infer=false`; however, the same response contains `versions` entries `6` and `auto` with `enabled=true`, slugs `gpt-6` and `auto`, and an `Instant` preset for `gpt-6`. Categories identify Auto and Instant. The enabled versions, not top-level `enable_infer`, are the model-picker availability contract.
- An intermediate change `42d115e2c1b31ab6e02decfcd39ebc4d650da2d0` incorrectly filtered on `enable_infer=false` and would have removed all models. Corrected in client `ba7f2fef42c6d6c6e5597f3c390bb1bb5407bf5e`, tests `672b2057f87bdd2b702a58ea1b271daa09205e87`, and runtime error text `42a39429200ed012920d32c57f890d1f8f32f9dc`: use `versions.enabled/slugs` when present; fallback to all parsed models for older responses without version metadata. Expected current picker: `gpt-6` and `auto`.
- Phone cookie probe `dsh-anon-init-cookie-probe-20261214-0850` showed `conversation/init` sets Cloudflare cookie names `__cf_bm`, `__cflb`, `_cfuvid`. Follow-up no-message test `dsh-anon-legacy-no-message-cookie-probe-20261214-0853` POSTed an empty `messages` array to legacy `/backend-anon/conversation` with and without those server-issued cookies; both returned HTTP 403, application/json, 121 bytes. Thus cookie persistence alone does not clear the legacy server block. No prompt was sent.
- Current runtime-only validation for the corrected version filter is run `49248895940` on SHA `8d6dc13a9888461cdc2a63a2d84f0561682e0947`; check its terminal result before treating the code change as verified. Earlier incorrect run `49248690270` was on SHA `42d115e2c1b31ab6e02decfcd39ebc4d650da2d0` and must not validate the corrected code.
- None of these changes remove the primary generation blocker: actual phone Sentinel still says `force_login=true` and requires PoW/Turnstile/`so`. No real prompt, no challenge-solving, no browser or WebView.


## 8. Обновление статуса — 14 декабря 2026, фактическая генерация на Android

- На физическом Android выполнена одна новая проверка legacy Anonymous generation: public build ID получен с `chatgpt.com/`; серверные cookies собраны в памяти; `POST /backend-anon/conversation/init` вернул HTTP 200; затем один запрос `POST /backend-anon/conversation` с моделью `auto` и точной DSH-структурой вернул HTTP 403, JSON, `Unusual activity`, ноль SSE data frames и отсутствие ответа. Cookie/build ID вариант не устранил отказ. Это не повтор неизменённого CI-запроса: тест выполнен на реальном Android network после build ID и init, с same-session cookies.
- До этого no-message POST к legacy `/backend-anon/conversation` возвращал 403 как без cookies, так и с серверными cookies. Следовательно, отсутствие cookie jar не является достаточным объяснением.
- Legacy `conversation/init` возвращает HTTP 200 и default model `auto`; response не показывает text-chat remaining quota. Feature limits относятся к image generation, deep research, file upload, paste-to-file и dictation; не трактовать `image_gen limit=0` как лимит чата.
- Model picker: текущая и legacy каталоги возвращают пять записей; top-level `enable_infer=false` встречается и у доступных версий. Реальная eligibility определяется `versions.enabled/slugs`: доступны `gpt-6` и `auto`, Instant preset указывает на `gpt-6`. Клиент использует это поле, fallback сохраняет старую совместимость. Не возвращать ошибочную фильтрацию только по `enable_infer`.
- Клиент теперь классифицирует HTTP 403 с текстом `Unusual activity` как `unusual_activity`; source/test commit `4fe20f7e8c3675414bbbfad7dce49c6e25600232`.
- Исправление идентичности CI: ранние Node probes посылали Android-labelled User-Agent из GitHub Actions, что не было достоверным представлением Android. Custom User-Agent удалён из Node probes; повторные CI запросы с default Node identity сохранили те же Sentinel flags. Android network результаты получены отдельными phone-channel tasks.
- Текущий статус Stage C: legacy Android conversation route подтверждённо блокирует inference как unusual activity даже после build ID/cookies/init; новый `backend-anon/f` требует `force_login=true` и обязательные PoW/Turnstile/`so`; MWeb no-context prepare выдаёт conduit token, но no-prompt updates дают HTTP 409, а требования также включают challenge gates. Ни один маршрут пока не вернул реальный ответ ChatGPT. Это подтверждённый блокер трёх проверенных вариантов, но не доказательство отсутствия всех возможных Anonymous маршрутов.
- Runtime-only CI: run `49248895940` failed before compilation because Maven Central returned HTTP 429 for Gradle Kotlin DSL plugin marker `6.4.2`; no source diagnostic. Retries `49249201591` (SHA `f862fdbd32e364bf35dfd5a48f01a95d0792fa88`) and `49249361374` (SHA `4fe20f7e8c3675414bbbfad7dce49c6e25600232`) were in progress at Gradle compile; check exact terminal results. APK packaging remains intentionally skipped.
- Следующий шаг: дождаться CI на точном HEAD, затем исследовать оставшиеся direct Anonymous варианты без challenge solving, WebView, browser identity spoofing, proxy rotation или SIWC. Не повторять legacy generation POST в неизменном виде. Не собирать APK, пока не найден подтверждённый transport.


## 2026-12-14 — Web-host legacy endpoint also refuses Anonymous

- Direct diagnostics run `49249674280`, source SHA `f1658dbfb45690aa567218a2c32b58b2d1fabd87`, SUCCESS. On `chatgpt.com`: landing GET 200, legacy `POST /backend-anon/conversation/init` 200; no-message `POST /backend-anon/conversation` returned HTTP 403 `application/json` both without cookies and with server-issued cookies. The same 403 was independently reproduced against `android.chat.openai.com` using exact client headers and on the physical phone. This excludes the web-host legacy route as an obvious alternate.
- The current direct diagnostics run also confirms: current and legacy model catalogues return 200; exact legacy client headers still include enabled versions `gpt-6` and `auto`; legacy `conversation/init` returns 200; cookie persistence does not clear the 403.
- Source error mapping now distinguishes 403 bodies containing `Unusual activity` as `unusual_activity`; runtime surfaces that as an upstream unusual-activity restriction, separate from local DSH quota/transport failure. Client/test commit `4fe20f7e8c3675414bbbfad7dce49c6e25600232`; runtime message/test commit `e1a5809d3a5c0e8fd78f4c251787a769756f17db`.
- Corrected model availability uses `versions.enabled/slugs`; current live enabled slugs are `gpt-6` and `auto`. The top-level `enable_infer=false` flag is retained as raw metadata and is not used as a model-picker gate.
- Runtime-only runs `49249201591`, `49249361374`, `49249469368` and the latest run for commit `e1a5809` were still in progress at Android Gradle compile when last checked. Run `49248895940` failed before compilation due Maven Central 429. Do not claim the corrected source tests passed until a terminal SUCCESS on a SHA containing the client/test/runtime commits.
- No real ChatGPT answer, no APK, no device changes. Current confirmed blocker remains upstream Anonymous access: legacy routes return 403 unusual activity; new `backend-anon/f` and MWeb requirements say force login and require PoW/Turnstile/`so`. This is not a proven chat-quota exhaustion.


## 2026-12-14 — Unapproved WebView build artifact identified

- Earlier unapproved workflow run `49227665600` completed SUCCESS on SHA `42d8a4ddd23e0bbfe2567b6faf5066a8372504a5`, which contains the rejected WebView transport. It produced artifact `16725788201` (`dsh-go-1.4.1-russian-arm64-apk`, 228,104,388 bytes) and integrated source artifact `16724325942`. These artifacts are **not approved**, are not Anonymous-only, and must not be installed, distributed, or described as the current working APK.
- The last earlier APK run `49169473065` predates the WebView transport and also predates the current direct Anonymous work; it is not the current build.
- No approved APK has been packaged from the current Anonymous-only source. Keep packaging disabled until the direct Anonymous transport and runtime tests are verified.


## 2026-12-14 — Corrected model filter passed Flutter protocol tests

- Runtime-only run `49249201591`, source SHA `f862fdbd32e364bf35dfd5a48f01a95d0792fa88`, job `151514698886`: Android Kotlin compile SUCCESS; Antigravity metadata contract SUCCESS; Node 22/24 OAuth regressions SUCCESS; unified provider diagnostics SUCCESS; ChatGPT Anonymous session-header seam tests SUCCESS; ChatGPT Anonymous bridge protocol/integration compile tests SUCCESS; Russian localization regressions SUCCESS. The model-version filter tests are included in step 26 and passed.
- At the last check, run `49249201591` had progressed to step 34, Upload integrated source tree; ARM64 runtime build and remaining upgrade/auth-bridge checks were still pending. It is not yet a terminal workflow SUCCESS.
- Runs `49249361374` (source SHA `4fe20f7e8c3675414bbbfad7dce49c6e25600232`), `49249469368` (SHA `ec1612537d97a7aec2f99c4e123366bb5b685535`) and `49249876518` (SHA `e1a5809d3a5c0e8fd78f4c251787a769756f17db`) remained at Android Gradle compile at the same check. These later SHAs include unusual-activity error mapping and runtime message changes, so their tests are still required.
- Run `49248895940` remains a pre-compilation Maven Central 429 failure; it is superseded by the retry run `49249201591`, whose relevant Flutter tests have passed.


## 2026-12-14 — Error-code and model-filter tests passed

- Runtime-only run `49249361374`, source SHA `4fe20f7e8c3675414bbbfad7dce49c6e25600232`: Android Kotlin compile SUCCESS; Node 22/24 regressions SUCCESS; unified provider diagnostics SUCCESS; ChatGPT Anonymous session-header seam SUCCESS; ChatGPT Anonymous bridge protocol/integration compile tests SUCCESS. This SHA includes model-version filtering and `unusual_activity` classification tests.
- At last check run `49249361374` had passed the ChatGPT test step and was in Russian localization regression tests; ARM64 runtime build and remaining upgrade/auth-bridge checks were pending.
- Runtime message localization commit `e1a5809d3a5c0e8fd78f4c251787a769756f17db` is being validated by run `49249876518`; it was still at Android Kotlin compile at last check.
- Run `49249201591` (SHA `f862fdbd32e364bf35dfd5a48f01a95d0792fa88`) has also passed ChatGPT protocol tests and reached ARM64 runtime build; it predates the unusual_activity classification commit.


## 2026-12-14 — Runtime-only run 492492 completed successfully

- Run `49249201591`, job `151514698886`, source SHA `f862fdbd32e364bf35dfd5a48f01a95d0792fa88`, terminal SUCCESS. Confirmed: Android Kotlin compile; Antigravity metadata contract; Node 22/24 OAuth regressions; unified provider diagnostics; ChatGPT Anonymous session-header seam; ChatGPT Anonymous bridge protocol/integration compile tests (including enabled-versions model filtering); Russian localization; integrated source upload; ARM64 runtime build; runtime upgrade contract; Antigravity runtime exclusion; real DSH auth-bridge smoke.
- APK packaging, APK hash/signing, APK upload and release publication were all SKIPPED by runtime-only mode. This run produces no APK.
- This run validates the model-version filter but predates the later unusual_activity error classification and localized runtime message. Those later changes are covered by runs `49249361374` and `49249876518`, still pending at last check.


## 2026-12-14 — Latest test corrections, model-picker UI audit and public MWeb reference

- Failed CI runs 49281231062 (SHA cff3ea2167ebe9b6692ad247f58ae854066dd32e) and 49281623545 (SHA f33223b4a75dbb1f6cf69296c71af1495dcdd9a1) exposed two test-fixture/assertion errors, not upstream inference errors: protocol fixture used context_window although the parser consumes upstream max_tokens; SSE test searched escaped raw JSON wire text instead of decoding each data frame. Fixed in commits af63f67987ee88a349c04e454b587e512bbaef93 and 6e5c58117e3357cf1fdc5d6de55e45279f63568f respectively.
- Reviewed provider-page model availability. The live catalogue has enable_infer=false on model records while versions.enabled/slugs marks gpt-6 and auto as enabled. The client already filters correctly; the page's raw-flag Unavailable label was misleading. Removed it in commits 9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f and 90ee94af517ace225a460dabfd6b90c1d2b608d9.
- Runtime-only CI runs: 49300060871 (SHA 6e5c58117e3357cf1fdc5d6de55e45279f63568f), 49300274846 (SHA af63f67987ee88a349c04e454b587e512bbaef93), 49300452508 (SHA 9c872cc4a78f3fa36665ae02a2a59583c2b8ba8f), and 49300472506 (SHA 90ee94af517ace225a460dabfd6b90c1d2b608d9). At this append, all four had passed patch restore/apply, Flutter setup/dependency setup and Maven mirror configuration, and were at Android Kotlin source compilation; none had a terminal result yet. The last run is the one containing the final UI cleanup and both test corrections. APK packaging/signing/hash/upload/release are skipped by runtime-only.
- Public source audit: xtekky/gpt4free OpenaiChat.py describes MWeb requirements prepare/finalize, then form-urlencoded conversation prepare with browser-specific clientContextualInfo and conversation/updates with prompt plus requirements token; it also computes PoW and may send challenge tokens. This explains why DSH no-context prepare 200 and no-prompt updates 409 are not end-to-end evidence. Do not copy fabricated browser metadata or challenge solving.
- Public source audit: 6Kmfi6HP/chatgpt2api-cf uses official Android app identity headers, pooled/rotated device UUIDs after upstream refusals, and configurable egress placement. Do not copy these mechanisms into truthful DSH identity transport.
- No new live endpoint call, challenge response, prompt, inference quota use, APK packaging/install, or device setting change occurred. Stage C remains open; no real ChatGPT Anonymous answer is confirmed.
- Next: inspect terminal CI and exact logs on run 49300472506; if source tests/analyzer pass, continue ARM64 runtime, upgrade contract, Antigravity exclusion, auth-bridge smoke and artifact checks. Continue looking for a direct Anonymous route that accepts truthful DSH identity without browser-only context or challenge solving.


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


## Priority update — 2026-12-15

The newly reported GPT-6/Auto failures identify a local model-switch compaction budget mismatch (65,536 completion reservation versus 34,834 declared context). This now takes priority over Android-host preflight and over revisiting the historical 403. The implementation is DSH-local: explicit 8,192 per-model completion defaults for Anonymous `gpt-6`/`auto`, plus route-scoped compaction headroom and summary cap of 4,096 each. Other providers are left unchanged.

Runtime-only CI is the next gate. Do not send a generation prompt or repeat the historical 403 probe as part of this budget fix. After CI, separately validate the installed DSH behavior; Android preflight and any device action remain separate steps. The new archive was not attached to the current conversation, so the 34,834/65,536 values are user-reported until raw archive lines are available. An explicit request-envelope `maxTokens=65536` would take precedence over adapter defaults and is covered as a negative control in the smoke test.


## 2026-12-15 — Current-build closeout by owner direction

The current ChatGPT Anonymous implementation phase is closed as **not ready / technical blocker**, and the approved fallback sequence is activated. This is not a claim that all possible Anonymous routes are impossible.

- Local GPT-6/Auto compaction-budget regression is fixed and CI-verified on workflow 49526587120 / code SHA 4e775f409a93917c3f05fedb2b2d7b1ad0ca6860 (83 Anonymous tests, analyzer, ARM64 runtime build and compaction smoke passed). No live generation was proven.
- Legacy Android conversation returned upstream 403 Unusual activity; direct web-host requirements returned force_login=true and required PoW/Turnstile/so; MWeb requirements required challenges and no-prompt updates returned 409.
- The Android-host requirements-only button was found and tapped once on the phone (task dsh-android-host-preflight-full-ui-flow-20261215t1444z), but no safe response fields/status were captured. Shell reproduction was not possible because the installed package is non-debuggable and run-as cannot read the persisted DSH device ID. This candidate is **inconclusive**, not a proven server denial. No prompt, challenge, prepare or generation was sent.
- Deferred Android-client-identity/Play Integrity candidate remains BLOCKED for current sideload DSH build: no confirmed OpenAI allowlist/enrollment/provisioning contract. No package spoofing, device-ID rotation or fake attestation.
- Fallback provider order has been revalidated and appended to provider progress files: Gemini consumer plan blocked; Qwen Chat consumer route blocked and scraping is excluded; Claude consumer subscription OAuth cannot be routed through a third-party DSH provider; DeepSeek consumer route unconfirmed while Open Platform API is separate developer billing.

**Next active project stage:** Account Runtime Gateway design/source audit, per the approved roadmap. This stage must preserve independent provider adapters and exact credential/entitlement/billing semantics; it must not fabricate access where no supported route exists.

Full evidence and handoff: `docs/session-log/2026-12-15-chatgpt-anonymous-current-build-closeout.md`.

# Owner priority override — 2026-12-15

The owner explicitly superseded the next-stage handoff in this plan. Do not proceed to Account Runtime Gateway while the owner-directed ChatGPT Android-client replacement investigation is active.

New active priority: build a DSH-owned Android client intended to replace the official ChatGPT Android app in the user experience, and determine whether OpenAI's Android-host backend route will accept DSH's genuine app identity and authorized credentials.

This does not reopen or erase the historical closeout of the previous Anonymous build. It reopens the distinct Android-host candidate. The existing `/backend-anon/sentinel/chat-requirements` probe remains requirements-only and no-prompt; its previous physical-device response was not captured, so its status remains inconclusive.

Do not impersonate the official ChatGPT package, forge Play Integrity/Sentinel evidence, rotate device identity after a refusal, or bypass login/challenge gates. If the server requires official-package attestation, record the exact response and seek a supported DSH enrollment/credential path. Do not claim that a User-Agent or package-name header alone establishes app identity.

The immediate diagnostic source change and CI status are recorded in:
- `dsh-go-russian/chatgpt-anon/PROGRESS.md`
- `docs/session-log/2026-12-15-chatgpt-android-client-reassessment.md`

The open-source Sign in with ChatGPT / Responses API route remains a distinct fallback candidate, not a silent replacement for the owner-requested Android backend route.

---

# OWNER PRIORITY OVERRIDE — 2026-12-16 — CHATGPT FREE / OFFICIAL ANDROID CLIENT

This addendum supersedes older instructions in this document to continue SIWC as the active implementation, use Anonymous/WebView guest as the ChatGPT solution, or move to another provider/Account Runtime Gateway. Those paths remain historical research only. The single active task is DSH-CHATGPT-ACTIVE-TASK.md.

Mandatory order: finish read-only audit of official ChatGPT Android APK (Manifest, every DEX, auth, exact client IDs, server communication, session lifecycle); compare verified findings with DSH source; then implement a genuine ChatGPT Free account route in ordinary DSH chat; validate live Free prompt, streaming, cancellation, continuity, refresh/logout and quota attribution. Do not substitute Codex, API billing, Anonymous guest or another provider.

Current evidence/limitations: package com.openai.chatgpt v1.2026.342; Manifest and v3 signer report extracted; auth URLs/scopes and serializer field names identified; Play Integrity references found but enforcement not proven. JADX stopped at ~35% with 110 errors. Raw APK/DEX are not currently in the analysis workspace; exact client ID, full session lifecycle and inference protocol remain unresolved. Details: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.

DSH branch dsh-go-russian-integration was at 06248a060fda0f3d91a06b6b62576a94a02236c2 before the documentation update. Workflow #1536 / run 49670323912 succeeded on that SHA; this is not live ChatGPT Free proof.

Investigate a genuine authorized account route. Do not forge package identity/signing/Play Integrity or bypass security/entitlement challenges. Presence of an SDK does not prove a server requirement.

Every new chat starts by opening DSH-CHATGPT-ACTIVE-TASK.md, then checking current HEAD and latest ledger entry. Do not ask the owner to restate the task.