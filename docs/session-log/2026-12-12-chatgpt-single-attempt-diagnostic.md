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


## Update 2026-12-12T04:03:36Z — CI #880 result and #876 closeout

### Tests-only #880
- Run: `48928297711`; job: `150484062000`; source SHA: `d06d0b46b1bd2b5dd81b13ea2c8b5c16fa7ecf31`; conclusion: SUCCESS.
- Transform printed `SIWC_SINGLE_ATTEMPT_OK; initial callback is exchanged once and invalid_grant is surfaced.`
- Node 22: 89 tests, 88 passed, 0 failed, 1 skipped.
- Node 24.22.1: 89 tests, 88 passed, 0 failed, 1 skipped.
- Flutter diagnostics bundle: 24 passed; Russian localization/regression: 131 passed.
- Tests-only run skipped integrated source upload, runtime build, APK build, package verification and artifact upload. No APK was built.

### Old diagnostic APK #876
- Run `48926325227`; job `150477603812`; source SHA `60aa058b5d10ec7e0de6ac97711408feddd36210`; all build/runtime/package/upload steps success.
- APK versionCode `12121144`, size 229.3 MB, SHA-256 `32fce5222280430bda9b513d2e76c2ee83c74312ff4a4cf43fcc6333c4934712`; artifact ID `16595679981`, artifact ZIP digest `ca2fd26b5d87496bdcd03ee72a1a625e4760bf28ddf459a611b657a099904663`.
- Packaged retry handler hash `611785fc4466a55c4252d2a1d59510b707a57be5fdcf4583baf32c1b0f5730dd`; this artifact predates the single-attempt transform and is not suitable for current device verification. No install or direct publish.

### Follow-up archive extraction
- Read-only task 0401 found the latest archive correctly but searched `engine.log` for the event strings and got 0; task 0403 searched `app-evidence.json` and also got 0. Both attempts failed to locate the event source; no data was changed.
- Task 0404 is scanning all archive members for the safe event markers and request IDs. It does not launch authorization or alter the phone.


## Update 2026-12-12T04:08:14Z — exact raw SIWC correlation and second cleanup attempt

- Corrected read-only scan task 0407 read `engine.log` directly and succeeded. Earlier attempts failed for specific reasons: wrong grep target/filename, `unzip -Z1` unsupported on device, and storing full 344 KB engine.log in shell variable caused `printf: Argument list too long`. The archive was not modified.
- Archive #862: `dsh-go-diagnostics-20261211-211746.zip`, SHA-256 `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`, mtime 2026-12-11 21:17:47.859 +0300. Individual event lines contain no timestamps; only archive mtime is available.
- Raw counts: 2 callback_state_accepted, 2 callback_code_accepted, 2 browser_callback_received, 2 token_exchange_started, 2 token_endpoint_failure_status_400, 2 token_exchange_invalid_grant_retry, 2 callback_retry_redirect, 2 callback_retry_page_sent, 2 callback_retry_response_finished; 5 authorization_state_fingerprint.
- Attempt `0f1c679e-fe51-4d11-919d-7dabe3223cdc` returned request ID `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`; attempt `99e1f350-f19c-4c47-b3ed-3bf3fafb33c4` returned request ID `d7864518-c2e9-4c52-94f4-ed92cd9e5123`. Both initial callbacks were accepted and each initial token exchange returned 400 `invalid_grant` with unclassified reason. Each retry redirect response finished, but no subsequent callback was logged.
- Seven later authorization attempts were launched but had no accepted callback and no token exchange. Five included state fingerprint events. They are not token-exchange failures.
- Run #884 failed because the new transform expected a redirect helper without its existing comment. Exact fix: update the helper anchor to include the comment; commit `0156454fb1cb5e6af55327d95db7117e72b8b1e3`.
- The cleanup transform now also removes redirect helper, held callback response, second notify branch, retry-only state and finish logic, and restores immediate 200 on the initial callback. Run #886 on SHA `10cc4f5291fd5f264efdeb6c27605b04c75aa00d` was in progress at the unified provider diagnostics regression step.


## Update 2026-12-12T04:09:14Z — #886 SUCCESS: retry lifecycle fully removed

- Run `48928882686`, job `150485977939`, source SHA `10cc4f5291fd5f264efdeb6c27605b04c75aa00d`, conclusion SUCCESS.
- Transform printed `SIWC_SINGLE_ATTEMPT_OK; one initial callback is acknowledged immediately and exchanged once.`
- Final transformed `oauth.mjs` no longer contains `redirectReply`, `heldResponse`, `canRedirect()`, the second notify branch, retry redirect/page/response-finished events, callback-disconnect retry event, or automatic retry loop. The first accepted callback is immediately answered with HTTP 200 before token exchange resolves.
- Node 22: 89 tests, 88 passed, 0 failed, 1 skipped. Node 24.22.1 OAuth/SIWC test step passed. Flutter diagnostics: 24 passed. Russian localization/regression: 131 passed.
- Tests-only run skipped Android runtime/APK/package/artifact stages. No APK was built. This confirms transformed source and tests only; it does not establish a fix for OpenAI's server-side invalid_grant.
- The #884 anchor mismatch was fixed by including the existing comment in the redirect helper anchor; #886 passed with the correction.


## Update 2026-12-12T04:09:54Z — support correlation evidence packet

- Added `docs/session-log/2026-12-12-openai-invalid-grant-support-evidence.md`, commit `b007b0e60084e2a06ece9efb489922607b830621`.
- It contains the two full request IDs and attempt UUIDs, endpoint, exact observed event sequence, archive provenance, source-level protocol audit and investigation questions. It excludes authorization codes, PKCE verifier, tokens, cookies and account identifiers.
- This is a prepared evidence packet only. No support ticket was sent; OpenAI backend log access is unavailable through current tools. Root cause remains unknown.
