# DSH — восстановление контекста и контрольная точка 2026-12-10

Дата фиксации: 2026-12-10 20:21 (+03:00; 17:21Z).
Основная ветка: `dsh-go-russian-integration`.
Проверенный HEAD на момент фиксации: `c888b22d1508341109671d64d18c16d977a72296`.
Телефонный канал: `webmany1985-a11y/telefon-kanal`, ветка `main`.

## Почему создана эта запись

Загруженный handoff `DSH-FULL-PROJECT-MEMORY-2026-12-09 (1).md` прочитан и использован как историческая основа. Он содержит 3 699 строк / около 80 501 слова и заканчивается событиями 2026-12-09, поэтому не включает значительную работу 2026-12-10. Эта запись дополняет его фактическими сведениями из актуальной ветки, CI и телефонного канала. Не заменять старую историю и не трактовать её как текущий статус без этой записи.

## 1. GitHub: текущая ветка и новые документы

Текущий branch HEAD: `c888b22d1508341109671d64d18c16d977a72296` (2026-12-10 16:05:10Z), сообщение `[ledger] record official provider constraints`. Перед ним идут docs/research commits:
- `ce6293adc8c762a9c418149923ed4f8a26802e7a` — ограничения Gemini/Claude/DeepSeek и пользовательское уточнение по SIWC.
- `edf1ec48e08b74694817ec76a0de2e10face507f` — обновлённое исследование провайдеров и Qwen Serve.
- `158f135dee05d4ebfd59d1f208a0a34fb90c52c6` / `1eb15c74fc50c1a50379bb1da91cde3e1c58b8ef` — Qwen account-plan audit и запись о том, что SIWC не работает.
- `b29300c3f62eaf1ce853ff38f0e25c834365ce8d` — глубокий аудит Qwen Code 0.29.8 / qwen serve.
- `88afce721e972557795d1812c035841d5d757cee` — базовое многопровайдерное исследование.
- `bb569bc40beee85db9452316ff01cd89fc115f17` — commit диагностической APK-сборки #752.

Актуальные документы:
- `DSH-PROJECT-CONTEXT.md`
- `DSH-SESSION-LEDGER.md`
- `DSH-ACCOUNT-PLAN-UNIVERSAL-ADAPTER-RESEARCH-2026-12-10.md`
- `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md`

Исследовательский документ сейчас содержит не только первоначальную выжимку, но и официальный разбор ограничений по Gemini, Claude, DeepSeek, отдельный глубокий разбор Qwen Serve и различие между SIWC и Codex. Подробные первичные URL сохранены в самом документе.

## 2. R34, APK #752 и точная разница между собранным и установленным

### Установленный телефонный пакет — подтверждённая версия

Read-only результат `dsh-post-r707-install-attempts-20261210t1508z` (ответ 2026-12-10 12:16:01Z) подтверждает:
- package: `io.github.ccch1mneyyy.dsh_app.test`;
- `versionCode=12101931`, `versionName=1.4.1`;
- runtime manifest: `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-58487ab654a0`;
- ACP 0.3.8, Antigravity CLI 1.5.27, DSH Go bridge 0.4.0.
Это фактический установленный на тот момент пакет. Не путать его с APK workflow #752.

### Диагностический APK workflow #752 — собран, но установка не подтверждена

GitHub Actions:
- workflow #752, run ID `48577268658`;
- commit `bb569bc40beee85db9452316ff01cd89fc115f17`;
- conclusion: SUCCESS;
- APK build number из полного job log: `12102319`, package version `1.4.1+12102319`;
- APK SHA-256: `1547b7de4d5ba4cb612edc1c0327beeb5361db845fe6ceaeb2e2dc1a570106ad`;
- runtime внутри APK: `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-eb9a27d3400e`;
- packaged rootfs SHA-256: `3dc399182b0e1a4852e406f848abda039ec0741856dbebef43cc5095c990faed`;
- artifact ID `16423626922`, размер 309,477,956 bytes;
- digest ZIP artifact: `fc9469ba1ba8c637ce0cbaf89243691781048af95dfd0219c5e993fa8c80b0d9`;
- artifact URL: https://github.com/webmany1985-a11y/qwen/actions/runs/48577268658/artifacts/16423626922
- полный run: https://github.com/webmany1985-a11y/qwen/actions/runs/48577268658.

В логе подтверждены Gradle `BUILD SUCCESSFUL`, размер APK около 297 MiB, packaged ACP/browser handoff check и SHA-256. Это GitHub Actions artifact, не GitHub Release asset. Не называть его установленным: телефонный пакет `12101931` и APK #752 `12102319` различаются и имеют разные runtime fingerprints. Установка #752 не подтверждена.

### Предшествующие runtime-only CI

- #749 / run `48572092569` / commit `e83a579cac03bae8e11528f430d2e843fa8ba512`: SUCCESS; ARM64 runtime, ACP provider, Android browser handoff, official CLI ACP initialize и real DSH auth-bridge smoke прошли.
- #750 / run `48573797770` / commit `b7d9ef0edeba60ad6f35ba400d352722ccb838d8`: SUCCESS; UI явно маркирует `Gemini · Antigravity`.
- #751 / run `48575413702` / commit `1b0a4e90bdbc17662d7a0117d9c2b1965242b10a`: SUCCESS; уточнено, что AI Plus получает базовую недельную квоту Antigravity, но региональные ограничения сохраняются.
- #752 — единственная из этой серии, которая упаковывала APK; установка не подтверждена.

## 3. Последний диагностический ZIP телефона

Последний ZIP, найденный в телефоне и прочитанный через телефонный канал:
`/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261210-151231.zip`
- mtime: 2026-12-10 15:12:31 +0300;
- размер: 24,704 bytes;
- `unzip -t`: PASS, все пять записей целы;
- записи: summary.json, providers.json, settings.json, app-evidence.json, engine.log;
- settings.json намеренно не читался;
- в этом ZIP нет отдельного app-errors.json.

Summary:
- app `1.4.1+12101931`, versionCode `12101931`, ARM64;
- runtime running, TAWC active, launch spawned, error=null;
- installed/bundled runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-58487ab654a0`;
- DSH `0.2.2-rc.1`, Node `24.22.1`;
- Android 13 / SDK 33, Redmi/Xiaomi 220333QNY, 3.64 GB RAM, свободное хранилище около 2.8 GB;
- phone bridge и accessibility service connected;
- performance tier=low из-за памяти ниже 5 GiB.

Provider snapshot из ZIP (это сохранённые event markers, не самостоятельный live test):
- Gemini `antigravity-acp`: protocol initialize 18, background_token_source_warning 60, authentication_succeeded 12, quota_exhausted 12; last state quota_exhausted.
- ChatGPT `openai-siwc`: browser authorize notice 79, authentication attempt failed 66, callback accepted 77, callback failed 21, attempt started 24, region failures 7, network failures 2, timeout failures 13, token exchange failures 9. Это подтверждает, что SIWC не исправлен.
- Claude: browser auth attempts 7, failed 7.
- Qwen: no matching event markers. Это не доказывает недоступность Qwen, только отсутствие наблюдаемых событий.

## 4. R34: свежая причина, почему Gemini не отвечает

Телефонные результаты:
- `dsh-r35-prebuild-device-health-20261210t0941z`: на том снимке установлен versionCode 12101633 / R34 runtime; базовые `failed to construct executor=0`, `unknown component=0`; свежие ACP server logs показывали `authenticated successfully=1`, затем `ResourceExhausted`, HTTP 429, `Individual quota reached`. В этих логах tools/list=0 и tools/call=0.
- `dsh-post-r707-install-attempts-20261210t1508z`: позже установлен versionCode 12101931 / runtime hash 58487ab654a0. Несколько ACP processes успешно аутентифицировались, но prompt завершался `ResourceExhausted (HTTP 429): Individual quota reached`. Отдельно FetchConfig возвращал HTTP 403 `PERMISSION_DENIED`, текст `Your location is not eligible for this service at this time. Detected location: BY.`
- В этих ACP logs `tools/list=0`, `tools/call=0`, `unknown component=0`, `failed to construct executor=0`. Следовательно, прежняя R33 ошибка executor registry в этих свежих логах не повторилась; однако реальный MCP tool round-trip по-прежнему не доказан.
- `dsh-r34-post-install-provider-auth-correlation-20261210T0922Z` попытался вывести слишком большой сегмент через printf и получил `Argument list too long`; не использовать его неполный вывод как доказательство.
- `dsh-r34-engine-tail-provider-events-fix-20261210T0924Z` исправил способ фильтрации/вывода лога; подтвердил многочисленные DeepSeek profile HTTP 403, но это отдельная ветка.

В ZIP `dsh-go-diagnostics-20261210-151231.zip` DSH engine имел 130 HTTP 403, ошибочно классифицированных как `errorCode: network`; контекст этих 403 указывает на DeepSeek `/auth-api/v0/users/current`. DeepSeek model catalog параллельно успешно загружал 2 модели. Это не ошибка Gemini и не причина Antigravity quota failure.

**Точная интерпретация:** Google account OAuth внутри Antigravity ACP проходит. Затем Antigravity backend отказывает по двум разным причинам: quota exhausted (429) и location not eligible / BY (403 FetchConfig). Это две независимые серверные проверки. Нельзя смешивать их с DSH executor registry и DeepSeek 403.

## 5. Прямой Gemini OAuth adapter — что реально реализовали и почему убрали

В ветке была настоящая серия изменений, а не только идея:
- commits `bcd9ade911960a8fd32faa07c1f484580935dfb5`, `f0d6eda59b31a69f581389acc934aab1ce40e0c7`, `03d4eaff39e74f116bcd70e74472f398a777e590`, `97f8cacece2f51a5f5b247cbb147b09a205d97b9` и соседние тестовые/CI commits добавляли `antigravity-oauth-token-store.mjs`, `antigravity-oauth-adapter.mjs`, тесты, provider registration и smoke checks.
- Token-store path: `~/.gemini/antigravity-cli/antigravity-oauth-token`; поля access_token, refresh_token, expiry и token_type. Секреты в отчёты не выводились.
- Adapter читает эту Antigravity credential store, получает/обновляет access token, вызывает `daily-cloudcode-pa.googleapis.com/v1internal:loadCodeAssist` с metadata `ideType: ANTIGRAVITY`, получает managed project/model catalog и использует `v1internal:streamGenerateContent` для generation. В запросах используются Antigravity user-agent/metadata/session contract.
- Это прямой Antigravity account/runtime endpoint, а не отдельный Google AI Plus entitlement API. Даже если список моделей содержит Gemini Hydrogen и HTTP 200, это не доказывает независимую AI Plus квоту и не снимает Antigravity geo gate.
- Телефонные read-only probes 2026-12-10: OAuth token store найден, размер файла 587 bytes; access/refresh/expiry поля присутствуют. Token expiry в одном снимке: 2026-12-10 16:11:16.999 +03. Shell environment не имел python3/node/jq; доступны toybox/stat/find/curl и др. Probe direct refresh/loadCodeAssist вернул HTTP 200; model catalog вернул HTTP 200 и включал Hydrogen и ряд других моделей. Следующая проверка обнаружила только наличие ключей currentTier/paidTier, но значения не выводились/не парсились. Генерация не запускалась.
- Важно: этот эксперимент не достиг критерия успеха AI Plus. Он использовал Antigravity credential и Antigravity endpoint.
- Официальная политика Google, проверенная в текущих docs, запрещает использовать Antigravity OAuth/entitlement вне официального runtime и превращать harness в raw model proxy; Gemini CLI docs отдельно запрещают harvest/piggyback OAuth для доступа стороннего ПО к Google backend. Поэтому commit `e83a579cac03bae8e11528f430d2e843fa8ba512` удалил token-store/adapter import, provider registration, probe command, runtime staging, package smoke и runtime hashes из production runtime patcher. Исходные экспериментальные файлы остаются в Git для истории, но production APK их не должен включать/регистрировать.
- Не возобновлять этот raw token proxy как production feature и не отправлять новые запросы на закрытые Antigravity backend endpoints в обход официального runtime. В журнале сохранять результаты как отрицательный эксперимент, не стирать историю.

## 6. Google AI Plus — проверенная граница

Подтверждённая коррекция: официальная Antigravity Plans page указывает baseline weekly quota для Free и Google AI Plus, включая Gemini 4 Hydrogen, когда аккаунт и локация eligible. Значит AI Plus может иметь Antigravity baseline quota; это не означает, что можно использовать её вне Antigravity.
- В текущем phone FetchConfig Google явно определяет BY и возвращает `PERMISSION_DENIED / location not eligible`. Belarus отсутствует в официальном Antigravity availability list.
- Google AI Ultra third-party coding-agent pilot (анонс 2026-12-09) исключает AI Plus и AI Pro и ограничен allowlisted apps; DSH не участник.
- Google AI Studio plan linking для developer usage не включает AI Plus; прямой Gemini API и Cloud/Vertex billing — отдельная тарификация.
- Gemini CLI current consumer coding-agent path не предоставляет AI Plus entitlement.
- Не менять timezone, region, VPN, сеть или настройки аккаунта/телефона; не считать UI locale доказательством серверной eligibility.
- Успешный OAuth, managed project, HTTP 200 model catalog, присутствие Hydrogen и даже наличие currentTier/paidTier keys не доказывают AI Plus entitlement. Нужен реальный inference с подтверждённой quota attribution, но только в официально разрешённом backend/runtime.

## 7. Многопровайдерное направление — утверждённая рамка

Пользователь расширил задачу с Gemini на Gemini, Qwen, Claude, ChatGPT и DeepSeek, используя собственную account authorization и plan quota там, где провайдер действительно предоставляет такой маршрут. Не подменять consumer plan API key/Cloud billing. Универсального token converter нет: issuer, audience, scopes, client registration, entitlement и quota provider-specific.

Предлагаемая архитектура — локальный DSH Account Runtime Gateway с единым интерфейсом для DSH conversation UI, но разными адаптерами:
- ACP child runtime: Gemini Antigravity (официальный runtime), Qwen Code;
- Qwen Serve managed daemon (предпочтительный исследованный Qwen путь): own OAuth/token refresh, subscription status, sessions, SSE; loopback-only, strict random bearer, disable Web Shell, no remote exposure, managed shutdown; Plus/Pro supported, Free OAuth discontinued 2026-04-15;
- ChatGPT SIWC: существующая реализация DSH с PKCE/dynamic client registration/plan scope, но callback/token exchange/inference пока не работают; пользователь подтвердил, что предыдущий shared Codex путь расходовал Codex quota. Не считать SIWC успешным без фактического ChatGPT plan quota attribution;
- Claude: только неизменённый официальный Claude Code runtime и его собственная авторизация; product hosting требует Anthropic Commercial Terms prerequisite. Не строить собственный Claude.ai token proxy;
- DeepSeek: existing Harness account route требует prepaid Open Platform balance, не consumer Free Chat allowance; profile endpoint 403 и generation не подтверждена.
- Codex остаётся отдельной интеграцией и не должен автоматически подменять ChatGPT SIWC. Пользователь ранее явно говорил Codex не трогать; не начинать работу над Codex app-server без повторного явного разрешения.
- Qwen Serve first prototype в исследовательском плане mock-only: process lifecycle, loopback auth, safe device login polling, membership projection, session/SSE, cancellation/shutdown. Не запускать live login и не тратить quota в CI.

## 8. Сохраняющиеся проектные правила

1. Сначала source audit, локальные tests, runtime/packaged checks и CI; не собирать APK на каждую гипотезу.
2. APK только после согласованного исправления и всех no-APK checks; одна итоговая сборка.
3. Не устанавливать APK и не выполнять изменяющие действия на телефоне без явного согласия. Read-only phone channel допустим.
4. Не менять timezone, region, VPN/network/account settings.
5. Phone-channel task считается завершённой только после ответа `gotovo` с matching JSON id, `itog`, timestamp и output. Не создавать дубль незавершённой задачи.
6. В каждом checkpoint фиксировать точные SHA, workflow run/job, artifact ID, versionCode/runtime fingerprint, phone task ID и то, что не подтверждено.
7. Не выводить/коммитить токены, cookies, client secrets, OAuth URLs или account identifiers.
8. Не объявлять рабочим provider по OAuth login, model list, ACP initialize или APK build; acceptance требует real prompt response, streaming, cancellation/session and, when relevant, DSH MCP round-trip.
9. Не просить пользователя повторять известные сведения и не начинать с R33, если есть свежие R34 fingerprints.
10. Не утверждать, что ChatGPT Memory сохранена. Этот Git checkpoint — durable handoff.

## 9. Точный следующий маршрут

1. Использовать эту запись вместе с `DSH-PROJECT-CONTEXT.md`, `DSH-SESSION-LEDGER.md` и research doc; не перечитывать/повторять старые R30–R33 эксперименты без причины.
2. Сверить точный установленный R34 fingerprint (12101931 / runtime 58487ab654a0) с APK #752 (12102319 / runtime eb9a27d3400e). Не устанавливать #752 без отдельного согласия.
3. Продолжать provider-neutral source audit, приоритетно ChatGPT SIWC root cause (без Codex) и Qwen Serve mock-only proof; для Gemini отдельно фиксировать Antigravity 429 quota vs 403 BY gate. Не возвращаться к прямому Antigravity token proxy.
4. Проверить и документировать, что в production runtime нет экспериментального token adapter/probe; source files могут оставаться как исторический отрицательный эксперимент.
5. После каждого tool action немедленно добавлять append-only запись в ledger или отдельный timestamped session log. При каждом новом чате сначала прочитать этот checkpoint и последние коммиты, а не полагаться на сводку в предыдущем ответе.


## 10. Уточнение исходного задания пользователя: все пять семейств, платные И БЕСПЛАТНЫЕ аккаунты

Пользователь дополнительно восстановил дословный смысл более раннего ответа ассистента, который должен считаться частью исходного задания, а не новой опцией:

> Расширяем задачу на все пять семейств: Gemini, Qwen, Claude, ChatGPT и DeepSeek. Проверяем не только платные планы, но и бесплатные аккаунты с их собственными лимитами.
>
> Не использовать ключи Gemini API, OpenAI API, Anthropic API, DeepSeek API или Qwen API как основной способ подключения. Цель — авторизация пользовательского аккаунта и доступ, который этому аккаунту предоставляет сам сервис. Собственный API DSH — унифицированный интерфейс и адаптер, а не подмена источника генерации.
>
> Для каждого семейства отдельно проверять авторизацию, право на генерацию, квоту и обновление сессии. Нельзя считать, что любой токен входа в аккаунт автоматически годится для запросов к модели. Если конкретный сервис не предоставляет пригодного механизма, зафиксировать это только для него и не распространять вывод на остальные.

Это обязательное расширение scope и критериев исследования. Проверка должна включать бесплатный уровень/бесплатный аккаунт каждого из пяти семейств, если такой уровень существует, а также платные уровни. У бесплатного уровня фиксировать именно его собственные лимиты, правила сброса/ограничения и пригодный официальный runtime path. Если сервис не имеет бесплатного плана, или free account не имеет доступного account-based inference route, явно отметить это как подтверждённое отсутствие/неподтверждённость, не подменять developer API billing и не обобщать на другие семейства.

### Матрица проверки для каждого из пяти семейств

Для каждого provider family вести раздельные строки как минимум для Free и каждого релевантного paid plan:
1. User account authorization: какой официальный способ входа/подключения, кто владеет сессией, как обновляется/отзывается.
2. Model inference entitlement: предоставляет ли этот аккаунт право на генерацию в конкретном клиентском/runtime сценарии.
3. Quota semantics: бесплатные/платные лимиты, период сброса, rate/usage limits, поведение при исчерпании.
4. Supported execution surface: официальный CLI/ACP/app-server/serve/runtime или иной явно разрешённый endpoint.
5. DSH adapter feasibility: можно ли вызвать поддерживаемый runtime и привести его ответы/stream/cancel/errors к внутреннему DSH API без извлечения consumer tokens и без подмены на API-key billing.
6. Evidence level: docs only / auth success / model list / real generation / streaming+cancel / quota attribution. Не повышать статус по одному успешному OAuth или каталогу моделей.

### Архитектурное требование

DSH Account Runtime Gateway — унифицированный внутренний API/адаптерный слой. Он маршрутизирует запросы к provider-native runtime с account-owned authorization. Это не «конвертер токена в API», не общий endpoint, который подменяет entitlement, и не скрытый переход на Gemini/OpenAI/Anthropic/DeepSeek/Qwen developer API keys. Provider-specific адаптеры обязаны сохранять источник генерации и плановые ограничения исходного пользовательского аккаунта. Developer API может упоминаться только как отдельная альтернатива/диагностический контроль, но не как выполнение основного требования.

Техническая невозможность или ограничения одного provider/plan не дают основания прекращать проверку остальных четырёх. Отдельно различать:
- сервис/семейство вообще не поддерживает account-based inference;
- конкретный план (например Free) не имеет такого entitlement;
- вход OAuth успешен, но generation entitlement не доказан;
- entitlement есть, но регион/квота/runtime ограничивает запрос;
- интеграция DSH пока не реализована или сломана.

Это требование должно присутствовать в любой будущей сводке, плане, acceptance matrix и реализации.


## Correction recorded after full 10 December Gemini handoff review

The controlling Gemini goal is Google AI Plus/account-plan inference inside DSH **without Antigravity entitlement, Antigravity quota, or Antigravity-only regional restrictions**. The official Antigravity ACP route is diagnostic history only, not the target implementation. The controlling handoff `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md` and commits `a3255f557bd3b2b4a89835ff02911de2c08c44f9` / `b52eaa68367400f8d96865d06c67143d5dc9ab2d` establish this direction. Phone evidence on 10 Dec separately shows Antigravity location HTTP 403 / detected BY and inference HTTP 429 / Individual quota reached; the discovered OAuth store and model catalog were Antigravity-specific and did not prove AI Plus entitlement. The Google AI Ultra partner pilot excluded AI Plus/Pro and DSH. No approved non-Antigravity AI Plus inference route was identified, so Gemini is BLOCKED. Do not continue Antigravity ACP/MCP as the selected Gemini provider, restore the raw token proxy, reuse another partner's OAuth client, or substitute API-key/Vertex billing. Preserve all prior ACP source/tests/CI/phone evidence as historical diagnostics only. Full evidence and exact task IDs: `docs/session-log/2026-12-10-gemini-antigravity-exclusion-correction.md`. This correction supersedes contradictory later planning text in this document.
