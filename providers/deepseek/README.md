# DeepSeek — рабочая папка DSH

## Важное разделение продуктов
Consumer DeepSeek Chat и DeepSeek Open Platform / API / Harness — разные маршруты. Platform prepaid balance не доказывает consumer subscription entitlement.

## Текущий статус по сохранённой матрице
- Consumer account route не подтверждён.
- Имеющаяся выборка из двух моделей не считается полным consumer model catalog.
- Ранее зафиксирован HTTP 403 на profile endpoint; это не доказывает отсутствие Free models или невозможность inference.
- Consumer Free quota/reset не установлены.
- Harness/Open Platform path связан с developer platform balance; не переносить его выводы на consumer Chat.
- Полноценная DSH consumer generation, streaming/cancellation/session и quota attribution не подтверждены.

## Основные источники
- [Матрица провайдеров](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)
- [Полный контекст проекта](../../DSH-PROJECT-CONTEXT.md)
- [Общий session ledger](../../DSH-SESSION-LEDGER.md)

## Очерёдность
DeepSeek следует после Claude. До наступления очереди не смешивать consumer Chat с Open Platform/Harness.

Новые действия записывать в [PROGRESS.md](PROGRESS.md).
