# ChatGPT SIWC — технический closeout текущего Free account пути
Дата: 2026-12-10
Ветка: `dsh-go-russian-integration`

## Краткий вывод

ChatGPT Free plan-backed inference через текущий OpenAI SIWC route не является подтверждённой/доступной целью: актуальный OpenAI OSS Quickstart указывает eligible Plus и Pro для ChatGPT plan usage. Free account может пройти identity-only sign-in с scopes `openid profile email`, но identity token не даёт права на Responses inference. Это отдельный, чёткий eligibility blocker для Free inference.

Наблюдавшийся в DSH HTTP 400 `invalid_grant` — отдельная проблема. Официальная спецификация не говорит, что Free denial должен выглядеть как `invalid_grant`; при успешном exchange без `chatgpt.tokens.use.direct` ожидается identity-only sign-in с выключенным plan usage. Поэтому точная причина DSH 400 остаётся неизвестной и не должна приписываться Free eligibility без серверного evidence.

Paid Plus/Pro route описан OpenAI для OSS, но реальная DSH generation/quota attribution на eligible paid account не проверена. Текущий DSH account context в проектных evidence — Free; paid credentials/account не предоставлены в текущей диагностике. Значит, по Free достигнут документированный blocker, а paid row остаётся unverified.

## Проверенные факты

### Текущий DSH source path

- Pinned upstream: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Effective build: pinned source + ordered 113 patches + transforms `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py` и `dsh-go-russian/scripts/apply-siwc-callback-trace.py`.
- Текущий OAuth scope constant включает identity scopes и plan-use scopes: `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`.
- Current DSH sign-in always requests the full plan scope set. Отдельный явный identity-only sign-in mode в DSH не обнаружен.
- `parseTokenSet()` принимает успешный grant без `refresh_token`, если `offline_access` не выдан; `hasPlanPermission()` требует оба `chatgpt.tokens.use.direct` и `resource.invoke`.
- `access()` отказывает с `siwc_plan_permission_missing`, если plan scope отсутствует. Существующий regression test проверяет: identity сохраняется, inference token не выдаётся.
- Callback code проходит через URLSearchParams; отдельный test подтверждает byte-for-byte сохранение кода с `+`, `/`, `=`, `%`, `&` и точное form serialization нативным Fetch.
- Effective bridge transform использует `describeFailure(error)`; patch 0113 добавляет отдельное отображение `siwc_invalid_grant`. Это улучшает диагностику, но не чинит серверный отказ.

### CI evidence

Последний профильный SIWC tests-only workflow:
- Run #591: `47840275495`
- Commit: `6b864b9665cbf2f6bda89991d82cf5b2129c8e5c`
- Result: SUCCESS.
- Node OAuth/bridge/SIWC tests: 86 total, 85 passed, 0 failed, 1 skipped. Один skip — integration test, которому нужен установленный DSH runtime на runner.
- Набор запускался на обычном CI Node и повторно на runtime Node 24.
- Provider diagnostics: 23 passed.
- Flutter/localization regression: 131 passed.
- APK/runtime packaging steps were skipped; APK не собирался.

Сверка current branch с run #591 показывает, что SIWC-specific patches и два SIWC transform scripts после #591 не менялись. Workflow YAML после этого изменялся для последующих ACP/runtime jobs; отдельного SIWC tests-only run на текущем HEAD ещё нет. Поэтому #591 — подтверждение SIWC source/tests на том коде, но не новый CI run current HEAD.

### Phone evidence

- `telefon-kanal/gotovo/dsh-siwc-token-endpoint-reason-readonly-20261205-1012.json`: HTTP 400, safe shape `string/code=invalid_grant`; no usable server description. В тех же старых логах отдельно встречались network, region и timeout errors — их нельзя объединять с 400.
- `telefon-kanal/gotovo/dsh-siwc-attempt-timeline-readonly-20261205-1040.json`: исторические повторные попытки, но timestamps недоступны в log extraction.
- Callback/state/code accepted and token exchange started были подтверждены в прежних device diagnostics; identity verification/grant save после 400 не подтверждены.
- В просмотренных именах свежих phone results от 2026-12-10 нового SIWC attempt не найдено. Телефон в этой сессии не менялся и новые OAuth attempts не запускались.

## Сверка с актуальными OpenAI SIWC docs (2026-12-10)

1. Quickstart разделяет identity-only и ChatGPT plan usage. Identity-only scopes: `openid profile email`. ChatGPT plan usage требует отдельные Responses scopes; для OSS quickstart eligible plans названы ChatGPT Plus и Pro.
2. Errors and recovery: если token exchange успешен, ID token валиден, но `chatgpt.tokens.use.direct` отсутствует, сохранить identity sign-in и пометить ChatGPT plan usage disabled; не выполнять inference.
3. Sign-in recovery: при `invalid_grant` отбросить authorization code и начать fresh authorization с сохранённым issued client ID. Текущая DSH retry implementation следует этому правилу и создаёт новые state/nonce/verifier; code не повторно используется.
4. Models/inference: inference считается успешным только при terminal `response.completed`, а не по HTTP response start или началу stream.

Official sources:
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference

## Решение для матрицы

- ChatGPT Free: **plan inference — blocked by documented eligibility; identity-only — supported by SIWC spec but separate DSH mode not implemented/tested; observed HTTP 400 remains unclassified.**
- ChatGPT Plus/Pro: **documented candidate route; live DSH inference and quota attribution not tested.**
- No Codex substitution. No API key substitution. No device/account/region/network changes.

## Что осталось открытым

- Не установлена причина HTTP 400 `invalid_grant` на стороне token endpoint. Локальный source/test audit не выявил доказанного client-side protocol mismatch.
- Не проверена paid Plus/Pro генерация; для этого нужен eligible paid ChatGPT account, которого нет в текущем phone evidence.
- Не реализован отдельный DSH identity-only sign-in UX. Это может дать Free account sign-in, но не Free plan inference.
- Не было нового SIWC tests-only CI на current HEAD после workflow YAML changes. Следующий SIWC source change должен запускать только tests-only workflow, без APK packaging.

## Итог по очереди

Для текущего DSH Free account цель «получать ChatGPT model inference из Free plan через SIWC» имеет подтверждённый eligibility blocker. Не следует тратить время на дальнейшие спекулятивные изменения PKCE/callback/token body без нового evidence: тесты этих участков проходят, а официальный контракт не даёт Free plan inference entitlement.

ChatGPT остаётся частично незавершённым по paid Plus/Pro, но текущий Free account путь доведён до ясного документированного результата. По утверждённой очереди следующий provider — Gemini; его исследование вести отдельно от старого Antigravity-only diagnostic route.


## Update 2026-12-10T21:54:52Z — current official eligibility and closeout decision

The current OpenAI Help Center article, updated eight days before this audit,
says anyone can use Sign in with ChatGPT for identity, but ChatGPT plan usage in
participating apps requires an eligible Go, Plus, or Pro plan. The open-source
SIWC Quickstart separately describes eligible Plus and Pro users for plan
usage in open-source clients. Free is not listed as an eligible plan in either
route. Sources:
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- https://developers.openai.com/siwc/quickstart

The SIWC Quickstart explicitly separates identity scopes from Responses API
scopes. The current Errors and Recovery guide says that after a successful
OAuth exchange, if a valid ID token is returned without
\`chatgpt.tokens.use.direct\`, the app must retain identity sign-in but disable
plan inference. It also says a \`subscription_sharing_user_not_eligible\` 403 is
a plan-eligibility/policy result and must not trigger repeated OAuth attempts.
Source:
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery

This establishes a clear blocker for a Free account: identity sign-in may be
available, but ChatGPT-plan inference is not. DSH still lacks a separate
identity-only UI state. The paid route remains unverified because no eligible
Go/Plus/Pro account was available for an end-to-end DSH test.

Keep the R34 \`invalid_grant\` evidence separate from plan eligibility. It is a
token-endpoint HTTP 400 observed before a Responses inference request; it is
not the documented \`subscription_sharing_user_not_eligible\` 403. The old R34
device logs do not include the newer safe grant-type/error diagnostics, so
the exact code-exchange/refresh failure remains unclassified. Do not infer
that Free-plan ineligibility caused that OAuth error.

The last successful SIWC-focused regression run remains #783
(\`48649737819\`): Node 22 87 passed/0 failed/1 skipped, Node 24 24 passed,
provider diagnostics 24 passed, localization 131 passed. It did not build an
APK or validate live ChatGPT inference. Do not create another diagnostics APK
or change the device/account just to collect more logs. Close the current
Free-account ChatGPT plan-use path as blocked; leave paid inference unverified.
Per the approved roadmap, proceed to the already-audited Gemini blocker, then
Qwen Chat.
