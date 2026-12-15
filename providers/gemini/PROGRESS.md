# Gemini — журнал прогресса

Журнал append-only: новые записи добавлять в конец, старые записи и выводы не переписывать.

## Начальная фиксация структуры — 2026-12-11

- Исходный статус: consumer-plan route для Google AI Plus не подтверждён; Antigravity route исследован отдельно и имеет зафиксированные ограничения; device 403 и 429 — отдельные evidence
- Это перенос уже имеющихся сведений из проектных документов, а не новая проверка кода, устройства или живого аккаунта.
- Общие источники: [матрица провайдер × тариф](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md), [полный контекст](../../DSH-PROJECT-CONTEXT.md), [общий session ledger](../../DSH-SESSION-LEDGER.md).
- Следующий шаг при наступлении очереди: после закрытия ChatGPT повторно сверить Gemini audits, текущие workflow и допустимые account routes; не обходить ограничения.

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


## 2026-12-15T14:55:00Z — Revalidation of consumer-plan fallback

- Re-read `docs/session-log/2026-12-11-gemini-account-route-final-audit.md` and rechecked current Google primary sources. The consumer Gemini CLI / Gemini Code Assist route remains discontinued for individual Free, Google AI Plus and Google AI Ultra accounts from 2026-06-18; Google says the Login with Google option no longer works for those tiers in Gemini CLI/IDE extensions.
- New Google AI Ultra third-party coding-agent pilot announced 2026-12-09 is not a DSH route: only personal Google AI Ultra subscribers and paying family-plan managers on personal Gmail qualify; Google AI Plus and Pro, Workspace, Education, Ultra Business and shared family members are excluded. The published eligible app list is Amp, fx, Hermes Agent, omp, OpenClaw, OpenCode and Pi; DSH is not listed. Pilot runs through 2027-01-09 and uses an official built-in app sign-in, not Antigravity OAuth reuse.
- Primary sources: https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals ; https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/ .
- Existing Antigravity ACP decision remains: do not ship it as DSH's model-provider backend; Google distinguishes interactive ACP delegation from using ACP as a backend worker for an external agent loop. Historical BY HTTP 403 eligibility and 429 quota remain separate evidence.
- Result: **Gemini consumer-plan route blocked for the target DSH integration**. No Antigravity route restored, no OAuth credentials copied, no API key/Vertex substitution, no source changes or live account request.
- Next provider in the approved order: Qwen Chat consumer product; keep Code/Agent and API Platform separate.