# ChatGPT — closeout текущего Free account и границы доказательств

Дата: 2026-12-12T20:19:47.977Z  
Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`  
Исходный HEAD перед записью: `56bfd1b4dcc2e7ce39501b3fed2bf17385cccb83`  
Пinned DSH source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Итог

**ChatGPT Free plan inference для аккаунта, показанного в пользовательских материалах 11 декабря, через текущий SIWC plan-use route заблокирован отсутствием разрешения на использование плана.** Это не означает, что OAuth identity sign-in невозможен или что все варианты ChatGPT Free технически исключены.

**ChatGPT Plus/Pro остаётся технически исследованным, но live DSH inference и quota attribution не подтверждены.** В имеющихся доказательствах нет авторизованного Plus/Pro test account. Поэтому ChatGPT не объявляется готовым и не закрывается глобально; закрывается только текущий Free plan-use маршрут с документированным eligibility blocker.

## Установленные факты

1. Пользовательские скриншоты от 11 декабря показывают ChatGPT Free и consent screen, где требуемое разрешение на использование плана недоступно, а Continue отключена. Это свидетельство конкретного показанного аккаунта/consent flow.
2. OpenAI SIWC разделяет identity scopes `openid profile email` и plan-use scopes `offline_access resource.invoke chatgpt.tokens.use.direct`. Identity-only login сам по себе не даёт право на Responses inference. Open-source SIWC Quickstart называет eligible Plus/Pro для использования плана; фактическое право всё равно проверяется по выданным scopes.
3. В device diagnostics `gotovo/dsh-post-899-chatgpt-success-markers-20261212-1008.json` зафиксировано: `token_exchange_succeeded=0`, `identity_verified=0`, `grant_saved=0`, `model_catalog_loaded=0`, `generation_started=0`, `generation_succeeded=0`; отдельно присутствовали region, network и timeout failures. Это подтверждает отсутствие успешного end-to-end результата в захваченном логе, но не устанавливает одну общую причину всех попыток.
4. Свежий агрегированный device snapshot `gotovo/dsh-post-899-fast-diagnostic-20261212t150029z.json`, generated `2026-12-12T15:00:59.693259Z`, содержит для ChatGPT: 23 authentication attempts, 12 token-exchange starts, 3 region-not-supported failures, 9 token-exchange failures и 20 timeouts. Счётчики агрегированы по сохранённым событиям; они не являются количеством успешных входов и не доказывают, что все ошибки имеют одну причину.
5. Отдельный архив 11 декабря `dsh-go-diagnostics-20261211-211746.zip` содержит два callback-accepted → token-exchange-started → HTTP 400 `invalid_grant` события с request IDs `ba4d585a-f8c9-4c80-ac49-876a9ab3389c` и `d7864518-c2e9-4c52-94f4-ed92cd9e5123`. Ответ не содержал полезного описания; classifier reason — `unclassified`. Это отдельная OAuth failure, не доказательство Free entitlement rejection и не объяснение более поздних timeout/region failures.
6. В effective SIWC pipeline есть dynamic registration, issued client ID persistence, PKCE S256, callback/state validation, exact redirect URI, safe token-endpoint diagnostics, single-attempt fail-closed behavior, grant persistence и Responses provider. Source audit не выявил подтверждённого client-side request-field mismatch, который объясняет серверный `invalid_grant`.
7. Anonymous `/backend-anon` работа остаётся изолированным research-only parser: transport, endpoint acceptance, account entitlement и live generation не реализованы. Reference использует статический Play Integrity failure blob и подмену official-app identity; это не является настоящей аттестацией DSH и не принято в production. Никаких запросов к endpoint не отправлялось.

## CI и кодовая база

- Текущий branch HEAD на момент closeout: `56bfd1b4dcc2e7ce39501b3fed2bf17385cccb83`.
- SIWC tests-only workflow run `49010659142`, source SHA `9ca4e823b652ca5bc08d272d80cd6dc873ff74c3`, завершён SUCCESS. Node 22 и Node 24.22.1: по 89 тестов, 88 passed, 0 failed, 1 skipped. Provider diagnostics: 48 passed. Flutter/localization и auth-bridge runtime smoke steps завершились успешно.
- Сравнение `9ca4e823...` → текущий HEAD показывает, что последующие изменения не затрагивали SIWC patches, scripts или workflow logic. Они добавляли anonymous parser, workflow и документацию; тесты SIWC остаются применимыми к неизменившемуся SIWC source.
- Diagnostic APK workflow run `49011017735` также завершился успешно и собрал/загрузил артефакт. Это build/package evidence, не установка на телефон и не доказательство входа или inference.
- Установленный на устройстве APK не менялся в рамках этого closeout. Никаких device/account/network/VPN/timezone settings не менялось. Codex не использовался.

## Что не подтверждено

- Причина HTTP 400 `invalid_grant` на стороне OpenAI остаётся неизвестной.
- Успешный SIWC token exchange, verified identity, saved inference grant, model catalog, real Responses output, streaming, cancellation, session continuity и quota attribution не подтверждены.
- Plus/Pro end-to-end не тестировался на eligible paid account.
- Отдельный DSH identity-only sign-in UX не реализован; даже при реализации он не превратит Free identity grant в plan inference.
- Anonymous endpoint не является рабочим DSH provider.

## Решение по очередности

Текущий Free account route доведён до ясного eligibility blocker и закрывается в этом статусе. ChatGPT остаётся **не готовым**: paid Plus/Pro остаётся unverified и может быть возобновлён при наличии соответствующего test account. По утверждённой очередности следующий provider — Gemini; его независимый от Antigravity account-token route исследуется отдельно. После документированного Gemini blocker — Qwen Chat, не Qwen Code.

## Первичные источники

- OpenAI SIWC Quickstart: https://developers.openai.com/siwc/quickstart
- OpenAI OSS registration/sign-in: https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- OpenAI errors/recovery: https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- OpenAI identity-only client contract: https://developers.openai.com/siwc/website
- Phone evidence repository: `webmany1985-a11y/telefon-kanal`, branch `main`, files listed above.

