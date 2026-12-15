# Qwen Chat — журнал прогресса

Журнал append-only: новые записи добавлять в конец, старые записи и выводы не переписывать.

## Начальная фиксация структуры — 2026-12-11

- Исходный статус: Free consumer product и visitor catalog обнаружены; DSH-compatible documented consumer inference/auth route не подтверждён; paid Chat tiers и их entitlement требуют отдельной проверки
- Это перенос уже имеющихся сведений из проектных документов, а не новая проверка кода, устройства или живого аккаунта.
- Общие источники: [матрица провайдер × тариф](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md), [полный контекст](../../DSH-PROJECT-CONTEXT.md), [общий session ledger](../../DSH-SESSION-LEDGER.md).
- Следующий шаг при наступлении очереди: после закрытия ChatGPT и Gemini исследовать именно Qwen Chat consumer auth/entitlement/inference; не подменять его Qwen Code и не использовать scraping/private endpoints.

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


## 2026-12-15T14:55:00Z — Revalidation before activating Qwen Chat stage

- Re-read `docs/session-log/2026-12-10-qwen-chat-free-account-route-audit.md`, `docs/session-log/2026-12-11-qwen-chat-webview-route-audit.md`, and current provider README. Qwen Chat Free product and public visitor model catalog exist; catalog metadata does not establish a documented consumer-account inference contract or entitlement.
- Rechecked current official Qwen Usage Policy (last updated 2026-04-09): it prohibits reverse engineering and model scraping. Current Qwen Terms of Service (last updated 2026-05-19) prohibit automated interaction/extraction from Services and scraping/mining outputs. Therefore the historical WebView/DOM/SSE extraction prototype remains rejected; do not build it as a DSH inference provider.
- Official Qwen Code OAuth remains a separate Plus/Pro Code/Agent entitlement, not Qwen Chat Free. Qwen API Platform/ModelStudio is separate developer billing. Neither may be silently substituted for Qwen Chat consumer access.
- Primary sources: https://chat.qwen.ai/legal-agreement/usage-policy ; https://qwen.ai/termsservice ; https://chat.qwen.ai/legal-agreement/models .
- Result: **Qwen Chat consumer integration remains blocked** under the current accepted product boundary: no documented/authorized third-party consumer inference route was found, and the researched web-scraping route is explicitly excluded. No account login, cookies, tokens, prompt, quota-consuming request, or source implementation was performed.
- Next provider in the approved order: Claude. Begin a fresh consumer account/auth/entitlement/inference route audit; do not treat Claude Code/CLI as a completed DSH Chat integration without verifying its official terms and OAuth scope.