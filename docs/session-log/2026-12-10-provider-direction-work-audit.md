# УСТАРЕВШАЯ ОЧЕРЁДНОСТЬ — ЧИТАТЬ ПРИОРИТЕТНОЕ УТОЧНЕНИЕ

Этот файл фиксирует выполненные ранее исследования и выводы на тот момент. Его старый раздел «Следующие задачи» **не является текущим планом**. Последнее прямое решение пользователя записано в `docs/DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md`: матрица → ChatGPT → Gemini → Qwen Chat → Claude → DeepSeek → Account Runtime Gateway. Gemini теперь активно исследуется через account tokens, включая неофициальные/недокументированные технические варианты; Qwen Chat нужно начать исследовать отдельно от Qwen Code; Anthropic Terms не ставятся пользователем как блокер; DeepSeek должен показывать Free модели вместе с paid. Пользователь просит не отвлекать его правовыми/договорными дискуссиями и сосредоточиться на технической реализации.

---

# DSH: фактическая работа по пяти направлениям — восстановленный журнал

Дата восстановления: 2026-12-10. Этот документ фиксирует именно уже выполненные проверки после постановки пяти направлений и отделяет их от запланированной, но ещё не выполненной разработки. Он дополняет, а не заменяет основной checkpoint.

## Ключевое исправление

**Qwen — это Qwen Chat Free, а не Qwen Code.** Углублённый аудит Qwen Code 0.29.8 / Serve ниже действительно проводился, но исследовал другой продукт. Считать его историческим сравнением, а не направлением реализации. Не создавать Qwen Code/Serve адаптер, не использовать его Plus/Pro подписку вместо бесплатного Qwen Chat. Qwen Chat остаётся blocked до официального разрешённого free third-party interface; не обращаться к private endpoints, cookies, browser automation или WebView.

После обозначения scope Gemini, Qwen, Claude, ChatGPT и DeepSeek начались реальные source/doc audits и read-only проверки на телефоне. Это не было просто планированием. Однако универсальный Account Runtime Gateway и четыре новых provider adapters ещё не реализованы. Нельзя называть mock-only Qwen Serve прототип завершённым: он был следующим предлагаемым шагом.

## ChatGPT Free scope refresh (10 Dec 2026)

The current OpenAI SIWC open-source cookbook and Quickstart explicitly name eligible Plus/Pro users for plan-backed inference. The Help Center says anyone can sign in, but does not explicitly grant Free plan usage to OSS tools. Therefore Free identity-only sign-in is possible in principle; Free inference through `chatgpt.tokens.use.direct` is not documented/proven. The DSH code must not infer entitlement from successful identity sign-in and must remain gated on the actual granted scope plus a completed Responses request.

The first authorization-code `invalid_grant` remains unexplained; the public docs do not establish that Free eligibility is the cause of that specific 400. Do not silently downgrade scopes after `invalid_grant`.

Codex is explicitly excluded by the user. Do not build, launch, test, or use Codex CLI/app-server as a substitute for ChatGPT Free; previous use consumed Codex allowance and did not prove general ChatGPT Free allowance.

Primary updated checkpoint: `DSH-SIWC-FREE-ELIGIBILITY-CHECKPOINT-2026-12-07.md`, update commit `6e61323b66a884c6c66033df3c61d6417300eb17`.

Official sources:
- https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites

## Claude Code plan/terms refresh (10 Dec 2026)

Current Anthropic sources resolve two earlier uncertainties:
- Claude Code is not included in the Free plan. Current pricing marks it unavailable on Free and included in paid individual plans (Pro/Max/Ultra); Team/Enterprise access depends on seat. Free Claude Chat is not an API/CLI inference entitlement.
- The official CLI documents `claude -p`, `--input-format stream-json`, `--output-format stream-json`, `claude auth login`, and `claude auth status`. This is a technical candidate for a subprocess bridge.
- Anthropic's Consumer Terms apply to individual Free/Pro/Max/Ultra; Commercial Terms apply to Team/Enterprise and API use. However, the Claude Code Legal and Compliance page specifically requires any product that preinstalls or runs Claude Code inside its product/service to agree to Commercial Terms, preserve the unmodified binary and built-in auth methods, and ensure each user signs in with their own credential.
- Third-party developers may not offer Claude.ai login inside their own app or route Free/Pro/Max/Ultra plan credentials on behalf of users; no DSH-owned OAuth/token proxy.
- Therefore: Claude Free Chat/Free inference is BLOCKED. Paid Claude Code stream-json integration is technically possible only after DSH product-level Commercial Terms prerequisite. Until then keep it outside the DSH model-provider runtime; the existing terminal launcher is not a model adapter.

Official sources:
- https://www.anthropic.com/legal
- https://code.claude.com/docs/en/legal-and-compliance
- https://code.claude.com/docs/en/cli-reference
- https://claude.com/pricing
- https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan

## Хронология и фактические результаты

### 1) ChatGPT / SIWC — исходный source audit (7 декабря, продолжен в multi-provider оценке)

Документы в основном репозитории:
- `DSH-SIWC-OAUTH-DIFFERENTIAL-AUDIT-2026-12-07.md`
- `DSH-SIWC-ROOT-CAUSE-INVESTIGATION-2026-12-07.md`
- `DSH-SIWC-FREE-ELIGIBILITY-CHECKPOINT-2026-12-07.md`

Выполнено:
- Дифференциально проверены OAuth authorize/token endpoints, dynamic client registration/client ID, scopes, resource, loopback redirect URI, PKCE S256, state/nonce/verifier, callback validation и form encoding относительно OpenAI DevKit/discovery.
- Исправления effective transforms: issued client ID сохраняется до token exchange; canonical `agent_name_hint='DSH Go'`; повторная авторизация hints.
- Добавлены regression tests для opaque authorization code с символами `+`, `/`, `=`, `%`, `&`, duplicate callback, concurrent sign-in и Node native Fetch serialization.
- Tests-only CI #588: 85 tests, 84 passed, 0 failed, 1 skipped; 23 provider diagnostics passed; 131 Flutter/localization tests passed.
- CI #591: 85 passed, 0 failed, 1 skipped на Node 22 и Node 24.22.1; 23 diagnostics и 131 localization tests passed. APK/runtime stages были skipped.
- На клиентской стороне причина первого HTTP 400 `invalid_grant` не обнаружена; server-side отказ OpenAI не объяснён, actual Android request bytes не captured.
- Free account может пройти identity-only sign-in, но plan-backed inference в проверенной SIWC документации подтверждён для eligible Plus/Pro; Free inference не доказан.
- Пользователь отдельно сообщил, что прежний Codex путь расходовал Codex allowance и не является нужным ChatGPT путём. Codex запрещено трогать до отдельного разрешения.

Статус: серьёзный source/test audit выполнен; рабочая генерация SIWC на Android не доказана.

### 2) Qwen — углублённый официальный source audit (10 декабря)

Research commit: `b29300c3f62eaf1ce853ff38f0e25c834365ce8d`. Документационные отражения: `1eb15c74fc50c1a50379bb1da91cde3e1c58b8ef`, `158f135dee05d4ebfd59d1f208a0a34fb90c52c6`.

Проверены официальные Qwen Code 0.29.8 материалы и исходники:
- `docs/design/qwen-subscription.md`
- `docs/users/configuration/auth.md`
- `docs/users/qwen-serve.md`
- `packages/cli/src/serve/routes/subscription-auth.ts`
- `packages/core/src/qwen/subscription-oauth-client.ts`
- `packages/cli/src/acp-integration/authMethods.ts`

Выводы:
- Subscription login использует device OAuth на `auth.qwen.ai`, token exchange/refresh, member_type, revoke и официальный subscription inference gateway `api.qwen.ai/compatible-mode/v1`. Это account-based Plus/Pro, не developer API key.
- `qwen serve` предоставляет auth state/start/poll, userinfo/membership, revoke и sessions/prompts/SSE control surface; daemon сам владеет credential и refresh. DSH не требуется извлекать токен.
- ACP authMethods рекламируют только OpenAI API-key auth; чистый ACP child не решает first-run Qwen subscription login. Serve control routes — более подходящая точка интеграции.
- `qwen serve` experimental; tokenless loopback default даёт широкие полномочия daemon. Безопасный прототип должен быть loopback-only, с отдельным случайным bearer, Web Shell выключенным, без remote exposure и с управляемым shutdown.
- Node requirement >=22; DSH Node 24.22.1 совместим.
- Исследование зафиксировало прекращение legacy Free Qwen OAuth 2026-04-15 и наличие Plus/Pro subscription route. Не смешивать бесплатный consumer chat с бесплатным coding OAuth.

Не выполнено: Qwen Chat integration. Qwen Serve mock-only harness для Qwen Code исключён из scope и не является следующим шагом.

### 3) Claude — runtime/terms boundary и phone auth evidence

Проверен существующий DSH patch `0080-add-codex-claude-code-launcher.patch`: он запускает неизменённый Claude Code как terminal launcher, но не предоставляет полноценный DSH model adapter.

Зафиксировано:
- Не строить DSH-owned Claude.ai OAuth/token proxy и не собирать/проксировать consumer session tokens.
- Технический кандидат — официальный неизменённый Claude Code runtime с пользовательской авторизацией; prerequisite для embedding/hosting — Anthropic Commercial Terms.
- В исследовательских заметках есть неразрешённое расхождение по Free eligibility: ранняя часть описывает native OAuth для Free/Pro/Max/Ultra/Team/Enterprise, более поздняя проверка не нашла подтверждения Claude Code Free entitlement в consumer docs и подтверждает paid plans. Free нельзя объявлять поддержанным без повторной проверки актуальных официальных условий.
- Телефонный provider snapshot: 7 browser auth attempts, 7 failures. Генерация не доказана.

Не выполнено: stream-json adapter prototype; legal/commercial hosting prerequisite не закрыт.

### 4) DeepSeek — выполненные read-only phone source audits

Репозиторий `webmany1985-a11y/telefon-kanal`, ветка `main`, каталог `gotovo/`:
- `dsh-deepseek-account-403-source-audit-r2-20261210-062645z.json`, result SHA `20b6e9d4993a849e7ebd8dfb081951ff1a88a96f`, completed 06:28:05Z.
- `dsh-deepseek-origin-and-403-handler-r3-20261210-0630z.json`, result SHA `1efafbcc3851e74325e871818f10a5a44e611dd6`, completed 06:32:23Z.
- `dsh-deepseek-403-source-and-antigravity-usage-r3-20261210-062330z.json`, `itog=ok`.
- `dsh-dshlog-http-error-context-r2-20261210.json`, `itog=ok`.
- `dsh-post-r707-403-endpoint-20261210t121647z.json`, `itog=ok`.

Выполнено:
- Прочитаны README установленного DeepSeek account platform module, account controller type definitions и runtime file inventory.
- README описывает profile/balance как запросы с сохранённым `x-dsh-auth-token` к `/auth-api/v0/users/current` и `/api/v0/users/get_user_summary` на `platformOrigin`; inference/file auth имеет отдельный `inferenceOrigin`. Credential issuer должен совпадать с platformOrigin.
- В диагностическом dsh.log обнаружено 122 HTTP 403, ошибочно классифицированных как `errorCode: network`; model catalog при этом мог успешно загрузить 2 модели.
- Source audit не локализовал точную catch branch, которая превращает HTTP 403 в network error. Это остаётся открытой задачей, не готовым исправлением.
- Исследование Harness указывает на prepaid DeepSeek Open Platform balance для default model service; это не consumer Free Chat allowance.

Не выполнено: реальная генерация; доказательство consumer Free quota; точечное исправление error classification.

### 5) Gemini / Antigravity — ACP compliance audit, OAuth experiment и phone probes

Документы:
- `DSH-ANTIGRAVITY-ACP-TERMS-AUDIT-2026-12-10.md`
- `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md`
- `DSH-GEMINI-API-OPENAI-COMPAT-INTEGRATION-2026-12-10.md` — отдельный API-key/billing путь, не решение AI Plus subscription.

ACP audit:
- DSH adapter `dsh-antigravity-acp@0.3.7` запускает неизменённый Google Antigravity CLI 1.5.27 через ACP JSON-RPC; Google OAuth остаётся внутри CLI.
- DSH tools отдаются через loopback MCP с ephemeral 256-bit bearer; native tools выключены в DSH custom-agent profiles.
- CI ACP validation #78 / run `48342104530` passed syntax, OAuth URL handoff, official CLI ACP initialize/browser-launch smoke и source checks. Реального Google account login, model generation, region test и APK в этом run не было.

Отдельный direct-token experiment:
- Реально добавлялись защищённый token reader, in-memory refresh, `AntigravityOAuthAdapter`, provider registration, model catalog и stream generation smoke.
- Phone probes подтвердили только наличие credential store (587 bytes; access/refresh/expiry fields), HTTP 200 для loadCodeAssist/model catalog и наличие Hydrogen в model IDs. currentTier/paidTier keys были, но значения не получены. Prompt generation не запускалась.
- Этот путь использовал Antigravity credential и Antigravity backend; независимую AI Plus quota attribution не доказывал и пересекал terms boundary.
- Commit `e83a579cac03bae8e11528f430d2e843fa8ba512` удалил adapter registration/import/probe/runtime packaging из production. Не восстанавливать raw token proxy.

Phone probe IDs:
- `dsh-gemini-oauth-store-metadata-20261210-1349`
- `dsh-gemini-oauth-store-shell-audit-20261210-1354`
- `dsh-gemini-oauth-store-structure-20261210-1358`
- `dsh-gemini-oauth-token-expiry-transport-20261210-1403`
- `dsh-gemini-oauth-direct-loadcodeassist-probe-20261210-1410`
- `dsh-gemini-oauth-model-tier-probe-20261210-1413`
- `dsh-gemini-oauth-catalog-keys-probe-20261210-1419`

Ни один из этих probes не запускал prompt generation.

### 6) R34 phone diagnostics и CI — отдельно от реализации провайдеров

Установленный телефонный пакет:
- `io.github.ccch1mneyyy.dsh_app.test`
- versionCode `12101931`
- runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-58487ab654a0`
- ACP 0.3.8, Antigravity CLI 1.5.27, DSH Go bridge 0.4.0.

Diagnostic ZIP `dsh-go-diagnostics-20261210-151231.zip`: integrity PASS. settings.json намеренно не читался. Gemini OAuth auth succeeds, затем 429 Individual quota reached; отдельно FetchConfig 403 location not eligible / BY. В свежих ACP logs tools/list=0, tools/call=0, unknown component=0, failed to construct executor=0.

CI:
- #749 / run `48572092569`: SUCCESS; ARM64 runtime, ACP provider, Android browser handoff, official CLI ACP initialize и real DSH auth-bridge smoke. Не реальная generation.
- #750 / run `48573797770`: SUCCESS; UI Gemini · Antigravity и пояснение entitlement.
- #751 / run `48575413702`: SUCCESS; уточнены quota baseline и region gate.
- #752 / run `48577268658`: SUCCESS; diagnostic APK versionCode `12102319`, SHA-256 `1547b7de4d5ba4cb612edc1c0327beeb5361db845fe6ceaeb2e2dc1a570106ad`, runtime hash `eb9a27d3400e`. Установка не подтверждена.

## Текущее разграничение: сделано vs не сделано

СДЕЛАНО: исходный аудит существующих пяти путей; SIWC OAuth source/test investigation; historical out-of-scope Qwen Code 0.29.8/Qwen Serve source audit; Claude launcher/terms boundary review; DeepSeek account 403 phone source audits; Gemini ACP terms/source audit и direct OAuth negative experiment; серия read-only телефонных probes; R34 диагностика; CI #749–#752.

НЕ СДЕЛАНО: универсальный Account Runtime Gateway; Qwen Chat remains blocked; no Qwen Code/Serve prototype; Claude stream-json adapter; DeepSeek 403 classification fix; полноценный SIWC Android end-to-end inference; реальные generation+streaming+cancel+quota attribution по всем пяти семействам; общий provider×plan acceptance matrix с подтверждёнными generation evidence; установка APK #752.

## Следующие задачи — не считать выполненными

1. Создать provider × plan matrix (Free и каждый paid tier), отдельно фиксируя auth, inference entitlement, quota/reset, supported runtime, refresh/revoke и evidence level.
2. ChatGPT SIWC: продолжить source-level differential audit и выяснить server-side invalid_grant/callback failure. Codex не запускать.
3. Qwen Chat: keep blocked; monitor only for an official permitted Free-account third-party interface. Do not implement Qwen Code/Serve as a substitute.
4. Claude: проверить актуальный Free eligibility и закрыть Commercial Terms prerequisite; только потом прототипировать официальный unmodified Claude Code stream-json bridge.
5. DeepSeek: найти точную HTTP 403 → errorCode network catch branch, покрыть тестом и отделить consumer Chat от prepaid Open Platform route.
6. Gemini: оставаться на официальном Antigravity ACP runtime; не обходить BY eligibility и не возвращать raw token proxy.
7. Перед любым изменением сверять HEAD, CI, phone queue/results. Не менять телефонные region/timezone/VPN/network settings; не устанавливать APK без отдельного согласия; не выводить secrets/tokens/cookies.

## Связанные документы и первичные evidence locations

Основной repo `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`:
- `DSH-ACCOUNT-PLAN-UNIVERSAL-ADAPTER-RESEARCH-2026-12-10.md`
- `DSH-ANTIGRAVITY-ACP-TERMS-AUDIT-2026-12-10.md`
- `DSH-GEMINI-API-OPENAI-COMPAT-INTEGRATION-2026-12-10.md`
- три `DSH-SIWC-...-2026-12-07.md` документа
- `docs/session-log/2026-12-10-1721Z-context-recovery-and-r34-audit.md`
- `docs/session-log/2026-12-10-post-message-work-recovery.md`

Телефонный repo `webmany1985-a11y/telefon-kanal`, branch `main`, каталог `gotovo/`: JSON result files перечислены выше. Эти файлы — первичные записи read-only проверок, а не сводочные пересказы.


## Correction recorded after full 10 December Gemini handoff review

The controlling Gemini goal is Google AI Plus/account-plan inference inside DSH **without Antigravity entitlement, Antigravity quota, or Antigravity-only regional restrictions**. The official Antigravity ACP route is diagnostic history only, not the target implementation. The controlling handoff `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md` and commits `a3255f557bd3b2b4a89835ff02911de2c08c44f9` / `b52eaa68367400f8d96865d06c67143d5dc9ab2d` establish this direction. Phone evidence on 10 Dec separately shows Antigravity location HTTP 403 / detected BY and inference HTTP 429 / Individual quota reached; the discovered OAuth store and model catalog were Antigravity-specific and did not prove AI Plus entitlement. The Google AI Ultra partner pilot excluded AI Plus/Pro and DSH. No approved non-Antigravity AI Plus inference route was identified, so Gemini is BLOCKED. Do not continue Antigravity ACP/MCP as the selected Gemini provider, restore the raw token proxy, reuse another partner's OAuth client, or substitute API-key/Vertex billing. Preserve all prior ACP source/tests/CI/phone evidence as historical diagnostics only. Full evidence and exact task IDs: `docs/session-log/2026-12-10-gemini-antigravity-exclusion-correction.md`. This correction supersedes contradictory later planning text in this document.
