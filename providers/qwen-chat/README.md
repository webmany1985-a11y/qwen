# Qwen Chat — рабочая папка DSH

## Важное разделение продуктов
Эта папка относится именно к Qwen Chat consumer app (Free и paid Chat tiers). Qwen Code, Qwen Code Agent, Qwen Serve и DashScope/Open Platform — отдельные продукты и не засчитываются как интеграция Qwen Chat.

## Текущий статус по сохранённым аудитам
- Qwen Chat Free продукт существует; публичный visitor model catalog был обнаружен. Каталог не доказывает account entitlement или inference.
- В матрице отмечены paid tiers мобильного приложения; их связь с web chat entitlement не подтверждена.
- Ранее рассматривался WebView + loopback bridge prototype. DOM/SSE extraction оставлен research-only/rejected для реализации из-за ограничений Usage Policy.
- Разрешённый DSH account inference route, credentials lifecycle, актуальный model catalog, streaming, cancellation, session/history и quota attribution не подтверждены.
- Не использовать private web inference calls, DOM scraping, CAPTCHA/WAF bypass или скрытые endpoints.

## Основные источники
- [Qwen Chat WebView route audit](../../docs/session-log/2026-12-11-qwen-chat-webview-route-audit.md)
- [Qwen Chat Free account route audit](../../docs/session-log/2026-12-10-qwen-chat-free-account-route-audit.md)
- [Матрица провайдеров](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)

## Очерёдность
Qwen Chat следует после Gemini. До наступления очереди не начинать реализацию и не смешивать consumer Chat с Qwen Code.

Новые действия записывать в [PROGRESS.md](PROGRESS.md).
