# DSH — восстановление работы после исходного handoff

Дата фиксации: 2026-12-10T17:37:07.267Z.
Основной репозиторий: `webmany1985-a11y/qwen`, ветка `dsh-go-russian-integration`.
HEAD до этой записи: `ddfab19a4f9327a8c4e16372b0982c28690e2222`.
Телефонный канал: `webmany1985-a11y/telefon-kanal`, ветка `main`.

## Зачем эта запись

Исходный загруженный файл `DSH-FULL-PROJECT-MEMORY-2026-12-09 (1).md` заканчивается событиями 9 декабря. Восстановлены последующие действия 10 декабря по актуальному GitHub branch history, DSH-SESSION-LEDGER, project context, provider research, GitHub Actions и результатам `telefon-kanal/gotovo`. Это дополнение к полной исторической памяти, а не замена старой истории.

## 1. Восстановленная последовательность работ 10 декабря

- R34 уже был на телефоне до сборки диагностического APK #752. Телефонные fingerprints: сначала versionCode `12101633`, runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-5a44879037c5`; позднее установленный пакет обновлён до versionCode `12101931`, runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-58487ab654a0`. Package: `io.github.ccch1mneyyy.dsh_app.test`.
- Устройство: Android 13 / SDK 33, ARM64, Redmi/Xiaomi 220333QNY, примерно 3.64 GB RAM. Runtime TAWC запущен, DSH bridge/accessibility подключены.
- R34 device health и ACP логи показали успешную Google/Antigravity OAuth authentication, но prompt завершался HTTP 429 `ResourceExhausted / Individual quota reached`. Отдельные FetchConfig запросы возвращали HTTP 403 `PERMISSION_DENIED`, `Detected location: BY`. Это два разных server-side отказа: квота и географическая eligibility.
- В проверенных свежих ACP logs после R34: `unknown component=0`, `failed to construct executor=0`, но также `tools/list=0`, `tools/call=0`. Старый R33 registry error в этих логах не повторился; реальный DSH MCP tool round-trip не доказан.
- Ошибка R34 ACP auth correlation из-за `printf: Argument list too long` не является доказательством; использованы более узкие исправленные log/ZIP reads. Отдельная crash/LMK проверка не подтвердила содержательный crash dump; найденный crash file был нулевого размера.
- Диагностический ZIP `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261210-151231.zip`, создан 2026-12-10 15:12 +03, размер 24,704 bytes. `unzip -t` PASS; 5 entries: summary.json, providers.json, settings.json, app-evidence.json, engine.log. settings.json намеренно не читался.
- В ZIP provider markers: Gemini Antigravity OAuth/auth success и quota_exhausted; ChatGPT SIWC многочисленные browser/callback/token-exchange failures, включая region/network/timeout; Claude browser auth attempts завершались failure; Qwen matching events отсутствовали. Отсутствие Qwen events не доказывает отсутствие поддержки.
- DSH engine в ZIP содержит повторяющиеся HTTP 403 для DeepSeek `/auth-api/v0/users/current`, которые классифицируются как `errorCode: network`; параллельно model listing загружает 2 модели. Это отдельная проблема DeepSeek account profile, не причина Gemini 429/403.

## 2. Gemini OAuth experiment — сделан и отклонён для production

В source history реально добавлялся экспериментальный `antigravity-oauth-token-store.mjs` / `antigravity-oauth-adapter.mjs`, тесты, provider registration и smoke. Он читал credential store официального Antigravity CLI, обновлял credential и вызывал Antigravity `loadCodeAssist` / model catalog / `streamGenerateContent` с `ideType: ANTIGRAVITY`.

Read-only phone probes подтвердили наличие локального Antigravity token-store (значения секретов не извлекались), HTTP 200 для loadCodeAssist/model catalog и наличие Gemini Hydrogen. Но tier values не были получены, реальная генерация не запускалась, а AI Plus quota attribution вне Antigravity не доказана. Это не независимый Google AI Plus backend.

Commit `e83a579cac03bae8e11528f430d2e843fa8ba512` удалил token-store/adapter import, provider registration, probe, runtime staging и связанные runtime hashes из production patcher. Исторические source/test файлы сохранены. Не возвращать raw Antigravity token proxy и не вызывать закрытые backend endpoints в обход официального runtime.

Корректное актуальное прочтение Google docs: Free и Google AI Plus имеют baseline weekly quota Antigravity, включая Gemini 4 Hydrogen, когда аккаунт и локация eligible. В данном телефонном случае backend сообщил BY и `location not eligible`; отдельно зафиксирован 429 quota exhaustion. Live tier `currentTier/paidTier` фактически не прочитан. Google AI Ultra third-party pilot — только Ultra/allowlisted apps; AI Plus и DSH не включены. AI Studio plan linking не переносит AI Plus quota в внешний Gemini API.

## 3. CI и APK

- Workflow #749 / run `48572092569`, commit `e83a579cac03bae8e11528f430d2e843fa8ba512`: SUCCESS. ARM64 runtime, packaged ACP provider, Android browser handoff, official Antigravity CLI ACP initialize и реальный DSH auth-bridge smoke прошли. Это runtime-only run, APK не собирался.
- Workflow #750 / run `48573797770`, commit `b7d9ef0edeba60ad6f35ba400d352722ccb838d8`: SUCCESS; UI явно называет маршрут `Gemini · Antigravity` и предупреждает, что Google OAuth не подтверждает AI Plus entitlement.
- Workflow #751 / run `48575413702`, commit `1b0a4e90bdbc17662d7a0117d9c2b1965242b10a`: SUCCESS; уточнены Antigravity baseline weekly quota и региональный gate.
- Workflow #752 / run `48577268658`, source commit `bb569bc40beee85db9452316ff01cd89fc115f17`: SUCCESS, diagnostic ARM64 APK собран. versionCode `12102319`; SHA-256 `1547b7de4d5ba4cb612edc1c0327beeb5361db845fe6ceaeb2e2dc1a570106ad`; runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-eb9a27d3400e`; rootfs SHA-256 `3dc399182b0e1a4852e406f848abda039ec0741856dbebef43cc5095c990faed`; artifact ID `16423626922`; ZIP digest `fc9469ba1ba8c637ce0cbaf89243691781048af95dfd0219c5e993fa8c80b0d9`.
- #752 — GitHub Actions artifact, не подтверждённая установка. Он отличается от установленного на телефоне versionCode `12101931` и runtime hash `58487ab654a0`. Не смешивать эти два пакета и не устанавливать #752 без отдельного разрешения.
- Source/CI success не подтверждает реальную генерацию Gemini, полноценный ChatGPT/Claude/Qwen/DeepSeek chat или DSH MCP tool call.

## 4. Исследование account-plan runtime по пяти семействам

Пользователь восстановил обязательный исходный scope: Gemini, Qwen, Claude, ChatGPT и DeepSeek; проверять Free и платные планы отдельно. Не использовать developer API keys / Cloud billing как основной маршрут. DSH API — только унифицированный интерфейс над provider-native account runtime. Для каждого плана раздельно доказывать login, inference entitlement, quota/reset, supported runtime, refresh/revoke, real generation, streaming/cancel и quota attribution. Успешный OAuth или список моделей не означает entitlement.

- **Qwen:** исследован официальный Qwen Code 0.29.8 и `qwen serve`. Serve exposes subscription device OAuth, safe flow polling, membership projection, revoke, sessions/prompts/SSE; daemon owns token refresh. Subscription inference uses Qwen's own account bearer on its official subscription gateway, not developer API key. Current route requires Plus/Pro; legacy Free Qwen OAuth discontinued 2026-04-15, free consumer-chat third-party inference not established. Serve is experimental; default listener tokenless and privileged. Any prototype must be mock-only first, loopback-only, strict random bearer, Web Shell disabled, no remote exposure and managed shutdown. Node >=22, so runtime Node 24.22.1 meets declared engine.
- **ChatGPT:** existing DSH `openai-siwc` implements dynamic client registration/PKCE and the `chatgpt.tokens.use.direct` scope/Responses plan route, but phone evidence shows callback/token exchange/region/network/timeout failures; no successful plan-backed generation. User clarified previous shared Codex path consumed Codex allowance and is not the desired ChatGPT route. Do not touch Codex or treat it as SIWC. Free-plan SIWC inference entitlement is not established; eligible paid plan route still needs working end-to-end verification.
- **Claude:** current DSH Anthropic pi-ai OAuth route is not an approved substitute for Claude Code subscription access. Do not build DSH-owned Claude.ai OAuth/token proxy. The safe technical candidate is only an unmodified official Claude Code runtime with user-owned login, subject to Anthropic Commercial Terms for embedding/hosting. Free-plan Claude Code eligibility is not established by the current official docs reviewed; paid Pro/Max/Ultra/Team/Enterprise are documented. Existing DSH launcher is terminal-only, not an integrated model provider.
- **DeepSeek:** first-party Harness account auth exists and uses `x-dsh-auth-token`, but default model services require prepaid DeepSeek Open Platform balance. This is not the free consumer DeepSeek Chat allowance. Phone profile endpoint `/auth-api/v0/users/current` returned HTTP 403, mislabeled as network; model catalog could still load two models. No successful generation or consumer Free account inference was proven. Do not reverse-engineer web cookies/private endpoints.
- **Gemini:** official Antigravity CLI/ACP is the supported account-runtime route found for Free/AI Plus baseline quota where country-eligible. Device OAuth succeeds, but current BY gate and 429 exhaustion prevent generation. No supported non-Antigravity route for AI Plus quota was found. Do not proxy Antigravity OAuth tokens or substitute Gemini Developer API key as if it were subscription access.

Detailed primary references and implementation analysis live in `DSH-ACCOUNT-PLAN-UNIVERSAL-ADAPTER-RESEARCH-2026-12-10.md`.

## 5. GitHub history and exact current position

Current branch HEAD before this recovery record: `ddfab19a4f9327a8c4e16372b0982c28690e2222` (2026-12-10T17:30:55Z). The latest three commits restore mandatory five-provider Free+paid scope in checkpoint, ledger and project context:
- `63854b8da2e6adcfc4f072dd8fef7d5374ffd95b`
- `cfcdc07851af28d6e6f7c9a854fc69e3abecce71`
- `ddfab19a4f9327a8c4e16372b0982c28690e2222`

Earlier 10 Dec work includes Qwen deep audit and provider research commits `b29300c3f62eaf1ce853ff38f0e25c834365ce8d`, `edf1ec48e08b74694817ec76a0de2e10face507f`, and the account-plan baseline `88afce721e972557795d1812c035841d5d757cee`; the R34 diagnostic APK build commit is `bb569bc40beee85db9452316ff01cd89fc115f17`.

Phone channel latest observed commit in this recovery: `f901eb196f697afa88310d00484cfa032e39b731` (2026-12-10T14:22:05Z), containing the final Gemini OAuth catalog-key probe response. A pending queue file `ochered/20261210T062230Z-dsh-post-region-auth-quota-followup-20261210-0628z.json` has no matching `gotovo` result in the current tree; do not claim it executed. A separate `dsh-final-apk-preinstall-readonly-20261210t115732z` task returned `prosrocheno`, not executed.

## 6. Следующие действия — без повторения уже сделанного

1. Сверить exact current branch HEAD, CI, releases/artifacts and phone-channel state before source edits.
2. Build the mandatory per-provider × Free/paid matrix with explicit evidence level; do not conflate login, inference, quota, refresh and supported runtime.
3. Continue source-level differential audit of ChatGPT SIWC only (not Codex); explain callback/token exchange failures separately from region/network.
4. Prototype Qwen Serve in mock-only CI with safe lifecycle/auth/session/SSE/cancel/shutdown. No live login or quota use in CI.
5. For Claude, resolve Commercial Terms/hosting prerequisite before any integrated runtime work; no custom Claude.ai OAuth.
6. Keep Gemini as official Antigravity runtime; no raw token proxy, no region/VPN/timezone/network changes. Real generation and tool round-trip remain unproven.
7. DeepSeek: keep account route clearly labelled prepaid Open Platform; separately classify HTTP 403 and correct the error taxonomy without inventing consumer Free entitlement.
8. No APK rebuild for hypotheses; no APK install or phone state changes without explicit approval.

## 7. Safety and operating rules preserved

No change to phone region, timezone, VPN, network or account settings. No APK installation without explicit approval. Read-only phone diagnostics only unless the user separately authorizes a change. Never read or expose secrets, tokens, cookies, settings.json or OAuth credentials. Do not mark a provider functional without real generation; do not mark DSH tools functional without an actual tool call. Codex remains out of scope unless the user explicitly changes that instruction.


## Correction recorded after full 10 December Gemini handoff review

The controlling Gemini goal is Google AI Plus/account-plan inference inside DSH **without Antigravity entitlement, Antigravity quota, or Antigravity-only regional restrictions**. The official Antigravity ACP route is diagnostic history only, not the target implementation. The controlling handoff `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md` and commits `a3255f557bd3b2b4a89835ff02911de2c08c44f9` / `b52eaa68367400f8d96865d06c67143d5dc9ab2d` establish this direction. Phone evidence on 10 Dec separately shows Antigravity location HTTP 403 / detected BY and inference HTTP 429 / Individual quota reached; the discovered OAuth store and model catalog were Antigravity-specific and did not prove AI Plus entitlement. The Google AI Ultra partner pilot excluded AI Plus/Pro and DSH. No approved non-Antigravity AI Plus inference route was identified, so Gemini is BLOCKED. Do not continue Antigravity ACP/MCP as the selected Gemini provider, restore the raw token proxy, reuse another partner's OAuth client, or substitute API-key/Vertex billing. Preserve all prior ACP source/tests/CI/phone evidence as historical diagnostics only. Full evidence and exact task IDs: `docs/session-log/2026-12-10-gemini-antigravity-exclusion-correction.md`. This correction supersedes contradictory later planning text in this document.
