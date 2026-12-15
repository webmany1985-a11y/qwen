# Claude — рабочая папка DSH

## Текущий статус по сохранённым сведениям
- Полноценная DSH интеграция Claude не начата.
- Consumer OAuth Free/Pro/Max предназначен для native Anthropic apps/Claude Code; Anthropic запрещает third-party developers предлагать Claude.ai login в собственном приложении или маршрутизировать consumer subscription credentials как свой model backend.
- Claude Console API key / supported cloud provider и Linked Billing — отдельные developer-billing маршруты, не замена consumer subscription.
- Обычный DSH model-provider route для Claude consumer plan не подтверждён; см. свежий аудит в PROGRESS.md.
- Техническое исследование Claude отложено до завершения Qwen Chat по утверждённой очередности.

## Основные источники
- [Матрица провайдеров](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)
- [Полный контекст проекта](../../DSH-PROJECT-CONTEXT.md)
- [Общий session ledger](../../DSH-SESSION-LEDGER.md)

## Очерёдность
Claude следует после Qwen Chat. Старые launcher/CLI эксперименты не объявлять готовой интеграцией.

Новые действия записывать в [PROGRESS.md](PROGRESS.md).
