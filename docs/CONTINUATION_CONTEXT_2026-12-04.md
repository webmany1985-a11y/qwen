# DSH Go — контекст для продолжения работы
Дата фиксации: 2026-12-04

> Это восстановленная сводка доступного контекста последних разговоров и технических действий, а не дословная выгрузка всех сообщений. Секреты, токены, пароли и содержимое settings.json намеренно не включены.

## Цель
Довести Android-приложение DSH Go до рабочего состояния: разобраться с обновлением runtime R18 → R19, проверить Google Sign-In / Antigravity OAuth через Antigravity ACP и подтвердить результат на телефоне. Пользователь просит продолжать автономно, не задавая повторно вопросы о стандартной диагностике, GitHub и сборках.

## Границы разрешений
- Не устанавливать APK, не переустанавливать приложение и не менять настройки/данные телефона без отдельного явного разрешения.
- Все команды в телефонный канал должны быть read-only и содержать menyaet:false.
- Не читать .credentials.yaml, токены, credential settings, секреты и settings.json.
- Разрешены анализ исходников, GitHub, CI, сборка APK, публикация артефактов и безопасная read-only диагностика.
- Не заявлять, что причина точно найдена, пока это не подтверждено данными.
- Не выполнять root-команды, меняющие состояние телефона.

## Репозитории
- Основной проект: webmany1985-a11y/qwen
- Рабочая ветка: dsh-go-russian-integration
- Телефонный канал: webmany1985-a11y/telefon-kanal, ветка main
- Upstream DSH Go: ccch1mneyyy/dsh-Go, версия 1.4.1, commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442
- Antigravity ACP upstream: dannndouglas/dsh-antigravity-acp, commit bfd18e3, версия пакета 0.3.7
- Для GitHub MCP использовать functions.exec и tools.mcp__GitHub__..., не web search.

## Последняя установленная сборка — подтверждено read-only проверкой
- package: io.github.ccch1mneyyy.dsh_app.test
- versionCode=12041305
- versionName=1.4.1
- lastUpdateTime: 2026-12-04 10:18 (время устройства)
- SHA-256 APK: 1aedf29c458c6e749dc8cda4c9787b00063a1ab4f43ad7a5a4bfb67fcdf25d87
- процесс приложения найден.
- активный runtime по-прежнему R18, хотя новая сборка должна содержать R19.
Это подтверждает установку новой APK, но не активацию R19. Package ID содержит .test; это может быть отдельное test-приложение рядом с production.

## Runtime R18 → R19
Ранее пользователь прислал диагностику:
- phase: error
- error: install failed: runtime_upgrade_blocked:manifest
- bundledVersion: r19
- installedVersion: r18
- launchSpawned: false
- tawcEngineActive: false
- connection: disconnected

### Что выяснено в upstream исходниках
Найдены файлы:
- app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeManifest.kt
- RuntimeUpgradeCompatibility.kt
- EngineUpgrade.kt
- RuntimeInstaller.kt
- тесты RuntimeManifestTest.kt, RuntimeUpgradeCompatibilityTest.kt, RuntimeUpgradeIntegrationTest.kt.

Выводы по найденным фрагментам:
- RuntimeManifest.fromJson блокирует malformed/unsupported manifest; schema 1 с полем layers тоже блокируется.
- EngineUpgradeSpec.validate требует baseId из 64 hex-символов, непустой ubuntuVersion и точное соответствие списка paths константе ENGINE_PATHS.
- RuntimeUpgradeCompatibility сравнивает baseCompatibility из staging с bundled manifest; сверяет ABI и идентичность OS release. Исключения могут превращаться в runtime_upgrade_blocked:manifest или runtime_upgrade_blocked:base.
- docs/design/runtime-layers.md описывает schema 2 с layers.base и layers.engine. baseId описывает identity базовой среды, архивный SHA — поставляемые байты. baseCompatibility содержит идентификатор базового дистрибутива и SHA Python executable.

Потенциальные причины runtime_upgrade_blocked:manifest:
1. некорректный/неподдерживаемый JSON/schema в bundled manifest;
2. несовпадение upgrade.baseId, ubuntuVersion или массива paths;
3. несовпадение baseCompatibility между manifest APK и staging/etc/dsh-app/runtime.json;
4. ABI или OS release mismatch;
5. ошибка формирования/распаковки staging.
Это гипотезы, не подтверждённая причина.

## Последняя команда телефона по сравнению staging и активного runtime
- ID: dsh-r19-staging-manifest-20261204-verify
- путь: ochered/20261204T000000-dsh-r19-staging-manifest-verify.json
- repo: webmany1985-a11y/telefon-kanal, branch main
- menyaet:false
- назначение: безопасно сравнить выбранные поля runtime.json в активном rootfs и каталоге staging, вывести безопасный список файлов staging.
Последний опрос gotovo/ не нашёл ответа с этим ID. Следующий шаг — повторно опросить gotovo/, искать поле id внутри JSON, не полагаться на имя файла. Если ответ есть — fetch_file и анализ. Если нет — проверить, что команда ещё в ochered/ и не просрочена. Не дублировать без необходимости.

Предыдущая команда dsh-device-r19-readonly-20261204-verify подтвердила установленный APK и активный R18.

## CI / APK
- workflow run ID: 47215978325
- URL: https://github.com/webmany1985-a11y/qwen/actions/runs/47215978325
- commit: f570136ac9473ec354b4323a2f9f3bf827f95785
- workflow: .github/workflows/dsh-go-russian-apply.yml
- release tag: dsh-go-1.4.1-russian-47215978325
- APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47215978325/app-arm64-release.apk

Workflow успешно прошёл восстановление и применение 109 патчей, проверки ресурсов, OAuth/SIWC regression tests, интеграцию ACP Android provider, сборку runtime arm64, auth bridge smoke на DSH runtime, сборку release APK и проверку артефакта. Успех CI не доказывает полноценный Google OAuth на телефоне.
Ранее упоминался SHA APK a3aad6283e5aab4ec1ff98527559224cddcb999be3a4db7b745dcf244027c52b; считать его неподтверждённым, пока он не сверен с конкретным релизным артефактом. Установленный на телефоне APK имеет SHA выше.

## OAuth / Antigravity ACP
- Пользователь ранее видел ошибку adapter.login is not a function.
- Исправление в dsh-go-russian/scripts/apply-antigravity-acp.py: вызывать adapter.client.login(signal), а не adapter.login().
- После OAuth обновляется каталог через adapter.listModels(resolved.provider), затем отправляется ctx.emit('llm/adapters-updated').
- Добавлено диагностическое логирование ACP_DIAG.
- CI проверяет интеграцию ACP и auth bridge smoke.
- На реальном телефоне исправление ещё не подтверждено. Не говорить, что Google OAuth уже работает.

## Дополнительная диагностика
### Python
Python уже установлен внутри DSH rootfs:
- rootfs: /data/user/0/io.github.ccch1mneyyy.dsh_app.test/files/runtime/rootfs
- /opt/python/bin/python3 -> python3.12
- chroot "$R" /usr/local/bin/python3 --version вернул Python 3.12.15
- есть pip, pip3, pip3.12.
Ошибка python3: inaccessible or not found относилась к host Android shell, а не к DSH rootfs. Python ставить повторно не нужно.

### OAuth логи
В безопасно отфильтрованных строках engine.log:
- OpenAI SIWC: browser_authorize_notice host=auth.openai.com
- иногда browser_callback_received
- token_exchange_failed_region_not_supported в нескольких попытках
- другие попытки: network/timeout
- DeepSeek endpoints временами возвращали 403/network/timeouts.
Это не следует автоматически переносить на Google OAuth Antigravity. Не предлагать обходы географических ограничений; можно проверять официальную доступность сервиса и обычное сетевое соединение.

### Browser handoff
В runtime ранее отсутствовали /usr/bin/xdg-open и /usr/bin/open. В workflow есть patch для /usr/local/bin/xdg-open, использующий /system/bin/am start и логирование [ACP_BROWSER] handoff=ok/failed.

### Диагностический архив
Пользователь предоставлял /storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261203-235211.zip
- архив проверен unzip -t, повреждений не было;
- SHA-256: dfc649d2de8cfae19f9567680a9ae674112a6dfeeb38e88c0784ce502d2aa4d5;
- внутри summary.json, settings.json, app-evidence.json, engine.log;
- settings.json не читать;
- безопасно анализировать только summary/app-evidence/engine.log с фильтрацией секретов.
Пользователь присылал краткую сводку из dsh-go-diagnostics-unpacked.txt, но не полный текст.

## История установленного состояния
Read-only проверка от 2026-11-30:
- package io.github.ccch1mneyyy.dsh_app.test
- versionCode 11300106
- versionName 1.4.1
- APK SHA-256 a6719d2f241250874d92129f258a5b33a153f0dcfbe740c13bbbfbcdc622694d
- firstInstallTime и lastUpdateTime: 2026-11-29 23:29:16
- foreground activity была ChatGPT, не DSH.
Это исторические данные; актуальное состояние — новая сборка от 4 декабря.

## Практические команды GitHub MCP
Список файлов в телефонном канале:
const r=await tools.mcp__GitHub__fetch({url:"https://api.github.com/repos/webmany1985-a11y/telefon-kanal/contents/gotovo?ref=main"});
const xs=JSON.parse(r.result.content);
text(xs.map(x=>x.name));

Получить файл:
const r=await tools.mcp__GitHub__fetch_file({repository_full_name:"webmany1985-a11y/telefon-kanal",path:"gotovo/<filename>.json",ref:"main"});
text(r.result.content);

Создать read-only команду:
await tools.mcp__GitHub__create_file({repository_full_name:"webmany1985-a11y/telefon-kanal",path:"ochered/<timestamp>-<slug>.json",content:JSON.stringify({id:"<unique-id>",sozdano:new Date().toISOString(),tip:"shell",telo:"<read-only shell script>",menyaet:false,opisanie:"..."},null,2),message:"Queue read-only ...",branch:"main"});

Получить исходник:
const r=await tools.mcp__GitHub__fetch_file({repository_full_name:"webmany1985-a11y/qwen",path:".github/workflows/dsh-go-russian-apply.yml",ref:"dsh-go-russian-integration"});
text(r.result.content);

## Следующие действия
1. Проверить gotovo/ на ответ dsh-r19-staging-manifest-20261204-verify; найти именно JSON с совпадающим id.
2. Сравнить bundled manifest из установленного APK (если безопасная команда извлечения может прочитать его без изменения состояния) с активным rootfs/etc/dsh-app/runtime.json и staging manifest.
3. Если staging manifest отсутствует — установить по безопасным логам/файловым признакам, на каком этапе остановился upgrade.
4. Fetch полного кода RuntimeManifest.kt, RuntimeUpgradeCompatibility.kt, EngineUpgrade.kt, RuntimeInstaller.kt и соответствующих тестов с точного upstream commit/ветки; сопоставить контракт с генератором runtime/lib/rtbuild.py и workflow сборки R19.
5. Если выявлена ошибка генерации manifest — исправить код/тесты в проекте, собрать новую APK и проверить её на CI. Не устанавливать её на телефон.
6. Продолжить отдельную проверку Antigravity OAuth после стабилизации runtime, только с read-only диагностикой на телефоне.

## Стиль взаимодействия
Отвечать по-русски, кратко и естественно. Не повторять просьбы о разрешении на обычную диагностику. Сообщать реальные результаты и различать подтверждённое и предположения. Если команда телефона ожидает ответ — прямо так и говорить. Не обещать, что действие выполнено, пока инструмент не подтвердил успех.


## Важное восстановление рабочего канала телефона (04.12.2026)
Телефон управляется не прямым ADB из облака, а через GitHub-репозиторий `webmany1985-a11y/telefon-kanal`:
- очередь команд: `ochered/<id>.json`;
- ответы JARVIS: `gotovo/<имя>.json`;
- формат shell-команды: `{id, sozdano, tip:"shell", telo, menyaet:false, opisanie}`;
- ответ сопоставлять по полю `id`, не только по имени файла;
- перед созданием новой команды проверять `gotovo/`, очередь и последние коммиты по пути `gotovo`;
- команда старше 10 минут просрочена; после публикации проверять ответ по свежим коммитам `gotovo/`.
Не говорить, что телефон недоступен: этот GitHub-канал является штатным каналом read-only управления. Не устанавливать APK и не менять телефон без отдельного разрешения.

## Подтверждённая причина R18 → R19 (04.12.2026, 11:38 UTC)
Свежий архив непосредственно с телефона:
- `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261204-140111.zip`
- размер 19,137 байт; SHA-256 `1f4f2ef19f85d12c10a1e375b6c951f5c9f9effda5d44d5b467b05accb17db46`;
- ZIP integrity OK; состав: summary.json, settings.json, app-evidence.json, engine.log. `settings.json` не читали.
- summary generatedAt `2026-12-04T11:01:11Z`, app versionCode 12041824, bundled R19 `...7fa99918d069`, installed R18 `...657017490a3e`, ошибка `runtime_upgrade_blocked:manifest`, engine inactive, launchSpawned=false.
- engine.log: пять неудачных попыток R19 активации; последняя на строках 1600–1607, extract прошёл, затем activation завершилась за 13 ms и отказала manifest.

**Корень проблемы доказан сравнением файлов на телефоне и исходников.**
- Активный R18 `runtime.json` содержит 15 `upgrade.paths`.
- Новый R19 APK manifest и staging `runtime.json` содержат 16 путей: те же 15 плюс `usr/local/bin/xdg-open`.
- Patch 0111 корректно добавил xdg-open в новый Kotlin `ENGINE_PATHS`.
- Но `RuntimeUpgradeCompatibility.parseUpgrade(previous)` повторно вызывал `EngineUpgradeSpec.validate()`, который требовал точного равенства старого списка путей текущему `ENGINE_PATHS`. Поэтому прежний R18 manifest с 15 путями отвергался как malformed до сравнения baseId. Это объясняет `runtime_upgrade_blocked:manifest`; baseId у старого и нового runtime совпадает.
- В CI тестах не было сценария, где allowlist расширяется между установленной и новой версиями, поэтому предыдущие тесты проходили.

## Исправление
- Добавлен `dsh-go-russian/patches/0112-allow-forward-engine-path-expansion.patch`.
- Для нового APK и staging остаётся строгая проверка exact `ENGINE_PATHS`.
- Для предыдущего runtime дескриптор проверяется структурно (валидный baseId/ubuntuVersion, непустые уникальные безопасные относительные пути), но старый список не сравнивается с новым allowlist; сравнивается immutable baseId.
- Добавлен отдельный тестовый класс `RuntimeUpgradeForwardPathsTest`: старый список без xdg-open должен разрешать upgrade; небезопасные пути должны блокироваться; несовпадающий baseId должен по-прежнему блокировать upgrade как `base`.
- Workflow обновлён с 111 до 112 патчей.
- Промежуточные CI попытки выявили и исправили только синтаксис unified diff и контекст существующего тестового файла; итоговый patch 0112 успешно применён в CI.
- CI run `47327733396` на commit `b3d2e8f4e255d5656dacd949593e3833c8279fa0`: patch application, localization tests, R19 runtime build, ACP provider verification, host DSH auth smoke, NDK и Maven setup прошли. APK build трижды не смог разрешить Gradle Kotlin DSL marker из-за HTTP 429 от `repo1.maven.org`; Android unit tests и packaged APK checks не запускались.
- Изолированный Maven preflight run `47329268818` подтвердил HTTP 200 для marker POM на `plugins.gradle.org` и `maven.aliyun.com/repository/gradle-plugin`; Google mirror и repo.maven.apache.org для этого marker вернули 404. Поэтому init script в workflow переставлен: Aliyun Gradle Plugin repository теперь первый, Plugin Portal дальше; `repo1.maven.org` удалён из всех трёх списков. Commit `f49e86e8a1503cd6b3c43853c79a02c8a65effed`; ожидается новый build run. Не считать исправление окончательно проверенным до прохождения Android unit tests, packaged APK checks и публикации артефакта.
- Read-only сверка текущей установки с телефона (11:49 UTC): versionCode 12041824, lastUpdateTime 2026-12-04 13:59:54 local, APK SHA-256 `6fe54a50c1021c8b421924b2a2af3fcc28a55215c6b50af3f8c33356b2abf94e`; это тот же APK, что в release build 47314810168. Активный runtime всё ещё R18.
- Не устанавливать APK на телефон. После успешного CI можно опубликовать APK, затем проверить его на телефоне только read-only после отдельного решения пользователя об установке.



## Подтверждённая диагностика непосредственно с телефона (2026-12-04)
- Через существующий GitHub phone-channel выполнены read-only команды; ZIP не просили пользователя переносить или копировать вручную.
- Найден ZIP на телефоне: `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261204-140111.zip`, SHA-256 `1f4f2ef19f85d12c10a1e375b6c951f5c9f9effda5d44d5b467b05accb17db46`. Архив цел, четыре файла внутри. `settings.json` не читали.
- В ZIP engine.log 1607 строк, повторяющийся отказ R19: `runtime_upgrade_blocked:manifest` на каждой попытке после успешных verify/extract и непосредственно при activate.
- Прямое сравнение активного R18 и staging R19 с телефона: R18 `upgrade.paths` содержит 15 путей и не содержит `usr/local/bin/xdg-open`; R19 содержит те же пути плюс `usr/local/bin/xdg-open` (16). Остальные показанные upgrade-поля совпадают: schema 1, baseId `4e5b05dadfef6bb2a6dbd00872ec8309320b1fc9c12b922d7a50157d6737fc38`, Ubuntu 24.04.5. Это конкретное расхождение в старом descriptor и новый allowlist является подтверждённым кандидатом на manifest rejection.
- Текущий установленный APK на телефоне: versionName 1.4.1, versionCode 12041824, SHA-256 `6fe54a50c1021c8b421924b2a2af3fcc28a55215c6b50af3f8c33356b2abf94e`; runtime активен R18. Это старый APK, не новый патч.
- Patch 0112 добавляет тестируемую совместимость со старым R18 path-list при переходе на R19. CI build run `47327733396` позже остановился на HTTP 429 от repo1.maven.org при загрузке Gradle Kotlin DSL 6.4.2; это отдельная инфраструктурная проблема, не телефон.
- Приоритет пользователя: телефон. Не устанавливать APK и не менять состояние телефона без явного разрешения. Продолжать read-only диагностику через phone-channel, а исходную проблему считать окончательно подтверждённой устранённой только после установки с разрешения пользователя и успешной активации R19.


## Продолжение 2026-12-04 12:00 UTC — приоритет телефон
- Прочитан и применён к диагностике реальный канал `webmany1985-a11y/telefon-kanal`: README.md задаёт схему команд `ochered/*.json` и ответов `gotovo/*.json`; сопоставлять по полю id, не по имени файла. Старые команды старше 10 минут отклоняются. Не просить пользователя копировать данные.
- Новая read-only проверка телефона `dsh-phone-runtime-state-readonly-20261204-1210` завершилась `ok` в 11:59:07Z. DSH process жив (PID 7163), установленный APK всё ещё 1.4.1 / versionCode 12041824, активный runtime R18, staging rootfs существует. Настройки не читались и телефон не менялся. Logcat grep поймал сторонние AGC/VK/Mail Xiaomi app сообщения, не относящиеся к DSH; не считать их ошибками DSH.
- Подтверждена точная механика исходного manifest отказа: `parseUpgrade(previous)` вызывал `EngineUpgradeSpec.validate()` со строгим сравнением предыдущего descriptor paths к новому `ENGINE_PATHS`. На телефоне старый R18 descriptor имеет 15 путей, а R19 manifest — 16, единственное различие — `usr/local/bin/xdg-open`. Поэтому предыдущий R18 descriptor отвергался как manifest до проверки baseId. Patch 0112 корректно вводит `expectedPaths = null` только для предыдущего runtime, сохраняя структурную проверку безопасных путей и обязательное совпадение baseId; новый APK manifest всё ещё строго сверяется с текущим `ENGINE_PATHS`. Тесты патча проверяют успешный переход с 15→16, отклонение traversal и отклонение другого baseId.
- Maven причина прошлой сборки: run 473277 использовал старую версию Gradle init script с Plugin Portal перед mirrors, поэтому Gradle добрался до repo1.maven.org и получил 429. В следующем commit добавлен отдельный probe plugin marker; run 47329268818 успешно проверил Aliyun gradle-plugin mirror HTTP 200 и Google Central mirror 404 (ожидаемо). Текущий run 47329348573 на commit f49e86e8 выполняет сборку APK; шаг 26 Configure resilient Maven repositories прошёл, шаг 27 Build release arm64 APK ещё выполняется. Дальнейшие обязательные шаги: Android unit tests (включая RuntimeUpgradeForwardPathsTest), packaged APK runtime manifest equality, rootfs hash, SIWC markers, artifact + release.
- Никаких изменений на телефоне. Не устанавливать новый APK до отдельного явного разрешения пользователя. Следующий ответ/действия ориентировать прежде всего на телефон; после успешной сборки получить разрешение перед установкой и затем read-only подтвердить runtimeVersion R19 и engine active.

- Дополнительная read-only инвентаризация всех пакетов телефона `dsh-all-installed-packages-readonly-20261204-1225`: найден ровно один DSH пакет — `io.github.ccch1mneyyy.dsh_app.test`, versionCode 12041824 / versionName 1.4.1, процесс PID 17901; его runtime R18. Значит предыдущие проверки смотрели на единственную установленную DSH сборку, не на побочный неиспользуемый пакет.
- DSH-only logcat по PID приложения за последние 2500 записей вернул пустой результат по ключам runtime/engine/T AWC/ACP/OAuth/errors; сторонний общий logcat шум от других приложений не считать DSH ошибками.
- Попытка безопасно разобрать app-evidence.json через python3 на телефоне не сработала: в shell окружении JARVIS `python3: inaccessible or not found`. ZIP и settings.json не изменялись/не читались; повторить извлечение простыми unzip/sed средствами, если потребуется auth диагностика.
- В очередь телефона добавлена read-only команда `dsh-app-evidence-grep-safe-20261204-1230` для безопасного grep статусов app-evidence без секретов; ждать ответа по id.

- Read-only transaction-marker check on phone `dsh-runtime-upgrade-transaction-state-readonly-20261204-1206` completed `ok`: `rootfs.old` absent, `home.carry` absent, `rootfs.version` equals active R18 version, active `rootfs` intact, staging R19 present. This rules out the legacy interrupted-upgrade guard as a competing blocker; once manifest compatibility is fixed, there is no stale rootfs.old marker expected to stop the upgrade.

- Safe scan of ZIP `engine.log` auth markers (secrets/URLs redacted) returned distinct SIWC events: repeated `token_exchange_invalid_grant_retry`, four `token_exchange_failed_region_not_supported`, and two `token_exchange_failed_network`. This is a separate OpenAI OAuth/token-exchange problem from the R18→R19 manifest rejection. Do not assume it is a software regression until current VPN/network transport and a fresh post-runtime-fix attempt are checked. Netherlands is listed as a supported country in current OpenAI country documentation; if phone traffic is exiting through an unsupported VPN/proxy region, that could explain the region marker, but this remains unconfirmed. Phone VPN transport read-only check `dsh-network-vpn-state-readonly-20261204-1208` is queued; wait for its result.

- Phone network read-only check `dsh-network-vpn-state-readonly-20261204-1208` completed `ok`: active connection is MTS LTE cellular, marked `NOT_VPN`; no active VPN transport/service. DNS endpoints shown by Android are MTS Belarus resolvers and private DNS name `sync.bezmezhau.com`. Device IPv6 prefix is `2a02:bf0::/32`, advertised under AS25106 Mobile TeleSystems JLLC / ImageBelarus (Belarus). This strongly suggests the phone's cellular route is Belarus-associated, though actual OpenAI-observed egress geolocation has not been independently measured. Official OpenAI supported-country list includes Netherlands but not Belarus. Thus the four SIWC `region_not_supported` events are plausibly caused by network egress/roaming region rather than DSH OAuth code. Do not change DNS, VPN, SIM, or network settings without explicit permission; do not advise evading regional restrictions. If user is physically in a supported country while roaming on MTS Belarus, this distinction may matter.

- Safe read of phone runtime logs `dsh-runtime-auth-log-markers-readonly-20261204-1209`: on the currently installed R18, DSH did launch successfully earlier (`runtime ready in 34s`, `launch method: tawcroot`), so the Android app/runtime launcher itself is not generally broken. Later R19 attempts all fail at manifest activation as recorded. Runtime log also shows repeated DeepSeek account `/auth-api/v0/users/current` network errors and 5s model-listing timeouts, consistent with a separate connectivity issue. Runtime's `auth_timeline.log` and `cb.log` were empty. Log shows DSH process timezone `Europe/Minsk`; do not infer exact physical location from this alone.

- Phone-side R19 staging opener check `dsh-staging-xdg-open-readonly-20261204-1210` completed `ok`: staged R19 contains executable `usr/local/bin/xdg-open` (397 bytes, SHA-256 `70f2f6e4bf156196a2a15b7c8216bbaef4f3db5f77a1998be50ff04113c655e1`) whose script launches Android VIEW intent and logs handoff success/failure; active R18 does not contain this path. This independently confirms why the old descriptor has 15 paths and the staged R19 adds exactly the 16th path.
- Current CI run `47329348573` (commit `f49e86e8`) has completed release APK build successfully; Android runtime engine-upgrade regression test step is now in progress. Still pending packaged APK checks, SHA-256, SIWC markers, artifact and release.


## Release candidate built and verified — 2026-12-04 12:16 UTC
- CI run `47329348573` on commit `f49e86e8a1503cd6b3c43853c79a02c8a65effed` completed `success`; all 33 steps passed.
- APK build passed after Maven mirror order fix. Android runtime engine-upgrade regression suite passed (includes `RuntimeUpgradeForwardPathsTest`). Packaged ACP browser handoff runtime verification passed. APK integrity/SHA-256 passed. SIWC diagnostics inside release APK passed. Artifact upload and direct release publish passed.
- Release: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47329348573
- Direct APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47329348573/app-arm64-release.apk
- Artifact id `15838564161`, artifact name `dsh-go-1.4.1-russian-arm64-apk`, APK size 230,515,756 bytes.
- APK SHA-256 verified independently from downloaded workflow artifact and matches `SHA256SUMS`: `c6ef15463dc2780d3ca02dd54ddbaf0caca8b170fae888d5e667ea493cda2d80`.
- Independent APK inspection confirms runtimeVersion `r19-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-7fa99918d069`, ABI arm64-v8a, schema 1, exactly 16 upgrade paths including `usr/local/bin/xdg-open`; rootfs SHA-256 matches manifest; packaged rootfs contains executable path and its `etc/dsh-app/runtime.json` exactly matches manifest runtimeVersion and upgrade descriptor.
- This is a side-by-side/test package build (release script uses `--side`); phone currently has only `io.github.ccch1mneyyy.dsh_app.test` version 1.4.1 / versionCode 12041824 installed. The new APK has not been installed. User previously explicitly prohibited installing APK or modifying phone without permission. Next action must be to ask for explicit permission before installing; no install, app-data clear, DNS/VPN/SIM/network change is allowed without it. After authorized install, use phone channel read-only to confirm versionCode, APK SHA, runtimeVersion R19, rootfs.version, engine active, and no manifest failure.

- Final build metadata from successful CI log: versionName `1.4.1`, versionCode `12041959`, package flavor `dsh_app.test` (`io.github.ccch1mneyyy.dsh_app.test`), release arm64 side APK. Test task selected was `:app:testArm64DebugUnitTest` and completed successfully.
- Compared signing certificates from previous installed APK artifact (run 47314810168) and new APK artifact (run 47329348573). Both X.509 SHA-256 fingerprints match exactly: `9E:26:C3:C1:57:96:0F:E9:04:A0:36:63:61:4B:47:8A:F7:29:C4:19:CA:43:89:20:AE:1D:B8:62:79:BF:74:43`; same signing certificate, so signature mismatch should not block an in-place update.
