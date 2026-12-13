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
