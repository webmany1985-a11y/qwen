> **Актуальный статус на 2026-12-09:** этот файл содержит исторический handoff и не является источником последнего состояния. Перед работой обязательно прочитать `DSH-PROJECT-CONTEXT.md` в ветке `dsh-go-russian-integration` целиком. Основной repo — `webmany1985-a11y/qwen`; телефонный канал — `webmany1985-a11y/telefon-kanal`. R32 final APK опубликован: run #672 / `48318146833`, versionCode `12092205`, runtime R32, SHA-256 `c1725c7c76f0480dea310183f3e0133b63a8b5c28c0a0c8cd779a2cf0c57418f`. APK ещё не установлен; live Gemini text/tool acceptance на телефоне остаётся обязательной. Не использовать старую ветку `android-team/dsh-go-russian-work` как текущую рабочую ветку и не путать её с upstream `ccch1mneyyy/dsh-Go`.

---

# DSH / DSH Go — постоянный контекст проекта и handoff

Последнее обновление: 2026-12-04 (UTC). Это рабочая точка продолжения для следующих сессий. Сначала сверяться с этим файлом и свежим состоянием GitHub; не просить пользователя повторять уже зафиксированное. При новых фактах обновлять этот документ.

## 1. Репозитории и роли

- Основной проект DSH Go / ARK: https://github.com/webmany1985-a11y/qwen
  - Рабочая ветка интеграции: `dsh-go-russian-integration`.
  - Здесь находятся исходники интеграции, патчи, workflow сборки, тесты, APK/release.
- Канал взаимодействия с Android-телефоном: https://github.com/webmany1985-a11y/telefon-kanal
  - `ochered/` — очередь заданий для телефона.
  - `gotovo/` — ответы/результаты выполненных заданий.
  - Команда передаётся созданием JSON-файла в `ochered/`; исполнитель телефона забирает её и публикует результат в `gotovo/`. Проверять фактическое исполнение по коммитам и ответному JSON, а не считать команду выполненной сразу после записи.
  - Текущая сессия подтвердила, что GitHub-интеграция может читать и записывать оба репозитория. Это не равнозначно прямому ADB/экранному доступу к телефону.
- Дополнительный репозиторий Android-команды: https://github.com/webmany1985-a11y/android-team
  - В корне есть `CLAUDE.md`, `README.md`, APK `domashka-55.apk`, `domashka-56.apk`, каталоги `prilozheniya/`, `shablony/`, `tasks/`, `tools/`.
  - Последний просмотренный commit: `1a4ffa1fe6d36922e4a57bddd3580442c292667f` от 2026-11-22, «Добавить минимальное тестовое Android-приложение JARVIS». Не считать этот репозиторий частью DSH Go без проверки связей.

## 2. Подтверждённая хронология диагностики телефона (2026-12-04)

Порядок ниже восстановлен по истории коммитов и файлам `telefon-kanal`, а не по порядку пересланных пользователем сообщений.

### Ранние проверки
- В `gotovo/` есть диагностические отчёты по безопасной проверке ZIP, runtime, APK и ACP. Среди ключевых файлов:
  - `gotovo/dsh-zip-acp-safe-inspect-20261204-0432.json`
  - `gotovo/dsh-latest-zip-focused-20261204-0448.json`
  - `gotovo/dsh-runtime-install-log-check-20261204-0640.json`
  - `gotovo/dsh-tar-parent-entry-audit-20261204-0630.json`
  - `gotovo/dsh-acp-current-runtime-proof-20261204-0950.json`
  - `gotovo/dsh-acp-app-errors-safe-20261204-1002.json`
  - `gotovo/dsh-acp-installed-apk-opener-audit-20261204-1015.json`
  - `gotovo/dsh-acp-subprocess-env-audit-20261204-1022.json`
  - `gotovo/dsh-acp-apk-tar-entry-check-20261204-1030.json`
  - `gotovo/dsh-acp-opener-parent-path-check-20261204-1042.json`
- Эти проверки показали расхождение между упакованным rootfs и установленным runtime: `xdg-open` присутствует внутри APK/rootfs и есть копия в `node_modules/open`, но ожидаемый путь `runtime/rootfs/usr/local/bin/xdg-open` в установленном rootfs отсутствовал. Это ломает/нарушает Android browser handoff. Не сводить проблему только к OAuth или сетевому доступу Gemini.

### Сверка реально установленной версии (новая проверка текущей сессии)
- 2026-12-04 07:07 UTC через очередь телефона выполнено задание `dsh-r19-phone-preflight-202612040707`.
- Запрос: только чтение — версия пакета, runtime, пути opener, APK inventory; никаких установок и чтения токенов/настроек.
- Ответной цепочкой подтверждено:
  - package: `io.github.ccch1mneyyy.dsh_app.test`
  - versionName: `1.4.1`
  - versionCode: `12040623`
  - установленный runtime: `r18-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-657017490a3e`
- Задание `dsh-installed-apk-sha-202612040707` выполнено телефоном в 07:07:55 UTC. SHA-256 реально установленного `base.apk`:
  `a3aad6283e5aab4ec1ff98527559224cddcb999be3a4db7b745dcf244027c52b`.
- Это окончательно подтверждает, что на телефоне сейчас старая сборка `12040623`, runtime r18. SHA совпадает с ранее опубликованной сборкой/релизом `dsh-go-1.4.1-russian-47215978325`, а НЕ с более новой сборкой ниже.
- Важно: прежнее сообщение, будто телефон уже на новой r19 сборке, было неверным. Факты с телефона говорят обратное: установлена r18 / build 12040623.

## 3. Более новая сборка DSH Go (CI, но пока не установлена на телефон)

Подтверждена GitHub Actions run `47270677856` в `qwen`:
- ветка: `dsh-go-russian-integration`
- commit: `86b1f0a6b54f39666c26f3306bad24123aa3a535`
- workflow job: `apply-russian-patches`, job ID `144832262788`
- CI успешно завершил локализацию, OAuth bridge/SIWC tests, интеграцию Antigravity ACP Android provider, сборку ARM64 runtime, проверку ACP provider, browser handoff, smoke test auth bridge, проверку APK/SHA и диагностику SIWC внутри release APK.
- В логах указаны `dsh-antigravity-acp@0.3.7`, runtime `r19-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-9ec880d6a7c2`, `ANTIGRAVITY_ACP_ROOTFS_OK version=0.3.7`, `APK_ACP_BROWSER_HANDOFF_OK`.
- APK: build name `1.4.1`, build number/versionCode `12041305`, package test flavor `io.github.ccch1mneyyy.dsh_app.test`, ARM64. В логе сборки размер около 230.5 MB.
- SHA-256 APK из CI log: `1aedf29c458c6e749dc8cda4c9787b00063a1ab4f43ad7a5a4bfb67fcdf25d87`.
- Release: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47270677856
- Artifact: `dsh-go-1.4.1-russian-arm64-apk`, artifact ID `15811049070`, размер 229262894 bytes, срок хранения до 2027-01-03.
- CI зелёный доказывает сборку и прохождение тестов, но НЕ доказывает установку или реальный успешный запуск ACP на телефоне.
- Не путать новый SHA `1aedf29...` с установленным SHA `a3aad628...`.

## 4. Исходная причина и исправление в коде

- В исходниках `qwen/dsh-go-russian/scripts/apply-antigravity-acp.py` внесено исправление переноса browser opener из staging в рабочий rootfs; в Android runtime обновлении предусмотрена установка `xdg-open` в ожидаемый путь.
- Новая сборка содержит исправленную runtime-логику и проверки browser handoff.
- Рабочая гипотеза: проблема ACP/Gemini могла возникать не только из-за OAuth/сети, но и из-за отсутствующего browser opener / неверного browser handoff. До проверки на новой версии не объявлять это единственной причиной потери связи с Gemini.
- Ранее проверялись доступность Google download server и `accounts.google.com` (HTTP 200), а также свободное место около 10 GB. Это не доказывает, что ACP процесс способен авторизоваться и поддерживать соединение с Gemini.

## 5. Текущее состояние и следующий шаг

- Предыдущее состояние build `12040623` / runtime r18 / SHA `a3aad628...` и последующая промежуточная сборка `12041824` / SHA `6fe54a50...` теперь исторические.
- По свежей диагностике dsh-go-diagnostics-20261204-153914.zip на телефоне установлен build `12041959`; SHA установленного base.apk `c6ef15463dc2780d3ca02dd54ddbaf0caca8b170fae888d5e667ea493cda2d80` совпадает с опубликованной сборкой run `47329348573`.
- На телефоне активен runtime `r19-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-7fa99918d069`; phase=running, tawcEngineActive=true, launchSpawned=true, error=null, connection=connected.
- Владелец проекта ранее явно обозначил: не устанавливать новую APK без его разрешения. Это ограничение сохраняется.
- Следующая работа:
  1. Считать R18→R19 runtime upgrade восстановленным на телефоне; повторная сборка/установка ради manifest ошибки не требуется.
  2. Найти штатный authenticated UI путь для read-only `/antigravity-doctor`; попытка через `fraza` не сработала, а unauthenticated RPC получил 401.
  3. Учесть lazy-start из `apply-antigravity-acp.py`: официальный ACP server намеренно не скачивается и не запускается при одном только чтении каталога моделей; он стартует при первом реальном prompt или при явном `/antigravity-login`. Поэтому отсутствие процесса в idle snapshot само по себе не означает поломку.
  4. Не инициировать OAuth и не отправлять модельный запрос без явного действия пользователя; после будущего реального запуска собрать `[ACP_DIAG]` этапы, exit code, browser handoff и sanitized stdout/stderr.
  5. Разобрать отдельные DeepSeek network errors и `Insufficient Balance`, не смешивая их с runtime/ACP.
- Все команды на телефоне по умолчанию read-only. Не читать `settings.json`, OAuth tokens, cookies, credentials и прочие секреты. Не выполнять установку, удаление данных, очистку, сброс или изменение системных настроек без отдельного разрешения.

## 6. Правила продолжения работы ассистента

- Сначала читать этот handoff и актуальные коммиты/workflows обоих основных репозиториев. GitHub — источник истины для исходников/CI; `telefon-kanal/gotovo` — источник истины для результатов с телефона.
- Не просить пользователя пересказывать историю, названия репозиториев, package ID, версии, SHA или предыдущие проверки, если они уже есть здесь.
- Не путать постановку команды в `ochered/` с выполнением. Подтверждать выполнение только ответным JSON в `gotovo/` и коммитом исполнителя.
- В отчётах явно разделять: проверено на CI; проверено на телефоне; только гипотеза; ещё не сделано.
- Не заявлять, что есть полный прямой доступ к Android/ADB. Доступ к телефону осуществляется через репозиторий-канал, если его исполнитель работает и возвращает результаты.
- Пользователь предпочитает русский язык, краткое живое общение и самостоятельное продолжение работы без повторных вопросов по уже известному контексту.


## 7. Проверка опубликованного APK (2026-12-04, после handoff)

- Повторно получен GitHub Actions artifact ZIP ID `15811049070` через GitHub download endpoint; архив реально скачан и открыт в рабочем окружении.
- В архиве находятся `app-arm64-release.apk` (230515692 bytes) и `SHA256SUMS`.
- SHA-256 APK вычислен локально после извлечения: `1aedf29c458c6e749dc8cda4c9787b00063a1ab4f43ad7a5a4bfb67fcdf25d87`; он совпадает с `SHA256SUMS`, CI log и digest опубликованного GitHub Release asset.
- GitHub Release API подтверждает asset `app-arm64-release.apk`, размер 230515692 bytes, state `uploaded`, digest `sha256:1aedf29...`; прямая ссылка: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47270677856/app-arm64-release.apk
- Значит, готовый APK не просто заявлен CI: бинарник скачан, извлечён и его SHA-256 независимо пересчитан и совпал с опубликованным digest.
- Этот artifact относится к промежуточному run `47270677856`. Он исторически не был установлен на момент проверки; более новая сборка run `47329348573` теперь подтверждена как установленная по совпадающему APK SHA в разделе 8.

## 8. Свежая проверка телефона (2026-12-04, снимок 15:39 local / 12:39 UTC)

- Найден новый архив: /storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261204-153914.zip, размер 19,697 bytes, SHA-256 6b88c301c217fb662377615d25dd5b70e18e5a4c63359c246dcc6b328f2ae8be. ZIP целый. В нём 5 файлов: summary.json (12,218 bytes), settings.json (297 bytes), app-evidence.json (7,007 bytes), engine.log (211,753 bytes), app-errors.json (184 bytes). settings.json не читали.
- Устройство Xiaomi Redmi 220333QNY, Android 13 / SDK 33, arm64, RAM 3,643 MB, свободное место 8,816 MB. Performance tier отмечен как low из-за памяти ниже 5 GiB; lowRam=false.
- APK: versionName 1.4.1, versionCode 12041959, lastUpdateTime 2026-12-04 15:33:22 local. SHA-256 реально установленного base.apk равен c6ef15463dc2780d3ca02dd54ddbaf0caca8b170fae888d5e667ea493cda2d80, совпадает с latest release/run 47329348573.
- Runtime R19 активен: r19-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-7fa99918d069. Сводка: phase=running, currentExecutionMode=tawcroot, tawcEngineActive=true, launchSpawned=true, launchFailureReason=null, error=null. Phone bridge listening, accessibility service connected, local connection state connected.
- Исторические строки runtime_upgrade_blocked:manifest остались в engine.log от предыдущих попыток старой сборки. Позже в том же логе новая попытка успешно завершилась: R19 extract/sync/activate, runtime ready in 37s, затем DSH слушает 127.0.0.1:3080. Не трактовать старые строки как текущую ошибку.
- На активном rootfs присутствует исполняемый /usr/local/bin/xdg-open (397 bytes, executable). Shim принимает только HTTPS и запускает Android VIEW intent; наличие файла подтверждено, фактический browser handoff в этом пассивном снимке не запускали.
- ACP package version 0.3.7 присутствует: dsh-antigravity-acp, @deepseek-ai/dsh-acp, @deepseek-ai/dsh-acp-app и CLI shim dsh-antigravity-acp. ACP cache содержит версию 1.3.0 с agy_acp_server.par (930,848,992 bytes) и localharness_external (123,224,968 bytes). В idle snapshot в ps нет процесса agy_acp_server или pi-ai; видны только DSH node server и phone relay процессы. Из listening TCP портов виден DSH 127.0.0.1:3080; ACP listener не подтверждён. В engine.log нет ACP/Antigravity markers. Но apply-antigravity-acp.py прямо задаёт lazy-start: сервер не скачивается/не запускается при загрузке каталога; стартует при первом prompt или `/antigravity-login`. Поэтому отсутствие процесса в idle snapshot ожидаемо и само по себе не ошибка. Живой ACP session/end-to-end connection всё ещё не доказан; local connection=connected не считать подтверждением официального ACP.
- Старые tmp bridge logs: fwd.log содержит повторные ConnectionRefusedError к upstream 127.0.0.1:53692 с текстом «pi-ai не слушает»; watch.log показывает закрытие порта. Это старые следы отдельного локального forwarding-теста, не доказательство текущего состояния официального ACP. Текущий process/port snapshot также не показывает pi-ai.
- В app-errors.json одна явная последняя ошибка сессии: Insufficient Balance at 2026-12-04T12:38:39.209Z (request id 660a6126-7389-4a38-9d39-d583a208c1f4), без stack. В engine.log этот request id не найден, поэтому провайдера по имеющимся данным не атрибутировать.
- app-evidence.json содержит 39 generic OtherError session entries с пустыми stack; 8 process exit records имеют status 0; два voice calls завершились code 0 с backend=unknown. Android logcat DSH/crash filter не показал FATAL EXCEPTION/ANR/DSH-specific crash.
- После R19 startup в engine.log продолжаются DeepSeek network failures: /auth-api/v0/users/current status 403 / errorCode=network, запросы https://api.deepseek.com/models периодически timeout 5000 ms, иногда каталог загружается с 2 моделями. DNS в runtime многократно переключался между несколькими resolver sets. Это отдельная проблема provider/network, не причина прежнего manifest failure.
- Исторические OpenAI SIWC попытки в engine.log ранее завершались region_not_supported, network, invalid_grant_retry, state_mismatch, wrong_path, manual_unavailable или timeout. Эти события предшествуют последнему R19 startup; свежий снимок не подтверждает успешную SIWC авторизацию.
- Все свежие задания на телефон были только read-only (menyaet=false). APK не устанавливался ассистентом, настройки телефона не менялись, settings.json и секреты не читались.

### Следующие шаги после свежей диагностики
1. Считать R18→R19 runtime upgrade подтверждённо восстановленным на телефоне; повторно собирать/устанавливать APK ради manifest ошибки не требуется.
2. Найти штатный безопасный путь вызова `/antigravity-doctor` через активную DSH-сессию; не обходить auth guard и не читать токены.
3. Разобрать Insufficient Balance и DeepSeek network errors отдельно от ACP/runtime.
4. Для подтверждения ACP end-to-end нужен фактический запуск ACP-запроса и browser handoff; не считать наличие package/cache и локальный порт DSH достаточным доказательством.
## 9. Уточнение по ACP doctor / локальному API (2026-12-04)

- Исходник `dsh-go-russian/scripts/apply-antigravity-acp.py` содержит регистрацию `/antigravity-doctor` (команда DSH host). Она возвращает JSON из `adapter.diagnostics()`, runtime platform/arch и install config; диагностика не запускает OAuth и не открывает браузер.
- Попытка отправить инструкцию выполнить slash command через `tip=fraza` не сработала: JARVIS вернул обычный текстовый ответ о поиске команды. Не считать doctor выполненным.
- Read-only запросы без авторизации к `POST http://127.0.0.1:3080/api/session/list` и `/api/commands/list` ответили `401 Unauthorized` (`x-dsh-go-guard: reject`). Это ожидаемый auth guard. Не извлекать и не использовать токен из `dsh.log`, cookie store, SharedPreferences, credentials или settings.
- Найдена структура сессий в `/root/.dsh/sessions/--root-workspace--/session-<UUID>`, но содержимое сессий не читалось. Для `commands/execute` требуется authenticated DSH RPC и `agentId`; использовать только штатный клиент/активную сессию, не обходить защиту.
- В очередь поставлен следующий read-only аудит: поиск новых diagnostic ZIP, текущих provider errors и список активных session dirs по метаданным. До ответа исполнителя не утверждать, что свежий ZIP найден.
## 10. Продолжение диагностики и исправление ACP exit telemetry (2026-12-04)

- Повторный поиск в `/storage/emulated/0/Download/DSH-Go` подтвердил, что последний ZIP по-прежнему `dsh-go-diagnostics-20261204-153914.zip` (15:39 local, 19,697 bytes); более нового архива не найдено. Более ранний пустой inventory был вызван неполным обходом каталогов; прямой `ls` подтвердил архив.
- С телефона без credentials проверены публичные endpoint: `https://accounts.google.com/.well-known/openid-configuration` вернул HTTP 200; `https://api.deepseek.com/models` вернул HTTP 401 без auth (ожидаемо и подтверждает DNS/TLS/HTTP доступность); `https://oauth2.googleapis.com/token` на GET вернул 404 (ожидаемо для endpoint, предназначенного для POST). В момент проверки полного сетевого обрыва не было.
- В старом DSH log остаются периодические 5-секундные timeout на `api.deepseek.com/models` и повторные 403 на `/auth-api/v0/users/current`. DNS-настройки runtime часто менялись между resolver sets: `8.8.8.8/1.1.1.1`, `134.17.1.0/134.17.1.1`, `223.5.5.5`, IPv6 `2a02:bf0::a/::9`, локальный `192.168.8.1`. Это подтверждает нестабильность/переключения сетевой конфигурации в период логов, но не устанавливает единственную причину. Публичный GET probe показал, что сеть работала в момент нового снимка.
- Кодовый review `apply-antigravity-acp.py` обнаружил дефект диагностики: `lastExit` объявлялся и возвращался `/antigravity-doctor`, но нигде не присваивался. Поэтому exit code официального ACP subprocess терялся.
- Исправлено в `dsh-go-russian/scripts/apply-antigravity-acp.py`: child.done теперь сохраняет `exitCode`, `signal`, `cancelled` либо безопасный error code в `lastExit` и пишет `[ACP_DIAG] process_exit` / `process_failure`. Проверка runtime source теперь требует эти маркеры. Runtime revision поднята до r20; workflow manifest verifiers обновлены с r19 на r20.
- Commit `a182dc9d0b99c0c44c5d8e6196f77f5639f5dce6` содержит ACP exit telemetry fix; commit `7d5d1325ff53b107f11b81b28367cca6500383dc` обновляет workflow verifiers. CI run 405, ID `47339905862`, запущен по push, на момент handoff in progress. Предыдущий run 404 отменён concurrency при обновлении workflow.
- APK R20 ещё не собран/не подтверждён до успешного окончания CI. APK не устанавливать без явного согласия пользователя.
- Команда `/antigravity-doctor` всё ещё не выполнена: попытка `tip=fraza` не является вызовом slash command; unauthenticated local RPC вернул 401. Не обходить auth guard и не извлекать локальный DSH token/cookie. Очередь read-only проверки ACP cache/account endpoint выполнена; результат `gotovo/dsh-r19-acp-cache-integrity-and-deepseek-endpoint-20261204-1307.json`. Сохранённый cache metadata показывает ожидаемую версию 1.3.0 и точные размеры двух файлов. `request_id=660a6126-7389-4a38-9d39-d583a208c1f4` в DSH session JSONL не найден; provider/model attribution не установлена.
## 11. Точная семантика DeepSeek 403 (2026-12-04)

- Установленный `@deepseek-ai/dsh-deepseek-account-platform@0.2.2-rc.1` исходник просмотрен на телефоне. `platformRequest()` логирует `errorCode=no-response` только при fetch exception/нет HTTP-ответа; HTTP 401 при наличии `x-dsh-auth-token` превращается в `expired`; любой другой неуспешный HTTP статус (включая 403) превращается в `network`. Значит, наблюдаемый 403 — это полученный HTTP отказ, а не DNS/socket timeout. Кодовая метка `network` здесь слишком широкая.
- `getProfile` отправляет сохранённый grant в `x-dsh-auth-token` на `GET /auth-api/v0/users/current`; `getBalance` использует `GET /api/v0/users/get_user_summary`. README плагина говорит, что issuer grant должен совпадать с `platformOrigin`; default `platformOrigin` в пакете — `https://platform.deepseek.com`, default `inferenceOrigin` — `https://api.deepseek.com`. Не читать фактический private config/credentials и не предполагать, что defaults не переопределены.
- В случае 403 возможен server-side forbidden отказ для сохранённого grant/аккаунта/происхождения; это не доказывает истечение токена (401 выделен отдельно), не доказывает нулевой баланс и не связано автоматически с `Insufficient Balance`. Нужен безопасный account state/error code либо подтверждённый provider request correlation.
- Следующее read-only задание ищет `request_id=660a6126-7389-4a38-9d39-d583a208c1f4` в DSH session logs и выводит только allowlisted provider/model/status/error fields; conversation text, secrets и credentials не выводятся.
### Request correlation result
- Поиск точного `request_id=660a6126-7389-4a38-9d39-d583a208c1f4` во всех файлах под `/root/.dsh/sessions` не нашёл совпадений. В результате не извлекались session messages. `Insufficient Balance` остаётся без подтверждённой provider/model attribution.
- Дополнительный no-auth probe с телефона: `https://platform.deepseek.com/auth-api/v0/users/current` вернул HTTP 403 (DNS/TLS прошли); `https://platform.deepseek.com/api/v0/users/get_user_summary` вернул HTTP 200. Поскольку профиль endpoint и без авторизации отвечает 403, один лишь статус 403 не позволяет заключить, что сохранённый grant истёк/неверен. Нужен валидированный account state или response body от авторизованного вызова, которые в текущей диагностике отсутствуют.
## 12. ACP cache architecture verification (2026-12-04)

- На телефоне проверены реальные файлы в `/root/.dsh/cache/antigravity-acp/1.3.0-linux-arm64/`: `agy_acp_server.par` 930,848,992 bytes, executable; `localharness_external` 123,224,968 bytes, executable; `.dsh-ready.json` version 1.3.0 и размеры совпадают.
- `file`/`readelf` подтверждают обе программы как ELF64 little-endian ARM64: `agy_acp_server.par` — dynamic shared object, `localharness_external` — static executable. Архив не перепутан с x86_64. Сам бинарник не запускался.
- Следующая read-only проверка смотрит ELF interpreter/NEEDED libraries и resolver spawn path; это может исключить несовместимость системного loader/shared libraries, но не заменяет реальный ACP handshake.
## 13. Найдено критичное env propagation расхождение в ACP spawn (2026-12-04)

- Source review подтвердил конкретную проблему интеграции: `dsh-antigravity-acp/dist/acp/client.js` вызывал `runtime.spawn(..., env: { PYTHONUNBUFFERED: '1' })`. Android direct runtime `runtime/direct/processes.mjs` строит окружение дочернего процесса из `options.env ?? process.env`; при явном `env` оно НЕ дополняется `process.env`. Следовательно, ACP subprocess терял `HOME`, `PATH`, `TMPDIR`, `BROWSER=/usr/local/bin/xdg-open`, `XDG_*` и другие базовые переменные, несмотря на то что DSH host их имел. Это может объяснить, почему browser handoff shim был упакован, но не был доступен ACP subprocess; фактический runtime failure stage ещё не снят.
- Исправление внесено в `apply-antigravity-acp.py`: ACP subprocess получает только безопасный allowlist окружения (`HOME`, `PATH`, `TMPDIR`, `BROWSER`, `LANG`, `LC_ALL`, `XDG_*`, `LD_LIBRARY_PATH`, `SSL_CERT_FILE`, `SSL_CERT_DIR`, `NODE_EXTRA_CA_CERTS`, `TZ`) плюс `PYTHONUNBUFFERED=1`. Полное `process.env` не передаётся, чтобы не раскрывать произвольные credentials/секреты дочернему процессу.
- Из-за изменения runtime source revision поднята до r21; workflow package verifiers обновлены на `r21-dsh0.2.2-rc.1-*`. CI run 409 (ID `47341293282`) был начат до последней правки и может завершиться старой ошибкой проверки guard; run 410 (ID `47341440144`) содержит исправление guard validation и является актуальным кандидатом.
- В первом r21 attempt run 407 был failure: диагностическая integration patch ожидала переписать два child-exit guard, но initial patch уже добавлял новый guard. В последнем коммите это исправлено: script теперь проверяет наличие двух ожидаемых guards вместо повторного rewrite. Не смешивать это с функциональной ошибкой ACP.
- Дополнительно подтверждено на самом телефоне: установленный R19 `client.js` содержит ровно `env: { PYTHONUNBUFFERED: '1' }`; установленный `/opt/dsh-go/direct/processes.mjs` выбирает `options.env ?? process.env`, то есть явный env не наследует родительский. Установленный `direct/preload.mjs` вызывает `installCommands()`. Это доказывает, что в R19 ACP subprocess действительно получал урезанное окружение и не видел `BROWSER`, `PATH`, `HOME`, `TMPDIR` и др.
### R21 CI progress (run 410)
- Run `47341440144` / `https://github.com/webmany1985-a11y/qwen/actions/runs/47341440144` uses head commit `610991f6a7d8d652da4630a90e2ce56f5f792d5e` (script env allowlist + corrected guard verification).
- Step 17 `Integrate official Antigravity ACP Android provider`: success.
- Step 20 `Build arm64 Android runtime`: success.
- Step 21 `Verify Antigravity ACP provider in Android runtime`: success.
- Step 22 `Install host-architecture DSH for auth smoke`: success.
- Step 23 `Smoke-test auth bridge against real DSH runtime`: success.
- Step 24 pinned Android NDK setup: success. Step 25 persistent release signing key: success. Step 26 resilient Maven repository setup: success. Step 27 release APK build was in progress at last poll; engine-upgrade regression, packaged handoff verification, APK hash and artifact upload remain pending.
### R21 APK build retry / Gradle marker issue
- Run 410 (`47341440144`) completed failure at step 27 after three Gradle retries. Exact failure: `Plugin [id: 'com.android.application', version: '9.1.0']` marker artifact `com.android.application:com.android.application.gradle.plugin:9.1.0` could not be resolved from Plugin Portal, Aliyun mirrors, or Google Maven. R21 runtime build, ACP provider verification, host DSH install, and auth bridge smoke had already passed.
- AGP 9.1.0 itself is a published Google Maven module (`com.android.tools.build:gradle:9.1.0`); the failing item is plugin marker resolution. Added a narrow Gradle `pluginManagement.resolutionStrategy.eachPlugin` mapping for `com.android.application` to `com.android.tools.build:gradle:${requested.version}`, preserving the requested version and existing repositories. This bypasses only the marker POM and still resolves the real AGP module from Google Maven.
- New run 411 ID `47343137247`, head commit `d2051d46888f9e7a63f36b4c5f4917ff38859775`, is testing this workaround. Do not mark APK build complete until step 27 and all subsequent regression/package verification steps pass.
- Run 411 progress: step 5 `Verify and apply all 112 patches in order` succeeded; step 6 ARB/XML validation succeeded; Flutter setup was in progress at last poll. The new AGP direct-module resolution workaround has not yet reached Gradle APK build step 27.
- Run 411 advanced past step 17 `Integrate official Antigravity ACP Android provider` successfully; Russian localization tests and patch application also passed. Step 18 integrated-source upload was in progress at last poll; subsequent runtime build and Gradle marker workaround still pending.
- AGP version compatibility checked: pinned upstream wrapper is Gradle 9.3.1, which meets Android's documented minimum for AGP 9.1.0. AGP 9.1.0 is a published Google Maven module; therefore do not downgrade AGP or Gradle solely to address the marker-resolution error. See Android's [AGP compatibility table](https://developer.android.com/build/releases/about-agp) and Google Maven artifact listing.
- Run 411 step 20 `Build arm64 Android runtime`: success. Step 21 `Verify Antigravity ACP provider in Android runtime`: success, including R21 package/runtime verification. Step 22 host-architecture DSH install was in progress; Gradle/APK build step 27 still pending.
- Run 411 step 22 `Install host-architecture DSH for auth smoke`: success. Step 23 `Smoke-test auth bridge against real DSH runtime`: success. Step 24 pinned Android NDK setup was in progress; APK build step 27 and all later checks pending.
- Run 411 steps 24 `Install pinned Android NDK`, 25 `Configure persistent Android release signing key`, and 26 `Configure resilient Maven repositories` all succeeded. Step 27 `Build release arm64 APK with transient-network retries` is now running with direct AGP module resolution.
- Run 411 step 27 `Build release arm64 APK with transient-network retries`: success at `2026-12-04T13:40:03Z`. The direct `com.android.application` → `com.android.tools.build:gradle:9.1.0` mapping resolved the prior plugin marker failure. Step 28 Android runtime engine-upgrade regression tests were in progress; packaged ACP handoff verification, APK SHA, SIWC diagnostics and artifact upload remain pending.
- Run 411 step 28 `Run Android runtime engine-upgrade regression tests`: success. Step 29 `Verify packaged ACP browser handoff runtime`: success. Step 30 APK SHA verification: success. Step 31 SIWC diagnostics inside release APK: success. Step 32 APK artifact upload was in progress; final artifact link/size/SHA to be captured when complete. Step 33 direct release publish is conditional on `publish_apk` input and may be skipped on push.
## 14. R21 final APK published (run 411, 2026-12-04)

- GitHub Actions run 411: `47343137247`, conclusion `success`, head `d2051d46888f9e7a63f36b4c5f4917ff38859775`.
- Release: `https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47343137247`.
- APK: `https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47343137247/app-arm64-release.apk`.
- SHA256SUMS: `https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47343137247/SHA256SUMS`.
- APK SHA-256: `50d20ce6a64af74bc94037c3de1414a45c42cf716bef1c68150b102b5018192f`; size 230,486,835 bytes; versionName 1.4.1; versionCode `12042128`; package `io.github.ccch1mneyyy.dsh_app.test`.
- Runtime: `r21-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-cb0e962b7b2a`; rootfs SHA-256 `c339b856919b963a51f90d806bc87656d1f8ea48e446370835e09ed94a768880`.
- CI passed: all 112 patches; ACP integration patch verification; R21 runtime build; packaged ACP provider and browser handoff verification; host DSH auth smoke; Android runtime upgrade regression tests; packaged APK manifest/rootfs/path/x-dg-open checks; APK SHA; SIWC diagnostics; artifact upload and release publish.
- Important: this is a side-by-side test APK, it does not replace the official app. It has NOT been installed on the user's phone. Phone remains on R19 build `12041959` until the user explicitly authorizes installation. Do not install or change phone without explicit permission.
- Actual official ACP server launch/session/browser handoff on the device is still unverified. R21 addresses the confirmed R19 subprocess env loss and records process exit telemetry; after user-authorized installation, capture a new diagnostics ZIP and verify `[ACP_DIAG] process_exit`, BROWSER handoff and a real ACP request.
## 15. R21 final release verification and follow-up phone diagnostics (2026-12-04)
- CI run 411 `47343137247` completed `success`; all workflow steps 1–33 passed, including ARM64 runtime, ACP provider verification, host DSH auth smoke, Android NDK/signing, Gradle APK build, runtime upgrade regression tests, packaged ACP browser handoff verifier, APK SHA, SIWC diagnostics, artifact upload, and direct release publication.
- Published release `dsh-go-1.4.1-russian-47343137247`: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47343137247
- APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47343137247/app-arm64-release.apk ; SHA256 `50d20ce6a64af74bc94037c3de1414a45c42cf716bef1c68150b102b5018192f`; 230,486,835 bytes; versionCode `12042128`; package `io.github.ccch1mneyyy.dsh_app.test`; R21 runtime `r21-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-cb0e962b7b2a`.
- Run 411 release asset API confirms APK digest `sha256:50d20ce6a64af74bc94037c3de1414a45c42cf716bef1c68150b102b5018192f`. This is a side-by-side test APK and is NOT installed. User has not authorized installation; phone remains on prior R19 build until explicit permission.
- A fresh read-only phone queue command was created: `dsh-r21-followup-latest-diagnostics-zip-and-phone-logs-20261204-1648`, file `telefon-kanal/ochered/20261204T134800-dsh-r21-followup-latest-diagnostics-zip-and-phone-logs-20261204-1648.json`. It inventories the newest DSH diagnostics ZIP and safe engine/app error logs, excludes `settings.json` and all credential/token/cookie/secret files, and does not change device state. Await response in `gotovo/` before claiming the ZIP/log check is complete.
### Freshest phone ZIP/log inspection (2026-12-04 15:39 local)
- Phone queue `dsh-r21-followup-latest-diagnostics-zip-and-phone-logs-20261204-1648` completed `ok`. Latest file in `/storage/emulated/0/Download/DSH-Go` is still `dsh-go-diagnostics-20261204-153914.zip` (19,697 bytes; SHA256 `6b88c301c217fb662377615d25dd5b70e18e5a4c63359c246dcc6b328f2ae8be`). Earlier ZIPs found: 14:01, 12:41, 10:19, 07:24 and older; no newer archive exists in the directory.
- ZIP entries: `summary.json` (12,218 bytes), `settings.json` (297), `app-evidence.json` (7,007), `engine.log` (211,753), `app-errors.json` (184). `settings.json` was deliberately not read. Initial shell's `unzip -Z1`/sed listing failed because Android's bundled unzip/sed use limited options; second command used `unzip -l` and `unzip -p` successfully.
- ZIP summary confirms app `1.4.1+12041959` / versionCode `12041959`, Xiaomi Redmi 220333QNY / Android 13 / arm64, free storage 8,816 MB. Runtime is still R19 `r19-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-7fa99918d069`: `phase=running`, `tawcEngineActive=true`, `launchSpawned=true`, `error=null`, local connection `connected`, phone bridge listening and accessibility connected. R21 release has NOT been installed.
- Focused `engine.log` scan confirms historical `runtime_upgrade_blocked:manifest` entries remain from earlier attempts, followed later by successful R19 startup (`runtime ready in 37s`). They are historical, not the current runtime state. No `ACP_DIAG`, Antigravity server, `agy_acp_server`, `pi-ai` or browser-handoff markers were found in the ZIP log scan. This is consistent with the currently installed R19 lacking the R21 instrumentation and ACP's lazy-start behavior; it does not prove a live ACP session.
- `app-errors.json` contains one explicit latest error: `Insufficient Balance`, request ID `660a6126-7389-4a38-9d39-d583a208c1f4`, at `2026-12-04T12:38:39.209Z`, empty stack. `app-evidence.json` separately holds 39 generic session `OtherError` entries with empty stacks; eight process-exit records all show status 0. No crash/ANR marker was found in the focused engine-log scan.
- DeepSeek remains a separate provider/network issue: repeated `/models` listing sometimes succeeds with 2 models, while account requests return status 403 with `errorCode: network`; at least one `/models` request timed out after 5,000 ms and the previous catalog was retained. `resolv.conf` entries change repeatedly across resolver sets. Do not attribute this to ACP/R21 or runtime upgrade.
- OpenAI SIWC log contains multiple `browser_authorize_notice` events and several `browser_callback_received` events, but no successful token-exchange evidence in this ZIP. Do not treat callback receipt as proof of completed authorization.
- Follow-up phone commands now queued, all `menyaet=false`: `dsh-r19-153914-zip-python-structured-log-summary-20261204-1652` (structured exact counts/log summaries) and `dsh-phone-r19-installed-version-runtime-acp-process-recheck-20261204-1653` (verify installed APK SHA/runtime/current ACP process and related log inventory). Await JSON results in `telefon-kanal/gotovo/`.
### Current live DSH log and installed-build recheck (2026-12-04 16:49 local)
- Phone command `dsh-phone-r19-installed-version-runtime-acp-process-recheck-20261204-1653` completed `ok`. `dumpsys package` confirms package `io.github.ccch1mneyyy.dsh_app.test`, versionName `1.4.1`, versionCode `12041959`, lastUpdateTime `15:33:22`. Installed `base.apk` SHA256 is still `c6ef15463dc2780d3ca02dd54ddbaf0caca8b170fae888d5e667ea493cda2d80`, size 230,515,756 bytes. This exactly matches R19 release 47329348573, not R21.
- Installed R19 ACP client is reconfirmed at `.../dsh-antigravity-acp/dist/acp/client.js:106`: `env: { PYTHONUNBUFFERED: '1' }`. Thus the safe-env propagation fix from R21 is definitely not yet installed.
- Latest related live log is `/data/user/0/io.github.ccch1mneyyy.dsh_app.test/files/runtime/logs/dsh.log`, size 212,950 bytes, mtime 16:47 local. This is 1,197 bytes larger than the ZIP's `engine.log` (211,753 bytes), so the ZIP is not quite the latest log snapshot; live `dsh.log` is now the primary log to inspect.
- Live `dsh.log` counts: `ACP_DIAG=0`, `antigravity=0`, `agy_acp_server=0`, `pi-ai=0`, `browser=32`, `handoff=0`, `runtime_upgrade=6`, `DeepSeek=471`, `deepseek-account=471`, `Insufficient Balance=0` in engine log, `errorCode=56`, `timeout=210`, `FATAL=0`, `ANR=0`. Browser matches are login/browser authorization events, not ACP handoff. Runtime upgrade count 6 corresponds to historical manifest failures; R19 is now installed and running.
- `ps` showed three generic Node processes but no process named `agy_acp_server`, `pi-ai`, or `dsh-antigravity-acp`. ACP lazy-start remains the likely explanation while idle; no real ACP request was triggered.
- Python3 is unavailable in the phone shell, so the structured ZIP parser command returned `python3: inaccessible or not found`; no data was changed. The `unzip -l`/`unzip -p` shell inspection succeeded separately. A follow-up should use `awk`/`grep`/`sed` available on the phone rather than Python.

## 16. R21 installed and verified on device (2026-12-04 14:08 UTC)
- This section supersedes all earlier statements in sections 14–15 that R21 was not installed / phone remained on R19. User explicitly reported manually reinstalling the new build; assistant did not install it.
- Read-only phone task `dsh-phone-after-user-reinstall-verify-installed-build-and-latest-diagnostics-20261204-1406` completed `ok` at `2026-12-04T14:08:54.787978Z`.
- `dumpsys package`: package `io.github.ccch1mneyyy.dsh_app.test`, versionName `1.4.1`, versionCode `12042128`, lastUpdateTime `2026-12-04 17:00:12` local (+03:00).
- Installed base.apk SHA256 `50d20ce6a64af74bc94037c3de1414a45c42cf716bef1c68150b102b5018192f`, size 230,486,835 bytes. It exactly matches published R21 APK and GitHub release digest. Runtime manifest confirms `r21-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-cb0e962b7b2a`, Node 24.22.1, Ubuntu 24.04.5, arm64.
- Active rootfs ACP client contains R21 safe environment allowlist for subprocess (including HOME/PATH/TMPDIR/BROWSER and certificate/timezone variables) plus `PYTHONUNBUFFERED=1`; this verifies the R19 child environment-loss fix is present in the actually installed rootfs.
- Latest ZIP: `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261204-170308.zip`, local mtime 17:03:09, size 19,769 bytes, SHA256 `d1126f00c2c7d3497c8ed5ccad2b56ee6d2a3870ccf11914d6d71cb41faee651`. Contains summary, settings, app-evidence and engine.log. Never read settings.json.
- ZIP summary: `phase=running`, `tawcEngineActive=true`, `launchSpawned=true`, `launchFailureReason=null`, `error=null`, free storage 8,749 MB. Runtime ready in 31–34s in engine log. The Android runtime is running; no current launch failure is shown.
- The latest ZIP's engine log shows repeated DeepSeek `errorCode: network` / `no-response` and intermittent 5-second timeout fetching `https://api.deepseek.com/models`, interspersed with successful model catalogue loads (2 models). Treat this as a separate provider/network problem, not an ACP runtime diagnosis.
- This passive snapshot does not yet prove an actual ACP server session, OAuth completion, or browser handoff. ACP is lazy-started; no ACP process at idle is not a failure. Do not autonomously trigger OAuth or send a model prompt. A new read-only task `dsh-r21-acp-live-evidence-readonly-202612041412` was queued at 14:12 UTC to inspect only current process/listener and existing ACP markers in live logs/latest ZIP; it must not start any process or change state. Await its result before claiming fresh ACP markers.
- All phone commands remain `menyaet=false`; do not install/uninstall APK or change device settings without explicit permission.
- The R21 release CI run 411 remains `success`; run URL: https://github.com/webmany1985-a11y/qwen/actions/runs/47343137247.


### R21 idle ACP process snapshot (2026-12-04 14:12 UTC)
- Phone task `dsh-r21-acp-live-evidence-readonly-202612041412` completed `ok` at 14:12:47Z.
- Installed package identity remains versionCode `12042128`.
- Process snapshot shows DSH Node web server (PID 21488) and phone relay only. No `agy_acp_server`, `pi-ai`, or separate Antigravity ACP process. Only listener confirmed is DSH localhost port 3080; no ACP listener is present.
- The task's attempted live-log paths did not match the actual live log path, so it found no live log file there. Do not interpret that as zero ACP markers in the actual live log.
- The newest ZIP remains `dsh-go-diagnostics-20261204-170308.zip`; its engine.log grep shows no ACP/Antigravity/agy_acp_server/pi-ai/browser-handoff markers. It does contain intermittent DeepSeek network/no-response and model-list timeout entries.
- This is consistent with ACP lazy-start while idle. It is not proof of ACP failure and not proof of ACP success. No OAuth, ACP prompt, or browser launch was initiated.
- Follow-up task queued: `dsh-r21-live-dsh-log-exact-path-acp-scan-202612041413`, using the actual previously confirmed path `/data/user/0/io.github.ccch1mneyyy.dsh_app.test/files/runtime/logs/dsh.log`; read-only, `menyaet=false`. Await its result for accurate live ACP and DeepSeek log counts.


## 17. R21 live ACP scan and штатный путь запуска (2026-12-04 17:18 local)

- Повторно проверен актуальный ответ телефонного канала для задания dsh-r21-live-dsh-log-exact-path-acp-scan-202612041413, commit 8aa92deb4fc20b8189a772acf8afed63095450a3, результат ok.
- Точный live log: /data/user/0/io.github.ccch1mneyyy.dsh_app.test/files/runtime/logs/dsh.log, размер 217,183 bytes, mtime 2026-12-04 17:11:55 local. Скан дал ACP_DIAG=0, antigravity=0, agy_acp_server=0, pi-ai=0, ACP_BROWSER=0, handoff=0. Следовательно, после установки R21 реальный ACP login/prompt ещё не был запущен или не оставил диагностических маркеров; это не доказывает ошибку ACP, так как server lazy-start.
- Тот же live log подтверждает отдельную нестабильность DeepSeek: повторяющиеся errorCode: network и no-response, периодические успешные загрузки списка из двух моделей, тайм-ауты GET https://api.deepseek.com/models после 5 секунд. В логах повторно меняется набор DNS resolver. Не смешивать этот дефект с ACP.
- Source review dsh-go-russian/scripts/apply-antigravity-acp.py подтвердил штатный UI-путь в R21: кнопка «Войти через Google» в карточке Gemini/официальных провайдеров и в выборе модели. Оба UI-пути используют штатную authenticated DSH session и выполняют /antigravity-login; команда вызывает adapter.client.login(signal), затем обновляет каталог моделей. Для безопасной диагностики предусмотрена команда /antigravity-doctor, которая возвращает allowlisted adapter/runtime/install diagnostics без OAuth.
- Вызов slash command через текстовую подсказку/обычный prompt не эквивалентен штатному authenticated command RPC. Не обходить 401 guard и не извлекать session token/cookie. Не выполнять login от имени пользователя.
- GitHub Actions run 411 / 47343137247 повторно проверен: status completed, conclusion success, head d2051d46888f9e7a63f36b4c5f4917ff38859775.
- Следующий шаг после того, как пользователь сам нажмёт «Войти через Google» в DSH: запросить свежий live log/diagnostics ZIP и проверить ACP_DIAG stages, process_exit/process_failure, ACP_BROWSER handoff, завершение OAuth и успешную загрузку Gemini models. До этого не делать новую APK только из-за нулевых ACP markers.
- Все проверки телефона read-only; APK и настройки телефона не менять.


## 18. R21 root cause and R22 backend change (2026-12-04)

- Read-only device probe confirms the actual Android kernel is ARM64 with CONFIG_ARM64_VA_BITS=39; DSH Node process mappings top out in the 39-bit user address range. The installed rootfs is Ubuntu 24.04.5 / glibc 2.39 / arm64.
- The installed Google standalone agy_acp_server.par is version 1.3.0. Google issue #64 reports standalone ACP server 1.3.0 and 1.4.0 aborting on 39-bit ARM64 VA; a later report says 1.4.1 still fails. This matches the installed binary and kernel and explains the generic ACP disconnect before browser handoff. Do not spend more time adjusting xdg-open until the process backend is compatible.
- The separate Linux RLIMIT_RTTIME hypothesis is ruled out on this device: soft/hard realtime timeout is unlimited. Android process seccomp is active (Seccomp: 2), but the known Go CLI faccessat2 clipboard-init failure is conditional on a clipboard helper being present on PATH. The DSH rootfs PATH contains none of termux-clipboard-get, xclip, xsel, wl-copy, wl-paste, pbcopy, or powershell.
- Google’s official CLI release 1.5.24 (published 2026-12-04) provides the documented first-party ACP command agy acp. The Go CLI 1.5.18+ is reported to avoid the 39-bit TCMalloc failure; use the current 1.5.24 release rather than the separate 1.3.0 ACP server. Official release assets are pinned by SHA-256: ARM64 f52384af98841b81c8ed47748301688a3df011e47da67c5f0592c525a64f2a36; x64 65bbc9ed7e880eece4a7ff8a81c16fd7f469010384080708a531cf3f1fe1520e.
- R22 implementation: bundle the official ARM64 CLI under /opt/dsh/antigravity-cli/antigravity; configure dsh-antigravity-acp with command=/opt/dsh/antigravity-cli/antigravity, args=[acp], autoInstall=false; set AGY_CLI_DISABLE_AUTO_UPDATE=1; retain the safe environment allowlist and Android OAuth URL browser fallback. The explicit command override prevents the plugin from downloading the incompatible standalone ACP 1.3.0 binary. opt/dsh is already in Android’s engine-upgrade allowlist, so the CLI is replaced on runtime upgrade.
- R22 CI verifies the ARM64 CLI ELF header and runtime manifest, then runs a host-x64 ACP initialize-only smoke test checking protocol v1 and oauth-personal. This smoke test must not call authenticate, open a browser, or send a model prompt.
- R21 phone logs still show no ACP markers and no ACP process at idle; ACP is lazy-started and the user has not initiated a post-R21 login. Do not claim the CLI backend works until a new R22 APK is installed and the user explicitly starts Google sign-in. Do not initiate OAuth or send a model prompt autonomously. No APK has been installed or device state changed by this investigation.

- Device storage check: 8.6 GB free on /data; current runtime is about 3.6 GB and /opt/dsh about 409 MB. The old standalone ACP cache is about 0.9 GB and is intentionally left untouched; R22 uses the bundled CLI path instead.
- R22 run 418 downloaded the ARM64 CLI archive and verified its SHA-256, then stopped because the archive's executable is named antigravity rather than agy. The integration branch now uses the actual archive executable name in the runtime config, rootfs verifier, and x64 smoke test. Run 421 is rebuilding this corrected revision.
