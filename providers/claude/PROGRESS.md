# Claude — журнал прогресса

Журнал append-only: новые записи добавлять в конец, старые записи и выводы не переписывать.

## Начальная фиксация структуры — 2026-12-11

- Исходный статус: не начато как полноценная DSH consumer-account интеграция; текущие launcher/CLI материалы не доказывают inference
- Это перенос уже имеющихся сведений из проектных документов, а не новая проверка кода, устройства или живого аккаунта.
- Общие источники: [матрица провайдер × тариф](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md), [полный контекст](../../DSH-PROJECT-CONTEXT.md), [общий session ledger](../../DSH-SESSION-LEDGER.md).
- Следующий шаг при наступлении очереди: после закрытия ChatGPT, Gemini и Qwen Chat провести исследование Claude consumer auth, entitlement, model catalog и разрешённого inference route.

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


## 2026-12-15T14:58:00Z — Initial Claude consumer-route audit

- Goal: verify whether Claude Free/Pro/Max subscription OAuth can serve as a normal DSH model provider, without substituting API billing or embedding an unrelated Claude Code session.
- Anthropic's current Claude Code legal/compliance documentation states OAuth authentication is intended for ordinary use of Claude Code and other native Anthropic applications. Developers building third-party products/services that interact with Claude must use Claude Console API keys or a supported cloud provider; Anthropic does not permit third-party developers to offer Claude.ai login in their own applications or route requests through Free/Pro/Max/Ultra plan credentials on behalf of users, and may not collect/store/intermediate Claude.ai credentials or session tokens.
- The same document says Claude Code must be installed and run as published by Anthropic. It distinguishes an end user signing into the unmodified Claude Code binary from a third-party application using subscription OAuth as its own model backend. DSH's custom provider adapter would be the latter, not an unmodified native Claude Code surface.
- Claude Console linked billing is a separate route: it links a Claude Console organization to a third-party app, bills that organization directly, and explicitly excludes Claude subscription plans (Pro, Max, Ultra, Team, Enterprise). It is not a consumer-plan entitlement bridge.
- Primary sources: https://code.claude.com/docs/en/legal-and-compliance ; https://support.claude.com/en/articles/18467148-use-your-claude-platform-account-in-a-third-party-app ; https://platform.claude.com/docs/en/manage-claude/authentication .
- Result: **Claude consumer subscription route is not an approved DSH model-provider path under the published Anthropic terms.** API key/Console or supported cloud provider is a separate paid developer route. An unmodified Claude Code binary as a separately user-driven tool is not equivalent to a DSH model provider and requires a separate product decision.
- No Claude credentials, account state, tokens, or prompts were accessed; no source code or device state changed.
- Next provider in the approved order: DeepSeek. Recheck official consumer subscription terms and whether a documented third-party inference route exists before any implementation.