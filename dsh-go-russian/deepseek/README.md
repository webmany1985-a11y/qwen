# DeepSeek — изолированный рабочий проект DSH

Эта папка — единая точка входа для всей разработки DeepSeek в DSH, по структуре аналогичная `dsh-go-russian/chatgpt-anon/`.

## Состав

- `README.md` — назначение, архитектура, границы и карта материалов.
- `PROGRESS.md` — append-only журнал DeepSeek: исходные исследования, диагностика, патчи, проверки и следующие шаги.
- `patches/0115-deepseek-account-default-on-startup.patch` — копия актуального патча 0115. Канонический экземпляр для ordered patch workflow пока остаётся в `../patches/`.
- `source/README.md` — карта исходных файлов DSH, затронутых патчем, и способа воспроизведения.
  
## Область проекта

Цель — полноценный DeepSeek provider runtime в DSH с чётким разделением:
1. Consumer DeepSeek Chat account route и его фактические entitlement/quota.
2. DeepSeek Open Platform API с отдельной developer billing.
3. Отдельные API-key и account-based маршруты DSH, не смешивающие учётные данные и оплату.

Проект должен покрывать авторизацию/сохранённые credentials, обнаружение моделей, выбор модели по доступным entitlement, генерацию, streaming, cancellation, sessions, usage/quota attribution, refresh/revoke и структурированные ошибки. Наличие модели в каталоге само по себе не подтверждает право на inference.

## Текущее подтверждённое состояние на 2026-12-15

- В диагностическом архиве обнаружена загрузка двух моделей через account route и отдельно через API-key route. Это подтверждает только model discovery.
- `GET /auth-api/v0/users/current` возвращал HTTP 403 с `errorCode: network`; это профильный endpoint и не является доказательством отказа inference.
- Фактический активный default provider/model на устройстве не был извлечён; настройки экспорта этого поля не содержали.
- Патч 0115 исправляет инициализацию account default при уже сохранённой авторизации на старте, не перезаписывает другой provider и учитывает `rememberLastSelection: false`.
- Патч сопоставлен с pinned upstream source, но на момент создания этой папки не подтверждён CI, Flutter tests, APK или live inference.
- Consumer account inference, streaming, cancellation, session continuity и consumer quota остаются неподтверждёнными.
- Open Platform API — отдельный developer-billing маршрут; не выдавать его за consumer subscription или Free quota.

## Порядок работы

1. Сначала проверить актуальный HEAD ветки и состояние ordered patch workflow.
2. Довести patch 0115 до реального CI и тестов на точном HEAD.
3. Проверить account startup/default selection на чистом и сохранённом состоянии.
4. После прохождения локальных тестов выполнить согласованную проверку account inference; отдельно проверить streaming, cancellation и sessions.
5. Построить полный model/plan/entitlement/quota matrix для consumer и Open Platform раздельно.
6. Вести каждое новое действие в `PROGRESS.md` и общем `../../DSH-SESSION-LEDGER.md`.

## Источники и связанные материалы

- Исходные provider notes: `../../providers/deepseek/` (сохранены без удаления; здесь собрана рабочая копия).
- Provider × plan matrix: `../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md`.
- Общий проектный контекст: `../../DSH-PROJECT-CONTEXT.md`.
- Общий журнал: `../../DSH-SESSION-LEDGER.md`.
- Pinned upstream base: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Внешнее исследование Harness issue #13491 — только аналогичный upstream failure mode, не доказанный root cause конкретного устройства.

## Правило достоверности

Каждый результат помечать как подтверждённый, гипотезу, неполную проверку или блокер. Не объявлять DeepSeek работающим до реального account inference и связанных регрессионных проверок. Не смешивать consumer account, API key и Open Platform billing.
