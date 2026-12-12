# ChatGPT SIWC — возврат к диагностике первоначального token exchange

UTC: 2026-12-12T04:00:07Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`

## Исходная точка и проверка целостности

- Branch HEAD перед этим этапом: `ce65a662b5dbc4b6273c1856608ded421430d63a`.
- Сверка `60aa058b5d10ec7e0de6ac97711408feddd36210...ce65a662b5dbc4b6273c1856608ded421430d63a`: ровно два документационных изменения (`DSH-SESSION-LEDGER.md`, `providers/chatgpt/PROGRESS.md`), без source/workflow изменений.
- После новых изменений HEAD: `c3961141f538e6df93213ea3339ed78acbbcced4`.
- Удалённая рабочая копия проверена через GitHub. Локальный git worktree/dirty status в этой сессии недоступен и не заявляется.

## Установленные факты

- Pinned upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Upstream `app/assets/engine/auth/siwc/oauth.mjs`, blob `a09325503e924634171d81986a00247644063135`, уже содержал цикл повторного authorization после `siwc_invalid_grant`.
- Patch `0107-siwc-retry-in-same-browser-tab.patch`, blob `af0571019078e2aa47fa3c0a76f3ede59a2db582`, перестроил callback listener в `createBrowserSession`, удерживал первый HTTP response и направлял ту же вкладку через HTTP 302 на следующую authorize попытку. Следовательно, retry — отдельное поведение, а не необходимая часть принятия первоначального callback.
- Свежий телефонный архив #862: `dsh-go-diagnostics-20261211-211746.zip`, SHA-256 `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`. Результат read-only task: `telefon-kanal/gotovo/dsh-chatgpt-after-consent-screen-readonly-20261211-1848.json`, выполнен `2026-12-11T18:49:11.534370Z`.
- В архиве два раза подтверждена последовательность `callback_state_accepted` → `callback_code_accepted` → `browser_callback_received` → `token_exchange_started` → HTTP 400 `invalid_grant`. Request IDs: `ba4d585a` и `d7864518`. После этих отказов срабатывал retry; это не меняет того, что первоначальный callback был принят, а первоначальный обмен уже завершился ошибкой.
- Точная серверная причина обоих `invalid_grant` остаётся неизвестной. Free plan consent denial — отдельный этап и не доказан как причина HTTP 400.
- Сверка source с актуальным OpenAI SIWC sign-in contract: token request передаёт issued `client_id`, исходный `code`, `code_verifier`, тот же `redirect_uri` и `resource` в form-encoded POST. По этим полям явное расхождение в проверенном коде не найдено. Это source-level audit, не доказательство корректности фактического запроса на устройстве.
- OpenAI public sign-in guide описывает fresh authorization с issued client ID как recovery после `invalid_grant`; для текущей диагностики по решению пользователя временно отключается автоматическая повторная попытка, чтобы изолировать первоначальный обмен. См. https://developers.openai.com/siwc/token-sharing-open-source/sign-in.

## Изменения этого этапа

1. Добавлен `dsh-go-russian/scripts/apply-siwc-single-attempt.py`, commit `a567e2afc4c4d1bb7cd4f62cddef3a9a86e25bbc`. Transform ограничивает authorization одним циклом и при первом `invalid_grant` сразу сообщает `token_exchange_failed_invalid_grant`, не создавая вторую authorize попытку. Retry-specific regression tests заменяются тестами one-shot exchange, request-ID preservation и stale-state rejection.
2. Workflow обновлён commit `52d0bf7de3976cf6d5b022da3636cd9c1cb0f3bd`: новый transform выполняется после SIWC diagnostics/callback trace; source guard запрещает unbounded retry loop и повторное присваивание `selected ??= { clientId }`.
3. Packaged APK guard обновлён commit `c3961141f538e6df93213ea3339ed78acbbcced4`: вместо проверки retry redirect он должен проверять один initial exchange и surfaced failure.
4. Изменения не затрагивают OAuth scopes, PKCE generation, callback state validation, client ID selection, token request fields, token parsing или fail-closed inference entitlement guard.

## CI и неудачные попытки

- Предыдущий diagnostic APK workflow #876: run `48926325227`, job `150477603812`, запущен на старом source commit `60aa058b5d10ec7e0de6ac97711408feddd36210`; его APK (если build/package завершится) всё ещё содержит прежний retry flow и не является проверкой новых изменений.
- Последний опрос #876: APK build step завершился success; Android runtime engine-upgrade regression step был in progress; SHA/APK diagnostics/package guards/upload ещё не подтверждены.
- Попытка получить job logs #876 вернула точную ошибку GitHub API `404 BlobNotFound` (2026-12-12T03:55:25Z). Это ограничение доступа к log blob, а не результат сборки.
- Новый one-shot transform пока не проверен CI. Нельзя объявлять изменение подтверждённым до tests-only workflow.

## Безопасность и ограничения

- Не выполнялись новые OAuth attempts, не менялись телефон, аккаунт, тариф, регион, сеть или настройки.
- APK не устанавливался.
- Не записывались authorization code, verifier, access/refresh tokens или raw response body.
- Root cause `invalid_grant` не установлен; request IDs сохранены для корреляции/обращения к OpenAI.

## Следующий шаг

Запустить tests-only workflow `[siwc-tests]` на текущем HEAD `c3961141f538e6df93213ea3339ed78acbbcced4`; проверить patch application, Python transform, Node 22/24 SIWC suite, Flutter diagnostics/localization и exact logs. Если tests fail — исправить конкретную ошибку и повторить только после изменения исходников. Не собирать новый APK на этой гипотезе.
