# ChatGPT — рабочая папка DSH

## Назначение
Здесь ведётся вся отдельная работа по ChatGPT/SIWC: рабочий план, source audits, диагностика OAuth, тестовые результаты, Android evidence и история прогресса.

## Состояние по последней сохранённой матрице
- SIWC / OAuth/AuthBridge: source implementation и регрессионные тесты существуют.
- На устройстве ранее наблюдался token endpoint HTTP 400 `invalid_grant`; точная причина не классифицирована.
- ChatGPT Free: plan-backed inference имеет подтверждённый eligibility blocker для описанного SIWC route. Identity-only sign-in — отдельный сценарий; DSH UI/flow для него не реализован/не проверен.
- Plus/Pro: SIWC Quickstart документирует eligible Plus/Pro, но реальная DSH generation и quota attribution не подтверждены.
- Последний в матрице указанный SIWC regression run — #783 / `48649737819`; он не доказывает live inference и не собирал APK. Перед продолжением проверить актуальные HEAD/workflows.

Важно: Free eligibility blocker и HTTP 400 `invalid_grant` — разные вопросы. Не объяснять 400 отсутствием Free entitlement без server evidence.

## План и доказательства
- [План закрытия ChatGPT](DSH-CHATGPT-EXECUTION-PLAN-2026-12-11.md) — копия общего плана из `docs/`.
- [Технический closeout SIWC](../../docs/session-log/2026-12-10-chatgpt-siwc-technical-closeout.md)
- [Исправление навигации повторной попытки SIWC](../../docs/session-log/2026-12-10-chatgpt-siwc-retry-navigation-fix.md)
- [Матрица провайдеров](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)

## Очерёдность
ChatGPT — единственная активная цель. Не начинать другие provider до закрытия ChatGPT. Codex не использовать как замену ChatGPT и не расходовать его квоту.

Новые действия записывать в [PROGRESS.md](PROGRESS.md).


## Текущее уточнение — 2026-12-12

- [Closeout текущего Free account и границ доказательств](../../docs/session-log/2026-12-12-chatgpt-current-account-closeout.md)
- Free plan inference через текущий SIWC route заблокирован для показанного аккаунта; paid Plus/Pro inference не проверен. ChatGPT не объявлен готовым.
