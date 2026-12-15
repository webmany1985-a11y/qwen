# DeepSeek — журнал прогресса

Журнал append-only: новые записи добавлять в конец, старые записи и выводы не переписывать.

## Начальная фиксация структуры — 2026-12-11

- Исходный статус: consumer route исследован частично; HTTP 403 profile endpoint и неполный catalog зафиксированы, но consumer Free inference/quota не подтверждены; Harness/Open Platform — отдельный продукт
- Это перенос уже имеющихся сведений из проектных документов, а не новая проверка кода, устройства или живого аккаунта.
- Общие источники: [матрица провайдер × тариф](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md), [полный контекст](../../DSH-PROJECT-CONTEXT.md), [общий session ledger](../../DSH-SESSION-LEDGER.md).
- Следующий шаг при наступлении очереди: после закрытия ChatGPT, Gemini, Qwen Chat и Claude исследовать consumer DeepSeek Chat отдельно от Open Platform/Harness.

## Шаблон следующей записи

### YYYY-MM-DDTHH:MM:SSZ — краткое название
- Цель:
- Исходный commit SHA:
- Источники и точные пути:
- Изменённые файлы:
- Workflow / task / device evidence IDs:
- Проверки и действия:
- Результат: подтверждено / не подтверждено / ошибка / blocker
- Ограничения и безопасно зафиксированные ошибки:
- Следующий конкретный шаг:
- Commit SHA после изменения:


## 2026-12-15T15:00:00Z — DeepSeek consumer route revalidation

- Re-read current DeepSeek provider README and prior project context. The prior HTTP 403 on a profile endpoint and incomplete two-model catalogue are not sufficient to conclude that Free consumer inference is impossible; they remain separate observations.
- Current DeepSeek Terms of Use (last updated 2026-03-27) describe consumer Services and prohibit reverse engineering, automated capture/copying of service content (robots/automatic setups), scraping and unauthorized security circumvention. No documented third-party consumer-account OAuth/model-provider contract was found in the official materials checked.
- DeepSeek Open Platform Terms (effective 2026-04-29) explicitly grant API services based on DeepSeek Chat models for integration into downstream systems/apps and services to end users. This is a supported developer API route, but it is a separate Open Platform/developer-billing product, not proof of consumer Chat account entitlement or consumer Free quota.
- Primary sources: https://cdn.deepseek.com/policies/en-US/deepseek-terms-of-use.html ; https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html .
- Result: **DeepSeek consumer account route remains unconfirmed; official Open Platform API is a separate technically viable developer-billing route.** Do not substitute it for consumer Chat silently and do not build a scraper of the consumer app.
- No consumer account login, cookies, tokens, prompt, quota-consuming request, or source implementation was performed.
- This completes the current provider-order research pass. Next project stage is the approved Account Runtime Gateway: define one DSH contract for sign-in/status, model discovery/capabilities, prompt/streaming/cancel, session handoff, usage/quota, refresh/revoke and structured errors, with independent provider adapters. The gateway must preserve provider-specific entitlement/billing and must not invent a consumer route where none is confirmed.