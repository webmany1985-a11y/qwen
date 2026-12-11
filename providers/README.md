# DSH — рабочие папки AI-провайдеров

Этот каталог разделяет проектную документацию по каждому AI-провайдеру. Общие правила, исходный контекст и полный сквозной журнал остаются в корне проекта; в provider-папках лежат профильная выжимка, собственные планы, доказательства и отдельный журнал.

## Папки
- [ChatGPT](chatgpt/README.md)
- [Gemini](gemini/README.md)
- [Qwen Chat](qwen-chat/README.md)
- [Claude](claude/README.md)
- [DeepSeek](deepseek/README.md)

## Как вести работу
1. Сначала читать README и PROGRESS соответствующего провайдера.
2. Перед изменениями сверять фактический HEAD ветки и общий `DSH-SESSION-LEDGER.md`.
3. Новые результаты добавлять в конец provider-specific `PROGRESS.md`; старые записи не переписывать.
4. Фиксировать дату/UTC, commit SHA, точные пути, workflow/task IDs, тесты, результаты, ошибки, ограничения и следующий шаг.
5. Не записывать токены, cookies, пароли и иные секреты.
6. Разделять consumer Chat, provider-native coding/agent product и developer API. API billing не подменяет consumer subscription.
7. Login, каталог моделей, CI, сборка APK и реальная генерация — разные уровни доказательств. Не объявлять готовность без end-to-end доказательств, streaming/cancellation/session и понимания квоты.

## Общие источники
- [Утверждённая очередность](../docs/DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md)
- [Матрица провайдер × тариф](../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)
- [Полный контекст проекта](../DSH-PROJECT-CONTEXT.md)
- [Общий журнал сессий](../DSH-SESSION-LEDGER.md)

## Очерёдность
ChatGPT → Gemini → Qwen Chat → Claude → DeepSeek → общий Account Runtime Gateway.

По текущему прямому указанию пользователя активен только ChatGPT. Создание этих папок — организационная подготовка и перенос существующей информации, а не разрешение начать реализацию следующего провайдера. К следующему направлению переходить только после закрытия ChatGPT по его критериям.
