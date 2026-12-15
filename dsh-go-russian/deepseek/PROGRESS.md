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

## 2026-12-15T15:27:00Z — DeepSeek account startup-default bug and patch 0115

- Latest phone diagnostic archive `dsh-go-diagnostics-20261215-160011.zip` contains repeated `[llm-deepseek-account] model listing from https://api.deepseek.com/models loaded 2 model(s), skipped 0 row(s)` and the same two-model listing for the separate API-key route. This confirms account-route model discovery is alive; it does not prove a signed-in credential or successful inference.
- The same archive records `GET /auth-api/v0/users/current` HTTP 403 (`errorCode: network`). This is the profile endpoint only. Public DeepSeek Harness discussion #11601 documents the CloudFront WAF 403 on this profile endpoint while sign-in and inference origins are separate; do not treat this profile 403 alone as inference denial.
- No `MISSING_CREDENTIAL`, `deepseek-official` default selection, or DeepSeek inference attempt appears in the extracted engine/app logs. Current default model is not yet device-confirmed. The settings card showed `Аккаунт DeepSeek`, balance `$0.00`; opening its detail page produced no accessible UI labels, so stored-account status remains unconfirmed.
- Public DeepSeek Harness discussion #13491 exactly documents a pre-existing stored DeepSeek account grant with `agent-default-model` stuck on `deepseek-official`, causing `MISSING_CREDENTIAL`; its root cause is initialization gated only on a fresh sign-in transition. Link: https://github.com/deepseek-ai/deepseek-harness/discussions/13491 .
- Pinned DSH source SHA `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` reproduces the relevant gate: `AccountController` calls `initializeDefaultModel` only from the fresh sign-in completion path; an initial signed-in account view does not call it.
- Added patch `dsh-go-russian/patches/0115-deepseek-account-default-on-startup.patch`. It runs default initialization once per API generation for any signed-in account view, including persisted credentials at startup; resets the guard on sign-out; and guards the call so an unrelated provider default or `rememberLastSelection: false` is preserved. Added tests for the settings guard and startup/re-sign-in behavior.
- Patch commit chain: initial patch `8edfdbc482059db959aaba9106ad689346a34f58`; final patch-series/workflow docs commits `369dcd83f4eff3fa62eee24c73bd0697e3c262ac` and `59c417c7375ea3cbb9a919f512fdb3954a068a7b`; validation-marker commit / current branch HEAD `3f0bc949ac9f3c41cf6519e8a20bd77bef6336ac`. Final patch blob SHA `1a12423f052614b4ee6cc9069f860c5de074a203`.
- A local unified-diff simulation matched and applied all 6 patch hunks against the pinned base files. This is patch-application simulation only, not a real `git apply`, Dart analysis, Flutter test, APK build, or device test.
- GitHub Actions workflow `dsh-go-russian-apply.yml` is active and patch count/README were updated to 115, but the connected GitHub integration did not create a run for HEAD `3f0bc949ac9f3c41cf6519e8a20bd77bef6336ac`; `fetch_commit_workflow_runs` returned no runs and combined status is empty. No CI success is claimed.
- The first settings extraction queue task `dsh-deepseek-current-default-model-settings-readonly-20261215t1514z` expired before execution because its creation timestamp was stale. A corrected task `dsh-deepseek-current-default-model-settings-readonly-20261215t1527z` is queued; do not reuse the stale task.
- Status: patch authored and statically matched to base; **not fully verified**. Next: read current default-model settings from the corrected phone task, obtain a real workflow test run, then only after passing tests proceed to a fresh-session DeepSeek account inference test. Do not equate profile 403 or public model listing with inference success.

## 2026-12-15T15:27:20Z — DeepSeek device settings export result

- Corrected phone task `dsh-deepseek-current-default-model-settings-readonly-20261215t1527z` completed at 15:27:11Z (`ok`). The earlier `...1514z` task expired due stale `sozdano` and produced no output; the corrected task is the usable result.
- `settings.json` contains `hasApiKey: true`, `customProviders: 3`, and ordinary UI settings. It does not expose the active engine default provider/model. `summary.json` yielded one model identifier `220333QNY` but no provider/default selection. No `MISSING_CREDENTIAL`, `no API key for provider route`, or related marker exists in the JSON archive.
- Therefore the current phone's default provider remains **unconfirmed**; the archive does not prove that `deepseek-official` is selected. The DeepSeek account route model catalog is confirmed to load two models, but there is still no actual inference request/result.
- Do not label issue #13491 as the confirmed device root cause. Patch 0115 addresses a verified DSH source defect and a matching upstream failure mode; device correlation remains a hypothesis until default provider is captured or a fresh-session inference test proves it.

## 2026-12-15T — DeepSeek workspace consolidation

- Создана отдельная рабочая папка `dsh-go-russian/deepseek/`, по структуре аналогичная `dsh-go-russian/chatgpt-anon/`.
- В папку переносится рабочая точка входа и копируются текущие DeepSeek progress notes и patch 0115; исходные `providers/deepseek/` и канонический patch в `dsh-go-russian/patches/` оставлены на месте, чтобы не ломать существующие ссылки и workflow.
- Содержимое этой записи фиксирует организацию материалов, а не новый тест или изменение runtime.
- Следующий шаг: проверить созданные файлы и актуализировать ссылки/общий session ledger.
