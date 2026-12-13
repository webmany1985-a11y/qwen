# DSH — возобновление Qwen Account Plus/Pro integration candidate

Timestamp: 2026-12-13T09:46:23Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Pre-change HEAD: `e2c86f48f71a5027e51e8f50c1092ae2635b5409`

## Причина возобновления

Пользователь уточнил, что текущая задача — не продолжать SIWC/ChatGPT diagnostic APK, а восстановить незавершённую реализацию Qwen, которую предыдущий исполнитель не довёл до результата. По дереву текущего HEAD найден наиболее конкретный кандидат: Qwen Account Plus/Pro provider prototype.

## Найденные артефакты

- `dsh-go-russian/inbox/qwen-subscription-prototype-20261211.tar.gz`, 11,394 bytes; ожидаемый SHA-256 `c9be136baf0972bb6fc32299b3c192e8b1d203585adf90715b749d220b1355bd`.
- `dsh-go-russian/qwen-subscription/apply-qwen-subscription.py`, blob `77c7dbdd7a492595c2d5f0b724b1e8bb7542b337`: transform для AuthBridge, loopback provider route, Subscription enum/status/UI и EN/ZH/RU strings; fail-closed source anchors; archive hash verification.
- `dsh-go-russian/qwen-subscription/qwen-subscription-bridge.test.mjs`, blob `18960641ff8d39a15e7bfacdfef35f033958ebf1`.
- `dsh-go-russian/qwen-subscription/qwen_subscription_test.dart`, blob `ce115dee0e8ba7f781c4f0444096e201280a3a10`.
- `dsh-go-russian/qwen-subscription/README.md`, blob `47c0298164767c2a5603474976bfe91b7c453b74`.

## Точная граница реализации

Прототип описан как Qwen Account device-code OAuth + опубликованный OpenAI-compatible account endpoint для Plus/Pro. Он не реализует Qwen Chat Free, QwenCloud billing или Qwen Chat WebView scraping. Публичный OAuth client ID в прототипе идентифицирует Qwen Code; DSH-specific OAuth registration и live DSH client acceptance не подтверждены. Поэтому пока это candidate, не доказанный production route.

Старый Qwen Chat WebView/DOM/SSE prototype явно помечен REJECTED / DO NOT INTEGRATE; его не возобновлять.

## CI contract

`.github/workflows/dsh-go-russian-apply.yml` содержит отдельный marker `[qwen-subscription-tests]`: он включает Qwen transform и Node/Flutter mock regressions, но отключает APK packaging. Upstream pin: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.

## Выполнено на момент записи

- Проверен актуальный branch HEAD и дерево GitHub: `e2c86f48f71a5027e51e8f50c1092ae2635b5409`.
- Прочитаны controlling roadmap и Qwen prototype README/transform/tests/workflow.
- Установлено, что Qwen transform не входит в обычные сборки автоматически; он включается только специальным marker.
- Никакой live OAuth, account token, inference request, quota-consuming request или действия на устройстве не выполнялись.

## Следующий шаг

Запустить отдельный test-only CI с `[qwen-subscription-tests]`. Проверить archive SHA, применение transform к pinned upstream, Node OAuth/proxy/AuthBridge tests, Flutter provider model test и отсутствие упаковки APK. Затем исследовать OAuth client registration/entitlement boundary и только после успешных тестов решать вопрос о production integration. Не заявлять live Qwen sign-in/inference до реальной проверки.


## Дополнительная проверка официального протокола Qwen — 2026-12-13

После успешного test-only CI сверены текущие официальные исходники и design doc QwenLM/qwen-code:

- docs/design/qwen-subscription.md
- packages/core/src/qwen/subscription-oauth-client.ts
- packages/core/src/qwen/oauth-config.ts
- packages/core/src/qwen/subscription-content-generator.ts
- packages/core/src/qwen/subscription-request.ts
- packages/core/src/qwen/subscription-session.ts

**Подтверждённое расхождение версий протокола:** текущая официальная Qwen Account Subscription реализация документирует отдельный auth origin https://auth.qwen.ai, client ID qwen-code-cli, device/token/userinfo/revoke routes /api/oauth/device/code, /api/oauth/token, /api/oauth/userinfo, /api/oauth/revoke; inference gateway закреплён на https://api.qwen.ai/compatible-mode/v1. OAuth scope — model:invoke profile:read; membership проверяется через userinfo и поле member_type; Plus/Pro — eligible plans. Для inference официальная реализация добавляет Bearer token на транспортной границе, запрещает redirects и повторяет запрос только один раз после 401 с token refresh. Каталог моделей загружается с gateway. Источник: официальный Qwen Code repository, текущие файлы перечислены выше.

Ранее DSH audit от 2026-12-10 описывал legacy Qwen Code OAuth (chat.qwen.ai/api/v1/oauth2/device/code, client ID f0304373b74a44d2b584a3fb70ca9e56, scope openid profile email model.completion) и DashScope/resource_url path. Это не совпадает с текущим официальным subscription design. README прототипа DSH подтверждает, что он использует Qwen Account device-code OAuth и OpenAI-compatible account endpoint, но не раскрывает конкретные маршруты в самом README.

**Результат:** успешные тесты на 676c2a77a7cc234b9e72f1afe08c75561ecdf9c8 доказывают работу mock/regression контракта прототипа, но не актуальность его production endpoints. До реального sign-in/inference требуется извлечь и сопоставить qwen-subscription.mjs из архива qwen-subscription-prototype-20261211.tar.gz с текущим официальным design, затем перенести актуальный протокол и его тесты в DSH. Не использовать legacy Qwen Code OAuth как доказательство совместимости нового Subscription API и не называть это Qwen Chat Free.

CI evidence: run 49094536310, job 151018391022, SUCCESS; archive SHA-256 проверен (OK); transform применён; Node prototype suite 9/9, AuthBridge suite 2/2, Flutter Qwen model test 1/1; локализация 131 passed. APK/runtime/package steps intentionally skipped.

Неудачная попытка извлечения архива через текущий Code Mode runtime: atob is not defined, затем DecompressionStream is not defined; причина — отсутствие этих Web APIs в isolate, а не повреждение архива. Это не меняло репозиторий. Следующий шаг — получить распакованное содержимое через workflow artifact/log extraction либо другой поддерживаемый файловый путь, затем проверить и обновить adapter по актуальному официальному контракту.


## Извлечённый модуль и hardening — 2026-12-13

Получен и распакован CI artifact из run 49095102758. Модуль qwen-subscription.mjs: 29,033 bytes, исходный SHA-256 ed759277e728f97e5fbdf4e2b09afd82319b5df89c7f2caa1ec50fb09e6ca46d. После hardening artifact из run 49095487548 содержит модуль с SHA-256 91396b8d3d2b7009b5ca0377503e374473a9154f6843bae2989d7114ad52277c; ZIP SHA-256 74a133fc572c86bb4ef0703c2a664e3c19f120df676bc4193c4b1f533f5415bc. node --check прошёл.

В исходном модуле обнаружены и исправлены два дефекта:
1. signIn сначала делал userinfo, и только после успешного userinfo сохранял token pair. При временной ошибке membership lookup валидный OAuth grant терялся. Теперь token pair сохраняется сразу после успешного device-code token exchange; затем выполняется userinfo и профиль записывается только если access token в credential record всё ещё тот же.
2. status() при повторном успешном userinfo после первоначального сбоя не сохранял subject, потому что сравнивал отсутствующий subject с возвращённым subject. Теперь обновление проверяет текущий access token и сохраняет subject вместе с membership-полями.
3. QwenSubscriptionService.routeProfile() теперь останавливает loopback proxy, если загрузка model catalog/создание route завершается ошибкой.

Добавлен qwen-subscription-hardening.test.mjs с двумя regressions: сохранение device grant при userinfo outage и восстановление Plus membership/subject; остановка loopback proxy при 503 на model catalog. Первоначальный CI run 49095339183 завершился FAILURE: первый тест поймал отсутствие сохранения subject после recovery. Это зафиксированная неудача, не скрытая. После дополнительного исправления run 49095487548 на commit 5909dd8ee4169933a11483c81b285a12618a7eb0 завершился SUCCESS. В нём: prototype OAuth/proxy suite 9/9; AuthBridge suite 2/2; hardening suite 2/2; Flutter Qwen model test 1/1; localization 131 passed; Node 22 и Node 24 suites по 89 tests, 88 pass и 1 skipped; соседние bridge/provider tests 24 и 21 passed. Android APK/runtime/package steps skipped как и положено test-only маркеру.

Локальная независимая проверка на извлечённом финальном модуле: node --check SUCCESS; node --test hardening suite 2/2 SUCCESS. На устройстве не выполнялись действия; реальный Qwen OAuth, userinfo, catalog и inference не вызывались. Qwen account live acceptance и DSH client registration остаются непроверенными.

Текущий следующий CI run 49095797170 проверяет git diff --check после применения Qwen transform на HEAD 10e809faeecbd857799cad00ac1627ae800aea31. Ожидается завершение; APK packaging отключён.


## Android package smoke failure and correction — 2026-12-13

Qwen APK-path run 49095991261 on commit ab5e984aff5b008e68239e699e69c835ead2ed08:
- Qwen transform, source artifact, ARB/XML validation, Node/Flutter tests, Android runtime build, runtime-upgrade contract and Antigravity exclusion all passed.
- Host DSH smoke failed at step 35 before NDK/APK packaging. Exact output: `FAIL every entry activated (the bridge loaded)` followed by `SyntaxError: Unexpected token 'o', "not found" is not valid JSON` from appAuth/list.
- Diagnosis confirmed from source: Qwen transform adds a static import of ./qwen/qwen-subscription.mjs to app/assets/engine/auth/index.mjs, but smoke-real-dsh.mjs copied only index.mjs and bridge.mjs into the temporary guest overlay. The missing static dependency prevented AppAuth plugin activation; appAuth/list then returned the router's plain `not found`. This is a Qwen integration smoke-fixture omission, not an OAuth/API rejection and not a live-account failure.

Correction committed in dsh-go-russian/qwen-subscription/apply-qwen-subscription.py: smoke overlay now copies qwen/qwen-subscription.mjs into guest/qwen, checks that the module is mounted, and expects the additional qwen-subscription signedOut provider in the fresh appAuth/list result. The patch marker is embedded in the smoke fixture to keep the transform idempotent. Next run uses [qwen-subscription-apk] again; no APK was produced in run 49095991261 and no device was touched.


## Smoke-fixture patch iteration — 2026-12-13

Run 49096629926 on commit d9b8c8315e9820ed9c811dc827883e8b8d1fadd3 failed during transform step 7, before tests or packaging. Exact error: `assert Qwen module mounted: expected one anchor, found 0`. The pinned upstream smoke script uses single-quoted console.log('== appAuth/list on a fresh home'), while the first transform anchor expected template-literal backticks; the patch tuple was also malformed during the first correction attempt. Both were corrected in apply-qwen-subscription.py using the exact upstream anchor and a three-element patch tuple. No upstream or device state was changed by the failed run. Next, a source-only Qwen test run will validate transform anchors/idempotence before another APK build.


## Smoke overlay correction validated — 2026-12-13

Source-only run 49096762543 on commit 86a90d92ef846125e4c09886b56547c8316ef23e completed SUCCESS. Qwen integration transform (including smoke-real-dsh.mjs patch) applied successfully; Node OAuth/proxy/AuthBridge suite passed; Russian localization tests passed; Qwen Flutter model test passed. The smoke itself is intentionally not executed in tests-only mode. Next action is the full [qwen-subscription-apk] run to exercise the corrected real-DSH smoke and package the arm64 APK. No live Qwen account or device actions.
