# Gemini — рабочая папка DSH

## Текущий статус по сохранённым аудитам
- Для Google AI Plus независимый публичный consumer inference route в DSH не установлен.
- Старый Gemini CLI / Gemini Code Assist consumer OAuth путь изменён/закрыт Google deprecation; AI Ultra partner pilot не означает доступ для AI Plus или DSH.
- Antigravity — отдельный runtime/product route, не доказательство самостоятельного Gemini AI Plus inference.
- В исторических device evidence зафиксированы отдельные HTTP 403 (location eligibility) и HTTP 429 (quota). Их нельзя объединять в одну причину.
- Gemini API key / Vertex — отдельные developer-billing маршруты и не замена consumer plan.
- Не обходить региональные/аккаунтные ограничения и не использовать hidden endpoints.

## Основные источники
- [Финальный аудит account route](../../docs/session-log/2026-12-11-gemini-account-route-final-audit.md)
- [Аудит deprecation consumer route](../../docs/session-log/2026-12-10-gemini-consumer-route-deprecation-audit.md)
- [Коррекция исключения Antigravity](../../docs/session-log/2026-12-10-gemini-antigravity-exclusion-correction.md)
- [ACP/MCP roundtrip implementation](../../docs/session-log/2026-12-10-gemini-acp-mcp-roundtrip-implementation.md)
- [Матрица провайдеров](../../docs/DSH-PROVIDER-PLAN-MATRIX-2026-12-10.md)

## Очерёдность
Gemini — следующий провайдер после ChatGPT. Пока ChatGPT не закрыт, эта папка служит для сохранения и поиска уже имеющихся материалов; новая реализация не начинается.

Новые действия записывать в [PROGRESS.md](PROGRESS.md).
