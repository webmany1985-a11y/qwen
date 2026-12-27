> **НАПРАВЛЕНИЕ ЗАКРЫТО 2026-12-27.** Consumer-маршрут «настоящий ChatGPT Free через официальное Android-приложение» непроходим: сервер требует first-party device integrity (`app_attest_challenge` / Play Integrity), а OAuth-callback привязан к пакету и подписи OpenAI. Переупаковка/подмена официального приложения не рассматривается (ломает подпись и аттестацию, нарушает права и ToS). Итог и что делать дальше: [docs/DSH-CHATGPT-FINAL-CLOSEOUT-2026-12-27.md](docs/DSH-CHATGPT-FINAL-CLOSEOUT-2026-12-27.md). Рабочий путь OpenAI в DSH — официальные режимы Codex (доступен Free и платным планам) и Sign in with ChatGPT (при выданном plan permission); см. матрицу в `CLAUDE.md` от 02.12.2026. Ниже — историческая постановка задачи от 16.12, сохранена как архив; новые сессии не должны её повторять.

> **CANONICAL CHATGPT INTEGRATION DECISION — READ FIRST.** The owner-approved primary and fallback routes, exclusions and recovery order are defined in [docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md](docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md). Read it before this task. It supersedes historical SIWC/Anonymous/browser-auth plans. DSH remains a universal multi-provider workspace; see [the canonical multi-model product decision](docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md).

## Current owner-approved ChatGPT routes (2026-12-16)

1. **Primary — official-app architecture research and reuse:** finish read-only APK/DEX/auth/session/network analysis; map verified mechanisms to DSH; implement genuine ChatGPT account use in the ordinary DSH chat through an independent ChatGPT adapter. Verify account/plan, models, real consumer inference, streaming, cancellation, continuity, credential lifecycle and quota.
2. **Reserved fallback — client/protocol compatibility investigation:** only if the primary path is concretely incomplete, inspect official request metadata, protocol details, client identity and any app/integrity checks. Establish what is informational versus cryptographically bound and whether a legitimate enrollment/authorization path exists. Do not assume package name/User-Agent spoofing is sufficient; do not forge signatures or attestation or bypass security/entitlement challenges. Keep this as a fallback investigation, not the default.
3. **Not active routes:** SIWC/DCR/browser OAuth, Anonymous/guest/WebView, Codex, API-key billing, generic cookie/session transfer and other-provider fallback. Their old logs remain historical evidence only. Do not restart them because an old file appears first in search.

The goal remains a genuine ChatGPT consumer account and its actual entitlement/quota in DSH's normal chat. DSH is not becoming a ChatGPT-only clone: one DSH-owned conversation must continue to support provider/model/account switching and the complete multi-provider architecture.

---

## Current implementation status — 2026-12-22

**Рабочая область:** только репозитории владельца `webmany1985-a11y`; основная ветка изменений — `webmany1985-a11y/qwen:dsh-go-russian-integration`, телефонный аудит — `webmany1985-a11y/telefon-kanal`. Не писать в `ccch1mneyyy/dsh-Go`. SIWC/DCR, Anonymous, WebView и Codex исключены.

**Уже реализовано в qwen research branch:**
- Per-account encrypted grant vault: отдельный SHA-256-derived filename и AndroidKeyStore AES-GCM key alias на каждый account ID; account ID входит в AAD и сверяется с grant. LOAD/SAVE/CLEAR account-scoped; потерянный SAVE acknowledgement — один read-back, без replay.
- Consumer transport: public Valdi-confirmed model catalog, current-node conversation lookup, requirements-token gate, raw usage endpoint and account headers.
- Text-only conversation POST body and SSE decoder: delta patch operations, assistant text accumulation, terminal events, resume token and `stream_handoff` continuation through `/backend-api/f/conversation/resume` with `x-conduit-token`; maximum three handoffs. Attachments, reasoning/tool/DIL and remote cancellation are not implemented.
- Strict usage-window DTO decoder: nullable `usedPercent`, required `limitWindowSeconds` and `resetAfterSeconds`; no plan/Free-limit inference.
- Consumer mock CI Run #33 `50825448362`: **50 passed, 0 failed**.

**Ordered patch chain:** 136 active patches. Patches 0134–0135 add source-confirmed DEVICE_KEY response and OAuth token request DTO builders with fail-closed tests; patch 0136 repairs the official UI test fixture's missing live read-list connection override. Run #1664 (`51014341781`) completed SUCCESS: all 135 patches applied; token request DTO tests passed on Node 22 and Node 24 (combined 134 tests, 133 passed, 0 failed, 1 skipped). Run #1667 (`51018094693`) failed at patch application because the first fixture patch targeted the wrong file; corrected patch 0136 targets `subscriptions_test.dart` and was confirmed by green full UI suites in Runs #1668 and #1669. Earlier Run #1658 (`51009170396`) completed SUCCESS: all 134 patches applied; Android Kotlin compile, DPoP/device-key self-check, Node 22/24 OAuth regressions, subscription API, browser retention, secret-prompt UI, diagnostics, localization, provider switching, capability contract and real DSH AuthBridge smoke passed. Patch 0136 corrected the live read-list connection fixture; the full subscription UI suite passed in Runs #1668 and #1669, so those six historical fixture failures are resolved. `[siwc-tests]` skipped runtime/APK build, APK hash, upload and release. Run #1650 (`50917200248`, source SHA `16e6f52dbd941cd458f5b48422ebeb7e2ba2495d`) applied all 133 patches and completed SUCCESS: Android Kotlin source compilation, ChatGPT DPoP self-check, Node 22 OAuth/SIWC tests (122 tests, 121 passed, 0 failed, 1 skipped), Node 24 runtime regression, subscription API, provider diagnostics, localization, same-session provider switching and real DSH AuthBridge smoke. The full legacy subscription UI diagnostic still reports 36 passed / 6 stale SIWC/official-OpenAI fixture failures; this step is continue-on-error, not a clean UI suite. The smoke log's `OpenAI channel initialization failed` is emitted by the legacy SIWC registration catch, not by the new Consumer adapter. Run #1650 was intentionally test-only via `[siwc-tests]`: ARM64 runtime/APK packaging, APK hash and upload/release were skipped. No APK was built.

**APK research:** Verified public APK evidence artifacts #14 (`17038290516`), #22 (`17042277095`) and #23 (`17046997135`) all match the same base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Run #22 recovered and hash-verified generated OAuth request serializers: `qn8` (authorization-code), `xvz0` (refresh), `yhc1` (revoke). Run #23 completed SUCCESS; artifact ZIP SHA-256 `e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8`, callgraph exit 0. It emitted `gcp0`, `rg8`, `rcp0`, `jnb0`, `np` and usage DTO/serializer sources. `gcp0` confirms `api/first_party_authorize/next`; `rg8` confirms a multi-step native flow including email/phone verification, password, workspace, MFA, passkey, social and external-URL states. `jnb0` and `np` are coroutine machinery, not the missing request DTO. Root usage serializer `qoe1` confirms the eight optional top-level usage fields; nested rate-window `zme1` schema remains unresolved. Runs #40/#45/#46 source-confirm the DEVICE_KEY challenge flow and exact response DTO; `wh8` persists a UUIDv4 signing-key handle in the account credential (`yt91.r`); `bi8` and `p68` use the same `py2` key for DPoP, and `gaz` uses it for DEVICE_KEY. DSH shared per-account key scope is aligned; only rotation/replacement semantics remain. Runs #56–#59 targeted evidence retries failed before runner allocation (runner_id=0, zero steps/no artifacts); pause further retries until the evidence repository's Actions runner is available. The recovered public-perdex source already closes DEVICE_KEY/DPoP key sharing and official callback construction. Runs #40/#45/#46 also recovered the DEVICE_KEY challenge envelope and response contract: `eaz` type/purpose/data, `daz` signed challenge fields, `axk0` response `{publicKey, challenge, deviceSignature}`; `oy2.c` signs canonical 32-byte Base64URL nonce with P-256/SHA256withECDSA and JOSE raw signature. DSH patch 0134 now builds that response DTO from the native proof.

**Still missing:** production Consumer provider registration and auth/session coordinator; remaining first-party step DTO/body transitions (OTP/MFA/passkey/workspace and exact `xwk0`/token-response serializers); DPoP proof wiring into code exchange/refresh/workspace flow; legitimate DSH callback/identity acceptance; ID-token trust/signature boundary; nested usage-window schema/UI mapping; signing-key rotation/credential replacement semantics; attachments, reasoning/tool/DIL events, complete cancellation and real account/server acceptance. Official Android callback is package/signing-certificate bound and cannot be reused by DSH. No live OpenAI login/inference request has been sent; no APK built/installed; no phone/account/settings changes.

---

# DSH — АКТИВНАЯ ЗАДАЧА: ОФИЦИАЛЬНЫЙ CHATGPT ANDROID → FREE-АККАУНТ В ОБЫЧНОМ ЧАТЕ

**Главная точка восстановления.** В новом чате открыть этот файл первым, затем DSH-PROJECT-CONTEXT.md, DSH-SESSION-LEDGER.md и последний APK audit checkpoint. Не начинать со старых SIWC/Anonymous handoff и не просить владельца повторять задачу.

## Приоритет владельца от 2026-12-16
Сначала завершить извлечение и исследование установленного официального ChatGPT Android APK: Manifest, все DEX, компоненты авторизации, точные client IDs, взаимодействие с сервером и жизненный цикл сессии. Затем сопоставить доказанные механизмы с исходниками DSH и реализовать работу с настоящим ChatGPT Free-аккаунтом в обычном чате DSH.

Это единственная активная provider-задача. Не переходить к Gemini/Qwen/Claude/DeepSeek или Account Runtime Gateway до ясного результата либо доказанного технического блокера ChatGPT.

## Цель и критерии
DSH должен использовать настоящий ChatGPT Free account и его реальное consumer entitlement/quota в обычном чате. Не подменять это Codex/Codex quota, OpenAI API billing, анонимной гостевой генерацией или другим provider. Подтвердить login, account/plan identity, модели, реальный prompt, streaming, cancellation, conversation continuity, refresh/expiry/logout и quota attribution.

Исследовать официальный Android-клиент как источник технических фактов. Не считать package name/User-Agent достаточной app identity. Не подделывать подпись/Play Integrity/attestation и не обходить CAPTCHA, Turnstile, Sentinel, PoW, login или entitlement gates. Если сервер требует app identity/attestation, доказать точное требование и проверить официальный enrollment/authorization путь. Не менять телефон, приложение, настройки, сеть, регион, время или аккаунт без прямого указания владельца.

## Уже подтверждённые APK факты — актуальная сводка 2026-12-16

### Public ChatGPT package — now the audit target

- Public acquisition run `49888299556` succeeded; artifact `17041219962` SHA-256 `080fc1e38cd3f5a3a3e4d2310940d3df25252d9330f21d12b9ffdd9f2bd69332`.
- Embedded XAPK SHA-256 verified as `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`. All 20/20 split APK signatures verify and match signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea` / SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`. Package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, 11 DEX.
- Extracted public XAPK base APK SHA-256: `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`.

### Public DEX identity verified — earlier source audit applies

- Earlier runs #14/#15/#21 analyzed a different base APK SHA-256: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It reports the same package/version/versionCode and signer, but its base bytes differ from the newly verified public XAPK base (`a1d022...`).
- Corrected DEX comparison run `49889565637` / job `153746760353` completed SUCCESS; artifact `17043790330` SHA-256 `0322825b827d0b13f134bc771cd6fe560150b41b918becdfda939856bf27afc0`. All 11 old/public DEX hashes match: 11 identical, 0 different, 0 missing. This closes the source-identity gate; prior OAuth/client, DPoP, quota, first-party and integrity findings apply to the verified public release.
- First comparison run `49889456961` failed because the workflow searched for an outer ZIP after `download-artifact` had already extracted it; the corrected workflow searches for the XAPK directly and passed. The failed run did not compare DEX and is excluded.
- Earlier source results now apply to the public DEX: run #15 emitted 89,554 Java source outputs; 9/11 DEX had JADX exit 3 with 2,536 errors, 2/11 exited 0; 6,247 indexed priority source hashes matched. Run #21 exported 17 targeted classes and a successful callgraph. This remains broad but partial decompilation, not a clean all-class decompile.

### Confirmed public-release static findings

- Public Android OAuth client ID source-confirmed in the DEX shared by the public release: `app_xwBKzt04752TTSfXnki17hmB`; callback template `{packageName}://auth.openai.com/android/{packageName}/callback`, resolving to `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`. Client ID is public, not a secret.
- Authorize builder: code + PKCE S256, random state/nonce/verifier, audience `https://api.openai.com/v1`, configured scopes, app version/locale/device ID; app-specific mode conditionally adds issuer/login hints and `app_hash` derived from package + signing-certificate data.
- Token serializers: authorization-code `qn8` = clientId/code/codeVerifier/redirectUri + optional authSessionLoggingId; refresh `xvz0` = clientId/refreshToken; revoke `yhc1` = clientId/token.
- DPoP: EC P-256 keypair in AndroidKeyStore; protected header `typ=dpop+jwt`, `alg=ES256`, public JWK; payload callsite fields map to method, normalized URL, epoch iat, random JTI and optional ath. `jan1.n` signs with SHA256withECDSA and converts DER to JOSE raw R||S; `iy2` is the signing coroutine, `gy2` a clock/time helper, `jy2` orchestrates. `k68` attaches DPoP header. Refresh path reads HTTP Date and applies bounded clock-offset correction (>30s server-ahead or >300s local-ahead) for classified errors. Separate 32-byte Base64URL lookup-key nonce; not standard HTTP DPoP-Nonce.
- Native first-party onboarding: `/api/first_party_authorize/next` with login/signup/MFA/passkey/workspace stages. `jnb0` is a synthetic coroutine lambda, not the request DTO; its onboarding branch calls `gcp0` with `rg8`, `gg8` and `oy2`, then constructs `np`/`dw` request work. DEVICE_KEY envelope and response body are now mapped (`eaz` → `daz` → `axk0`); other step DTO/body mappings remain pending. `ki8` lists Email/Google/Phone/Apple/Microsoft; `gg8` is a sealed serializable auth-method type.
- Usage: `GET /backend-api/wham/usage`, header `OAI-App-Brand: chatgpt`; `zne1.b` decodes `soe1` and caches `kqe1`. Response serializer/field semantics/UI mapping missing. Reset-credit consume: `POST /backend-api/wham/rate-limit-reset-credits/consume`, body `redeemRequestId` + nullable `creditId`; Free eligibility/quota attribution unproven.
- Play Integrity is distinct: conversation-integrity token, request-level `X-Sentinel-Payload`, and device-integrity `/sentinel/chat-requirements` + `/playintegrity`. Server enforcement per endpoint is not proven.

## Ограничения текущего аудита

- Run #22 (`49887375620`, job `153738834868`) completed SUCCESS. Artifact `17042277095`, ZIP SHA-256 `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; base hash matched `99dd...`; 31/31 targeted source hashes match, callgraph exit 0, secret scan zero hits. Fourteen classes had JADX exit 3 but emitted source; seventeen exited 0. Its DEX is proven identical to the public release.
- Public DEX identity is confirmed by run `49889565637` (11/11 identical). No need to re-decompile all public DEX. Run #23 (`49892544896`, job `153757087883`) completed SUCCESS and uploaded artifact `17046997135`; its source/callgraph are inspected. It includes `gcp0/rg8/rcp0`, `qoe1/soe1` and conversation targets.
- Still unresolved: remaining first-party request DTO/body and step payload transitions (`np/dw`, `fg8/eg8`, step-specific serializers); nested usage serializers (`bne1/lle1/ape1`, `zme1/ine1`) and exact rate-window child fields; official key rotation/credential replacement semantics; DEVICE_KEY and DPoP sharing is confirmed; DPoP header/payload serializers (`pby0/oby0/sby0/rby0`) and exact refresh/workspace proof path; remaining integrity payload/callsite mapping; conversation event DTO/remote-cancel schema. The DEVICE_KEY envelope/signature primitive and response body shape are now source-confirmed and have a DSH builder. The exact Android app-substitution mechanism remains unrecovered; do not infer package/signing/install/update/data migration.
- No live consumer login/token exchange, Free plan attribution, model list, prompt generation, streaming, cancellation or quota attribution has been verified.
- DSH credential persistence gap is verified on pinned source: Host `credentials-local` writes grants to app-private `$DSH_HOME/.credentials.yaml` (mode 0600, not application-level encryption). The custom API-key secure vault does not encrypt generic OAuth grants. Design a provider-specific secure backend/native Keystore-backed service before storing ChatGPT refresh tokens.
- Previous unauthenticated authorize probe returned `invalid_authorize_request` using a deliberately non-equivalent request; it does not prove client/callback rejection. No credentials were entered.

- Android consumer API host is `https://android.chat.openai.com`; OAuth token host is `https://auth.openai.com`. Do not use the Codex/web `chatgpt.com` host. DSH generic custom-provider profiles do not support this consumer protocol; a separate Host `LlmAdapter` is required. Existing `openai-codex` is not ChatGPT consumer.
- Native ChatGPT request builder does not send a DSH tool/function schema and its decoder does not emit generic external tool-call events. This is not a hard blocker: owner-approved candidate is bounded DSH-controlled orchestration through the existing shared Host tool registry (prompt/parse/dispatch/follow-up), with strict schema/permission validation and mock-only fidelity tests. Do not claim native tool calling; capability contract needs a native-vs-orchestrated distinction if adopted.
## DSH / CI checkpoint

- Primary repo: `webmany1985-a11y/qwen`; branch: `dsh-go-russian-integration`; HEAD at this checkpoint: `1ab018ad8a53e1e386b25a54c4731d54ebb04ba7` (documentation-only status commits; no DSH source changes).
- No CI run validates this documentation-only HEAD. Do not treat older CI as evidence for current SHA.
- Patch 0134 adds a tested source-level DEVICE_KEY response builder to the DSH patch chain; it has not been installed or packaged. No runtime, device, account or settings were changed. Evidence workflow changes are isolated to `webmany1985-a11y/telefon-kanal`.
- Old SIWC invalid_grant and Anonymous 403/challenge results remain historical only. Codex remains separate and is not a substitute for ChatGPT consumer entitlement.

## План — текущий порядок

1. Poll run #23 `49892544896` until it completes; verify artifact, source hashes, callgraph, redaction and per-class exit statuses. It repeats 31 prior targets plus 15 new conversation/quota targets; don't create another overlapping run.
2. Once the evidence runner is available, target only remaining first-party step payloads (`np/dw`, `fg8/eg8`, `xwk0`), token-response/JWK serializers (`uhc1`, `e150`), nested quota windows (`bne1/lle1/ape1`, `zme1/ine1`), DPoP proof/refresh callsites (`p171`, `pby0/oby0/sby0/rby0`) and integrity payload classes. `kcp0`, `wh8`, `bi8`, `py2`, `p68` and DEVICE_KEY response are already recovered. Do not repeat verified OAuth token request serializers.
3. Finish the static auth/session, DPoP, first-party onboarding, usage/quota, integrity and conversation transport map with exact evidence.
4. Complete Official App → DSH gap matrix, including secure credential persistence and legitimate app-identity/integrity boundary. Recover the exact owner-approved Android app-substitution mechanism; do not guess.
5. Build mock-only protocol/adapter tests and secure-storage tests. Do not make live authorize probes or attempt package/signature/app-hash impersonation.
6. Only after static gaps are closed or individually classified as concrete blockers, implement a separate ChatGPT consumer adapter in ordinary DSH chat and verify real Free account, models, generation, streaming, cancellation, continuity, refresh/logout and quota attribution.

## Следующий шаг

Continue the source-backed gap matrix from the full public-perdex artifact. Do not retry the evidence workflow while its runner remains unavailable. Prioritize remaining first-party step payload serializers, token-response/JWK descriptors, nested usage windows, DPoP refresh/workspace callsites, and the ID-token trust boundary. Keep the 0134 DEVICE_KEY builder; the official callback is package-bound, so do not attempt to reuse it for DSH.

## Восстановление контекста
Этот файл открывать первым. Проверить актуальный GitHub HEAD и последний ledger entry. Затем открыть docs/session-log/2026-12-16-chatgpt-official-apk-audit.md. Не повторять SIWC/Anonymous старые попытки и не переходить к другому provider.

---

## Актуальный checkpoint — 2026-12-16, supersedes earlier APK coverage statements above

The older "35% / raw DEX unavailable" paragraph is historical and is superseded by the new per-DEX work below. Do not treat it as current status.

- Official APK base reconstruction SHA-256 verified: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; ZIP integrity passed; 11 DEX extracted.
- Run #2 `49786349784` completed successfully and emitted 89,554 Java files. JADX exit status was nonzero for the first nine DEX but source output was produced; last two DEX exited zero. This is broad per-DEX output, not proof every class/method decompiled cleanly.
- The first export script selected the first 600 broad matches and was not priority-complete. Run #5 `49790003646` fixed priority ranking but failed after decompilation because the redaction module had a Python syntax error. Its extraction step failed before source copying and no artifact was uploaded.
- Redaction module corrected in evidence repo commit `129cc519973389259deb0ac86ca8badb64278812`; local Python compile/behavior validation passed six secret/JWT test cases. The workflow path filter was extended in commit `cc5203cdb06ca398b9d1c39512acd166dd3befb6`.
- Corrected run #6: `49795475164`, job `153413661334`. At this checkpoint, APK assembly, hash verification, ZIP check, DEX extraction, Java setup and JADX download/checksum passed; per-DEX decompilation was still in progress. Extraction, redaction self-test and artifact upload are not yet confirmed.
- Latest DSH branch checkpoint before this append: `08afaa5403226b5a585988fe32f8bf35e2716100`. Detailed append-only history is in `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md`.
- Current DSH foundation remains: shared DSH conversation/model switching and Tool Gateway; patch 0117 is client-side capability DTO/parser only; no verified Host emitter; `openai-codex` is Codex, not ChatGPT consumer auth. No completed official ChatGPT adapter exists.
- **Immediate next step:** poll run #6. If it passes, download and inspect the artifact; verify priority index counts, all source hashes, redaction coverage and targeted classes. Then trace actual OAuth client ID callsites, PKCE/callback/token lifecycle, storage/refresh/logout, account entitlement, conversation request schema, streaming/cancel and quota. Build the Official App → DSH gap matrix before adapter implementation.
- Do not repeat SIWC, Anonymous, Codex or API-key routes as substitutes. Do not claim real ChatGPT Free inference until the complete end-to-end acceptance criteria above are tested.


---

## Latest checkpoint — 2026-12-16, run #6 reviewed

The older checkpoint saying run #6 was still in progress is superseded.

- Run #6 completed SUCCESS: 49795475164 / job 153413661334. Artifact ID 17000352607, SHA-256 1752bfbd28450507e48ca6ac865a5f65057c283bab427983161fc93f8983b267.
- Base APK hash revalidated; 11 DEX; 89,554 JADX source files emitted. First nine DEX had nonzero JADX exit codes despite emitted source; decompilation is broad but imperfect.
- 2,760 redacted priority source files exported and all indexed hashes verified; redaction self-test passed 6/6 and 92,330 text files were redacted.
- Confirmed: authorization-code + PKCE/state/nonce; package-derived callback; conditional package/signing-derived app_hash; oauth/token exchange; ID-token issuer/subject/audience/azp/expiry/issued-at/nonce checks; account-match validation; Auth0 token fields and DPoP key aliases; device and conversation Play Integrity mechanisms; redirect header stripping; SSE→WebSocket handoff metadata.
- Exact client ID remains unresolved because t9h config source was not included. The exact token serializer, credential backend, inference request schema, integrity-token transport, stream/cancel path and quota attribution remain unresolved. Do not infer server-side enforcement solely from client code.
- Expanded dependency-aware run #7 is active: evidence repo run 49803958202 / job 153443036248, head 29ae22bcb0faf557d2dcfa33cf263e40bb3a88c1. It targets missing auth/network/storage/conversation dependencies.
- The legacy full-APK export workflow was malformed; automatic push trigger disabled and DEX inventory command repaired. The per-DEX workflow remains the active audit.
- No DSH provider source was changed. No official ChatGPT Free adapter or end-to-end inference has been completed.
- Detailed source hashes and evidence: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md. Continue with run #7 artifact, then finish the Official App → DSH gap matrix before implementation.


---

## Superseding execution checkpoint — 2026-12-16T13:56Z

Run #7 did NOT produce the promised source export. It failed after decompiling all 11 DEX because the exporter unpacked a 2-tuple as 3 values (ValueError at .github/scripts/chatgpt_apk_source_export.py:147). Its 13,126-byte artifact is diagnostics only. This supersedes any earlier wording that run #7 was still in progress or that its artifact should be inspected as a priority-source bundle.

The exporter was corrected in evidence repo commit 1674c0b6db0f46fd54ee0371167adf9020e688da; the dependency path is now held in a dictionary keyed by (dex_name, rel) and retrieved without tuple unpacking. Run #8 49811473424 / job 153469376972 is running on that exact SHA. APK reconstruction/hash/ZIP and Java/JADX setup passed; per-DEX decompilation is in progress; export/redaction/upload are pending.

Next: validate run #8 artifact and source hashes; then trace remaining auth/config/token/storage/DPoP/inference/stream/cancel/quota classes and complete the Official App → DSH gap matrix. No provider source implementation exists yet; do not begin it until those steps are complete.


---

## Superseding checkpoint — 2026-12-16T14:18Z

Run #8 official Android APK artifact was independently downloaded and validated even though GitHub reports the workflow cancelled. Artifact 17008486344, 12,812,703 bytes, SHA-256 82976a1bd28833ccf5c8a74dcfb95ad8dbd275364b8f46651b59533b49122700. Base APK expected/actual hash both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. Eleven DEX logs, 89,554 emitted Java files; exported 5,810 source files with 5,810/5,810 indexed SHA-256 matches and zero missing. Auth/OAuth/token/DPoP/refresh/integrity target sources now include t9h, bg8, xep0, md8, py2, t651, zsq0, vdp0, di8, x9e, w051, xg8, xh8, phk0 and integrity b.java.

New verified source trace: OAuth auth-code exchange coordinator vdp0 invokes xep0.d.g("oauth/token", TokenExchange,...); md8 is a coroutine continuation, not a JSON DTO; aar0 is TokenExchange request descriptor. Response path validates ID-token nonce and account lookup-key identity, then persists Auth0 credentials. bg8/zf8 stores the Auth0 preference namespace through Context.getSharedPreferences(name,0). xg8 writes access/refresh/ID tokens, expiry, scope, token_type, key_pair_alias and refresh bookkeeping. py2/g73/oy2/jy2 implement DPoP key lifecycle/signing abstractions; a.java/phk0 attach DPoP signer conditionally when token_type is DPoP. Exact concrete classes dng (network wrapper), gax (DPoP keystore), zp (request credential/proof object) remain absent from selected export and must be explicitly added to EXACT_CLASSES for next targeted export. No refresh endpoint/body schema is yet proven.

Run #9 evidence workflow 49815168926 on SHA 9b8f78448ae9463efe196642fcc0263ba0e0e2bd is still in progress at the last poll: checkout, APK hash/ZIP, Java 17 and JADX setup passed; DEX decompilation was active; no artifact yet. Run #8 logs also show classes3.dex ended with Java heap OutOfMemoryError at JADX save stage (5g heap), though it emitted 7,968 Java sources. Nine other DEX had JADX nonzero exit with emitted source; classes10/11 completed cleanly. Investigate classes3 completeness and consider a targeted larger-heap retry before treating its decompile as complete.

Next: poll run #9; validate its artifact and source hashes; then patch exact class export for dng/gax/zp and address classes3 heap issue in a subsequent workflow run. Complete network/serializer/refresh/DPoP gap matrix before adapter implementation. No DSH provider source code or live inference test yet; no device/account/settings changes.


---

## Superseding checkpoint — 2026-12-16T14:33:35Z

Current project branch dsh-go-russian-integration HEAD: 3ba013a044c6de7850428907013b9ba548b051a0. Evidence repository telefon-kanal main HEAD: 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25.

### New source facts confirmed
- Official app's OAIAPIService exposes unary send and chunked stream; both return cancellable OAIAPIRequestTask. OAIAPIRequest includes method/path/body/headers/retry/gateway metadata.
- OAIAuthenticatedAccountService exposes accountUserId/workspaceId/apiOrigin, scope/lifetime, API service, authenticated WebSocket connect and revalidation. OAIAuthenticatedWebSocketRequest carries path/headers/subprotocols/health policy.
- Conversation SSE handler recognizes resume_sse_endpoint and subscribe_ws_topic, records resume endpoint/topic and triggers SSE→WS handoff. This is not yet a full conversation transport trace: exact request/callsite binding, resume request, headers, cancellation and account bootstrap remain unresolved.
- DSH upstream pinned source has reusable generic route/model catalog, canonical chat/cancel, and secure-storage foundations. Existing account_api.dart is DeepSeek-specific; provider_keys.dart stores custom API keys, not ChatGPT consumer credentials. Existing openai-codex is still a separate Codex route.
- The official→DSH gap matrix was extended with this evidence. No DSH provider source code was changed.

### Evidence workflow
Run #12 49819133967, job 153497665365, exact evidence SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25: in_progress. Checkout, APK hash/ZIP validation, Java 17 and pinned JADX verification passed; DEX decompilation is active; export/redaction/upload pending; no artifact yet. Job-log retrieval returned 404 BlobNotFound at 14:32:12Z, which is not a workflow failure. Do not infer a hang or failure.

### Next exact step
Poll run #12 and inspect its artifact/source-index hashes when available. Then inspect dng, gax, zp and the classes3 retry result, continue direct callsite tracing for account bootstrap, model catalog, consumer inference, SSE/WS resume, cancellation, quota and integrity enforcement. Only after these gaps are closed or individually documented as blockers should the independent ChatGPT consumer adapter be implemented. No live ChatGPT Free inference or device test has been performed.


### Additional native auth bridge findings — 2026-12-16T14:37Z
- OAIAuthenticationMethod exposes Browser and Codex only; OAIAuthenticationCapabilities exposes corresponding booleans. This is a declared native method surface, not proof that Browser is the consumer ChatGPT login route for an independent DSH client.
- OAIAuthenticationService exposes signIn/capabilities and typed completion; OAIRenewableAuthentication exposes signIn/restore/accessToken/clear callbacks keyed by sessionId and rejected access token. OAIScopedAuthorizationRequest carries scope, reauthentication and workspaceId.
- OAIPlatformServices aggregates these contracts; generated DEX wrappers arq0/hsq0 delegate to supplied functions and are not the underlying implementations. The concrete callback implementation likely sits in embedded Valdi assets, which the current DEX-only export does not capture.
- Next evidence-workflow enhancement after run #12: APK entry inventory plus bounded extraction of textual JS/JSON/config assets, redaction and SHA-256 index. This is needed to trace concrete auth/session callbacks. No token, client secret or credential value is to be copied into DSH.


---

## Superseding poll checkpoint — 2026-12-16T14:43:11Z

Evidence repository `webmany1985-a11y/telefon-kanal`, run #12 `49819133967`, job `153497665365`, exact SHA `0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25`: still in progress. Checkout, APK reconstruction/SHA-256/ZIP integrity, Java 17 and pinned JADX 1.5.7 verification passed; per-DEX decompilation is active; export/redaction/upload are pending; no artifact exists. The workflow includes a 6 GiB classes3 retry on OOM and preserves the first attempt log. A fresh job-log retrieval returned Azure 404 BlobNotFound, which is not a workflow failure. About 19 minutes had elapsed, consistent with prior decompilation timing. DSH branch HEAD before this documentation checkpoint was `4da18a0faa2a0161ebfc3509154027758c154619`; no provider source code changed. Next: validate the completed run artifact, inspect dng/gax/zp and classes3, then add bounded embedded APK/Valdi JS/JSON/config asset extraction with redaction and hash index. No live ChatGPT consumer inference is confirmed.


## Superseding checkpoint — 2026-12-16T16:44Z

Project branch dsh-go-russian-integration HEAD before this docs update: 34417a94696d2376ed9b921f9241d7c2df3d1a79. Evidence repository webmany1985-a11y/telefon-kanal main HEAD: a9d38a77c3c41785393ed065f1688441fb39d2c5.


## 2026-12-16T16:44Z — Valdi embedded-module audit: authenticated account/session/network contracts

Evidence repository: webmany1985-a11y/telefon-kanal, main HEAD at successful run #12: 7df39c2e2e8c91a817d5bc1ff75c674394a11f14. GitHub Actions run 49848248026, job 153600111018, completed successfully. Artifact ID 17021274825, 11,750,713 bytes, SHA-256 54e0140990d1195271203f2d75f453f462c6e3b98678c863728705a1d56df0a1. Reconstructed base APK SHA-256 expected and actual both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; ZIP integrity passed.

### Confirmed Valdi module findings
- APK contains 119 .valdimodule entries; scanner successfully decompressed all 119 using Zstandard. Key modules include oai_authentication, oai_authentication_session, oai_conversation, oai_core, oai_crypto, oai_platform_services, oai_websocket and valdi_http.
- oai_authentication_session includes ChatGPTAuthenticationApiClient.checkAccounts(), issuing GET /backend-api/accounts/check/v4-2023-04-27. Its response decoder validates account records and exposes account_id, account_user_id, plan_type, can_access_with_session, account list and ordering. This is a real account-check contract, but not proof of DSH access or Free entitlement for a given account.
- The same module contains SessionAuthenticatedAccountService: it validates bearer-token syntax and encoded origin-relative paths before session requests. Its failure mapping distinguishes cancellation/network/other authentication errors.
- OAIRequestCredential.recoverRejectedCredential recognizes token_revoked, token_invalidated, require_sso_login and token_expired, mapping them to Revoked, RequiresSSO and Renew recovery paths. Revoked/SSO cases report credential revocation; renewal calls the credential service accessToken path. Exact refresh endpoint and token-rotation payload remain unproven.
- OAINativeCredential delegates to host-provided renewableAuthenticationService and exposes signIn, restore and accessToken callback paths. This confirms the Valdi consumer bridge to native auth, not an independently callable DSH login route.
- oai_platform_services contains OAINetworkClient. Unary requests go through native apiService.send; chunked streaming goes through apiService.stream. The client validates origin-relative paths, HTTP method, JSON body and optional headers/gateway/retry controls; it classifies unavailable, invalid request, network, timeout, cancelled, host-rejected, service and serialization errors. A request lifecycle retains native references, delivers stream chunks and propagates cancellation to the native task.
- valdi_http contains a generic cancellable streaming HTTP client and SSE parser/client. SSE checks HTTP 200 and text/event-stream, processes retry and Last-Event-ID, reconnects when configured, and cancels in-flight requests on close/reconnect. This is transport infrastructure, not proof that the consumer conversation route uses this generic SSE client.
- oai_websocket contains a stateful WebSocket session with CONNECTING/OPEN/CLOSING/CLOSED states, bounded message/pending-send limits, health checks, cancellation/abort and native close/error propagation. oai_platform_services creates an authenticated-account WebSocket factory through the host native module.
- oai_crypto is a small protected-key contract declaring hardware Secure Enclave and OS-protected non-extractable protection modes, plus typed failures. It does not expose private key material.
- oai_conversation is predominantly UI/presentation code in this artifact. It is not the missing authoritative conversation inference service implementation; network execution is abstracted through platform/native services elsewhere.

### Evidence limitations and scanner follow-up
- Run #12 scanner logged VALDI_MODULES=119, EXTRACTED_STRINGS=500000, TEXT_EXPORT_BYTES=0, RAW_MODULES_EXPORTED=0. The 500,000-string ceiling was reached; priority auth/conversation/platform modules were processed first, but the complete string inventory for all modules was truncated. Decompressed payloads are binary Valdi module containers, not directly UTF-8 JS source files; printable source fragments were extracted, not full source files.
- Run #13 49849596927, exact SHA 0238f50238ffccd8dbf50c92291b453e00749171, failed at the Valdi scanner with UnboundLocalError: variants (job 153604907199, line 108). Base APK hash/ZIP validation and textual asset export passed; scanner failed before redaction/upload, so no artifact was produced. Failure was caused by the decompressed-only refactor using variants before initialization.
- Fixed by assigning decoded_data = decoded if decoded is not None else raw. Fix commit in evidence repo: a9d38a77c3c41785393ed065f1688441fb39d2c5; file SHA 945fb06cfdcb3e920b6e46429d930b9dd626c372. The scanner now scans the decompressed payload only (avoids random binary noise from original compressed bytes). Syntax and workflow outcome still need confirmation from the new run.
- Run #14 49849716513, exact SHA a9d38a77c3c41785393ed065f1688441fb39d2c5, was in_progress at 16:43:29Z; job 153605358209 was checking out the evidence repository. No run #14 artifact/result was yet available at checkpoint creation.

### DSH status / next steps
No ChatGPT provider runtime source was changed and no live ChatGPT account request or inference was made. DSH's ChatGPT consumer adapter remains absent. Do not equate the official app's native bridge with a DSH-authorized route. Next: poll run #14 and inspect its scanner logs/artifact; expand source-like string extraction with explicit completeness accounting; inspect exact native classes/callsites for account bootstrap, authenticated account construction, consumer inference request, model catalog, quota and stream handoff; then update the gap matrix. Keep Codex separate and do not switch providers.


Next exact step: poll evidence run #14 49849716513 on the exact fix SHA, inspect job 153605358209, download and independently validate the resulting artifact and redaction. Then trace the native account/bootstrap and inference callsites; no provider implementation until the exact authorized route, entitlement and request/response contract are established.


## New checkpoint — 2026-12-16T16:47Z

Project branch dsh-go-russian-integration HEAD before this docs update: b857cec3c14bc3b0c4550f1ae0909af62675b1ac. Evidence repo main HEAD: a9d38a77c3c41785393ed065f1688441fb39d2c5. DEX evidence run 49819133967 / artifact 17013078248; Valdi evidence run 49849716513 / artifact 17023104036.


## 2026-12-16T16:47Z — Per-DEX source audit: actual authenticated API host and SSE handoff

### DEX workflow evidence
- GitHub Actions workflow: ChatGPT APK per-DEX decompilation (read-only), run 49819133967, workflow 456422471, overall conclusion success, exact source SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25. Job 153497665365 completed. Artifact ID 17013078248, 12,927,680 bytes, SHA-256 eaa2b0c44e45ecd7d9f079de0659d95b3b59426586751555d0007871cc1fc916.
- APK base hash matched expected and all 11 DEX files were separated. JADX 1.5.7 / Java 17 were verified by workflow. The overall workflow tolerates per-DEX partial errors: classes3.dex decompilation exited 3 after Java heap OutOfMemoryError at 72% during save, but had already emitted 7,968 Java source files. This is not a complete successful decompilation of classes3.dex.
- Despite the classes3 OOM, priority source classes needed for this trace were present. In particular dng.java was exported; inspection proves it is a synthetic multi-interface dispatcher used for multiple unrelated code paths (including onboarding analytics and UI helpers), not the authenticated API network wrapper. Earlier association of dng with the network wrapper is corrected. The actual wrapper is qdx.

### Confirmed native authenticated API implementation
- defpackage.qdx (classes2) implements com.openai.feature.valdiapphost.AuthenticatedValdiApiService. It is the native host implementation behind the Valdi API bridge, not merely an interface declaration.
- qdx validates requests before execution. Its helper com.openai.feature.valdiapphost.impl.a.f accepts safe origin-relative /backend-api/ paths and rejects malformed/unsafe forms; qdx.b reports OAIAPIFailureKind.HOST_REJECTED for invalid paths. A separate conditional policy can reject certain POST routes when the host capability flag is enabled. This is not a general authorization grant and does not mean every backend route is available to DSH.
- qdx copies request headers, maps OAIAPIRequestMethod to native HTTP methods, serializes bodyJson, supports optional Sheep Gateway use (conditional x-openai-use-sheep: 1), tags certain requests, and sets special timeout policies for selected paths. The source shows 180-second handling for POST /backend-api/explore_experimental/generate, 120 seconds for a flagged class of requests, and 60 seconds for /backend-api/explore/feed/dil and POST /backend-api/widget_server_action. These are app-specific transport policies, not recommended DSH defaults.
- qdx.send creates a completion bridge and a pdx coroutine; qdx.stream is delegated through a per-request ndx OAIAPIService wrapper and mdx streaming coroutine. The wrapper converts native responses to OAIAPIResponse and maps failures to typed OAIAPIFailureKind. Underlying p5k1 extends qx9 (HttpRequester) and supplies the configured HTTP client; qx9 records request outcome, status, path/method, transport and timing metadata and preserves cancellation behavior.
- OAIAPIRequest's Valdi schema is explicit: method, path, optional bodyJson, optional useSheepGateway, optional headers and optional disableAutomaticRetries. OAIAPIResponse carries statusCode, optional bodyText/bodyBytes/contentType. OAIAPIService exposes send(request, completion) and stream(request, onChunk, completion).
- AuthenticatedValdiApiService.o(boolean, boolean, qe3) creates an OAIAPIService instance for a request/account scope. OAIAuthenticatedAccountService exposes identity, scope, apiService, maxWebSocketMessageBytes, connect(authenticated WebSocket request, listener) and revalidate(completion). OAIAuthenticatedAccountIdentity carries accountUserId, workspaceId and apiOrigin; OAIAccountScope carries identifier and lifetime. yqq0 is the adapter delegating these account service operations to supplied native callbacks.

### Conversation stream handoff evidence
- com.openai.feature.conversations.impl.conversation.stream.a (classes5) examines server event metadata. It recognizes event name resume_sse_endpoint and extracts subscribe_ws_topic when present. When handoff metadata and the required endpoint are available, it throws StreamHandoffException("SSE stream requested handoff to resume endpoint") and routes control to the downstream handoff handler. This confirms a real SSE handoff contract and WS topic metadata path, not merely generic SSE/WebSocket libraries.
- The extracted source does not disclose a fixed resume URL or the complete WebSocket frame protocol. Those values are supplied dynamically in event metadata; exact runtime exchange still needs a permitted live trace or further callsite analysis.
- vmd (classes4) contains first-party origin validation (HTTPS, trusted OpenAI/ChatGPT production and staging domains) and an endpoint path array containing /backend-api/conversation, /backend-api/f/conversation and /backend-api/sentinel/chat-requirements. Treat this as a helper's configured path list, not proof by itself that each path is the live generation callsite.

### DPoP / protected key evidence
- zp is an AccessToken value object carrying token string, a wgf0 wrapper, an optional string and an optional nve1 DPoP signer. Its toString deliberately reports only whether a DPoP signer is present; it does not print the token.
- gax implements the AndroidKeyStore bridge: alias listing/deletion, AES/GCM decryption, AES/GCM key generation with user authentication required and invalidation on biometric enrollment, and P-256 EC key-pair generation/retrieval. This confirms local protected-key support. No private key or token material was exported.
- A local post-download audit of the redacted DEX artifact found 11 DEX entries, 119/119 module source coverage in the Valdi artifact, and no matches for common API-key, bearer-value, JWT or refresh/access-token assignment patterns in the Valdi string inventory. This is a bounded pattern check, not a proof that no secrets exist. Redaction marked 5,127 sensitive-looking string fragments for review.

### Run #14 Valdi scanner verification
- Evidence workflow run 49849716513 completed successfully against exact SHA a9d38a77c3c41785393ed065f1688441fb39d2c5; job 153605358209 passed all steps, including APK hash, 11.75 MB artifact upload and redaction validation.
- Artifact ID 17023104036, 11,552,671 bytes, SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c. Reconstructed APK hash matched expected: 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0.
- Scanner result: VALDI_MODULES=119, INPUT_BYTES=8197800, EXTRACTED_STRINGS=477542, TEXT_EXPORT_BYTES=0, RAW_MODULES_EXPORTED=0. All 119 modules have string rows; the 500,000-row cap was not reached after scanning decompressed payloads only. Module containers remain binary; this is a complete bounded printable-string inventory, not complete source reconstruction.
- Post-download checks: all 119 module entries represented in the string TSV; 477,542 extracted rows; 5,127 REVIEW-SENSITIVE-KEY markers; zero matches for the tested common OpenAI key, bearer-value, JWT and refresh/access-token assignment patterns. These checks are bounded and do not replace manual review.

### Updated conclusions and next steps
The real native host API wrapper is qdx, with per-request OAIAPIService adapters ndx/pdx/mdx, and a configured authenticated-account boundary. The DEX trace establishes request object shape, safe backend-api path validation, host-side execution, typed errors, streaming callback, account identity/scope and SSE-to-resume handoff. It still does not establish that DSH can obtain a consumer ChatGPT session, what exact conversation request body/model is used, or whether the app's Free account entitlement is sufficient for the target route. No DSH provider runtime was changed and no live inference was executed.

Next: inspect qdx helper/policy and the concrete account-service callback construction; trace conversation request construction and response-event mapping; inspect exact chat-requirements and integrity token producers at the callsites; then map each contract to the existing DSH adapter without copying credentials or inventing a route. Do not conflate native Browser/Codex login with consumer ChatGPT authorization.



## Auth lifecycle checkpoint — 2026-12-16T16:53Z

DSH branch HEAD before this docs update: a5412122939463e8c0702b4480269caf045aebab. Evidence repo main HEAD: 78acdbffd6f3abf97f9430b8ae78c44933af2597; targeted DEX export run 49851588371 pending.


## 2026-12-16T16:53Z — Native auth bridge and credential lifecycle contracts

### Browser vs Codex authentication is explicitly separated
- OAIAuthenticationMethod is an enum with distinct Browser and Codex values; OAIAuthenticationCapabilities reports browser and codex support independently.
- OAIAuthenticationService exposes getCapabilities() and signIn(method, completion). OAIAuthenticationCompletion returns onAuthenticated(String) or typed OAIAuthenticationServiceFailure.
- OAIRenewableAuthentication is a separate interface: signIn(completion), restore(sessionId, completion), accessToken(sessionId, rejectedAccessToken, completion), clear(sessionId, rejectedAccessToken, revokeRefreshToken, completion). OAIRenewableAuthenticationCompletion returns onCredential(sessionId, accessToken), onCleared(), or typed failure.
- arq0 and hsq0 are thin Valdi-to-native callback adapters. Their presence does not identify the concrete callback implementations or grant DSH access. OAIPlatformServices carries separate authenticationService and renewableAuthenticationService fields alongside authenticatedAccountService and apiService.

### Native credential and workspace-token lifecycle
- com.openai.feature.auth.impl.a is the native AuthRepository implementation; it depends on ci8 credential storage and nve1 DPoP signing-key support. It returns zp access-token values with an optional DPoP signer and contains token-refresh/recovery orchestration.
- com.openai.feature.auth.impl.b is a WorkspaceTokenExchanger. It calls AuthApiImpl.p68.c with a zp token and workspace/account context, then checks the returned token's chatgpt_account_id against the expected account; mismatch becomes WorkspaceTokenAccountMismatchException. This confirms workspace-scoped token exchange and account binding.
- p68 is AuthApiImpl and accepts the zp access-token/DPoP structure. Its refresh logic includes invalid_dpop_proof, refresh_token_reused and token_expired response codes (HTTP 400/401/403 classes), and retries after correcting the DPoP proof timestamp using server time. The exact API interface and route declarations are delegated through ytp0 and are not yet exported in the current artifact.
- ob8 is the native credential record. It requires a JWT user_id claim and derives expiry from exp. com.openai.auth.b extracts chatgpt_account_id and profile/auth claims from token namespaces. These claims are native identity/account binding evidence, not a Free entitlement response.
- ci8 (AuthStorage) manages credential persistence, per-user ownership metadata, session logging IDs, DPoP credential detection and migration/cleanup. It does not expose a plaintext export path in the reviewed source. gax/nve1 provide protected signing-key operations; no key material was exported.

### Do not overinterpret auth endpoint strings
- w051 is a Sentry/telemetry sanitizer. It redacts /api/accounts/authorize, /api/accounts/authorize/native and /api/first_party_authorize/next from recorded request/response data. It also sanitizes /oauth/token and /oauth/revoke payloads and redacts keys such as access_token, refresh_token, client_secret, code_verifier, DPoP and token.
- These strings prove the logging layer treats those routes and fields as sensitive. They do NOT prove that a particular route is called in the current Browser sign-in flow, nor reveal its payload. The exact auth API declaration/callsite remains pending.

### Targeted export follow-up
- Evidence repo commit 78acdbffd6f3abf97f9430b8ae78c44933af2597 adds ytp0 and p68 to the exact source-export set. DEX run 49851588371 was still in progress at 16:53Z, job 153612022679; no artifact or completion result was available at checkpoint time.
- Next: inspect the run's source index for ytp0, g68 and related auth request/serializer types. If the interface is present, trace method annotations, request DTOs and DPoP proof assembly. If absent, use targeted JADX single-class export for the missing descriptor rather than repeating the entire 11-DEX decompilation.

No DSH provider runtime was changed; no account credential was extracted or transmitted; no live ChatGPT generation was attempted. Browser and Codex remain distinct; DSH must not substitute Codex for consumer ChatGPT.



## Consumer protocol and public APK checkpoint — 2026-12-16T17:02Z

DSH branch HEAD before this docs update: 0183b9bd845d7fd16d10c5521fffe4fbbc627973. Evidence repo main HEAD: 78acdbffd6f3abf97f9430b8ae78c44933af2597. DEX run 49851588371 pending; public APK not yet acquired.


## 2026-12-16T17:02Z — Full ChatGPT consumer conversation client and internal/public APK distinction

### ChatGPT consumer conversation request (Valdi module evidence)
- chatgpt_services contains ChatGPTDirectResponseClient, ChatGPTConversationApiClient, AuthenticatedChatGPTConversationHistoryClient and ChatGPTConversationEventDecoder.
- Model catalog: GET /backend-api/models. The client sends supports_model_picker_upgrade_presets=true and decodes default_model_slug, models[].slug and versions[].intelligence_presets[].model_slug. Model selection is checked against this account's returned catalog; unavailable selections are rejected rather than assumed valid.
- Chat requirements: POST /backend-api/sentinel/chat-requirements with an empty JSON object. The response decoder reads token and optional turnstile, proofofwork and so challenge objects, each with a required flag. The basic integrity provider sends OpenAI-Sentinel-Chat-Requirements-Token. If the response says requiresDeviceIntegrity, the basic provider fails closed and the first-party DeviceIntegrityService provider is required.
- New conversation: parentMessageId is generated as a UUID if no conversation exists. For an existing conversation with no explicit parent, the client loads GET /backend-api/conversation/{conversationId} and validates current_node to obtain the parent message.
- Generation: POST /backend-api/f/conversation. The request headers include Authorization: Bearer <session.accessToken>, ChatGPT-Account-Id: <session.activeAccount.id> and Content-Type: application/json. The body builder includes action=next; conversation_mode.kind=primary_assistant; history_and_training_disabled=false; messages[] with author.role=user, generated message id and text or multimodal_text content; optional conversation_id; model; parent_message_id; stream=true; timezone_offset_min; optional attachments metadata; optional skills_settings_overrides with model_written_dil and model_written_dil_v2. Image content uses file-service:// asset_pointer values plus image dimensions/size. Device integrity bodyPatchJson is merged into this body before sending.
- Streaming: foreground uses ServerSentEventClient over StreamingHTTPClient. Event decoder recognizes resume_conversation_token, stream_handoff and message_stream_complete; a handoff requires a valid resume token and matching conversation ID. The direct response client follows resume_sse_endpoint handoffs and caps the chain at three. It emits text deltas, conversation state, reasoning, DIL result and entity references.
- History: GET /backend-api/conversations, GET /backend-api/conversation/{id}, pins endpoint /backend-api/pins, and authenticated file download path are present in ChatGPTConversationHistoryClient. The history client validates returned conversation IDs, mapping/current_node and message shape.
- Error mapping distinguishes expired session (401), first-party integrity rejection (403) and temporary rate limiting (429). This is client-side error interpretation, not proof of actual plan quotas.

### Device-integrity requirements and package mismatch
- Valdi ChatGPTDeviceIntegrityProvider calls DeviceIntegrityService.prepare with accountId, accessToken, baseUrl, optional conversationId and parentMessageId. The native response schema contains bodyPatchJson plus headerNames/headerValues. The provider validates header names and values before merging them into the generation request.
- Native Android implementation com.openai.valdi.integrity.b first checks context.getPackageName() == com.openai.chatgpt.internal; otherwise it fails with the message that the official-debug-signed internal Android application must be installed. This is a confirmed internal-build guard, not a generic consumer-app flow.
- That native implementation uses Google Play Standard Integrity, sends POST /backend-api/playintegrity with package_name, nonce, integrity_token and device_id, obtains scoped cookies, then obtains chat-requirements token and builds bodyPatchJson containing bot_token.play_integrity_token and bot_token.chat_requirement_token. It returns device/integrity headers. The code uses the internal app package identity; DSH must not copy the internal package name, signing identity or internal Play Integrity project configuration.
- Public Google Play listing uses package com.openai.chatgpt: https://play.google.com/store/apps/details?id=com.openai.chatgpt (checked 2026-12-16). APKMirror's public package listing for ChatGPT 1.2026.328 reports package com.openai.chatgpt and OpenAI signing certificate SHA-256 fingerprint b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c; listing: https://www.apkmirror.com/apk/openai/chatgpt/chatgpt-1-2026-328-release/chatgpt-1-2026-328-2-android-apk-download/ . This is third-party distribution metadata, not a substitute for Google Play verification.
- The inspected internal APK identifies itself in the device-integrity User-Agent as ChatGPT/1.2026.209 build 2620909 and is guarded by com.openai.chatgpt.internal. Public listing metadata reports a later 1.2026.328 build 2632814/2632815. Therefore code and attestation details must be rechecked against the public package before DSH adopts them.
- Public APK retrieval was attempted from the model container but failed at DNS resolution (Temporary failure in name resolution); no public APK bytes were downloaded. Do not claim the public build was audited.

### Current evidence and next step
- Valdi scanner run #14 49849716513 succeeded against evidence repo SHA a9d38a77c3c41785393ed065f1688441fb39d2c5; artifact 17023104036, SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c; 119 modules, 477,542 extracted printable strings, all modules represented, no raw module export.
- DEX targeted source export run #13 49851588371, commit SHA 78acdbffd6f3abf97f9430b8ae78c44933af2597, remained in progress at 16:52Z during per-DEX decompilation; no artifact available at that check. It adds ytp0/p68 to the exact export list to expose AuthApiImpl endpoint declarations.
- Next: obtain public package com.openai.chatgpt APK bundle through an accessible trusted source, verify its signing certificate and package ID, then run the same bounded DEX/Valdi audit and compare its auth/device-integrity/conversation modules. Continue static analysis of current internal app in parallel, but keep internal-only attestation findings explicitly separate.

No DSH provider runtime was changed; no live ChatGPT account request or generation was made. Do not switch to Codex or other providers.



---

## Superseding continuation checkpoint — 2026-12-16T18:42Z

- Latest DSH branch HEAD at checkpoint: `04149bbc7e61a6c15c6555f6355c964037a86a62` (documentation-only append after targeted APK audit; verify branch before next work).
- Targeted official APK DEX export run `49851588371` / job `153612022679` succeeded. Artifact `17024489686`; downloaded ZIP SHA-256 `cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270`; 5,863 files / 5,847 Java sources. Source facts and caveats are appended to `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`, `providers/chatgpt/PROGRESS.md` and the gap matrix.
- Confirmed: AuthApiImpl `p68`; authorization-code DTO `sn8`; refresh-token DTO `zvz0`; Google token-exchange DTO `hg81`; DPoP clock-skew correction/retry; AndroidKeyStore AES/GCM and P-256 operations in `gax`; optional DPoP signer slot in `zp`. `p68.f` remains decompiler-stubbed; exact route/serializer mapping remains unresolved. `dng` is a synthetic dispatcher, not the network wrapper; `qdx` remains the verified native API host wrapper.
- Evidence repo `webmany1985-a11y/telefon-kanal` main commit `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913` adds JADX `--comments-level debug` to normal and classes3 retry invocations. Workflow run `49873947466` / job `153691332849` is active on that exact SHA. APK reconstruction/hash/ZIP, Java 17 and pinned JADX setup passed; per-DEX decompilation is in progress; no artifact yet. A job-log retrieval returned Azure 404 BlobNotFound, which is not a workflow failure.
- Public package lead only: APKPure search metadata reports `com.openai.chatgpt` 1.2026.342 / versionCode 2634224, XAPK SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`, signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. APKMirror metadata for a separate public build reports the same signer SHA-1 and certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`. These are third-party metadata only; no public XAPK/APK bytes have been acquired or verified, so do not claim the public build audit is complete.
- No DSH provider runtime source was changed; no credentials were imported/transmitted; no live ChatGPT Free inference was attempted; no device/account/network/region/time settings were changed.
- Next: poll run `49873947466`; download and verify its artifact; inspect whether debug comments recover `p68.f`. If not, export exact `p68` smali and serializer companions. Then obtain public package bytes through a verifiable source, confirm manifest/package/version/signature and compare the public build with the currently analyzed APK before relying on internal-only integrity details. Complete the Official App → DSH gap matrix before adapter implementation.


## Superseding correction — public Play package confirmed from APK manifest/signature audit (2026-12-16T18:50Z)

The earlier statements in this file that the public `com.openai.chatgpt` APK had not been acquired/audited are superseded. The evidence repository contains six parts of the base APK and three configuration splits. GitHub Actions manifest/signing run `49806690548`, job success, exact evidence SHA `aba1723bb1ce75e99980275cf318f7a1626de5ac`, reconstructed and verified the base APK:

- Base APK SHA-256 expected = actual = `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- aapt2 confirms package `com.openai.chatgpt`, versionName `1.2026.342`, versionCode `2634224`, minSdk 32, targetSdk 37.
- apksigner verifies APK Signature Scheme v3, one signer. Certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`; SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. Source Stamp is verified (source-stamp cert SHA-256 `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`).
- Three supplied configuration splits (arm64-v8a, ru, xhdpi) each verify with v3 and the same signer certificate/source stamp.
- Manifest artifact `17003318679`, 47,604 bytes; downloaded ZIP SHA-256 matches GitHub digest `7a45d80d0d8aaa27dbc381ebf6269ecc1aea08ee2527823ac995a95159491a8d`. The same base APK SHA is used by DEX source-export run `49851588371`; therefore the DEX source audit is tied to this verified public package/version, not a separately identified internal APK.

### Important integrity-path correction
The APK is the public package, but its embedded `com.openai.valdi.integrity.b` implementation is explicitly internal-only: `prepare()` rejects any package other than `com.openai.chatgpt.internal`; its POST `/backend-api/playintegrity` body and `OAI-Package-Name` header hard-code that internal package. `DeviceIntegrityNativeModuleFactoryImpl` constructs this implementation through `w9z`. Thus this code is present in the public APK but cannot succeed when invoked under the public package name. The correct conclusion is **internal-only integrity implementation embedded in the verified public APK**, not that the analyzed APK itself is an internal package. Whether the public consumer flow ever requires this device-integrity branch is not established; the Valdi client calls it only when chat-requirements indicate `requiresDeviceIntegrity`. We have not observed that condition on a live public Free account. Do not copy the internal package name, project number, attestation configuration or headers to DSH.

### Current conclusion
Public APK manifest/package/signature identity is confirmed; public build DEX and embedded Valdi modules are now the active evidence set. Remaining work is to resolve the public package's actual auth/session callbacks and the conditional integrity branch, not to obtain a separate public APK. No live account request or generation was performed.


## 2026-12-16T19:02Z — Public OAuth authorization-code + PKCE flow traced end-to-end to token endpoint

The run #15 source export is from the verified public base APK SHA `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0` (package `com.openai.chatgpt`, v1.2026.342 / 2634224). New exact source chain:

1. `t9h` supplies the OpenAI OAuth public client ID `app_xwBKzt04752TTSfXnki17hmB` (client identifier, not a client secret), public-build user-agent version `ChatGPT/1.2026.342 ... build 2634224`, and app configuration. Do not copy adjacent Google OAuth/config/key values from this class; they are outside the DSH requirement and some are sensitive.
2. `z68` constructs `ib8` with that client ID, a package-derived redirect URI, and `ib8.i` = `https://auth.openai.com/api/accounts/authorize`. The redirect URI for this verified public package is `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`. `ib8.j` scopes are `openid email profile offline_access model.request model.read organization.read organization.write`.
3. `zsq0.b` generates three independent 32-byte random values (base64url without padding) for PKCE verifier, state and nonce. It sets `response_type=code`, `audience=https://api.openai.com/v1`, `client_id`, `redirect_uri`, SHA-256/S256 code challenge, state, nonce, requester app version and UI locale. Interactive flow additionally sets issuer `https://auth.openai.com`, `screen_hint=login_or_signup`, `hydra_flow=condense`, and optional workspace/ccaps metadata. A package/signing-derived `app_hash` is conditional; it is not proof of a server-accepted attestation.
4. `m5j1` launches a browser/custom tab and holds the auth transaction. `WebRedirectActivity` forwards the incoming URI to `WebAuthenticationActivity`. The activity checks exact configured scheme/host/path, compares returned `state` to the stored state, handles OAuth error parameters and extracts the authorization `code`. The PKCE verifier/state/nonce remain associated with the in-memory auth transaction object.
5. `k5j1` receives the callback code and the stored PKCE verifier; `p68.a` builds `sn8` with client ID, authorization code, verifier, configured redirect URI and optional auth-session logging ID. The DTO defaults `grant_type=authorization_code`.
6. `vdp0` calls the Auth API through `xep0` at exact relative path `oauth/token` using the `TokenExchange` operation. This confirms the public app's authorization-code exchange endpoint path; exact JSON serializer property names and complete DPoP header/body behavior still await the companion serializer/debug export.
7. After exchange, `k5j1` checks the returned ID-token nonce against the original nonce. `v6j1` validates issuer `https://auth.openai.com`, nonempty subject, expected audience, `azp` when multiple audiences are present, `exp` and `iat`. Subsequent account lookup/session persistence is handled by the previously traced account/session services.

### Corrected status
- Exact OpenAI OAuth client ID and auth-code endpoint are now confirmed; earlier checkpoint wording that the client ID/route were unresolved is superseded.
- Public-build user-agent is v1.2026.342/build 2634224. The older v1.2026.209 value noted in a prior historical checkpoint is not the user-agent of this verified APK and must not be used for DSH.
- This confirms a real public consumer-account OAuth authorization-code + PKCE flow in the official app. It does not yet prove that a standalone DSH client is authorized to use the same public client ID/redirect URI; server-side client policy, enrollment and attestation remain to be tested through a legitimate path. Do not forge app identity or attestations.


## 2026-12-16T19:10Z — Public conversation request, model catalog, history and SSE resume traced

Evidence: `chatgpt_services.valdimodule` from public APK base SHA `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; bounded module strings artifact `17021274825` (downloaded ZIP SHA-256 `45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c`). The 500,000-string cap applies; this module's relevant sections were present.

### Endpoints and request contracts
- Generated `ChatGPTConversationApiClient.getModels`: GET `/backend-api/models`; response decoder reads `default_model_slug` and available model slugs.
- Generated `getChatRequirements`: POST `/backend-api/sentinel/chat-requirements`; response decoder determines whether first-party device integrity is required and yields the sentinel requirements token for the normal path.
- New message: POST `/backend-api/f/conversation` (not the legacy `/backend-api/conversation` path). Headers include bearer access token, `ChatGPT-Account-Id`, JSON content type, and validated headers from the selected integrity provider.
- Message JSON includes action `next`, optional conversation_id, conversation_mode.kind `primary_assistant`, history_and_training_disabled false, a user message with text or multimodal_text/image asset pointers, optional attachment metadata (id, mime_type, name, size, source local), selected model, parent_message_id, optional model-written-DIL skill overrides, stream true and timezone offset minutes.
- Upload service uses `/backend-api/files` and `/backend-api/files/process_upload_stream`; conversation history image resolution uses `/backend-api/files/download` with conversation_id.
- History: GET `/backend-api/conversations` with offset 0, limit 100, order updated, expand false, is_archived false; GET `/backend-api/conversation/{id}`; PATCH `/backend-api/conversation/{id}` for title/visibility; pins use `/backend-api/pins` and `/backend-api/pins/conversation/{id}`.

### Streaming and cancellation — important correction
- Foreground path uses `ServerSentEventClient` over `StreamingHTTPClient`; a background stream worker may be selected when injected. The client tracks and cancels request, upload, stream and connection handles on cancellation/error.
- Decoder recognizes `resume_conversation_token` and `stream_handoff`, requires a `resume_sse_endpoint` option, validates that the handoff conversation matches, and carries conversation ID, event offset and resume token.
- `resumeChatGPTDirectStream` appends `/resume` to the supplied SSE endpoint, sends conversation_id, optional model, offset and stream=true, and adds `x-conduit-token`. Handoff is an SSE resume request.
- Correction to earlier checkpoint wording: the inspected ChatGPT conversation path does **not** show an SSE→WebSocket handoff. The separate `oai_websocket` module and authenticated WebSocket factory exist as platform infrastructure, but no ChatGPT conversation transport callsite to them was found in the exported `chatgpt_services` module. Treat prior `subscribe_ws_topic` wording as unconfirmed/withdrawn.
- Error mapping distinguishes 401 session expiry, 403 integrity/account-device rejection and 429 rate limiting. Model selection is checked against the account's model catalog; unavailable models are rejected client-side.

### DSH relevance
This closes much of the public consumer chat wire-contract gap at the client-source level. It does not authorize DSH to call private consumer endpoints or prove server acceptance from a different client identity. No live request, credential use or generation was performed.


## Historical screenshot evidence — 2026-12-11

The three user-supplied Chrome screenshots from 2026-12-11 show the older DSH Go → ChatGPT browser consent/pricing flow: the account UI showed the Free plan, and the consent page displayed that the required ChatGPT plan permission was unavailable, with Continue disabled. This is historical evidence for the superseded SIWC/browser-plan permission route only. It does not establish anything about the newly traced official Android OAuth authorization-code flow, and it must not trigger a restart of SIWC/DCR/browser OAuth (these remain inactive per the owner-approved 2026-12-16 decision). No personal account identifiers from the screenshots are copied into project records.


## 2026-12-16T19:22Z — Manifest confirms no exported credential/session bridge

- The verified public APK manifest declares `WebRedirectActivity` exported for the package-derived OAuth callback scheme/host/path. `WebAuthenticationActivity` is explicitly non-exported. The redirect activity's reviewed implementation forwards the callback intent into the internal activity and finishes; it does not return an access token or Auth0 credential to the calling app.
- The manifest audit found no exported OpenAI account/session `ContentProvider`, token-broker `Service`, or permission-protected API for external apps to read or renew ChatGPT consumer credentials. File providers for files/glyphs/persona/clipboard are non-exported. Other exported components are system/deep-link/widget/sticker/payment integrations, not account token sharing.
- Therefore the public app's OAuth callback is an internal app flow, not an external DSH authentication bridge. Reusing the callback URI from DSH would not create an official credential-sharing API. No package/identity spoofing or token extraction is planned.


## 2026-12-16T19:30Z — Newly documented OpenAI OSS SIWC plan-usage route assessed (not activated)

### Official documentation findings
- OpenAI's current Sign in with ChatGPT open-source plan-usage docs describe a dynamic OAuth registration flow for open-source/local clients. The DSH repository `webmany1985-a11y/qwen` is confirmed public (`private=false`), so project visibility is compatible with the open-source client category.
- First registration uses `client_id=dynamic_agent_client`, actual app name via `agent_name_hint`, stable opaque `ext_agent_host_id`, fresh state/nonce/PKCE, loopback callback on `127.0.0.1` (example port 1455, exact path `/auth/callback`), resource `https://api.openai.com/v1`, identity scopes `openid profile email`, and plan scopes `offline_access resource.invoke chatgpt.tokens.use.direct`. Successful callback issues a user/workspace-bound `oaiapp_...` client ID, which must be persisted and reused; no client secret or partner API key is required.
- Token exchange is POST form-encoded authorization_code to `https://auth.openai.com/api/accounts/oauth/token` with issued client ID, code, PKCE verifier, exact redirect URI and resource. ID token must be verified against OpenAI JWKS, issuer, issued client ID audience, expiry and nonce; granted scopes must explicitly include `chatgpt.tokens.use.direct` before inference.
- Inference is Responses API only, with `store:false` and `stream:true`. The docs say this does not grant ChatGPT conversations or other account context. Preview limitations exclude Image Generation, File Search, Code Interpreter, native computer use, hosted MCP/connectors, audio/video, Files upload API and transcription; HTTP conversation state must be supplied in each request.
- Crucially, OpenAI's Quickstart explicitly states that **eligible ChatGPT Plus and Pro users** can use ChatGPT plan usage; it does not list Free users. The open-source route is available to open-source partners, but that does not make Free accounts eligible for the plan-use scope.

### Reconciliation with DSH history and owner decision
- The 2026-12-11 screenshot shows the old DSH Go consent flow reporting the required ChatGPT plan permission unavailable and disabling Continue. This is consistent with the currently documented Plus/Pro eligibility boundary for a Free account; it is not evidence that the official Android auth code flow is broken.
- This is a newly documented dynamic-registration OSS route, distinct from the old static SIWC/DCR/browser attempt. However the owner-approved 2026-12-16 decision explicitly lists SIWC/DCR/browser OAuth as inactive, and the current target is a genuine ChatGPT Free account. Therefore this route is recorded as a verified alternative for a future eligible Plus/Pro account, but is **not activated or implemented** and does not change the active primary route.
- If the owner later changes the account/priority, this route is preferable to reverse-engineering the private Android consumer endpoints: it is documented, user-consented, uses an issued client ID and Responses API, and avoids package identity spoofing. It still would not reproduce the full ChatGPT UI/backend feature set because of the preview limitations above.

Sources: OpenAI Developers, Sign in with ChatGPT Quickstart (https://developers.openai.com/siwc/quickstart), OSS plan-usage Overview (https://developers.openai.com/siwc/token-sharing-open-source), Registration and sign-in (https://developers.openai.com/siwc/token-sharing-open-source/sign-in), Preview limitations (https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). Read on 2026-12-16.


### SIWC OSS eligibility caveat — 2026-12-16

The GitHub API confirms `webmany1985-a11y/qwen` is public (`private=false`), but a recursive tree scan found no LICENSE/COPYING file anywhere in the repository. Public visibility alone does not establish that DSH qualifies as an open-source partner under OpenAI's SIWC program. Do not claim eligibility without a project license/terms and OpenAI program acceptance. This is additional to the current Free-account plan-use ineligibility; the SIWC route remains inactive.


## 2026-12-16T21:54+03:00 — Expanded public account/session and wire-contract checkpoint

The verified public APK source now confirms the JS account/session layer, account eligibility check, secure session restore, native credential renewal delegation, bearer/account headers, model catalog, requirements challenge, direct conversation request, SSE resume, file upload and history endpoints. The ordinary browser login uses the package-derived callback but does not include app_hash; that parameter is only built by a separate z=true first-party authorization branch.

The public DEX also contains wham/usage and wham/rate-limit-reset-credits/consume paths, but their callers and response semantics are not yet mapped. Account plan_type and model catalog are not quota evidence. The DEX debug run 49873947466 is still processing step 6; p68.f and DTO serializer companions remain open. No DSH provider runtime has been changed.

Next: recover p68.f and the exact serializer classes; trace wham/usage caller/decoder; inspect the DSH ordinary-chat provider and tool gateway. Keep the official OSS SIWC route inactive: the Free target is not listed as eligible, and repository license/program eligibility is unproven.



## 2026-12-16T21:57+03:00 — DSH host/provider seam and tool-parity assessment

Evidence: pinned upstream ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442; providers_api.dart blob 2f45666295b46e535a910769e29896ef729bb7f7; models_state.dart blob f0f133afbf3d63aa1197b27a1729aac76c2b13d1; auth bridge blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163; auth service blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6. Current qwen patch 0118 is the Codex-label regression patch, not a ChatGPT adapter.

### Generic provider path is insufficient for the consumer protocol
- The pinned DSH client ProviderApi enum exposes only openai-completions, openai-responses and anthropic-messages for hand-declared custom providers.
- ProviderProfile contains route/display name, protocol, base URL, API-key reference, static model list, headers, model overrides and default context/input metadata. It has no consumer-session object, account ID, token-refresh callback, sentinel challenge provider or custom transport lifecycle.
- Therefore a settings-only custom provider cannot implement the official Android ChatGPT consumer route. That route uses /backend-api/models, /backend-api/sentinel/chat-requirements and /backend-api/f/conversation, not the generic OpenAI Responses/Completions wire protocols. A separate Host-side adapter is required if the route proves viable.

### Existing subscription bridge is Codex, not ChatGPT
- The pinned appAuth bridge registers the llm-pi-ai/openai-codex and anthropic subscription routes through ctx.authorization.begin and stores their grants through the DSH credentials service. The current qwen patch 0118 explicitly changes the visible openai-codex label and tests from ChatGPT to Codex.
- The bridge's /backend-api/wham/usage call is attached to the openai-codex route. Its usage tests are explicitly mock-only and do not contact the service. This is adjacent evidence for the Codex adapter, not proof of ChatGPT Free message quota or eligibility. Keep it separate from the official Android ChatGPT session route.
- Patch 0117 adds ModelCapabilities parsing on the Dart client side. The hand-declared ProviderModelSpec does not carry this capability contract, and the earlier Host audit found no matching capability emitter. Do not mark tool support from provider/model names.

### Tool gateway parity gap
- DSH already has a shared Host tool registry and agent-loop pipeline; do not build a parallel registry.
- The inspected public ChatGPT Android conversation request builder sends user messages, model, parent, primary_assistant mode, stream and optional DIL settings; it does not include a DSH tools/function schema. Its event decoder suppresses tool-role messages and internal recipient-directed assistant messages rather than emitting generic external tool-call events.
- No source evidence currently shows that the public consumer conversation route can receive DSH tool definitions or return tool-call events to DSH. A text-only adapter would not satisfy the DSH shared-tool requirement. This is a confirmed gap in the inspected client contract, not proof that no other undocumented server contract exists.

### Decision and next work
- Do not wire ChatGPT into the generic custom-provider form or relabel openai-codex as ChatGPT.
- Continue the bounded DEX debug run for p68.f and serializer companions; trace the official APK's wham/usage caller/decoder separately from Codex; search the public ChatGPT modules for any external tool/function request contract; then decide whether a first-party consumer adapter can preserve DSH tools. No DSH runtime/provider source changed and no live account request was made.


## 2026-12-16T19:58Z — Quota endpoint request methods and DTO shape verified

From the already verified public DEX export (artifact 17024489686, SHA-256 `cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270`):
- `defpackage.yrp` coroutine case 4 builds `GET wham/usage`, adds request header `OAI-App-Brand: chatgpt`, and executes the request through the generic network client. No request body is set in this branch.
- `defpackage.u7y` coroutine default case builds `POST wham/rate-limit-reset-credits/consume`, serializes a `yle1` DTO containing exactly two string properties, and executes the request. The serializer companion/property names are not in the bounded export; the two values are passed from the caller as `q/r` strings.
- Both classes are synthetic multi-case coroutine dispatchers used for unrelated endpoints as well (yrp also contains compliance and aip/ledger calls; u7y also contains image-gen delayed accept, favorite-conversation and websites calls). Therefore the endpoint-bearing lambda class alone does not identify the feature/UI caller.
- No callsite for `new yrp(...)` or `new u7y(...)` is present in the selected source export, and no response decoder/caller was included. It is not yet known whether the usage response contains remaining messages, model-specific counters, reset timestamps, or whether the credit-consume endpoint is tied to ordinary chat limits.

### Next exact export
Add a reverse-reference pass over the full decompiled source roots for classes that instantiate `yrp` or `u7y`, and include the DTO serializer companions `xle1/wle1` plus relevant caller dependencies. Then trace the response decoder and the feature that calls each endpoint. Do not infer quota semantics from endpoint names or subscription UI strings.


### PKCE/app_hash callsite clarification — 2026-12-16

The normal browser login path through `k5j1` invokes the PKCE authorization builder with the `z=false` branch; that path does **not** add `app_hash`. The `app_hash` parameter is only added by a separate `z=true` flow (seen in another callsite such as `gcp0`). Keep these flows distinct; do not state that ordinary browser sign-in always sends app_hash.



## 2026-12-16T21:59+03:00 — Confirmed DSH Host adapter extension point; SIWC code used as static architecture reference only

Pinned upstream evidence: app/assets/engine/auth/siwc/provider.mjs, blob 4bfc70c5177e73ac5b9246bb12463404b5d6f712; app/assets/engine/auth/index.mjs, blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6; app/assets/engine/auth/bridge.mjs, blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163. These are source inspections only; SIWC remains inactive and no SIWC request or login was performed.

- The existing DSH custom Host adapter pattern is explicit: a provider module imports LlmAdapter from @deepseek-ai/dsh-llm, implements providerInfo/listModels/resolveModel/prepareCall/stream, and registers with llm.registerAdapter([providerId], adapter). It returns unregister/dispose/invalidate lifecycle hooks and uses AbortController/AbortSignal for request cancellation.
- The SIWC reference adapter maps the DSH message/tool model to the OpenAI Responses API: options.tools are converted to Responses tools; function_call output events become DSH tool-call blocks; tool results are replayed in the transcript. It also maps text/reasoning/usage events, image attachments, model catalog and typed errors.
- That reference is specifically tied to provider ID openai-siwc, API openai-responses, https://api.openai.com/v1/responses and the SIWC OAuth grant/plan-use permission. It is not the official Android ChatGPT consumer route and must not be activated for the current Free-account target.
- This confirms a reusable Host-side adapter seam and demonstrates how DSH's shared tool registry can be preserved when the upstream protocol has a real function-call contract. It does not solve the official consumer route: the inspected Android /backend-api/f/conversation builder has no external tools schema, and its decoder does not emit generic external function-call events. Therefore a ChatGPT-specific LlmAdapter can be designed, but complete DSH tool parity remains unproven.
- The ordinary custom-provider settings model remains a separate, insufficient path: only OpenAI Completions, OpenAI Responses and Anthropic Messages protocols are configurable, with static API-key references and headers; it has no consumer account/session lifecycle or custom streaming transport.

Next: recover the official DEX debug artifact and exact token exchange serializers; trace the official APK's usage endpoint caller; then determine whether any legitimate consumer endpoint exposes an external tool-call round-trip. Do not copy the SIWC adapter's OAuth scope or Responses endpoint into the Free consumer adapter.



## 2026-12-16T22:01+03:00 — Controlled orchestration candidate and app-replacement delivery boundary

### Tool support status — refine the blocker classification
The public Android client source still shows no native external tool/function schema or generic function-call event. However the owner-approved DSH goal explicitly permits a controlled orchestration adaptation for providers without native tool calling. Therefore absence of native tool calling is not yet a hard blocker.

Candidate to test (hypothesis, not implemented or confirmed): a ChatGPT-specific LlmAdapter can add a bounded, explicit tool protocol to the user-content instruction, parse structured tool intents from assistant text/SSE, emit standard DSH tool-call events, and dispatch only through the existing shared tool registry with schema/permission validation. Tool results may need to be sent back as explicit follow-up user messages in the same server-side conversation because the inspected public request builder sends user messages and uses server-managed conversation history. This changes role semantics and may expose orchestration text in the server transcript; test before adopting and disclose any fidelity loss. Preserve original DSH canonical history and tool-result provenance. Never execute arbitrary model text or unregistered tool names.

The DSH SIWC adapter is only a static architectural reference: it proves the Host LlmAdapter can emit tool-call blocks and use llm.registerAdapter, but its OpenAI Responses function-call contract and plan-use permission are not the Free consumer route. SIWC remains inactive.

### App replacement boundary
The owner-approved product goal says DSH is intended to replace the official ChatGPT app in the user experience, not to become a parallel optional client. The current canonical decision does not specify a same-package install/upgrade/signing mechanism, and the active protocol audit does not establish one. Do not assume either a new independent package identity or the official ChatGPT package/signature. Keep delivery/package/installer work separate and unresolved; do not change the device, install/uninstall apps, or modify package/signing configuration until the exact owner-approved mechanism is recovered and technically verified.

### Next work
1. Finish DEX debug run 49873947466 and recover p68.f plus auth serializers.
2. Reverse-reference yrp/u7y and export xle1/wle1 callers/response DTOs to understand usage/quota.
3. Design a mock-only controlled-tool orchestration prototype against the existing DSH LlmAdapter event contract; no live ChatGPT account request until its protocol and user interaction requirements are established.
4. Keep the delivery/package mechanism as a separate unresolved requirement.


### Quota HTTP-method correction — 2026-12-16

Withdraw the earlier classification of `wham/usage` as GET and `wham/rate-limit-reset-credits/consume` as POST. Both request builders call `vjc0.b(..., 23)`, which installs a synthetic `hb0(22)` callback that may set the method; `hb0.java` is missing from the current bounded export. `rjc0`'s initial GET default does not prove the final method. The reset-credit request definitely attaches a serialized `yle1` body; the exact method for both endpoints remains unresolved until `hb0` is exported.



## 2026-12-16T22:06+03:00 — DEX debug run 14 complete; expanded serializer and reverse-reference export queued

### Run 14 result
- Evidence repository: webmany1985-a11y/telefon-kanal, commit ba7d170ea9b1b8c2f12d0dc461adc3c72a038913.
- Workflow run 49873947466, job 153691332849: all 9 operational steps completed successfully, including APK verification, per-DEX JADX with --comments-level debug, source export, redaction/validation and artifact upload.
- Artifact 17038290516, 14,156,279 bytes, SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06. Extracted 6,005 ZIP entries.

### New auth findings from the debug method dumps
- AuthApiImpl method p68.f now has a recovered JADX debug method dump. It constructs the token endpoint https://auth.openai.com/oauth/token and executes through the ytp0 HTTP service using a request-builder lambda class tp and response continuation k68. The tp class itself was not selected in run 14, so exact request serialization/headers remain open.
- p68.d wraps the request and retries after invalid_dpop_proof by correcting the DPoP proof timestamp from the server Date header. This confirms DPoP clock correction/retry behavior in addition to the earlier error categories.
- p68.g constructs refresh DTO zvz0; the exact serialized request fields are now source-confirmed and implemented in patch 0135. Authorization-code: clientId/code/codeVerifier/redirectUri/optional authSessionLoggingId/grantType; refresh: clientId/refreshToken/grantType; revoke: clientId/token. Builders are tested; the actual DPoP-bound token exchange coordinator is still missing.
- p68.h issues POST https://auth.openai.com/oauth/revoke using a two-string DTO aic1. Its serializer companion zhc1/yhc1 remains to be exported.
- p68.a constructs the authorization-code DTO sn8; its generated serializer companions rn8/qn8 remain to be exported.
- The o68 coroutine debug dump confirms the revoke request body is serialized through aic1 and sent to auth.openai.com/oauth/revoke. No credential values were copied.

### Expanded evidence export
- Updated evidence-repo .github/scripts/chatgpt_apk_source_export.py at commit 134e892aaee475087cbefd6c588802ea4fc9181a (blob ae24c476da3104c9ea16096d54863a6e726d5e1f).
- Added exact classes tp, k68, i68, o68, aic1, sn8, zvz0, rn8, qn8, yvz0, xvz0, zhc1, yhc1, xle1, wle1, yrp and u7y; added a reverse-reference scan to include classes that instantiate/reference yrp/u7y in the full decompiled source roots.
- This triggered evidence workflow run 49880064056 (run number 15), currently in progress. It will validate the modified exporter and upload the targeted caller/serializer evidence.
- A local container.download syntax-check attempt was blocked because the raw URL had not been opened in the conversation; no script error was observed. The workflow run is the validation path. This was a tool limitation, not a workflow failure.

### Next
1. Poll run 49880064056; inspect the exported tp and serializer classes, plus reverse-reference callers for yrp/u7y and DTO serializers xle1/wle1.
2. Trace the official APK usage endpoint caller and response schema; keep Codex bridge mock parser separate from ChatGPT Free evidence.
3. After the auth/quota source audit is complete, prototype controlled tool orchestration against DSH LlmAdapter with mock-only tests. No live ChatGPT account request or DSH runtime change yet.



## 2026-12-16T22:08+03:00 — Token request headers and DPoP clock-skew retry detail from p68/k68 debug dumps

Run-14 artifact 17038290516 was inspected beyond the top-level p68 method dump. The exported k68 request continuation shows the actual token HTTP request builder behavior:
- Method is POST to https://auth.openai.com/oauth/token.
- It adds ChatGPT-Account-ID when an account ID is supplied, adds DPoP when a proof is available, and adds oai-uit: True.
- The request body is serialized through the supplied ltq0 serializer; if absent, an empty body serializer is used. The request is executed through the shared ytp0 HTTP service.
- Additional standard header constants are referenced through wrr and the DPoP proof through tnw; those small classes were not included in run 14 and are queued for a later exact-class export. Do not guess their values.

The p68.i/p68.d path confirms a specific refresh-only clock correction:
- It applies only when the request DTO is zvz0 (refresh token), and only for HTTP 400/401/403 with a response Date header and a server/local DPoP timestamp difference greater than 30 seconds in one direction or 300 seconds in the other.
- For the refresh request, error codes invalid_dpop_proof, refresh_token_reused and token_expired are considered, and HTTP 400 invalid_grant is also allowed into this clock-correction branch.
- The implementation updates the DPoP time offset from the server Date and retries the refresh request once. This does not mean every invalid_grant is a clock error; it means an invalid_grant from this refresh path is not by itself enough to rule out DPoP clock skew. Compare the response Date and DPoP iat before diagnosing.

Run 15 exporter is already in progress and includes tp, k68, i68, the OAuth DTOs/serializers and yrp/u7y reverse references. A subsequent exact-class pass may be needed for wrr, tnw, vnw and the feature-flagged request interceptor r3f1. No DSH runtime changes or live account calls.


## Superseding checkpoint — 2026-12-16T20:25Z — DEX debug export #16 succeeded; OAuth token lifecycle endpoints recovered

### Evidence integrity
- Evidence repo `webmany1985-a11y/telefon-kanal`, main SHA `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913`; workflow run `49873947466`, job `153691332849`, SUCCESS.
- Artifact `17038290516`, 14,156,279 bytes, SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06` (matches GitHub artifact digest).
- Base APK SHA remains `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 11 DEX processed; JADX emitted 89,554 Java files. Nine DEX exited nonzero with 2,536 aggregate decompilation errors; classes10/11 exited cleanly. This is broad, imperfect decompilation, not 100% clean output.
- Exported 5,988 priority/package/dependency source files. Local SHA verification: 5,988/5,988 match, zero missing, zero mismatches. Local conservative secret scan found zero JWT-shaped strings, bearer literals or refresh/access-token assignment literals; GitHub redaction/validation step succeeded.

### Token endpoint and request details recovered from debug dump
- `p68.f` now has a recoverable instruction-level debug dump. Both authorization-code exchange and refresh-token grant use **POST `https://auth.openai.com/oauth/token`**. This is distinct from the newer OSS SIWC endpoint `https://auth.openai.com/api/accounts/oauth/token`.
- Request body is a Kotlin-serialized `ltq0` DTO (JSON path via `nrt0.w`), not the OSS SIWC form-encoded request. Request builder `k68` sets POST, a DPoP proof header, optional `ChatGPT-Account-ID`, `oai-uit: True`, default header presets `wrr.h/d/i` (plus optional `wrr.a`) and a retry policy. The DPoP proof is generated by coroutine/helper `tp` (source still missing from export). No bearer Authorization header is added in the visible token-exchange builder.
- Authorization-code DTO `sn8` carries client ID, code, PKCE verifier, configured redirect URI, optional auth-session logging ID and default `grant_type=authorization_code`. Callsite mapping is confirmed; exact serialized JSON property names await companion `qn8/rn8`.
- Refresh DTO `zvz0` carries two string values and defaults `grant_type=refresh_token`; `p68.g` constructs it and passes the account ID separately for the optional `ChatGPT-Account-ID` header. Exact serialized property names await `xvz0/yvz0`.
- Refresh retry: `p68.d` applies only to `zvz0` refresh requests. For selected DPoP/refresh errors (`invalid_dpop_proof`, `refresh_token_reused`, `token_expired`) with a response Date header and skew beyond +30s or -300s, it adjusts the DPoP clock offset and retries once. It does not blindly retry all `invalid_grant` responses.
- Revocation: `p68.h` / `o68` confirms **POST `https://auth.openai.com/oauth/revoke`** with a two-string JSON DTO `aic1`; exact field names/order await serializer `yhc1`. No DPoP header is visible in that revocation builder.

### Still unresolved / next exact work
- Missing source classes/companions: `tp`, `wrr`, `hb0`, `qn8`, `rn8`, `xvz0`, `yvz0`, `yhc1`, `xle1`, `wle1`; export them with targeted `--single-class` passes where normal JADX output is absent.
- Quota endpoints: `wham/usage` and `wham/rate-limit-reset-credits/consume` request builders both pass through `vjc0.b(...,23)` / `hb0(22)`; final HTTP methods remain unresolved until `hb0` is recovered. Reverse-scan the full normal decompile output for instantiating callers of `yrp` and `u7y`, then export response DTOs and UI/service callsites. Do not infer quota semantics from endpoint names.
- Auth-code, refresh and revoke token DTO fields are source-confirmed and have pure builders in patch 0135. Reset-credit DTO remains open. No live auth/token request, no account credentials, no live inference and no production DSH Consumer provider registration yet.


### Targeted DEX analysis run #17 — 2026-12-16T20:28Z

Evidence repo commit `de2fb6831b04ad1057d7cc45a97fe609c530b9a5` added read-only workflow `.github/workflows/chatgpt-apk-targeted-analysis.yml`; run `49881258447` is `in_progress`. It reassembles and verifies the same base APK, uses JADX 1.5.7 `--single-class` debug (and fallback when needed) for missing `tp/wrr/hb0/qn8/rn8/xvz0/yvz0/yhc1/xle1/wle1`, and generates a DEX call graph to identify callers of `yrp/u7y`. This is evidence tooling only; no DSH source changed. Poll this run and validate the artifact before proceeding.



## 2026-12-16T22:13+03:00 — Corrected Android consumer API base host

The public APK's OAIAuthenticationController constructor defaults its baseUrl to https://android.chat.openai.com on native platforms and https://chatgpt.com on web platforms (unless an explicit baseUrl override is injected). It constructs the HTTPClient from that baseUrl. ChatGPTConversationApiClient/ChatGPTDirectResponseClient use the session apiService, so the inspected Android account-check, model catalog, sentinel requirements, conversation, history and file routes are relative to the native default host https://android.chat.openai.com. OAuth token exchange remains on https://auth.openai.com.

Do not copy the DSH openai-codex bridge's https://chatgpt.com host into the Android consumer adapter: that is the Codex/web route and is separate evidence. Also do not classify the separate android.chat.openai.com/ces/v1 string as an inference endpoint; its purpose remains unknown.


### Credential-store layer distinction — 2026-12-16

There are two distinct storage layers and they must not be conflated:
- Auth0 SDK token cache: `com.auth0.authentication.storage`, obtained with Android `Context.getSharedPreferences(name, 0)`; DEX source shows access_token, refresh_token, id_token, token_type, expires_at, scope, refresh bookkeeping and key_pair_alias keys.
- Valdi `OAICredentialStore`: namespace `com.openai.valdi.authenticated_session`, implemented as `PersistentStore` with `enableEncryption: true`, `disableBatchWrites: true`, userId and foreground access policy. It stores a bootstrap credential record containing either nativeSessionId or accessToken, plus account/session metadata. Web uses memory storage; if secure native storage is unavailable, Android fails closed with OAIUnavailableCredentialStore.
The DPoP private key is separately managed through Android Keystore. Do not describe the Valdi encrypted store as the same thing as the Auth0 SharedPreferences cache.



## 2026-12-16T22:13+03:00 — Capability contract needs native-versus-orchestrated tool distinction

Patch 0117 currently defines ModelCapabilities.toolCalling as supported/unsupported/unknown, alongside streaming, cancellation, imageInput, fileInput, reasoning and contextWindowTokens. It has no field describing whether tool execution is native model function-calling or DSH-controlled orchestration.

If the ChatGPT consumer adapter uses the approved prompt/parse/dispatch/follow-up orchestration candidate, do not report native toolCalling=supported. Keep native toolCalling unsupported (or unknown until verified) and extend the provider-neutral capability contract with an explicit mode/capability such as toolCallingMode=native|orchestrated|unsupported|unknown or toolOrchestration=CapabilitySupport. The UI can then truthfully distinguish model-native function calling from DSH-managed orchestration. This is a design requirement, not yet implemented.


### Concurrent full-source reverse-reference export — 2026-12-16T20:35Z

Evidence repo commit `134e892aaee475087cbefd6c588802ea4fc9181a` (message: `audit: export auth serializers and usage endpoint callers`) already added exact auth serializer classes and a reverse-reference scan for `yrp/u7y` instantiating/caller source. Its per-DEX workflow run `49880064056` is `in_progress`. This run complements the targeted single-class/call-graph workflow `49881258447`; do not repeat or modify the source exporter until run 49880064056 artifact is inspected.


### Android OAuth redirect probe #18 — 2026-12-16T20:38Z

Run `49882095050` completed SUCCESS. One non-interactive GET to `/api/accounts/authorize` used the public Android client ID, standard auth-code/PKCE parameters and independent loopback redirect `http://127.0.0.1:1455/auth/callback`; no credentials/cookies were sent, redirects were not followed and login was not completed. Server returned HTTP 400 JSON, 160 bytes, no Location. The workflow retained only status/content-type/body SHA and deleted the body, so the OAuth error code/description is unknown. This does **not** prove redirect URI rejection or client rejection. A revised diagnostic run will retain only sanitized JSON `error`/`error_description` fields.



## 2026-12-16T22:17+03:00 — Keep historical SIWC invalid_grant separate from ChatGPT native refresh recovery

The historical HTTP 400 invalid_grant events in the DSH ledger belong to the earlier SIWC authorization-code exchange path, not to the new public Android ChatGPT consumer route. The newly recovered public Android AuthApiImpl clock-correction retry is explicitly limited to the refresh-token DTO zvz0 and depends on a server Date/DPoP timestamp skew; no equivalent automatic retry for the authorization-code DTO sn8 is confirmed.

Therefore this new source finding does not explain or reclassify the old SIWC invalid_grant events. Do not attribute them to DPoP clock skew or Free entitlement without matching request type, DPoP iat, server Date and error evidence. Keep SIWC inactive and keep its historical failure record unchanged.


## Superseding checkpoint — 2026-12-16T20:45Z — Targeted DEX analysis #17 recovered serializers, request attributes and quota callers

- Run `49881258447` SUCCESS; evidence commit `de2fb6831b04ad1057d7cc45a97fe609c530b9a5`; artifact `17038352455`, 7,784,731 bytes, SHA-256 `bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f`. Base APK SHA verified. Ten targeted class files emitted and 10/10 source hashes match; zero missing/mismatches. Conservative local scan found no JWT, bearer, token-assignment or API-key patterns.
- `hb0` case 22 is a no-op (only references `vjc0.a`). `rjc0` defaults to GET; `vjc0.b` sets path/adapter attributes but not method. Therefore `wham/usage` is GET/no body; `wham/rate-limit-reset-credits/consume` is GET with serialized JSON body. The latter is unusual but verified; do not relabel it POST based on the endpoint name.
- `wle1` serializer confirms reset-credit JSON fields `redeemRequestId` and nullable `creditId`.
- `xvz0` confirms refresh JSON fields `clientId`, `refreshToken`, optional/default `grantType=refresh_token` (default may be omitted by serializer).
- `qn8` confirms auth-code JSON fields `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, optional/default `grantType=authorization_code`.
- `yhc1` confirms revoke JSON fields `clientId`, `token`.
- `wrr` is a Ktor request-attribute registry, not HTTP header constants: NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, NoHttpLogging, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity, BodyIntegrityCheck. `k68` sets NoIntegrityCheck, ManualUnauthorizedHandling, NoHttpLogging, and conditionally NoAuth; actual visible headers remain DPoP, optional ChatGPT-Account-ID and oai-uit: True.
- `tp` case 5 generates the DPoP proof by calling `oy2.a(url, j68(... nowEpochSeconds ...))` using the p68 clock provider. Some JADX errors remain in tp/hb0 but the relevant cases were recovered.
- DEX call graph now identifies caller methods: `yrp` constructors are called by `lsp.a`, `zne1.b`, `gq81.H`, `kaa.invokeSuspend`, `z880.a`; `u7y` constructors by `nh71.p`, `q8y.L`, `ytj0.O`, `lhi0.v`. Caller source still needs export/inspection to determine constructor case and feature semantics.
- The full-source reverse-reference export run `49880064056` remains in progress; use it first. If caller files are absent, extend targeted workflow with the nine caller classes above.



## 2026-12-16T22:22+03:00 — Run 17 resolves quota HTTP methods and serializer fields; correct wrr interpretation

Evidence artifact: webmany1985-a11y/telefon-kanal workflow run 49881258447, artifact 17038352455, 7,784,731 bytes, SHA-256 bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f. Targeted single-class JADX export and full DEX callgraph completed; callgraph exit code 0.

### Quota request methods and body
- yrp.invokeSuspend issues GET /backend-api/wham/usage and explicitly sets OAI-App-Brand: chatgpt. This is now confirmed from the caller method, not inferred from the request builder default.
- u7y.invokeSuspend issues POST /backend-api/wham/rate-limit-reset-credits/consume. It explicitly sets zic0.c (POST), serializes a yle1 DTO, and the wle1 serializer defines redeemRequestId (required string) and creditId (nullable string).
- The usage response decoder/caller semantics, reset-credit response meaning, and Free-plan eligibility remain unknown. The DSH Codex bridge's mock parser is not proof of the Android Free response.
- DEX callgraph identifies constructor callers: yrp from lsp.a, zne1.b, gq81.H, kaa.invokeSuspend and z880.a; u7y from nh71.p, q8y.L, ytj0.O and lhi0.v. Caller source export is pending from run 15's reverse-reference scan; no UI meaning inferred yet.

### Auth serializer details
- qn8 serializes the authorization-code request fields clientId, code, codeVerifier, redirectUri, optional authSessionLoggingId and optional grantType (default authorization_code).
- xvz0 serializes refresh fields clientId, refreshToken and optional grantType (default refresh_token).
- yhc1 serializes revoke fields clientId and token.
- The targeted exporter had partial JADX exits for tp/hb0/qn8/wle1 but produced Java files; callgraph succeeded. These are source artifacts, not runtime tests.

### Corrected wrr interpretation and DPoP path
- wrr is not an HTTP-header constants class. It defines typed Ktor request attributes: NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, NoHttpLogging, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity and BodyIntegrityCheck, plus host allowlists.
- The k68 request continuation sets several wrr attributes; the actual OAuth token headers separately confirmed are ChatGPT-Account-ID (when supplied), DPoP and oai-uit: True.
- tp.invokeSuspend case 5 creates a DPoP proof by calling oy2.a(endpoint, j68(nowEpochSeconds)) and returns tnw. The proof/key helper classes oy2, tnw and vnw still need exact export; do not infer their full JWT/nonce behavior from the callsite alone.

Next: inspect run 15 caller-source output; export oy2/tnw/vnw and request policy helpers; trace the wham/usage response decoder and UI caller; then prototype the DSH adapter with mock-only tests. No live account request or DSH runtime change.


### OAuth redirect probe #19 — structured error fields still unavailable

Run `49882784039` completed SUCCESS with the improved parser. Same one-shot, no-credentials/no-cookies/no-redirect request returned HTTP 400 JSON, 160 bytes, no Location; body SHA is unchanged from run #18: `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9`. The response parser found no top-level `error` or `error_description`; classification remains `oauth_error_unspecified`. This still does not establish redirect URI or client rejection. One final diagnostic should capture a sanitized, bounded response-body excerpt (no raw headers/cookies) to identify the actual error.


### OAuth probe parser follow-up — 2026-12-16T20:48Z

The evidence repo already received concurrent fixes `707e030f1df5501a318a4b6979fe7224bec2fcbe`, `2ff3a152711cfd5dd41e10292faff05b757ad054`, `e3f52253c28b1bcc7acb42e6da3cdb67e13d16bd` to safely parse nested OAuth error fields and correct response redaction. New probe run `49883819349` is queued. Do not duplicate or overwrite this workflow change; inspect its sanitized artifact/result when complete.


### OAuth redirect probe #20 — authorize request rejected, parameter still unknown

Run `49883819349` SUCCESS. The sanitized response now reveals nested `error.code=invalid_authorize_request`, `error.message=Invalid authorize request`, with nested keys `code,message,param,type`. The body SHA is unchanged; HTTP 400, no Location, no credentials/cookies, no redirects/login. This proves the constructed authorize request is rejected, but the exact invalid parameter is not yet known because `error.param` and `error.type` were not retained. One final diagnostic will capture only those two safe fields; do not conclude redirect URI mismatch until param confirms it.


### Superseding source finding — exact native OAuth client and callback recovered (2026-12-16 22:33+03:00)

- The official Android OAuth client ID is now source-confirmed as `app_xwBKzt04752TTSfXnki17hmB`: `t9h.e` supplies the value; `z68` passes it as `ib8.a`; `zsq0.b` writes `ib8.a` to the authorization request's `client_id` parameter. This is a public OAuth client identifier, not a credential/secret.
- The callback is package-derived in `z68`: `{application.packageName}://auth.openai.com/android/{application.packageName}/callback`. For the audited package `com.openai.chatgpt`, the resulting URI is `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`.
- `zsq0.b` constructs authorization-code + PKCE S256 with random state/nonce/verifier, audience `https://api.openai.com/v1`, scopes from `ib8.j`, app version, locale and Android device ID. When its app-specific flag is enabled, it adds issuer, login/condense hints and an optional `app_hash` derived from package name plus signing-certificate data. The presence of this request parameter does not prove server acceptance or replace Play Integrity.
- Source hashes from run #14 index: `t9h.java` c5ee637443c7572f4184e3c12614afbc3367e69fe0c279d0bfedeea421077d5c; `z68.java` b0cbb29e2627dd1ed03b0d346aa53c5a1e8156e3d0be48add5cb2e41974513e5; `ib8.java` 46efb61376a0a46cd65506f78b2ee3ceadc8738830dccdb6bc1d31e3d8083418; `zsq0.java` 26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b. This supersedes the earlier "exact OAuth client ID unresolved" statement.
- A prior unauthenticated, no-cookie, no-redirect authorize probe using the public Android client configuration returned `invalid_authorize_request`; the rejected parameter is still unknown. Do not claim callback/client rejection until the sanitized `error.param` and `error.type` are recovered. No user login or credentials were used.


### OAuth authorize probe #21 — generic invalid request; official request builder recovered

Evidence run `49884436796`, artifact `17039082526` (ZIP SHA-256 `84f1c21e01b0cdbce5d59bfd5e0bb8ca7469c743c5cbb584cba12ef0596634f4`). Response HTTP 400 JSON: `invalid_authorize_request`, message `Invalid authorize request`, type `invalid_request_error`, param absent/null. No credentials/cookies/redirects/login; same 160-byte body hash as earlier probes. This does not prove redirect URI rejection or client denial.

Static run #14 sources `ib8/t9h/z68/zsq0` show the official callback is package-derived (`packageName://auth.openai.com/android/packageName/callback`), and the real authorize request includes app-version, locale, Android device ID, issuer, screen hint, Hydra flow and a package/signing-certificate-derived `app_hash` (plus optional workspace/capability values). The app generates PKCE verifier/state/nonce from 32 random bytes in Base64URL; the probe used a loopback redirect and hex state/nonce. Thus the probe was not equivalent to the official app flow. No more live authorize probes or app-identity spoofing. Next: inspect helper export run `49884093134` and full-source caller export run `49880064056`; keep DSH runtime unchanged until the supported external-auth route is established.



## 2026-12-16T22:35+03:00 — DSH Host credential storage posture and current evidence runs

The DSH Host credential service used by AuthBridge is file-backed: credentials-local writes grant payloads to $DSH_HOME/.credentials.yaml as plaintext YAML. The Android app manifest explicitly documents “The rootfs contains plaintext credentials; exclude it from Android backup” and sets android:allowBackup=false. The file is inside the app-private rootfs and excluded from Android backup, but it is not application-level encrypted.

This is separate from AppSecureStorage/ProviderKeyVault, which uses flutter_secure_storage backed by Android Keystore on Android and keeps a secure copy of custom provider API keys before re-pushing them into the Host store. Do not describe the Host YAML as encrypted. For the ChatGPT consumer route, keep the DPoP private key inside Android Keystore and store only its alias in the Host credential record; refresh/access tokens would follow the existing app-private Host credential-store posture unless a dedicated encrypted credential provider is implemented. No secrets were copied into project docs.

Current evidence runs: full caller-source export run 49880064056/job 153712938232 has completed decompilation/source export and is in redaction step 8; targeted DPoP helper export run 49884093134/job 153727227524 is in single-class debug step 6. Run 17 artifact 17038352455 already confirms quota methods, auth DTO serializers and the wrr request-attribute registry. No DSH provider runtime, device, account or settings changes.


### Run #15 and run #21 results — caller mapping and DPoP

Run #15 `49880064056` / artifact `17039468587` (SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`) completed. 11 DEX, 89,554 source outputs; 9 DEX had JADX exit 3 (2,536 decompilation errors), 2 exit 0. Selected index: 6,247 files, all hashes verified, no redaction scan hits. Treat as partial decompilation, not full clean decompile.

Caller mapping is now confirmed: `zne1.b` uses `yrp(byte 4)` for GET `wham/usage`, no body, and caches `soe1` in `kqe1`; response serializer/field names remain missing. `ytj0.O` uses `u7y(byte 3)` for POST `wham/rate-limit-reset-credits/consume`, body `redeemRequestId=bvt0.b`, `creditId=bvt0.a`. Response statuses: `reset`, `nothing_to_reset`, `no_credit`, `already_redeemed`, `unknown`. Other `u7y` callers are separate routes, not quota consume.

Run #21 `49884093134` / artifact `17041272137` (SHA-256 `308ede7d008c38ce18ddc8e62c143e7e890425a241491988a7f5661a3a367cdc`) exported 17 classes, all hashes verified, callgraph exit 0. DPoP: AndroidKeyStore EC P-256 key, alias persisted under `openai.login.dpop.`; SHA256withECDSA signature; proof inputs include method, normalized URL, JTI, optional access-token hash, iat and public JWK; `k68` attaches DPoP header. Clock offset correction/retry is present in refresh path. Separate 32-byte Base64URL lookup-key nonce validation is confirmed, but its caller/transport is not. Standard DPoP-Nonce transport remains unresolved.

Integrity is not one mechanism: conversation token generator `dgt`, request-level `p8e` X-Sentinel-Payload, and device-integrity `/sentinel/chat-requirements` + `/playintegrity` are distinct client-side flows. Server enforcement per endpoint is not proven. Next: targeted export the missing classes listed in the gap matrix; then close the static auth/integrity and quota response-schema gaps. No DSH runtime/device changes.


### Public package acquisition — in progress

The 2026-12-16 integration decision requires the public `com.openai.chatgpt` package; the internal package is not the implementation target. Found APKPure candidate `1.2026.342` / versionCode `2634224`, 143.3 MB XAPK, reported SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`, signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. APKMirror 1.2026.328 corroborates the signer fingerprint but is an older build.

Read-only acquisition workflow created in evidence repo: `.github/workflows/chatgpt-public-apk-acquisition.yml`, commit `4ded9af2b5aa93091e93c8a7c5ba199178eb14e1`, run `49888299556` currently in progress. Next: inspect the artifact, verify package/version and every split signature, then enumerate/decompile the public APK's DEX. Do not treat the candidate as verified yet; no installation or DSH runtime change.

## Superseding checkpoint — 2026-12-16 — public release verified; conversation export in progress

### Repository and evidence state
- Primary repo webmany1985-a11y/qwen, branch dsh-go-russian-integration; last recorded HEAD 05615c58ef0c2a8ca6d03a62cb7195b22ec86d00 before this checkpoint-only update. All recent primary-repo changes are documentation only; no DSH source/runtime changes.
- Public package acquisition run 49888299556 succeeded. Verified XAPK SHA-256 0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11; 20/20 split APK signatures valid and match the expected signer; package com.openai.chatgpt, version 1.2026.342, versionCode 2634224, 11 DEX. Public base SHA a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030 differs from the earlier base container SHA 99dd..., but corrected DEX comparison run 49889565637 proves all 11 DEX payloads identical (11/11, 0 different, 0 missing). Prior DEX source findings apply to the public release.
- Targeted run #22 49887375620 completed SUCCESS: artifact 17042277095, 31/31 source hashes verified, callgraph exit 0, secret scan zero hits; 14 classes exited JADX 3 but emitted source, 17 exited 0. Corrections: jnb0 is a coroutine lambda, not a DTO; gy2 is a clock helper, iy2 is the signing coroutine; roe1 wraps missing qoe1; gaz validates the 43-char Base64URL challenge and calls oy2.c.
- Run #23 49892544896, job 153757087883, is in progress at targeted decompilation. It adds conversation/network/quota classes cpu/vav/f1t/lmc/m1t/l2b/u4t/k1t/soe1/qoe1/np/gcp0/rcp0/rg8/ConversationStreamingService, while repeating the previous 31 targets. No artifact yet; do not start an overlapping run.

### Confirmed protocol and architecture facts
- Android consumer API base is https://android.chat.openai.com; OAuth token host is https://auth.openai.com. Do not reuse the Codex/web chatgpt.com host.
- OAuth client ID and package-derived callback are source-confirmed; PKCE S256 and token DTO serializers are mapped. DPoP uses Android Keystore EC P-256, ES256 JWS, SHA256withECDSA, DER-to-JOSE raw R||S conversion, and bounded refresh clock correction from HTTP Date. The lookup-key nonce is a separate 32-byte Base64URL operation.
- Conversation architecture partially mapped: coordinator supports stream/steer/poll; /backend-api/conversation and /backend-api/f/conversation[/prepare|resume|steer] paths are present; SSE events and a separate Conduit prepare/token path are evidenced. Local coroutine/service cancellation is confirmed; remote cancellation endpoint and complete request/event schema remain unknown.
- DSH generic custom-provider profiles cannot implement the consumer protocol. Use the Host LlmAdapter seam, not openai-codex or historical SIWC. DSH's shared tool registry is mandatory. Native external tool schema/events are not evidenced; owner-approved bounded prompt/parse/dispatch/follow-up orchestration through the shared registry is a candidate, not implemented. Capability metadata must distinguish native from orchestrated tool calling.
- DSH Host credentials-local writes generic grants to app-private plaintext $DSH_HOME/.credentials.yaml (mode 0600, not application-level encryption). The app-side secure vault only covers custom API keys. Official app token cache, Valdi encrypted credential store and DPoP Keystore key are distinct layers; design a dedicated secure OAuth credential path before persisting a ChatGPT refresh token.
- Product goal: DSH replaces the official ChatGPT app in the user experience. Exact technical package/installer/signing/data-migration mechanism remains unrecovered; do not infer or change device state.

### Next work
1. Poll run #23 and inspect its artifact, hashes, callgraph, redaction and decompilation exits.
2. Add only still-missing classes after reviewing run #23: first-party challenge/DTO/serializer helpers (eaz/fxk0/axk0, np/dw, fg8/eg8), usage serializer descriptors (bne1/lle1/ape1/zme1/ine1), DPoP serializers/key wrapper (p171/pby0/oby0/sby0/rby0) and remaining integrity payload classes. Do not repeat already verified sources.
3. Close conversation request/response, SSE/Conduit handoff, remote cancellation, attachments and error mapping. Then build mock-only Host adapter/tool-orchestration and secure-storage tests before any live account attempt.
4. No live login/generation, app installation, uninstallation, account/region/network/time/VPN/settings changes, or package/signing changes without explicit owner direction.


## Recovery checkpoint — 2026-12-16T20:18:40.952Z — chat continuation after interruption

- Reopened the owner-approved controlling decision, active task, unified multi-model decision, APK audit checkpoint, approved provider roadmap and prior execution plan. The 2026-12-16 ChatGPT integration decision supersedes the older SIWC/Anonymous instructions in the historical plans; active route is official Android APK architecture research, then a genuine ChatGPT Free consumer adapter in ordinary DSH chat. DSH remains a multi-provider workspace.
- Primary repository/branch: webmany1985-a11y/qwen / dsh-go-russian-integration. Branch ref resolves to HEAD `0a6e09deece753ae9b3f3cbc7ceea85c270a5946`. Compare from prior documented checkpoint `05615c58ef0c2a8ca6d03a62cb7195b22ec86d00`: ahead 4, behind 0; changed paths are only `DSH-CHATGPT-ACTIVE-TASK.md` and `DSH-SESSION-LEDGER.md`, documentation-only. Combined status has no status records; no push workflow runs were returned for this documentation-only HEAD. This does not constitute a source/runtime test.
- Latest official APK evidence run #23: evidence repo `webmany1985-a11y/telefon-kanal`, run `49892544896`, job `153757087883`. At 2026-12-16T20:18:40.952Z job remains `in_progress`; steps 1–5 passed, step 6 (targeted auth/quota/conversation class decompilation) is running, callgraph/redaction/artifact steps 7–9 are pending, and no artifact is published. A job-log retrieval returned Azure `BlobNotFound` (HTTP 404); this is a log-availability limitation, not a workflow failure. No duplicate run started.
- Confirmed current evidence remains: public ChatGPT Android 1.2026.342 package/split signatures verified; all 11 public DEX hashes match the previously analyzed DEX (11/11). OAuth client ID and package-derived callback are source-confirmed; PKCE, token DTOs, DPoP Android Keystore P-256/ES256, account usage endpoint and partial SSE/Conduit architecture mapped. Conversation body/event schema, remote cancellation, full auth/session bootstrap, usage serializer semantics, Free entitlement and live generation remain unresolved. No DSH provider adapter exists yet.
- DSH Host generic OAuth grants currently persist in app-private plaintext `$DSH_HOME/.credentials.yaml` (mode 0600, not app-level encrypted); a dedicated secure ChatGPT credential path is a prerequisite before storing refresh tokens. DPoP private key must remain Android Keystore-backed.
- Superseding next step: continue polling run #23; inspect its artifact/source hashes/callgraph/redaction/decompilation exits on completion. Then export only remaining missing DTO/serializer/integrity classes, close protocol gap matrix, and only then implement mock-tested adapter/storage in the ordinary chat. No live login/generation, APK installation, device/account/settings changes, app-identity spoofing or attestation bypass was performed.


## DSH runtime foundation audit — 2026-12-16T20:20:39.055Z — pinned upstream source review

The localization repository stores the DSH implementation as an ordered patch stack, not as a checked-out `app/` source tree. Direct fetches of `app/lib/...` from this repository returned 404; the controlling workflow `.github/workflows/dsh-go-russian-apply.yml` confirms that it checks out pinned upstream ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442, applies 118 ordered patches, then applies transforms. The following source findings are therefore attributed to the pinned upstream baseline; the full patched tree has not been rebuilt in this session and no claim is made that every patch leaves these files unchanged.

Verified baseline files and blob SHAs:
- `app/lib/state/chat_state.dart` — `be9f80887cc0917668c9664dcc23f9c3c0622159`: ordinary DSH `send()` owns optimistic pending prompts, stages attachments, delivers with now/steer/queue/interrupt semantics; `_stop()` calls `client.cancel(sessionId)` and waits for stop settlement; `setModel()` calls `client.setModelResult(sessionId, provider, model, reasoningEffort)`. This is the existing ordinary-chat seam for provider switching and cancellation.
- `app/lib/state/models_state.dart` — `f0f133afbf3d63aa1197b27a1729aac76c2b13d1`: model catalog comes from the active Host `session/modelCatalog` and is refreshed on provider/credential/adapter changes.
- `app/lib/state/providers_state.dart` — `868f5486f298f0e9c4da2bc853bc71ab64ad08c6`; `app/lib/state/provider_backend.dart` — `bd034252d1c8af0d20b9cf788c7392c59dbbab4e`: app custom-provider profile layer exposes OpenAI Completions, OpenAI Responses and Anthropic Messages configuration. This is not a consumer ChatGPT account/session/DPoP adapter.
- `app/lib/state/attachments.dart` — `3410036454f1af430184961ec37ccf5ff67b9829`: images are sniffed from bytes and may be sent inline (PNG/JPEG/GIF/WebP); non-images are staged/uploaded. Baseline limits include 20 MiB inline image, 200 MiB file, 9 attachments and 400 MiB aggregate message bytes. The ChatGPT adapter must map only modalities the official consumer route is proven to accept.
- `app/lib/secrets/secure_storage.dart` — `54cbd7ec474927e47fbfee84c26058f98de97c9c`; `app/lib/state/provider_keys.dart` — `887d5b73aecbc08d6c900e3f3a658d34a2cbf2ae`: Android secure storage is available through flutter_secure_storage/Keystore-backed storage for the app's local custom-provider API-key vault. The vault is only a recovery copy; request-serving credentials remain in Host `credentials-local`. Do not store ChatGPT refresh tokens only in the Host plaintext YAML without an explicit secure backend design.
- `app/lib/state/account_state.dart` — `6eac7796856606d97e5b886b8e336531b9ffd9d9`: the baseline account state file is DeepSeek-specific; it is not a reusable ChatGPT consumer account implementation.
- `app/assets/engine/auth/bridge.mjs` — `8ff4aeb7b099fbb2f06d222e95cdbf662a438163`; `app/assets/engine/auth/index.mjs` — `78c3e9db53ca2d3df40f07ad704864f1789a20e6`: the existing auth bridge handles `openai-codex` and Anthropic via pi-ai grants; its Codex usage route uses `chatgpt.com/backend-api/wham/usage`, so it is not the Android consumer ChatGPT route (`android.chat.openai.com`).
- `app/lib/state/sessions_state.dart` — `75b4d87ba54d6dcea6bb982f9c2c090353db2008`: DSH maintains a durable canonical session list and restores the active conversation independently of provider session state.

Assessment: the pinned baseline already has the ordinary chat, DSH-owned session/history, model selection, streaming event handling, cancellation and attachment foundations. A new consumer-specific Host `LlmAdapter` plus account/session lifecycle and secure credential integration is still absent. The adapter must not be added as a generic custom-provider profile or mapped onto `openai-codex`. Patch-stack interaction and the fully assembled patched tree remain to be verified before implementation.

Run #23 status at 2026-12-16T20:20:39.055Z: evidence repo `webmany1985-a11y/telefon-kanal`, run `49892544896`, job `153757087883`; steps 1–5 passed, step 6 targeted decompilation remained `in_progress`, steps 7–9 pending, no artifact. No duplicate workflow started.


## Artifact #22 independently verified — 2026-12-16T20:22:31.401Z

Downloaded artifact `17042277095` (run `49887375620`) and verified outer ZIP SHA-256 `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; ZIP integrity passed. Base SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX listed; callgraph exit 0. All 31 Java source files emitted (16 JADX exit 0; 15 exit 3 with output). Source index independently verified 31/31 after correcting a local verifier path mapping that had incorrectly retained the stripped `audit/` prefix; 0 missing/mismatch. Independent conservative secret scan: 0 JWT-shaped literals, 0 bearer-token literals, 0 access/refresh assignment literals.

New confirmed details: `gaz` requires a 43-character Base64URL lookup-key challenge and calls `oy2.c`; `oy2.c` validates a canonical 32-byte Base64URL nonce, constructs public EC JWK and invokes the signing-key service; `tp` case 5 creates a DPoP proof from URL plus p68 `nowEpochSeconds`. `qby0` defaults `typ=dpop+jwt`, `alg=ES256`; `tby0` is the DPoP payload DTO but companion serializer mapping remains missing. `jnb0` is a synthetic coroutine dispatcher (not a DTO) and calls `gcp0`/ `np`/ `dw` with `rg8`/ `gg8`/ `oy2`; run #23 targets these unresolved request/response classes. `gg8` is a sealed auth-method type; `ki8` lists Email/Google/Phone/Apple/Microsoft. `wle1` fields are `redeemRequestId` and nullable `creditId`; `roe1` delegates to missing `qoe1` serializer, so usage response remains open. Full evidence is appended to `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`.

## Superseding checkpoint — 2026-12-16T20:22Z

- HEAD at the start of this checkpoint sequence: `17499b02f585155a51df314eda8ba1e376d3977a` on `dsh-go-russian-integration`. The following commits in this sequence are documentation-only; re-read the branch HEAD before the next implementation step.
- Run #23 (`webmany1985-a11y/telefon-kanal`, run `49892544896`, job `153757087883`) remained in progress at targeted decompilation; no artifact was available and job-log retrieval returned `BlobNotFound` while the job was running.
- Run #24 (`49896080851`) was queued behind run #23 by the workflow concurrency group. It targets only 19 classes not in run #23: `eaz`, `fxk0`, `axk0`, `dw`, `p171`, `pby0`, `oby0`, `sby0`, `rby0`, `bne1`, `lle1`, `ape1`, `zme1`, `ine1`, `kte1`, `lte1`, `jte1`, `fg8`, `eg8`. The workflow now accepts an optional class-list input and the default set avoids repeating the 31 verified run-22 targets and the run-23 additions.
- Confirmed secure-storage implementation reference: the pinned upstream has a SIWC-specific AndroidKeyStore AES-GCM + abstract Unix socket/HMAC bridge. Use only its design pattern; implement a distinct ChatGPT vault and non-exportable P-256 DPoP signing path. Never put ChatGPT refresh tokens in Host plaintext YAML. Same-UID Host plugins are not isolated by the existing bridge.
- DSH Host `LlmAdapter` requires truthful attribution headers/User-Agent. Whether the Android consumer backend accepts DSH identity is unverified. No spoofing.
- Product direction is a DSH-owned Android client with DSH identity using the official Android consumer backend. Package/installer/signing/data migration remain unresolved.
- No DSH source/runtime changes, device changes, account changes, live login or generation. Next: finish run #23, inspect its artifact, then run #24, then a separate integrity-class export; only after the static protocol map is closed proceed to mock-only adapter/tool/storage tests.


## Full-source DEX artifact #15 independently verified — 2026-12-16T20:24:08.537Z

Downloaded artifact `17039468587` (run `49880064056`), ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`, ZIP integrity passed. Base APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Archive contains 6,247 Java files across 11 DEX; nine DEX exits 3 with sources, two exits 0. Source hash manifest has 6,247 rows after 13 summary lines; corrected verifier strips neither content nor hash and resolves under `auth-sources/`: 6,247/6,247 hashes matched, zero missing/mismatch. Initial verifier false alarm came from parsing summary rows and omitting the archive prefix. Independent conservative secret scan: zero JWT-shaped, bearer-token or access/refresh assignment literals.

Cross-checked native DEX source: `p68` exact OAuth token URL; `t9h` public app version/client identifier; `z68` package-derived auth callback; conversation stream coordinator detects `resume_sse_endpoint` and `subscribe_ws_topic` and throws handoff exception; `OAIAuthenticatedAccountService` exposes account-scoped API/WebSocket connection and revalidation methods. This does not yet close full remote cancellation or WS reconnect. Details and caveats appended to `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`.

## Superseding checkpoint — 2026-12-16T20:35Z

- DSH branch HEAD at the start of this checkpoint: `d222d64671c4b42ff64a18b95355f25e7c73b41a`; following commits in this sequence are documentation-only. Re-read branch HEAD before the next phase.
- Asset audit run #16 (`49898494157`) succeeded and artifact `17044819774` was downloaded and inspected. Manifest confirms the audited APK is public package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, minSdk 32, targetSdk 37. APK SHA matches the DEX source audit.
- New Valdi evidence confirms GET `/backend-api/models`, POST `/backend-api/sentinel/chat-requirements`, generation POST `/backend-api/f/conversation`, parent resolution via `GET /backend-api/conversation/{id}`, SSE delta decoding and `/resume` handoff with `x-conduit-token` (maximum three handoffs). Attachments use `/backend-api/files`, signed allowlisted upload URL, and `/backend-api/files/process_upload_stream`.
- Correction to earlier shorthand: the JS worker's confirmed continuation is SSE resume. `subscribe_ws_topic` and authenticated WebSocket APIs exist, but the main response stream's WebSocket handoff is not yet proven; run #23's native `ConversationStreamingService` export is still needed. Remote cancellation remains open.
- Integrity boundary: JS fallback proceeds only when no turnstile/proof-of-work/`so` challenge is required; otherwise it explicitly fails without a first-party provider. The bundled native DeviceIntegrityService rejects package names other than `com.openai.chatgpt.internal`; the public manifest is `com.openai.chatgpt`. Do not reuse OpenAI package identity, Play Integrity project or attestation. Whether the public runtime injects a native service instance remains unproven.
- Run #23 (`49892544896`) remained in progress; run #24 (`49896080851`) remained pending behind it. Asset run #16 is complete. No DSH source/runtime/device/account changes and no live account requests.
- Next: finish and inspect run #23, let non-overlapping run #24 complete, export remaining integrity serializers separately, close WS/cancel/usage/attestation gaps, then build mock-only Host adapter/tool/storage tests.

## Run-state addendum — 2026-12-16T20:41Z

- DSH HEAD at start of this addendum: `4593e4836aa4bda6ca7f06a9c817690f183f3781`.
- Asset run #16 `49898494157` remains successful; public APK manifest and Valdi protocol evidence are recorded above.
- Run #23 `49892544896` remains in progress; run #24 `49896080851` remains pending behind it.
- DEX `r50` confirms shared injection of `User-Agent` and `OAI-Package-Name` from app config. Public package/version are embedded in `t651`; the runtime package-header constructor value itself is not traced. DSH must use its own truthful identity.
- Retried run #23 log retrieval at 20:41:40Z; it again returned Azure `BlobNotFound` while the job remained in progress. No conclusion about the decompilation step or workflow health.
- No DSH source/device/account changes or live requests. Next: wait for run #23 to finish, inspect artifact, then allow run #24 to execute; continue remaining integrity classes and mock-only adapter work afterward.


## Run #23 completed — 2026-12-16T20:51:43.561Z

Artifact `17046997135` / run `49892544896` validated. ZIP SHA-256 `4a90b9cc2d76b0f83cdd25e18a145fdfc11211d8e13f1fcd604a46cfd1e1ce6b`; base SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. 46/46 target source hashes matched; 46 Java files emitted (19 JADX exit0, 27 exit3 with output); independent conservative secret scan 0; callgraph exit0, 306,823 nodes / 1,075,859 edges / 4,067 target-edge lines. Progress log 0/0 is anomalous; graph is non-empty.

New findings: ConversationStreamingService is local START_STICKY keepalive with 20-minute stop, not remote cancel. u4t coordinates submit/steer/queue/interrupt, stream-status/resume and local ConversationTerminatedException; no remote cancel endpoint surfaced (still unconfirmed). u4t.z0 status/resume method failed JADX type inference at updateSeq=11281. vav restricts native requests to HTTPS android.chat.openai.com:443 and /backend-api or /backend-anon, attaches oai-session-id/x-oai-convo-session-id/x-oai-turn-trace-id. gcp0 uses api/first_party_authorize/next; np constructs td8(rg8 stage, gg8 auth method) plus DPoP via oy2; td8+serializer missing. rg8 stage list recorded in audit. qoe1 usage serializer keys: rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell, premiumExhaustedAt, premiumExhaustionStateKnown, showUnifiedUsageInSettings; nested serializers incomplete. Callgraph identifies missing q1f/woe1 usage mapper and qgu/gyw network repository used by u4t. Run #24 49896080851 is in progress on 19 auth/DPoP/usage classes. After #24, next export must include qgu, gyw, hos, td8, woe1, q1f and relevant request/serializer classes; separately retry u4t.z0 with a different decompiler/flags. Full evidence appended to audit and gap matrix.


## Recovery checkpoint — 2026-12-16T21:03Z — run #23 closed; app-bound authorize identity confirmed

- Current owner-approved route remains official Android APK architecture research followed by a genuine ChatGPT Free consumer adapter in ordinary DSH chat. SIWC, Anonymous, Codex and API billing remain excluded as active solutions.
- Revalidated full-source DEX artifact #15 (run 49880064056/artifact 17039468587; ZIP SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf). Source-index SHA values match extracted zsq0, x1c0 and gcp0 files.
- New confirmed source finding: gcp0 invokes zsq0/ysq0 authorize builder with app-specific mode true. zsq0 obtains installed package name and signing certificate and conditionally adds app_hash derived from those installed identity inputs. This confirms local signing-identity binding in that first-party authorization mode only. It does not prove server enforcement, universal requirement, or availability of official DSH enrollment. Do not copy/synthesize OpenAI package identity or attestation. A separate non-app-specific call path exists via k5j1.
- Run #23 (49892544896/job 153757087883) is complete and artifact 17046997135 independently downloaded/ZIP-validated. Its source confirms u4t local cancellation/state handling and stream-status reconciliation; remote cancel endpoint remains unconfirmed. qoe1 references nested quota serializers; semantics remain pending run #24.
- Run #24 (49896080851/job 153787528530) remains in_progress at step 6 as of 2026-12-16T21:03Z. Steps 1–5 passed; steps 7–9 pending; no artifact. Job log retrieval returns Azure BlobNotFound HTTP 404; this is a log-availability limitation, not evidence of failure. Do not start a duplicate overlapping export.
- DSH branch dsh-go-russian-integration was compared against prior HEAD d222d64671c4b42ff64a18b95355f25e7c73b41a: ahead 17/behind 0, with changes only to documentation paths (active task, ledger, gap matrix, integration decision, APK audit, Valdi audit and provider progress). This does not expose the exact current HEAD SHA through the available branch-search/compare result; re-check exact HEAD before any source edit. No DSH source/runtime changes are recorded.
- New audit and gap evidence committed: f9c676578f487072f498eb03855c1ed7bac7b5db and 697cf626b00d692c10f2f7c835ff5ea07006ccb0. Session ledger append committed: 3105446e7c3cf1ece4c3287f2adced1de3cbe86d.
- Next: poll run #24 without duplication; after completion validate artifact ZIP, base hash, target source hashes, JADX per-class statuses, callgraph, redaction and secret scan. Then target only remaining network/session/usage classes qgu, gyw, hos, td8, woe1, q1f plus dependencies found in run #24; separately re-decompile u4t.z0 with a different decompiler/flags. Do not implement adapter until static auth/session/quota/stream/cancel and identity gaps are closed or classified as concrete blockers.
- No DSH source/runtime, device, account, network, region, time, VPN or settings changes; no APK install; no live login or generation.


## Recovery checkpoint — 2026-12-16T21:06Z — run #24 validated; Device Key and quota schema mapped

- Run #24 49896080851 succeeded; job 153787528530; artifact 17048827034. ZIP SHA-256 5a41b21503c99d039b1cb63cc099376c83623c677f2bef530b4e8c7468d6dbc3; APK base expected=actual 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; 11 DEX. 19/19 source hashes matched. JADX 14 exit0, 5 exit3 with source output. Callgraph exit0 306,823 nodes/1,075,859 edges/5,129 target-edge lines. Redaction 6/6; 46 files redacted; independent secret-literal scan zero hits.
- Device Key path now mapped client-side: eaz challenge identifies DEVICE_KEY; gaz validates it and calls oy2; oy2 validates a 32-byte Base64URL lookup-key nonce, produces P-256 JWK and delegates signing; axk0 is returned AuthStepData subtype with JWK/challenge/proof. DPoP header/payload serializers qby0/tby0 map typ/alg/jwk and htm/htu/iat/jti/optional ath. p171 stores KeyPair/signature material. Still missing daz/baz/z9z and exact endpoint/server acceptance. No copied app identity, no spoofing, no bypass.
- Usage response schema narrowed: soe1 eight fields; rateLimit/codeReviewRateLimit use bpe1/zme1; additionalRateLimits and rateLimitUpsell use jne1; credits nle1 (unlimited + optional balance); premiumExhaustedAt is Instant; premiumExhaustionStateKnown and showUnifiedUsageInSettings booleans. jne1 upsell fields mapped. zme1 field semantics still unknown. No real account data, Free plan attribution or quota reset behavior verified.
- Next focused export targets: qgu, gyw, hos, td8, daz, baz, z9z, xme1, gne1, woe1, yoe1, cpm0, bc8. q1f, o3e1, wgf0, rg8, gg8, g150, qby0, tby0 and p171 are already available; avoid duplicate work.
- DSH branch current HEAD was verified exactly: c5540fa4c9ed07911be6707217d38888d3383ec9 before the new run-24 documentation commits; compare base c554 to branch returned identical. New commits appended: d8ca21b92fa9e073c2dff81bafa4d32828c7d70d (audit), 8b93297421dadeefd27eb2b1c314308128bcf4d7 (gap matrix), ccea82fa216925abf5bb127550e37689ad0fbda1 (ledger). Re-check branch after the next documentation commit. No DSH source changes; no workflow runs on DSH docs-only commit.
- Next action: update the read-only APK evidence workflow's default target list and run the focused export. After artifact completion, validate APK hash, 13/13 source hashes, redaction and callgraph; inspect qgu/gyw/hos for conversation request/session behavior, td8/daz for auth transition, and woe1 for quota UI mapping. Then retry u4t.z0 with a different decompiler/flags if still needed. Do not start provider implementation until protocol gaps are mapped or classified as concrete blockers.
- No DSH source/runtime/device/account/settings changes; no live login or generation.


## Run #25 started — 2026-12-16T21:07Z

The read-only evidence workflow in webmany1985-a11y/telefon-kanal was updated on main in commit 49fe3711a160ceae05c9729979a7ca675babf407 (only .github/workflows/chatgpt-apk-targeted-analysis.yml changed). Push triggered workflow run 49905613167, run number 6; job 153804461569 was in_progress at checkout when checked. Target list is 13 classes: qgu, gyw, hos, td8, daz, baz, z9z, xme1, gne1, woe1, yoe1, cpm0, bc8. This set closes the remaining auth challenge DTO/serializer, usage-window serializer/UI mapper and conversation/session repository gaps identified from runs #23–24. No duplicate run is active. Await run completion, then validate artifact digest, original APK hash, 13 source hashes, per-class JADX statuses, callgraph and redaction before using any new findings.


## Additional authorization candidate — 2026-12-16T21:12Z

Run #15 source review found a separate official-app browser OAuth-code flow. k5j1 calls ysq0 with app-specific=false; zsq0(false) builds authorization-code + PKCE S256, state/nonce, openid scope, public client ID, package-derived redirect URI, app-version metadata, locale, Android device ID and workspace-selection flag, without app_hash/issuer/ccaps/screen_hint/hydra_flow. m5j1 launches WebAuthenticationActivity via an installed browser; k5j1 then sends callback code/state/verifier to p68 token exchange. z68 derives callback as packageName://auth.openai.com/android/packageName/callback. This is separate from gcp0 app-bound DEVICE_KEY authorization and not SIWC/Anonymous/Codex. It may be a valid official consumer OAuth candidate, but DSH package callback acceptance/registration is unknown. Previous loopback probe was not equivalent; no more live probes are planned. Do not spoof package identity or redirect registration. Audit/gap/ledger now contain this finding; run #25 remains active.


## Run #25 target-set clarification — 2026-12-16T21:14Z

The planned run #25 set includes cpm0 even though a cpm0.java exists in run #15's full-source archive. This is an intentional focused re-decompilation, not an accidental duplicate: the prior cpm0 source contains a major JADX type-inference failure/stack trace and is not reliable as a complete model. Run #25 uses --single-class debug mode to seek a cleaner reconstruction. The other 12 run #25 targets were not found in prior run #15/#23/#24 source outputs. Keep the existing run active; no overlapping duplicate started.


## Checkpoint — 2026-12-16T21:15Z

- Exact DSH branch HEAD: ac933daedf40ac683d675bcc9fe5e031c749b0e6; compare to dsh-go-russian-integration returned identical (ahead=0/behind=0). Since the prior baseline c5540fa4c9ed07911be6707217d38888d3383ec9, 14 commits are documentation-only across active task, session ledger, gap matrix, APK audit and provider progress. No source files changed. No CI runs are associated with the current DSH docs-only HEAD.
- Latest provider progress commit: ca4bc05a0eda79522adb0b16cf9a7d9ce04c26e4. Latest audit/gap commits: 7448668c8e8831806c51056d4ca15cd27d2f366b and e8976a79b63a8f8356942d34e94994ec3abdc6db. Latest ledger commit: ac933daedf40ac683d675bcc9fe5e031c749b0e6.
- Evidence workflow run #25: 49905613167, job 153804461569, still in_progress at step 6 (single-class decompilation) at last poll; no artifact. Job log retrieval at 21:14:26Z returned Azure BlobNotFound while active. This is not a failure conclusion. Do not duplicate the run.
- The alternate official browser OAuth-code path is now source-confirmed; DSH callback acceptance remains unknown. No live probes, no app identity spoofing, no DSH source/runtime/device/account/settings changes.


## Precedence correction — 2026-12-16T21:16Z

The separate k5j1/m5j1 browser OAuth-code flow found in run #15 is documented solely as official-app source behavior under route-A research. It is **not an approved DSH integration route**. Section 4 of docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md explicitly excludes generic browser OAuth as an active solution unless a future evidence-backed owner decision selects it. Do not implement, resume live probes or treat this as the selected replacement for the superseded SIWC route. Keep only the static finding: official app has an app-specific=false browser code+PKCE path with package-derived callback; DSH acceptance remains unknown. The primary task remains official APK architecture research and DSH consumer adapter planning within the approved route-A/route-B boundary. The 2026-12-10 SIWC instruction is historical and superseded by the 2026-12-16 integration decision.


## Final checkpoint — 2026-12-16T21:17Z

Current verified DSH HEAD: 940501ef8e9db1a02017dd4ccfc7dcc1d9fe4c37; branch compare is identical. Changes since source baseline c5540fa4c9ed07911be6707217d38888d3383ec9 remain documentation-only; no DSH source changes or CI runs. Latest append-only ledger is commit 940501ef8e9db1a02017dd4ccfc7dcc1d9fe4c37. Canonical 2026-12-16 route decision supersedes the older 2026-12-10 SIWC plan; browser OAuth findings are static source evidence only, not an approved DSH route. Evidence run #25 49905613167/job 153804461569 remains in_progress at step 6 with no artifact; job logs unavailable while active. Next: poll run #25; validate its artifact and inspect qgu/gyw/hos/td8/daz/baz/z9z/xme1/gne1/woe1/yoe1/cpm0/bc8. No live login, no phone/account/settings changes.


## Recovery checkpoint — 2026-12-16T21:22Z — Run #25 validated; API exports in progress

Run #25 `49905613167` / job `153804461569` completed SUCCESS. Artifact `17049212866`, 7,926,097 bytes, GitHub SHA-256 `aa4845f17e1487e94179b687cc0b3ace4b6cb02ca41c947a7147468f661bf835`; downloaded ZIP SHA and ZIP integrity independently verified. Base APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. All 13 target source hashes match. Callgraph exit 0: 306,823 nodes / 1,075,859 edges. Redaction self-test 6/6, 34 text files processed, independent JWT/Bearer/token-literal scan 0 hits.

New findings: `daz` challenge fields are challengeId/challenge/purpose/issuedAt/expiresAt/signature; `z9z` wraps type/purpose/data. Combined with Run #24, `eaz` validates DEVICE_KEY type, nonempty challenge ID/signature, issuedAt < expiresAt and challenge syntax. `xme1` maps rate windows to usedPercent (optional Double), limitWindowSeconds and resetAfterSeconds. `woe1` converts used percentage to remaining percentage and resetAfterSeconds to reset time; it groups primary/secondary, additional and code-review windows. No live Free quota values. Conversation data layer now maps `qgu` as ConversationRepository, `gyw` as ConversationCache, `hos` as Conversation model and `cpm0` as Message model; qgu delegates remote operations to `cpu.c/m/n` and `v771`, whose concrete API contract remains pending.

JADX auto-mode exit 3 for qgu, gyw, hos, xme1, woe1, cpm0 despite one source file each; the other seven targets exited 0. Do not call all classes cleanly decompiled. Fallback-mode workflow run `49908465279` / job `153814740353` targets those six; it was still in progress at last poll. Conversation API export run `49908886244` / job `153816261412` targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0 and was in progress at last poll.

Detailed append-only record: `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`. DSH branch HEAD `790d21c43ad29bc321f84610247a403b5d9267e1` was verified identical to the branch before this documentation update. No DSH source/runtime/device/account/settings changes; no live ChatGPT login or generation. No DSH CI validates the documentation-only HEAD.

Next: inspect fallback output, inspect CPU service/API export, then update the gap matrix with remaining exact API/request/stream/cancel/integrity gaps. Do not start overlapping class exports.

## Recovery checkpoint — 2026-12-16T21:28Z — fallback decompilation repaired six partial exports

Fallback workflow `49908465279` / job `153814740353` completed SUCCESS. Artifact `17049014373`, SHA-256 `8b4677d8ab4373dc1d940a0295d7dfc6e57295fa74ffb58f3ccde13eebe7051f`; downloaded ZIP SHA and ZIP integrity independently verified. Base APK hash matched. All six alternate-mode source hashes matched. qgu, gyw, hos, xme1, woe1 and cpm0 all exited 0 in JADX fallback mode; redaction self-test 6/6; 16 files redacted; independent secret scan 0 hits.

Fallback output is substantially more complete than auto mode (e.g. hos 858→2,619 lines; cpm0 4,029→10,438 lines), with no literal Method-not-decompiled/UnsupportedOperationException/return-null/TODO placeholders. It is low-level register-style output, not clean source; static initializer placeholders still need cross-check. This resolves the prior missing-output concern but does not itself prove semantic correctness.

Conversation API export `49908886244` / job `153816261412` remains in progress at class export. It targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0. This is the next critical evidence set because Run #25 shows qgu delegates remote operations to cpu.c/m/n and v771.

Full validation is recorded in `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`. No DSH source/runtime/device/account/settings changes; no live ChatGPT login or generation. No DSH CI validates the documentation-only HEAD.

Next: inspect Run #26 artifact and map the actual conversation API methods/body/response classes. Preserve remote cancel, streaming, integrity enforcement, Free entitlement and real generation as open gaps until proven.


## Recovery checkpoint — 2026-12-16T21:35Z — serializer wrappers traced; implementations queued

Run #27 `49909960132` / job `153820157957` completed SUCCESS. Artifact `17051421396`, SHA-256 `464813b29e7639f1aa0f2a30a01f048eea5ab2143e38a2667de37cc951871f35`; ZIP/base hash verified; 5/5 source hashes match; redaction 6/6; 14 files; independent token scan 0 hits.

New exact mapping: `aos.serializer() → zns.a` for Conversation; `zom0.serializer() → yom0.a` for Message. The wrappers do not contain the descriptor field names; actual serializer implementations are being exported in Run #28. `qgu.B` is a request lifecycle/concurrency wrapper, not the HTTP endpoint. Delete and fetch operations pass separate continuations (`kco` case1 → `xfu/j2b`; `bo8` default → `yfu`); archive path `kgu` case0 updates local `hrt0` state, server-side effect still unproven.

Run #28 `49910948996` / job `153823?` targets `zns,yom0` and fallback variants for `kco,kgu,bo8`; in progress at last poll. Run #26 `49908886244` / job `153816261412` still in conversation API class export; no artifact yet.

Full evidence and limitations are in `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`. No DSH source/runtime/device/account changes and no live generation.


## Recovery checkpoint — 2026-12-16T21:39Z — native Conversation API client boundary mapped

Run #26 `49908886244` / job `153816261412` completed SUCCESS. Artifact `17050503324`, SHA-256 `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`; downloaded ZIP SHA, ZIP integrity, base APK identity and 14/14 source hashes verified. Redaction 6/6; 32 files; independent token scan 0 hits.

New findings: `vav.j` filters HTTPS/443 traffic to `android.chat.openai.com` under `/backend-api` or `/backend-anon`. `cpu` is the Conversation API wrapper used by qgu: qgu.c→cpu.c, qgu.j→cpu.m, qgu.k→cpu.n. Those methods call request chains: cpu.c→abb/qao/m9v; cpu.m→we1/jw; cpu.n→dv90/h6/av. Run #29 exports those request classes and retries cpu/vav/qx9/v771/p4c0 in fallback mode.

Cancellation boundary: `v771.a/b` cancels one/all locally registered typed requests; `qx9.l/m` handle local coroutine/HTTP request cancellation and cleanup. This does not prove a remote server cancellation endpoint. Keep remote cancellation open.

Run #28 `49910948996` / job `153823703406` (zns/yom0 serializer implementations and kco/kgu/bo8 fallback) and Run #29 `49911778723` / job `153826652670` (CPU HTTP request pipeline) were in progress at last poll. Full evidence is in `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`.

No DSH source/runtime/device/account/settings changes; no live ChatGPT Free generation. No DSH CI validates the docs-only HEAD.


## Recovery checkpoint — 2026-12-16T21:44Z — native serializer schemas confirmed; repository tree located

Run #28 `49910948996` / job `153823703406` SUCCESS; artifact `17052476481`, SHA-256 `06661180b878452c19f3bfd3808e86236cb5b92862f39d451cd726e0ab3b93eb`; ZIP and base APK identity verified. Conversation serializer `zns.a` has 29 fields; Message serializer `yom0.a` has 187. Key fields include Conversation `remoteId/currentLeafNodeId/title/defaultModelSlug/isArchived` and Message `parentId/conversationId/role/content/model/channel/recipient/attachments/endTurn/responseMessageId/turnId`. Full exact descriptors are in evidence artifact 17052476481. Fallback kco/kgu/bo8 is register-style pseudo-Java and does not settle remote archive/delete/fetch endpoints.

Run #26 `49908886244` / job `153816261412` SUCCESS; artifact `17050503324`, digest `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`; 14/14 hashes and APK identity verified. `vav.j` confirms native HTTPS host/path filter for `android.chat.openai.com:443` and `/backend-api` or `/backend-anon`. `cpu` request chains map to qao/m9v, we1/jw, dv90/h6/av; exact builders are Run #29.

The qwen branch tree is accessible via Git Trees API: prior branch SHA `ab0c27996a2a1b5497820ebab3fb5825ba42cced`, 389 entries. It contains patch/evidence integration files and minimal workflow app fixture, not the pinned upstream DSH source tree; earlier guessed source paths returning 404 are not evidence of source absence in upstream. `dsh-go-russian/README.md` identifies upstream `ccch1mneyyy/dsh-go` pinned commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.

Run #29 `49911778723` / job `153826652670` remains in progress exporting native HTTP request builders/executors. Next: inspect its artifact when complete, trace route/body/response, reconcile with Valdi stream evidence, then update gap matrix. No ChatGPT Free live login or generation; no DSH source/runtime/device/account changes.

## Run #29 final result and Run #30 follow-up — 2026-12-17

Supersedes the preceding line that said Run #29 was still in progress.

- Run #29 `49911778723` / job `153826652670` completed SUCCESS. Artifact `17051459677`, 97,054 bytes, GitHub SHA-256 `797f9dff7fb76a3ee259c5a1fdbaf94e171456f13a837d512542ae033aa7f258`.
- Independent download SHA matched GitHub digest; ZIP integrity passed; original APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Source index 18/18 paths and hashes verified after redaction. Redaction self-test 6/6; 40 files processed. Independent scan found zero JWT-like, Bearer-token-like or OpenAI-key-like literals.
- Static transport facts: `vav.j` permits HTTPS `android.chat.openai.com:443` with first path segment `/backend-api` or `/backend-anon`; this is only an allow-filter. `vav.a` attaches `oai-session-id`, `x-oai-convo-session-id`, `x-oai-turn-trace-id`. `vav.b` builds a Ktor request and conditionally adds `Priority`, `x-openai-web-sse-compression`, and `debug=true`, then delegates through generic `plc0` transport.
- `qx9.c` treats a request as eligible for SSE handling when method is GET/POST, `X-OpenAI-Target-Path` is present, a request attribute is not a special excluded value, and `Accept` contains the SSE media type. `qx9` telemetry records request path/method, transport, durations and response status; it classifies Authorization as absent, DPoP, Bearer or other without logging token values.
- CPU orchestration chains call `pp`, `iz`, `dv`, `rv`, `hz6`, `s9v`, `nor`, `cav`, `ov`, `uv`, `de`, `vdb`, `we1`, `jw`, `dv90`, `h6`, `av`; these concrete builder lambdas were not in Run #29, so route paths and JSON body remain unverified.
- Run #30 workflow was added in evidence repo `webmany1985-a11y/telefon-kanal` at commit `94c9852dae05baea0b2b9ec87500a6d75dca42a8`; run `49973061368` is active, exporting the missing request lambdas/builders and transport wrappers. Poll and verify its artifact before updating protocol claims.
- No live account authentication, Free entitlement check, consumer generation, quota attribution, remote cancellation or DSH runtime test has occurred. No DSH source/runtime changes were made.

## Current checkpoint — 2026-12-17T08:30+03:00 — Run #30 route-builder export validated; helper audit #32 active

Owner-approved active route remains official Android ChatGPT APK static research → a separate ChatGPT consumer adapter in the ordinary DSH chat. SIWC/DCR/browser OAuth, Anonymous, Codex and API-key billing are not substitutes.

### Latest completed evidence
- Run #30 in webmany1985-a11y/telefon-kanal, workflow 49973061368, job 154035794522, SUCCESS. Artifact 17082508007, SHA-256 630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875; downloaded digest and ZIP integrity verified; original APK identity verified.
- 45 target classes exported, 78 Java outputs. 12 auto-mode exports exit 0; 33 auto-mode exits 3 with fallback exit 0. Fallback sources are register-style pseudocode. All 78 source-index paths and SHA-256 hashes independently verified. Redaction 6/6; 160 text files processed. Strict JWT/Bearer/OpenAI-key scans found no credential-like values; broad JWT regex false positives came from Java class names and stack traces.
- Concrete static builders now include: u9v conversations history request with nested messages, before/after, num_turns, optional project/owner headers; vdb product browse request; nor serialized conversations payload with 30s timeout; c20 conversation rename and separate Explore/tbo operations; dav/nav conversation, tbo, file routes. Exact HTTP verbs still await zic0 enum mapping.
- p4 /v1/threads explicitly sends X-OpenAI-Product-Sku: codex; exclude it from the consumer ChatGPT route. hr0 /backend-api/explore/interactions is Explore telemetry/error reporting, not chat generation.
- The ordinary ChatGPT message-send/generation endpoint, complete request body, response DTO mapping, SSE event mapping, entitlement/quota and remote cancellation are still NOT established.

### Helper audit / known failed attempt
- Run #31 49983579774 failed before JADX because the helper workflow's dex-file grep regex was over-escaped. Base APK hash and ZIP integrity themselves passed. This was an audit workflow bug, not an APK or app failure.
- Corrected workflow commit 6eec4f00465b659bf3c3605bb68a677d1b51ef12; corrected grep and printf escaping; added 240-second per-class timeout.
- Run #32 49983682021 / job 154070559241 was in progress at last poll. Targets include zic0, rjc0, vjc0, wrr, br6, m9v, qao, and related helpers. Next: verify artifact, map HTTP method enum and exact URL/request-body builders, then update gap matrix and decide whether another narrow export is required.

### Current implementation gate
Do not change DSH source/runtime until the Android request method, URL, serialization/body and response/stream contract are sufficiently grounded. Keep credential lifecycle, integrity/challenge, Free entitlement/quota, stream/cancel and live generation explicitly open. No live ChatGPT auth/generation or device/account/settings changes have occurred.
Full append-only evidence and commit trail: DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md.


### Latest checkpoint — Run #32 validated; Run #3 pending

- Run #32 `49983682021` SUCCESS; artifact `17083868508`; SHA-256 `5cbf4349cf121ac9d1f623cb67efe73b95ef1790c54e7e9532bd3fc95230fcc0`. ZIP integrity, original APK identity, 29/29 source-index hashes and redaction workflow passed. Independent scan: no Bearer credential values or OpenAI-key-like strings; broad JWT regex produced 10 manually confirmed false positives.
- HTTP method enum: `zic0.b=GET`, `c=POST`, `d=PUT`, `e=PATCH`, `f=DELETE`. Corrected interpretation: Run #30 `u9v` and `nor` conversations builders are GET; `c20` conversation rename is PATCH. None proves message generation. Earlier tentative POST/generation interpretation of the `conversation` rename route is withdrawn.
- `m9v/qao` are generic request execution/coroutine helpers, not an identified message DTO or generation endpoint. `rjc0/vjc0/br6` are generic Ktor request-builder/configuration helpers. `wrr` lists native auth/network option keys but does not prove which grant is used for a particular request.
- Critical open gaps unchanged: ordinary ChatGPT consumer message-send endpoint and complete body; response DTO/SSE event mapping; consumer credential lifecycle and integrity/challenge; Free entitlement/quota; remote cancellation; live generation.
- Follow-up narrow audit Run #3: commit `f66fff4631240e02309ccf67f6af747ba124504f`, run `49986438681`, job `154079515867`; exports only `abb`, `m0u`, `ezg`, `nrt0` in addition to helper context. Latest poll: in_progress, export step active, no artifact. Poll and validate before interpreting.
- qwen gap matrix and ledger have append-only Run #32 findings. No DSH source/runtime/device/account/settings changes or live ChatGPT auth/generation.

Next: poll Run #3, validate archive/hash/source-index/redaction, inspect payload-model linkage. Continue targeted read-only APK analysis until the consumer send/generation contract is grounded. Do not modify DSH source/runtime before that gate is met.


### Run #3 investigation update — candidate call chain, not endpoint proof

- From Run #32's fallback `cpu` output, method `cpu.c(oms, String, String, boolean)` constructs `abb(String, String, boolean)`, wraps it in `qao` (mode 2), and dispatches through generic `m9v`. The success path unwraps `dbb`, calls `dbb.a()` to obtain `zgu`, maps data through `uym1.l(...).j(...)`, then builds `dos` and returns `mod1`.
- Treat this only as a candidate message/conversation operation. The source is fallback register-style pseudocode; no endpoint, HTTP verb, complete body, or generation semantics are established until `abb` and linked classes are inspected.
- Run #3 `49986438681`, job `154079515867`: still in progress at export step 6; steps 1–5 succeeded; no artifact yet. Poll; do not overlap the export.
- Latest log retrieval attempt returned HTTP 404 `BlobNotFound` from GitHub/Azure storage; this is not a workflow failure.
- qwen ledger append recorded in commit `04cde4a635ccd126685c80118a5109dd03c63953`. No source/runtime changes; all implementation gates remain closed.


### Run #3 result — native POST conversation route and serialized body identified

- Run #3 `49986438681` / job `154079515867` SUCCESS. Artifact `17085104754`, digest/local SHA-256 `e6a7c8998ab2be9d440123abbeabf7db5fb2a2240bb8953db343c7b60f5d95b7`; ZIP integrity passed; original APK identity passed; 35/35 source-index hashes match. Redaction self-test 6/6 PASS; 74 text files redacted; independent strict scan found no Bearer credential-value, OpenAI-key-like or JWT header/payload/signature patterns.
- Confirmed `qao` branch 2 builds `rjc0` with `zic0.c=POST`, route segment `conversation`, and `abb` request body with its Kotlin serializer. This confirms a POST conversation request, not yet the complete consumer generation contract. Combined with the native `android.chat.openai.com:443` + `/backend-api` filter, likely full route is `/backend-api/conversation`; direct base-prefix assembly still to verify.
- `abb` has two required String fields and one optional/default-false boolean; generated serializer `yab.a`. Field names and meanings remain unknown.
- `cpu.c` constructs `abb(str3,str4,z)`, sends it via `m9v/qao`, and on success unwraps `dbb.a()` to `zgu`, maps the conversation-like response, and builds `dos`. Response DTO and stream contract remain open.
- Optional second string is placed under native request attribute `wrr.j = ConversationRequestId`, not proven to be a literal header. `m0u(2)` calls `py61.g(..., ["new_branch"], false)`; exact query-builder semantics pending.
- Run #4 targets serializer/response helpers `yab`, `py61`, `dbb`, `zgu`, `dos`, `mou`, `f7p0`, `e7p0`, `z6p0`. Workflow commit `8fc8e2f81df7d72df742bbd3cb2a8f4e9d474ebd`; run `49996361698` queued at last poll.
- Full append-only Run #3 evidence is in the session ledger and gap matrix. No DSH source/runtime changes or live consumer auth/generation.


### New generation-path lead — do not equate POST /conversation with the send operation

- Additional review of Run #3 `cpu.java` found `cpu.g(...)` dispatching `s9v(hz6(...))` through `p5k1`, then mapping the returned `zgu` via `uym1.k(zgu, ...)`. This separate path may be the actual message-send/streaming call; endpoint and semantics are not yet known.
- Keep the POST `conversation` + serialized `abb` request confirmed as a conversation operation, but do not assume it is the full generation endpoint.
- Run #4 serializer/response helper audit `49996361698` is still in progress at export step 6. Once it finishes and validates, schedule a narrow follow-up for `hz6`, `s9v`, `uym1` and any linked stream/request helpers.
- No DSH source/runtime changes. Full investigation appended to session ledger.


### Correction: cpu.g / hz6 is GET conversation, not message send

- Re-inspection of already exported Run #30 `hz6` and `s9v` corrects the prior lead: `cpu.g → s9v → hz6` builds a GET request on relative route `conversation`, with 45-second timeout and optional `Chatgpt-Project-ID` header; it reads/maps a conversation. `s9v` is a generic request executor, not proof of streaming generation.
- A separate potential turn pipeline exists in `vav.e(...)`, which orchestrates `kvu`, `b0x0`, `pdd0`, and `lic`; endpoint/body remain unknown. Investigate these request callbacks and lifecycle types before assigning generation semantics.
- The previous “cpu.g may be message-send” hypothesis is superseded by this correction. Run #4 remains in progress.


### Run #5 queued — vav turn/stream request callbacks

- Run #4 serializer/response helper audit `49996361698` remains active at export step 6; initial APK/JADX setup passed.
- Queued Run #5 `49997726662` behind Run #4 using the workflow concurrency group with `cancel-in-progress: false`; workflow commit `7831cf127ec3206543a07fc07a92fd8c2ef03a5c`.
- Run #5 exports 22 vav pipeline dependencies (`b0x0`, `kvu`, `pdd0`, `lic`, `z9v`, `mav`, `q9v`, `gcr`, `z7f`, `lnb`, `j5u`, `gxg0`, `fwu`, `xzb`, `pzg`, `uav`, `txu`, `swo0`, `yea1`, `oks`, `qfu`, `lav`) to resolve the request-builder callback and stream lifecycle. All target names were confirmed in workflow readback.
- No DSH source/runtime changes or live consumer authentication/generation.

### Run #4 result — POST conversation/new_branch is branch creation, not generation

- Run #4 49996361698 / job 154111879955 SUCCESS. Artifact 17090791417; GitHub digest/local ZIP SHA-256 5226894156246fadd013bf503eb0b659f3af1d2a10b7412e2e1ffe8326a4f94b; ZIP integrity passed. Original APK hash verified; all 45/45 source-index entries and hashes match. Redaction step passed; independent strict scan across 94 text/source/log files: zero JWT, Bearer-value or OpenAI-key-like hits.
- yab names abb fields: conversationId, messageId, isContextTruncationContinuation.
- qao branch 2 sets POST and attaches abb; m0u(2) adds new_branch through py61.g. py61.g/f/e appends encoded URL path segments, so the relative route is conversation/new_branch, not a query parameter. This operation creates a branch at a conversation/message and carries the context-truncation-continuation flag. It is not ordinary message generation; remove it from generation candidates.
- dbb wraps zgu; zgu field names remain unresolved because serializer ugu was not included. Generic result wrappers f7p0/e7p0/z6p0 do not establish generation semantics.
- Run #5 49997726662, job 154122980220, is in_progress at export step 6. Initial APK/JADX setup passed; no artifact yet. It targets the vav turn/stream pipeline.
- Critical gaps remain: actual ordinary ChatGPT send/generation endpoint and body; response/SSE event mapping; credential lifecycle/integrity challenge; Free entitlement/quota; remote cancellation; live generation.
- No DSH source/runtime/device/account/settings changes; no live ChatGPT authentication or generation.
### vav POST transport and response channel — route still unresolved

- Run #4 vav.java shows vav.b is a generic POST executor. It sets POST, invokes a caller Function1 to mutate the request builder (therefore route/body are supplied externally), applies request interceptors, optional Priority and x-openai-web-sse-compression, timeout and optional debug flag, then dispatches through plc0.
- Reused validated Run #30 c20.java: mode 12 obtains response bodyAsChannel and passes the channel plus response metadata/RTT/TTFB to a caller Function5. This confirms a streaming-capable body path, not SSE framing or a generation endpoint.
- vav.e creates/emits kvu, invokes a caller Function1 returning lic, creates pdd0 and calls pdd0.B(lic,...), then cleans up lifecycle state. Run #5 must resolve these callback types and the request-specific builder.
- Run #5 49997726662 / job 154122980220 remains in_progress at export step 6; no artifact yet. Do not assign a route or body until validation and callback inspection.
### Refined vav call-flow and Run #5 log retrieval

- Direct inspection of the validated Run #4 vav.java shows vav.e emits kvu, invokes the caller-supplied Function1, casts its result to lic, and calls pdd0.B(lic,...), then closes/releases lic. The injected callback is the unresolved request/stream implementation boundary.
- vav.b separately accepts a Function1 that configures rjc0 and a Function5 that consumes response channel/metadata; it builds POST and dispatches through plc0. The callback, not vav.b, determines route/body.
- vav.f is a retry/resume helper and vav.k/l/m are recovery/error handling paths; they do not establish the primary send endpoint.
- Run #5 49997726662 / job 154122980220 remains in_progress at export step 6 with no artifact. Job log retrieval returned HTTP 404 BlobNotFound from the GitHub/Azure log blob; status polling still works. Do not repeat unchanged log retrieval.

### 2026-12-17 — Added DEX call-site xref audit

- Created a separate read-only workflow in evidence repo `webmany1985-a11y/telefon-kanal`: `.github/workflows/chatgpt-apk-dex-callsite-audit.yml`. It assembles the pinned official APK, verifies SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, checks all 11 DEX files, installs pinned Androguard 4.1.3, and resolves DEX cross-references/callers for `Ldefpackage/vav;->e` and `->b`, including caller instruction listings. This is static APK analysis only; no runtime or device changes.
- Initial workflow commit `ede7560fae18a275baaa5523d51dfc5f9f74e5da`, run `50006268597`, job `154144423390`; at last poll it was in progress at checkout. The first workflow revision had over-escaped newline delimiters in its report formatting.
- Corrected the report newline escaping in commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`; readback verified the corrected Python output line. Corrected workflow run `50006290243` was pending at last poll. Prefer its artifact for formatted output; first run remains separate evidence and must be interpreted cautiously.
- Existing Run #5 JADX export `49997726662` / job `154122980220` remained in progress at step 6 with no artifact. Neither audit has yet established a message-generation route/body.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Next: poll both audits, validate artifact hashes/source or DEX coverage/redaction, inspect exact callers, then append evidence and corrections to the three qwen documents.


### 2026-12-17 — Run #5 callback/lifecycle export validated

- Run #5 workflow `49997726662`, job `154122980220`, completed SUCCESS. Artifact `17094400454`, GitHub digest SHA-256 `dcd9b0d5b8593e431969899a55ac59953aa780fc8085921925f25535c8843f09`; independently downloaded ZIP SHA-256 matches, `unzip -t` passed. Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Artifact has 160 files; source index has 78 entries, all 78 paths exist after accounting for stripped `audit/request-helpers/` prefix and all 78 source hashes match. Redaction self-test completed in workflow; independent strict scan across 160 text/log/source files: zero JWT header/payload/signature patterns, zero Bearer credential-value patterns, zero OpenAI-key-like patterns.
- Auto JADX source for `vav` confirms `vav.e(..., Function1 function1, ...)` creates a `kvu` lifecycle event, invokes the supplied callback (`function2.invoke(z9vVar2)`), casts the returned value to `lic`, hands it to `pdd0.B(lic,...)`, and releases it via `lic.b(null)` on completion/error paths. Thus the request/stream implementation remains injected through the callback; `vav.e` itself does not reveal route/body.
- `lic` is a stream/lifecycle interface with `b(Throwable)`, `c()`, `f()`, suspend `g(int,...)`, and `h()`. `pdd0.B` delegates it to `u9g0.e(lic, listener, continuation)`; this is lifecycle orchestration, not a network route.
- `kvu` is lifecycle metadata with fields boolean, two strings, optional `b821`, optional `j5u`; `j5u` holds three optional doubles. No endpoint/body semantics established from these DTOs.
- Additional call-flow: `vav.h(..., Function5)` returns coroutine backed by `mav`; `mav` invokes `vav.c(..., lav, mav)`. `vav.c` orchestrates `ta21.r0` with `gcr/z7f/q9v/lav/mav`. `lav` creates `kav` and calls the injected Function5 with `b0x0`, `txu`, `gxg0`, `kav`, and continuation. This is a separate callback chain associated with the `vav.c` path; do not conflate it with `vav.e`'s Function1 callback or assert the Function5's concrete implementation before caller/xref evidence.
- DEX call-site workflow initial run `50006268597` completed SUCCESS, but its 611-byte report exposed a target lookup defect: Androguard's `analysis.get_internal_methods()` scan reported zero overloads for `Ldefpackage/vav;->e` and `->b`, despite JADX source confirming those methods exist. This is a tooling/lookup failure, not evidence that the methods/callers are absent. Do not treat the initial report as a successful xref result.
- Corrected workflow run `50006290243` (commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`) passed APK verification and pinned Androguard installation; DEX analysis step was still in progress at last poll, no artifact yet. It remains to be validated; if it repeats the zero-target result or stalls, switch to direct DEX method/instruction scanning rather than the same internal-method lookup.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Main message-send route/body, response DTO/SSE framing, entitlement/quota and remote cancellation remain unconfirmed.


### 2026-12-17 — DEX scanner iteration defect and corrected rerun

- Direct DEX scan workflow commit `1cb0b0d964dfa609c00408bcb06cc3a266df322b`, run `50015652608`, job `154176029034` failed at step 6 after APK SHA-256 and ZIP checks passed and Androguard 4.1.3 installed. Exact Python error from job log: `ValueError: too many values to unpack (expected 2)` at `for dex_name, dex_bytes in dex_pairs`; `APK.get_all_dex()` returns DEX byte arrays, not name/bytes pairs. This is a scanner implementation defect, not APK evidence failure. Redaction self-test still passed (6/6); uploaded artifact contains only base verification and DEX list, no call-site evidence. Artifact `17098130921`, digest `8cc6004e975abd21d60fc7441bfbd9acf1e6a63e24043d5dd4f0027dc344a52b`; downloaded ZIP SHA-256 matched and ZIP integrity passed.
- Corrected iteration to `enumerate(dex_pairs)` and derive canonical DEX names (`classes.dex`, `classes2.dex`, …) in workflow commit `37a47180fcac7687fbd6e69ee3edd27ccda40d9f`. Corrected run `50015781654` was in progress at checkout at last poll; no result/artifact yet.
- Expanded JADX target list in commit `aadcfd332c3a169618e43254a4319dd6bcb89f5e` to include `kav`, `jav`, `oav`, `v9v`, `u9v` (in addition to existing helper/coroutine targets); run `50015718094` in progress at export step 6, no artifact yet. These classes are leads from vav.c/vav.g and adjacent coroutine chains, not confirmed vav.e callers.
- Corrected Androguard xref run `50006290243` still in progress at DEX analysis step 6 at last poll. Initial xref run `50006268597` did finish but reported zero target overloads despite JADX definitions; its result is a lookup defect and must not be interpreted as no callers.


### 2026-12-17 — Direct DEX scanner generator correction

- Corrected direct scanner run `50015781654`, job `154176600183`, failed at scan step 6 after APK verification and Androguard install passed. Exact Python exception from job log: `TypeError: object of type 'generator' has no len()` at `len(dex_pairs)`; in Androguard 4.1.3, `APK.get_all_dex()` yields a generator. This followed the prior unpacking defect; it is a second scanner implementation issue, not APK corruption or DEX parse failure. The artifact `17096993661` (digest `43477106e54f5cd84b3716c95350509ab0179d439a4d7324f713d6707488b513`) contains only the base verification and DEX list, no call-site evidence; ZIP digest validation still pending because the report was not used for conclusions.
- Fixed by materializing the generator with `dex_pairs = list(apk.get_all_dex())` in commit `76a12f3aebb49d4678db1f4b3145760f1250c6fe`; rerun `50016289467` queued at last poll. Direct scanner remains read-only and will not alter the APK.
- Expanded JADX run `50015718094` remains in progress at export step 6; job log retrieval for job `154176248656` returned exact HTTP 404 `BlobNotFound`. Status/artifact polling remains available; no export result yet.
- Corrected xref workflow run `50006290243` remains in progress at step 6 in the last status response. Do not treat either earlier xref run's zero-target report as absence of callers.


### 2026-12-17 — Direct DEX scan result is inconclusive; descriptor debug rerun

- Direct DEX scanner run `50016289467`, job `154178138432`, completed SUCCESS after the generator fix. Artifact `17098066894`, GitHub digest SHA-256 `a1af2ac6b1aaa7c0c72d7eed96b4594298bb8f0663356ae6f6b311f40d31705f`; downloaded ZIP SHA-256 matched and `unzip -t` passed. APK base hash matched and all 11 DEX files were enumerated. However, the report showed no `TARGET_DEF` rows and zero callsites for both `Ldefpackage/vav;->e` and `->b`. Because JADX source proves the methods exist, this is an unresolved Androguard direct-DEX descriptor/instruction lookup issue, not proof of no callers. Do not rely on the zero-callsite result.
- Added debug output for per-DEX class counts/sample descriptors, any class name containing `vav`, and instruction output/operands mentioning `vav` in workflow commit `8572e251b6eb6c80139b2c92a88bdab557cc70c6`. Debug run `50016812407` was in progress at the raw DEX scan step 6 at last poll; no artifact yet.
- Expanded JADX target run `50015718094` still in progress at export step 6; no artifact. Corrected Androguard xref run `50006290243` still in progress at analysis step 6; no artifact. These slow jobs remain under polling; the direct debug scan is the next quickest evidence path.


### 2026-12-17 — Corrected DEX descriptor and verified vav call sites

- Re-established qwen branch HEAD before documentation update: `0ae376771e70e4f639b6def4a4a924e58f09b0c6`. Evidence repository `webmany1985-a11y/telefon-kanal` is separate; no DSH source/runtime, device, account, app, network, region, time, VPN or settings changes were made.
- Debug DEX run `50016812407`, job `154179916884`, SUCCESS; artifact `17098970753`, SHA-256 `1709bd6265b8c2e00012212ed04a25861104cd98ed79dc02dee697c10b0e9f9b`. Its report enumerated all 11 DEX and established that the obfuscated class descriptor is `Lvav;`, not `Ldefpackage/vav;`. The previous zero-target report was caused by the incorrect descriptor; it was not evidence that the methods had no callers.
- Corrected the read-only workflow `.github/workflows/chatgpt-apk-dex-direct-callsite-audit.yml` to search `Lvav;->e(` and `Lvav;->b(`. Evidence-repository commit `99264f686fa652e38b5fc6a7403a37c72c9ee40b`; readback verified the exact target strings.
- Corrected DEX scan run `50017908434`, job `154183609278`, completed SUCCESS. Artifact `17098557218`, SHA-256 `efd3c8af39509843f6805f22d9b312acb4f7e5859cecad830a8a3e33f6dcdcb6`; downloaded ZIP SHA-256 matched; `unzip -t` passed. APK base SHA-256 expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX were scanned.
- Confirmed direct call sites: `Lvav;->e(` has 2 matches — `kav.invokeSuspend` in `classes8.dex` at code offset 186, and `z9v.invokeSuspend` at offset 46 (the coroutine continuation/resume path). The actionable caller is `kav.invokeSuspend`. `Lvav;->b(` has 3 matches — `fav.invokeSuspend` at offset 136, `jav.invokeSuspend` at offset 800, and `qav.invokeSuspend` at offset 434, all in `classes8.dex`.
- Source review of `vav.e` confirms it emits turn lifecycle metadata, invokes an injected `Function1` to obtain a `lic` stream/lifecycle object, passes it to `pdd0.B`, and performs cancellation/error cleanup. It does not itself establish the HTTP endpoint or request body. The next step is to inspect `kav` and identify the concrete callback supplied to `vav.e`.
- Existing JADX export run `50015718094`, job `154176248656`, was still in progress at export step 6 at the time of this entry; its target list includes `kav` and `jav` plus previously missing helper classes. No artifact yet. Inspect and validate it before queuing any further class export; then target only the callback/request classes revealed by `kav`.
- The older Analysis/xref run `50006290243` still uses the incorrect `Ldefpackage/vav;` descriptor and is not authoritative. Do not rely on its zero-target output. No live consumer login, generation, streaming, cancellation, Free entitlement or quota attribution has been tested.


### 2026-12-17 — Focused kav decompilation launched; broad export still stalled

- Rechecked actual qwen branch HEAD before this append: `1990fdb0e2487d3089c1fb9eba7be0e1bcf02efb`. This supersedes older ledger entries that name `0a27cb449c63bcc39a0368570c865d65dbc8594e`; that older value was an intermediate HEAD, not the current branch tip.
- Evidence repo `webmany1985-a11y/telefon-kanal`: broad JADX export run `50015718094`, job `154176248656`, is still `in_progress` at export step 6; artifacts list is empty. Job log retrieval returns Azure `BlobNotFound` HTTP 404, so no class output can be recovered from that route. It has not been declared failed.
- To avoid waiting on the oversized 57-class export, narrowed the same read-only workflow to only `defpackage.kav` and assigned a separate concurrency group so it can run independently. Evidence-repo commit `549c2660aaebc517aec7311b636b287ed3b3d9ae`; readback verified target list and concurrency group. Focused run `50020147199`, job `154191242344`, passed APK assembly/hash, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 setup; class export step 6 is `in_progress`; no artifact yet. Its live job-log endpoint also returns Azure `BlobNotFound` HTTP 404. Poll status/artifacts; do not treat as decompilation success until a validated artifact exists.
- Static evidence still identifies `kav.invokeSuspend` as a direct caller of `Lvav;->e(` in `classes8.dex`; this only prioritizes the class. The exact callback, route, body, response/stream mapping and server cancellation remain unconfirmed until `kav` source and linked classes are inspected.
- No DSH source/build/runtime files, device, app, account, settings, network, region, time or VPN were changed. No live ChatGPT auth or generation was attempted. This checkpoint records analysis/CI orchestration only; no DSH CI validation is claimed.


### 2026-12-17 — Focused kav source validated; next trace is vav.h caller

- Focused read-only JADX run `50020147199`, job `154191242344`, completed SUCCESS. Artifact `17100215992`, GitHub digest and downloaded ZIP SHA-256 both `b52c55cd30d4016810e4bfd6fe89d3d2d668fa37710b2bce4f277f82b686b690`; `unzip -t` passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. One class exported: `defpackage.kav`; auto JADX exit 3 with one Java output (type-inference warnings), fallback exit 0. Both source outputs exist and match their `source-index.txt` hashes: auto `9170706fbec6a9dcf2dc05233db73b2d880d99cd99539fe0a6f24a9390bc12cd`; fallback `232a55ed5e63750e0b2ad1eac0bf55f593dab89901059b18c2d4619da094d836`. Strict independent scan of the ZIP contents found no JWT-like token, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- Confirmed in `kav.invokeSuspend`: it invokes `vav.e(b0x0, String, String, boolean, Function1, String, j5u, String, String, txu, gxg0, continuation)`. The `Function1` is injected into `kav` through its `Function5.G` call; `kav` does not itself construct an HTTP URL or JSON body. Auto and fallback outputs both show the same `vav.e` call; DEX xref from the earlier validated all-11-DEX scan independently identifies `kav.invokeSuspend` as a direct caller.
- Previously validated `lav.java` shows `lav` constructs `kav` and passes it as the fourth argument to an outer injected `Function5`. `vav.h(..., Function5)` wraps that function in `mav`; `mav` then invokes `vav.c(..., lav, ...)`. This establishes the next trace target: find direct DEX callers of `Lvav;->h(` (and `->c(`) to identify the outer callback implementation that supplies the request/stream Function1. Do not equate this orchestration with a confirmed generation route.
- Started expanded raw DEX scan workflow after adding `Lvav;->h(` and `Lvav;->c(` to the existing `e/b` targets. Evidence-repo commit `cc2d984428cc846c1d04587705b587c07b3918e7`; readback verified all four descriptors. Run `50020675213`, job `154193045778`, passed APK assembly/hash, 11-DEX inventory and Python setup; pinned Androguard install is `in_progress`, scan not yet run, no artifact yet.
- Broad export `50015718094` remains `in_progress` at JADX export step 6 with no artifact; job log endpoint returns HTTP 404 `BlobNotFound`. It is superseded for the immediate next step by the validated focused `kav` export plus targeted DEX xref. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes or live ChatGPT auth/generation.


### 2026-12-17 — ZIP-order DEX scan corrects DEX filename attribution; vav.h callers confirmed

- Replaced the raw DEX scanner's `APK.get_all_dex()` enumeration-derived filenames with direct `zipfile.ZipFile` reads of actual `classes*.dex` entry names; pinned Androguard 4.1.3 now parses the exact named entry bytes. The earlier direct scan's class/callsite identities and offsets were right, but its `classes8.dex` labels were incorrect because enumeration order was not ZIP entry order. Do not retain those old DEX filenames.
- Corrected ZIP-order scan run `50021222940`, job `154194924177`, SUCCESS. Artifact `17100481926`, GitHub digest and downloaded ZIP SHA-256 both `c8a6ef5fd63d285ef81ce453715315382d4128697bedc7c36e4f4666f7949659`; `unzip -t` passed. APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX entries were parsed.
- Correct DEX locations/callers: `Lvav;->e(` — `kav.invokeSuspend` and `z9v.invokeSuspend`, both `classes6.dex`; `Lvav;->b(` — `fav.invokeSuspend`, `jav.invokeSuspend`, `qav.invokeSuspend`, all `classes6.dex`; `Lvav;->h(` — `b3t.invokeSuspend` and `l9c.invoke`, both `classes6.dex`; `Lvav;->c(` — `mav.invokeSuspend`, `classes6.dex`. This reconciles the DEX xref with JADX's `kav.java` header (`classes6.dex`). The authoritative caller offsets are in artifact `17100481926`.
- Focused JADX export for `defpackage.b3t` and `defpackage.l9c` is run `50021322922`, job `154195260914`; APK/JADX setup passed, class export step 6 remains `in_progress`, no artifact yet. Its purpose is to identify which outer Function5 callback invokes `kav` and supplies the inner Function1 request/stream factory.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send route/body and response/SSE semantics remain unconfirmed.


### 2026-12-17 — vav.h outer callers decompiled; request callback classes queued

- Focused JADX run `50021322922`, job `154195260914`, completed SUCCESS. Artifact `17101175394`, GitHub digest and downloaded ZIP SHA-256 both `aeaff031622580e2a4eab36798957e5d8716821fccf83b6c18e7dabbd7c1c08d`; `unzip -t` passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Two classes exported: `defpackage.b3t` and `defpackage.l9c`; auto JADX exit 3 with output and fallback exit 0 for each. All four source outputs match their source-index SHA-256 values (b3t auto `9f3f215aeb128b8fbe0dc471f689702eacd7985b5849a4764e26b0b290b0eb8d`, b3t fallback `c53b203ecd9e86f87344ac8992e08d844631af59fc0ffc58d870a58534821485`, l9c auto `743e35c1e2de86fc46e0db27fb2c504b8b098e04d2215ca5641472adf24a868c`, l9c fallback `b99443b8d27595960f7e9c50deb01b56623950dac3a341bb11aaca5dd4200f44`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `b3t.invokeSuspend` is a coroutine lambda owned by `u4t`; it reads a model slug from `hos.k` (defaults to `gpt-5`), then calls `vav.h(vav, model, null, null, null, new gav(vav, ...))`. It wraps the returned flow with `vdf/ab8/s2t/t2t`. This is a strong conversation-turn/streaming candidate, but the route/body still resides in the injected `gav` callback and is not yet proven.
- `l9c.invoke` is a synthetic multi-branch lambda; case 4 calls `vav.h` from a `j5n0` holder and supplies a `fav` callback. The other switch cases are unrelated UI/state work. Do not equate this second caller with ordinary chat generation until `fav` is inspected.
- Focused next export launched: `gav` and `fav`, evidence-repo commit `1638127975f2fab52344d009332ccebe1e683a24`, run `50021958625`, job `154197425965`; APK/JADX setup passed and class export step 6 is `in_progress`, no artifact yet. Goal: follow `gav/fav` into `kav.G`, identify the actual Function1 request/stream factory, then export only its concrete builder/DTO/parser dependencies.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send URL/body and response/SSE event contract remain unconfirmed.


### 2026-12-17 — fav resolves vav.b POST callback; txq is the request builder

- Focused JADX run `50021958625`, job `154197425965`, completed SUCCESS. Artifact `17099759400`, GitHub digest and downloaded ZIP SHA-256 both `1f268dd681375bc55c9cc0c012148b0ffcadba014101ab932f9777faa2635704`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both targets `gav` and `fav` exported; auto JADX exit 3 with source output, fallback exit 0. All four source-index hashes match (fav auto `7ea4fbafc058fa3829a34df8d250582a2f9abe24800fd1b85a29283c8c1ce669`, fav fallback `70cf930c5a4d9ac5ea5ef050fe825f43196c07afe602ae4095e5ccc38e259bfb`, gav auto `309ee135b93626b5b0d8846cb55db8bd4346578ba899bdc57f65121339fa3692`, gav fallback `fd9c95a056f624da333844f23bf4d9aee0874ffa5a55d930f6fcd59a0ce79044`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `fav` is the Function5 callback supplied by the `l9c` caller of `vav.h`. Its `invokeSuspend` calls `vav.b(b0x0, txu, this.w, this.v-or-null, this.x, this.y, awg0, function5, new txq(vav, whu), continuation)`. In `vav.b`, the Function1 mutates the Ktor request builder and the Function5 consumes response channel/metadata. This confirms the concrete POST transport path and narrows the request URL/body builder to `txq` with `whu` configuration. It does not yet prove that this particular `fav` call is the ordinary user message-send route.
- `gav`, supplied by `b3t` from `u4t`, instead calls `vav.f(..., true)`; this is the retry/resume path, not the primary request. Keep it separate from `fav`/POST.
- Follow-up export for `txq` and `whu` is run `50022600424`, job `154199607863`; APK/JADX setup is pending/in progress at checkout, no artifact yet. Next inspect route/path assembly, query/body serialization, and callback dependencies; then identify response DTO/SSE parser. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Direct POST callers separated: jav is resume; qav is primary-send candidate

- Focused JADX run `50023255942`, job `154201856510`, completed SUCCESS. Artifact `17100093991`, GitHub digest and downloaded ZIP SHA-256 both `2a6a7eab5d561b7c06731c75b6b3d09ca106ce8f0e25a6c849bc5080637d1350`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both classes `jav` and `qav` exported; auto JADX exit 3 with output, fallback exit 0. Source-index hashes verified for all four outputs (jav auto `089da833cb0709899c2edc58e1407fed9f52a722a66c3dc32a22b3e8eda082f4`, jav fallback `47d8cd3261243beb2da6e817877dd34002ac1e824b9ac8c30e967dc68e0c46aa`, qav auto `21b1d700cb512d0bd2e82a3695911b32301985466e34e0e5bba17c15b21ce768`, qav fallback `c778ab146d8b3bca3d8f0a23f7ec46ed0ee092adb16d95692acdd84a339d5cf7`). Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `jav.invokeSuspend` is another `vav.b` caller, but it constructs `whu` and passes `new txq(vav, whu)`; txq appends `f/conversation/resume` and a JSON body with `stream:true`. This is a confirmed resume/continuation request, not the initial user-message send. It is now separated from the primary-send search.
- `qav` is the remaining direct `vav.b` caller using a different Function1 request builder: `new hy(vav, fxuVarA, fxuVarA.j0, 19)`. It operates on an `fxu` payload/list and an optional `xl0` attachment/upload state before dispatching. This is the strongest current primary-send candidate, but endpoint and serialized body are not confirmed until `hy`/ `fxu` are inspected.
- Follow-up focused export `hy` and `fxu` launched at evidence-repo commit `64a1fb2f0a60763a5af2059d36c7230eb74f8463`, run `50023804599`; currently queued, no artifact yet. Next inspect route segments, payload serialization, upload dependencies and response consumer; then inspect any DTO/serializer/parser directly referenced by `hy`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav/hy identifies the primary conversation request path and body container

- Focused JADX run `50023804599`, job `154203722022`, completed SUCCESS. Artifact `17102555037`, GitHub digest and downloaded ZIP SHA-256 both `5c15d85392642741065b2d9acaf5db1f6b6fcf6c2f9716d13eb0388d01cdc083`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `fxu` auto JADX exit 0; `hy` auto exit 3 with output and fallback exit 0. Source-index hashes verified: fxu auto `0f3bc9b91b58b09d786f03c21bb763dec3320850a46c3b6debb5a29ff402f2d1`, hy auto `e8510bfeb6b5defde4a69216df6b7f94e24871aa588ca7023332917ae01b0223`, hy fallback `2ffb9d25053a318f7d3dc0a474b8074e21c79dbf1a7342bced08bed03cfbb748`. Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `qav.invokeSuspend` is a direct caller of `vav.b` and supplies `new hy(vav, fxuVarA, fxuVarA.j0, 19)` as the Function1 request builder. `hy` case 19 adds path segments `f/conversation` and applies `wrr.a(..., "/f/conversation")`; it builds JSON from `fxu.Companion.serializer()`, adds `"stream": true`, and assigns it as the request body. This is the primary conversation-send candidate, distinct from the already identified `/f/conversation/resume` request.
- The builder has conditional branches for a submission-check hook (`fxu.k0`), attachment approval context (`fxu.d`), optional upload state (`xl0`), the `x-openai-beacon-google-auth: 2` header under a specific auth implementation, and query values derived from `fxu.a` and `fxu.r`. Exact host/base prefix, HTTP method enum value `zic0.c`, query-key names, and serialized `fxu` field names remain under verification; do not infer them from obfuscated member names.
- Focused serializer/method/helper export is run `50024619631`, job `154206512305`, targets `exu`, `dxu`, `zic0`, `ezg`, `py61`; export step 6 remains `in_progress`, no artifact yet. A previous 5-target run `50024407842` is also still in progress and has no artifact; the prioritized 3-target run is authoritative when complete.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Request contract is static APK evidence only; no consumer request has been replayed.


### 2026-12-17 — Conversation POST method and 61-field JSON schema verified

- Focused schema/HTTP run `50024619631`, job `154206512305`, completed SUCCESS. Artifact `17102301119`, GitHub digest and downloaded ZIP SHA-256 both `634fd12b16e25072ae45c7af7ec7a0942eb3382cf2b6c4d89fa5579dcfb34639`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `exu` serializer accessor auto exit 0; `dxu` auto exit 3 with output and fallback 0; `zic0` auto exit 3 with output and fallback 0. Source-index hashes verified for all five outputs; strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- HTTP method confirmed: `zic0.c` is exactly `POST`; `vav.b` assigns it to the request builder before invoking the supplied Function1. The main conversation route therefore uses POST.
- Path helper verified: `py61.g(wwd1, String[], false)` splits and appends the provided path segments to the URL builder. `hy` supplies `f` and `conversation`, plus `wrr.a(..., "/f/conversation")`. Query helper `ezg.z` inserts a query parameter into `jw7` using the supplied key constant; the concrete key is still being resolved from `wrr`.
- Serializer descriptor `dxu` declares exactly 61 JSON fields for `fxu`. Non-optional fields: `conversationId`, `action`, `messages`, `model`, `timezone`, `timezoneOffsetMin`. Optional fields: `parentMessageId`, `attachmentMimeTypes`, `modelSelection`, `historyAndTrainingDisabled`, `temporaryChatRequestsPersonalization`, `forceDisableFeatures`, `consumerLockdownModeDisabled`, `conversationOrigin`, `continueFromSharedConversationId`, `continueFromSharedPostId`, `forkFromSharedPost`, `continueFromSharedProjectConversationId`, `sharedProjectConversationOwnerId`, `conversationMode`, `suggestions`, `enableMessageFollowups`, `forceUseSse`, `forceUseSearch`, `clientReportedSearchSource`, `forceParagen`, `paragenUiTreatmentOverride`, `editParagenGenerationModeOverride`, `editParagenPromptTemplateOverride`, `variantPurpose`, `rewriteSourceMessageId`, `supportedEncodings`, `acceptedVoiceNoteAudioFormats`, `supportsBuffering`, `supportsWalletEnrollment`, `systemHints`, `mapSearchParams`, `isOnboardingConversation`, `isReasoningSkipped`, `noAuthAdPreferences`, `adsSignals`, `forceAdCreativeIds`, `adsDebug`, `skillsSettingsOverrides`, `branchingFromConversationId`, `branchingFromMessageId`, `isContextTruncationContinuation`, `thinkingEffort`, `serviceTier`, `cyberAccessProgram`, `suggestedAutomationType`, `chosenSuggestion`, `oneOffModelOverride`, `clientPrepareState`, `clientPrepareDispatch`, `clientPrepareSource`, `clientContextualInfo`, `localFunctionNames`, `tppWorkHandoffConversion`, `businessAgentContext`, `genuiStateSnapshots`.
- These 61 serializer fields align in declaration/constructor order with `fxu.a` through `fxu.i0`; `fxu.j0` (upload state) and `fxu.k0` (custom submission hook) are local-only and are not serialized. The request body is this serialized object plus `stream: true`. The message-list element type and action enum values are still being traced from `zs4`/`ixu`.
- Query/base/JSON-helper export run `50025573001`, job `154209760361`, targets `wrr`, `l7g0`, `h7g0`, `lnb`; export step 6 remains `in_progress`, no artifact yet. A separate raw DEX xref run `50025670897` adds the exact `qav` constructor callsite target and is scanning; it will identify the caller that constructs `fxu`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Conversation query flags and request headers traced

- Query/base helper run `50025573001`, job `154209760361`, completed SUCCESS. Artifact `17101777397`, GitHub digest and downloaded ZIP SHA-256 both `641cbc6724d307ae6a300ddfbf29653a10564c46fb6ec7086ed62a59381005fa`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `wrr`, `l7g0`, `h7g0` auto exit 0; `lnb` auto exit 3 with output and fallback exit 0. Source-index hashes verified for all five source files; strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `wrr.j` is the typed `ConversationRequestId` query/feature key object; `wrr.k` is `ProjectRequestId`. `ezg.z(value, jw7, key)` inserts a typed query parameter using that key object. Exact wire query-name mapping is pending `nv7/jw7` inspection. `wrr.a(jw7, route)` marks the request as `SensitiveFileRequestRoute` and disables HTTP logging; it is not the path appender. `py61.g` appends path segments to the URL builder. `wrr.r` allowlists `openai.com`, `chatgpt.com`, `chatgpt-staging.com`, `api.openai.org`, and `api.openai-staging.com`; this is host validation, not proof of the selected base host.
- `lnb` case 3 is the common request-header mutator used by `vav.b`. It sets `Cache-Control: no-cache`, `Connection: keep-alive`, optional `X-Sentinel-Payload`, optional `x-conduit-token`, then calls `vav.a` to set `oai-session-id`, `x-oai-convo-session-id`, and `x-oai-turn-trace-id`. It also adds `OAI-Echo-Logs` from the last ten internal echo-log entries. For the `qav` call, the four string arguments to `vav.b` map respectively to sentinel payload, conduit token, session ID, and turn-trace ID. Exact origin of these four values remains to be traced from the `qav` constructor caller.
- Main request contract is now: HTTP `POST`; URL path segments `f/conversation`; body is the 61-field serialized `fxu` DTO plus `stream: true`; query parameter is typed as ConversationRequestId; session/sentinel/conduit headers are injected by `lnb`; optional ProjectRequestId and auth/attachment-specific hooks exist. Exact base host/prefix and query wire name remain open.
- Message/action serializer export run `50026726563`, targets `xs4`, `ys4`, `hxu`, `gxu`, queued; raw DEX qav constructor-xref run `50026469148` is scanning. These will map message fields/action enum and trace the origin of `fxu` plus sentinel/session inputs.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav constructor caller traced to rav; exact-signature xref failure corrected

- Raw DEX run `50026469148`, job `154212926675`, completed SUCCESS. Artifact `17102503799`, GitHub digest and downloaded ZIP SHA-256 both `fa93e44ed9a05778db4538bbe5fa1242dc004b1d60b9ff11e3d49592de5f4479`; ZIP integrity passed and APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- First xref attempt used a fully qualified qav constructor descriptor and returned CALLSITE_COUNT=0. Diagnosis: Androguard's formatted method reference inserts spaces between descriptor tokens, so the exact contiguous string did not match. Changed target to prefix `Lqav;-><init>(`; corrected run `50026469148` returns 2 callsites, proving the class and constructor exist. One is the expected self-copy in `qav.G` at offset 58; the external constructor call is `rav.invokeSuspend` in `classes6.dex` at offset 1404. Do not treat the first zero as evidence of no callers.
- The next upstream owner of the serialized `fxu` payload and four transport strings is therefore `rav.invokeSuspend`. Focused JADX export for `rav` is run `50027135402`, job `154215171461`, currently at checkout/setup, no artifact yet. Inspect it to map the `fxu` construction, message/action values, sentinel payload, conduit token, session ID and turn-trace ID.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — rav launcher and serialized message schema verified; upstream caller scan underway

- JADX focused run `50027135402`, job `154215171461`, completed SUCCESS. Artifact `17103375321`; ZIP SHA-256 `97f5130b16d409986ccbf4b758a2b68b168c90c15075760d4a188a6824718d5b`, matching GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Source-index hashes for both `rav.java` exports independently verified: auto `9889a5cc1d23edc97c9696d499d4db29f45e88df5b5c2d12f11837face17706b`, fallback `588bcca92553393698e4b2b87979bc22f3e8da24bac8c76d23b0a5db3e0c0b77`. Auto JADX exit 3 with output; fallback exit 0. Strict independent scan of both source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rav.invokeSuspend` is the external caller constructing `qav` and `mav`. It receives an already-built `fxu` DTO, `vav` transport, and four String arguments plus `tyw`; it constructs `kpz0` from coroutine state and passes `fxu`, request state, `tyw`, `vav`, and the four strings to `qav`. The external DEX constructor xref is run `50026469148`, artifact `17102503799`, with exactly two qav-constructor hits: expected self-copy in `qav.G` and external construction in `rav.invokeSuspend` (classes6.dex, offset 1404). Initial fully-qualified-descriptor xref returned zero because Androguard output separates descriptor tokens; prefix matching fixed it.
- `rav` also derives three booleans from `fxu`: whether the request is a particular conversation mode with a first user message whose metadata flag is not true; whether a custom submission hook `fxu.k0` exists; and a mode/attachment condition based on `fxu.C`, `fxu.j0`, and `fxu.l == "tpp"`. These are passed to `mav` with the qav callback. Their product meaning is not inferred beyond the source logic.
- Message serializer `xs4` (auto export failed with partial source; fallback succeeded) confirms each `zs4` message serializes 10 fields: `id` (through `wwm0.a`), required `author` (`ct4`), optional `user` (`xt4`), optional `content` (`yr4`), optional `createTime` (`wgf0`), `status` (`ut4`), optional `endTurn` (Boolean), optional `channel` (String), optional `recipient` (String), and `metadata` (`rt4`). Exact nested field schemas and action enum values remain to be extracted.
- Request-context key class `wrr` confirms typed keys `ConversationRequestId` (value type `uet`), `ProjectRequestId` (value type `pux0`), and `SensitiveFileRequestRoute` (String); it also defines auth/integrity flags `NoAuth`, `DisableDPoP`, `RequestAccessToken`, `ManualUnauthorizedHandling`, `RetryExpiredAccessToken`, `MixedAuth`, `NoAccountId`, `NoIntegrityCheck`, `NoHttpLogging`, `FailOnPlayIntegrity`, and `BodyIntegrityCheck`. These are typed request-context attributes, not proven URL query-string parameter names. `wrr.r` allowlists the five OpenAI/ChatGPT production and staging domains already recorded above; this does not establish which host is selected for a given request.
- New raw DEX caller scan run `50029518986`, job `154223335640`, is still in progress at the invoke scan; it adds `Lrav;-><init>(` to the earlier vav/qav targets to identify the UI/orchestration method constructing `rav`. New JADX pipeline run `50029544417`, job `154223422148`, is still exporting `fxu`, `qav`, and `mav`; no artifact yet. Both workflows had passed checkout, original APK assembly/hash validation, and pinned tool setup before their active analysis steps.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. This remains static inspection of the original APK and its request pipeline.


### 2026-12-17 — qav/mav request preparation and fxu field mapping verified

- Focused JADX run `50029544417`, job `154223422148`, completed SUCCESS. Artifact `17103976700`; ZIP SHA-256 `dafb2f0319a02d0796ff63b8cfc5883f5704abaa79f9dcedfa4861d30eabc6d7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All five source-index hashes independently verified. Strict secret scan of source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals. `fxu` auto exit 0; `qav` and `mav` auto exit 3 with source output and fallback exit 0.
- `qav` is the Function5 callback that prepares the final `fxu` payload and invokes `vav.b`. When `fxu.j0` upload state exists, it awaits upload/attachment handling via `xl0.c` for an already-known message or `xl0.a` for the first message; it then reduces the outgoing message list to the returned `zs4` message. It invokes the supplied callback, creates a copy of `fxu` with the selected message list, and calls `vav.b` with the original request context, `txu`, four String parameters, `awg0`, a Function5 callback, and `hy` case 19 as the final JSON body builder. Without upload state, it still invokes the callback and sends the original message list. This confirms attachment processing is upstream of the final `POST /f/conversation` serialization.
- `mav` is the orchestration wrapper around the send callback. It looks up model metadata using the model string (`fxu.f`); selects a request timeout using typed constants `wrr.p` (1 minute) or `wrr.q` (14 minutes), and creates a `txu` with that duration and a model eligibility boolean. It then prepares preflight/callback state and invokes `vav.c` before/around the Function5 send callback. The source establishes the timeout values and model lookup branch, but the complete business meaning of the booleans and preflight subcomponents is still under analysis.
- Raw DEX xref run `50029518986`, job `154223335640`, completed SUCCESS. Artifact `17104242977`; ZIP SHA-256 `5493a7f97799e14e157fafcadb91761f25d41245f5afb8f67facfcbb36f99bad`, matching GitHub digest; ZIP integrity passed. It scanned all 11 DEX files from the verified original APK. Exact external constructor caller for the conversation-send `rav(fxu, vav, ...)` is `f5n0.invoke` in classes6.dex, offset `0x530` (decimal 1328). Other hits include `v2n1.s` constructing a different `rav` overload and `np.invokeSuspend` constructing a list/export overload; those are not the conversation-send caller. The next focused JADX run is `50030236174` targeting `f5n0`.
- `fxu` JSON serializer `dxu` maps its 61 JSON fields in order to the Kotlin data object's fields `a` through `i0`: conversationId→a, action→b, parentMessageId→c, messages→d, attachmentMimeTypes→e, model→f, modelSelection→g, historyAndTrainingDisabled→h, temporaryChatRequestsPersonalization→i, forceDisableFeatures→j, consumerLockdownModeDisabled→k, conversationOrigin→l, continueFromSharedConversationId→m, continueFromSharedPostId→n, forkFromSharedPost→o, continueFromSharedProjectConversationId→p, sharedProjectConversationOwnerId→q, conversationMode→r, suggestions→s, enableMessageFollowups→t, forceUseSse→u, forceUseSearch→v, clientReportedSearchSource→w, forceParagen→x, paragenUiTreatmentOverride→y, editParagenGenerationModeOverride→z, editParagenPromptTemplateOverride→A, variantPurpose→B, rewriteSourceMessageId→C, supportedEncodings→D, acceptedVoiceNoteAudioFormats→E, supportsBuffering→F, supportsWalletEnrollment→G, timezone→H, timezoneOffsetMin→I, systemHints→J, mapSearchParams→K, isOnboardingConversation→L, isReasoningSkipped→M, noAuthAdPreferences→N, adsSignals→O, forceAdCreativeIds→P, adsDebug→Q, skillsSettingsOverrides→R, branchingFromConversationId→S, branchingFromMessageId→T, isContextTruncationContinuation→U, thinkingEffort→V, serviceTier→W, cyberAccessProgram→X, suggestedAutomationType→Y, chosenSuggestion→Z, oneOffModelOverride→a0, clientPrepareState→b0, clientPrepareDispatch→c0, clientPrepareSource→d0, clientContextualInfo→e0, localFunctionNames→f0, tppWorkHandoffConversion→g0, businessAgentContext→h0, genuiStateSnapshots→i0. The upload state `j0` and custom submission hook `k0` are local-only and are not among the 61 serialized fields.
- New follow-up runs: nested message DTO export `50029966775` is still in progress (targets `zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`); `f5n0` export `50030236174` is still in progress; transport class export `1f8a450b2060168aeadfc4aff7811c9270997793` has been committed and its workflow dispatch is pending confirmation (targets `vav`, `hy`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — f5n0 request-input adapter and complete top-level message DTO structure

- Focused JADX run `50030236174`, job `154225818476`, completed SUCCESS. Artifact `17103567424`; ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `8279ef5552b35814225cb990e33902405f06b105ae425dc17f64ae51dd051e82`, fallback `69241feeeb68a67042831f1245ad74f0d50ff4de3b99e85d81d2dfeb9cf36f79)); auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0.invoke` is the adapter that creates the conversation-send `rav`. It obtains `fxu` after client-prepare bookkeeping, updates the DTO with client prepare state/dispatch/source, calls a callback with the updated DTO and a Boolean, obtains display-density context, and constructs `rav` with `vav`, three captured String values, a fourth String supplied to its Function1 invocation, a `tyw` callback, and `dau.b`. The resulting mapping to the four `vav.b` header parameters is: parameter 1 = the String supplied to `f5n0.invoke`; parameter 2 = `dau.b`; parameter 3 = `f5n0.d`; parameter 4 = `f5n0.c`. Based on the already verified `lnb` mutator, these are respectively sentinel payload, conduit token, session ID, and turn-trace ID. The upstream origin/creation of these four values remains to be traced; do not treat their semantic names as evidence of how they are produced.
- The `f5n0` adapter uses a `lau` preparation registry and `cau`/ `bau`/ `p9u` state, records prepare telemetry through `t9u.a(...)`, then updates `fxu` through its copy helper before sending. This is a separate client-prepare layer, not proof of server-side entitlement or successful authorization. Next targeted export is `dau`, `lau`, `j5n0`, and `qq0`; DEX xref run `50030711922` adds `Lf5n0;-><init>(` to identify its construction site.
- Nested message DTO export run `50029966775`, job `154224891458`, completed SUCCESS. Artifact `17105275200`; ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matching GitHub digest; ZIP integrity passed; all nine source-index hashes independently verified. All nine targets (`zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`) decompiled with auto exit 0. Strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like, or access/refresh-token assignment literal.
- Message `zs4` structure is confirmed: `id` is typed `wwm0` (wire string wrapper); `author` is required `ct4` (role enum `ht4` plus optional author string and optional `ft4`); optional `user` is `xt4` (one String); `content` is a polymorphic `yr4`; `createTime` is `wgf0` (seconds+nanos instant); `status` is `ut4` with values `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; optional `endTurn` Boolean; optional `channel` and `recipient` Strings; `metadata` is `rt4` (large structured object, detailed schema pending). Action enum `ixu` has exactly `Next`, `Variant`, `Continue`. This refines the earlier 10-field schema without changing its wire field names.
- Transport export `50030399696` (targets `vav`, `hy`) remains in progress at JADX export. The new DEX xref run `50030711922` and prepare-state export run associated with commit `ee456012b0ab9486f24b0fff2de9c08dd84fa09d` have been dispatched/queued; confirm exact run IDs/status before treating them as running.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — vav transport and hy conversation body-builder contract verified

- Transport JADX run `50030399696`, job `154226367860`, completed SUCCESS. Artifact `17103084311`; ZIP SHA-256 `1b81259cfbae84dafa3edcca0b0b990dbcb4b52abcc0ab0ae356cc4705797882`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All four source-index hashes independently verified. `vav` and `hy` auto JADX exit 3 with output and fallback exit 0. Strict secret scan of all exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `vav.b` constructs the request builder with HTTP method `POST`, sets typed request-context attribute `MixedAuth` (`wrr.f`), invokes the supplied Function1 body builder, applies common request plugins, optionally adds `Priority`, optionally adds `x-openai-web-sse-compression` based on client capability and the supplied `awg0` state, then applies the four custom header values via `lnb`. It stores the `txu` timeout in the request builder and conditionally adds `debug=true`; it executes through `plc0.b`. This is the concrete transport implementation behind the previously confirmed POST.
- Exact four-header mapping is now cross-checked from both `vav.b` and `lnb`: parameter 1 → `X-Sentinel-Payload`; parameter 2 → `x-conduit-token`; parameter 3 → both `oai-session-id` and `x-oai-convo-session-id`; parameter 4 → `x-oai-turn-trace-id`. The mutator also adds `Cache-Control: no-cache`, `Connection: keep-alive`, and `OAI-Echo-Logs` (the last ten internal echo-log entries joined with commas). `vav.a` is the exact session/turn header setter.
- `hy` case 19 builds path segments `f/conversation`; marks `SensitiveFileRequestRoute="/f/conversation"` and `NoHttpLogging`; conditionally adds `x-openai-beacon-google-auth: 2` for a specific client implementation; enforces the custom submission-check service when `fxu.k0` exists, otherwise verifies that each outgoing message has the required approval context; and, when upload state exists, attaches either `RetryExpiredAccessToken` for conversation origin `tpp` or `ManualUnauthorizedHandling` for other origins. It serializes the 61-field `fxu` object, adds `stream: true`, and stores the JSON body in the request builder.
- The conversation ID (`fxu.a`) is inserted into the typed `ConversationRequestId` context key (`wrr.j`); if `fxu.r` is a project conversation, its project ID is inserted into typed `ProjectRequestId` (`wrr.k`). These are request-context attributes in the client builder, not proven URL query-string names. Their downstream transport/interceptor mapping remains to be traced. The base host/prefix is also still open; do not infer it from the host allowlist.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced conduit UUID extraction and f5n0 construction xref

- DEX xref run `50031227743`, job `154229201349`, completed SUCCESS. Artifact `17103947956`; ZIP SHA-256 `2667bacdea6170953efcae1f176c9a5f9ba9a255d9065a175b6398566a85ab9c`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It enumerated all 11 DEX files (classes.dex through classes11.dex) and traced 5 typed request-context fields. `Lf5n0;-><init>(Lj5n0; String; String; Lfxu; String; Lay0; Lqq0;)` has exactly two callsites: unrelated UI/layout lambda `v8n1.F` and conversation-send creator `h1t.invokeSuspend` (classes6.dex, offset 504). The latter is the only constructor overload used for the request pipeline. `ConversationRequestId` (`wrr.j`) has 36 references; `ProjectRequestId` (`wrr.k`) 12; `MixedAuth` (`wrr.f`) 96; `NoHttpLogging` (`wrr.i`) 39; `SensitiveFileRequestRoute` (`wrr.m`) 8. The request ID attributes are consumed across request middleware and conversation routes; exact network serialization is still being traced.
- Prepare-state JADX run `50030755760`, job `154227576370`, completed SUCCESS. Artifact `17104599369`; ZIP SHA-256 `5d757cd668ab78da2249859806c41a42af5252df29f3224e2271ef6e929a7f34`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `dau` auto exit 0; `lau`, `j5n0`, `qq0` auto exit 3 with output and fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `lau.d(String)` splits a token-shaped string, Base64URL-decodes its JWT payload segment, parses the JSON, and extracts the `conduit_uuid` claim. `lau.m(bau, ...)` invokes this extractor on `bau.a` and places the resulting string into `cau.a`; `lau.l(eau, fxu, ...)` validates prepare/completion reservation and message context before producing that `cau`. In `f5n0.invoke`, `cau.a` becomes `dau.b`, which is passed as `vav.b` parameter 2 and therefore becomes the `x-conduit-token` header. Thus the header value is the extracted `conduit_uuid` claim, not the complete token string. The exact upstream issuer/prepare endpoint and token validation path remain open; the extraction method alone does not establish signature verification.
- `lau` records client-side conduit prepare attempts/results, token-returned state, attempt IDs and durations; it tracks consumed/available prepare reservations and rejects context mismatches, missing prepare/completion, unavailable reservations and already-consumed values. This is a separate per-conversation prepare mechanism, not the ChatGPT account access-token refresh flow.
- Next source targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` are queued in run `50031967021`; these will establish the caller arguments and the conduit token object structure. The HTTP client/base/executor export `50031293439` (targets `rgc0`, `plc0`, `p5k1`, `c30`) remains in progress; no artifact yet.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — reconcile current request trace with previously verified public-app base URL and SSE handoff

- Correction/precedence note: the earlier statement in the 2026-12-17 vav section that the base host/prefix remained open is superseded by already verified public-release Valdi/DEX evidence in the canonical active task. The native API base is `https://android.chat.openai.com`; the primary conversation route is `POST /backend-api/f/conversation`. Current `hy` case 19 appends relative path segments `f/conversation`; the base client supplies the `/backend-api` prefix. The current `rgc0/plc0` export is to trace base configuration and request-context middleware, not to rediscover the already-confirmed host.
- Previously verified streaming contract remains applicable to the public release (11/11 DEX hashes identical): native direct worker uses SSE with reconnect disabled; `stream_handoff` resumes by POST to the supplied path plus `/resume`, carrying `conversation_id`, `model`, `offset`, `stream: true`, and `x-conduit-token`; at most three handoffs are supported. The present conduit analysis now explains that the `x-conduit-token` header value is sourced from the `conduit_uuid` claim extracted from the prepare result. Remote cancellation, authenticated WebSocket use in the main stream, and exact downstream request-context mapping remain separate open questions.
- This is a reconciliation of prior verified evidence, not a new inference from the `vav.j` SSE-compression host check. No change to DSH source/runtime/device/account/settings or live requests.


### 2026-12-17 — h1t caller narrows all four conversation header inputs

- Focused JADX run `50032462127`, job `154233482054`, completed SUCCESS. Artifact `17104628109`; ZIP SHA-256 `09bce20c6c7d03d0f4751326ca8041dff95156c4480007b914c1ea9a40b8871b`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `bbc1bbb46ed5daf830d1a49ac514edf36ff9210c3f702601d486864eab8a7d20`, fallback `79bf9b35878e9677ea28b4b226a405cf7b1499dbb34fe6917d474f8b7f4e49b7`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX xref already located the conversation-send constructor call in `h1t.invokeSuspend`; source now confirms it. `h1t` registers the active `eau/p9u` prepare state under a captured string in `lau`, awaits `w5y.E` to obtain the updated `fxu`, applies the attachment/custom-submission callback state, then constructs `f5n0` and wraps it in `dnd` with the conversation ID and parent-message ID. This is the UI/orchestration entry into the lower-level send pipeline.
- The four custom header values are now traced back one level: (1) `X-Sentinel-Payload` is the String passed at runtime to `f5n0.invoke(Object)`; its producer is still unknown. (2) `x-conduit-token` is `dau.b`, normally the `conduit_uuid` extracted by `lau` from the prepare result; if that extraction is null, `f5n0` falls back to the captured `h1t.X` String. (3) `oai-session-id` and `x-oai-convo-session-id` receive captured `h1t.Y` (stored as `f5n0.d`). (4) `x-oai-turn-trace-id` receives captured `h1t.u` (stored as `f5n0.c`). The `h1t.u` value is also used as the key/context for Conduit prepare bookkeeping and the callback objects `ay0/qq0`; exact semantic identity beyond those callsites is not assumed.
- `h1t` creates `dnd(j5n0, f5n0, qq0, fxu.conversationId, fxu.parentMessageId)`; the next target is `dnd` to trace the runtime String supplied to `f5n0.invoke` and therefore the source of `X-Sentinel-Payload`. Also inspect `v6p`, `w5y`, `u4t`, `ay0`, and `qq0` only if required by that call chain.
- The HTTP client/base/executor export `50031293439`, job `154229430156`, completed SUCCESS. Artifact `17103034958`; ZIP SHA-256 `f9e90b55bea4ec969f714e8ae5ad6e90351928acb328fdfcbb28374363542e35`, matching GitHub digest; ZIP integrity passed. Targets `rgc0`, `plc0`, `p5k1`, `c30`: `rgc0` and `plc0` auto exit 3 with output/fallback 0; `p5k1` and `c30` auto exit 0. `rgc0` is the configured Ktor HttpClient with installed plugins; `plc0` adapts `rjc0` to the client request executor; `p5k1` wraps that HttpClient plus app service/config dependencies. `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it is not itself proof of the ChatGPT account credential. The host remains the already verified `https://android.chat.openai.com` from the public-release audit.
- The new HTTP client/session config export run `50032925181` is queued (targets `qx9`, `wbr`, `k90`, `n90`, `xf8`, `c751`); the multi-target Conduit prepare export `50031967021` remains in progress (targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — conduit prepare token object and client-side validity window verified

- Conduit prepare JADX run `50031967021`, job `154231803443`, completed SUCCESS. Artifact `17105707269`; ZIP SHA-256 `403203a9e23e2b76fe9b6a1acce0423845eabc1bb11781915595f8eb06cc5bcb`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 10 source-index hashes independently verified. `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` auto exit 0; `h1t` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `bau` is the stored prepare-token record: `a` token string, `b` associated `fxu` request context, `c` attempt identifier, `d/e` time bounds. `eau` records a prepare attempt sequence/time and optional `bau`; `cau` records the extracted `conduit_uuid`, result metadata, original `bau`, and prepare outcome. `lau.d` extracts `conduit_uuid` from the JWT payload; `lau.m` performs consumption tracking and produces the `cau`; `lau.l` enforces context/reservation matching before completion.
- `lau.a` parses the prepare token payload's `iat` and `exp` claims and derives a bounded local validity window; the configured maximum is 60 seconds, with a 5-second safety margin in the time-bound calculation. It associates the token with the exact `fxu` context and a sequence/session attempt ID. The inspected method does not perform JWT signature verification; this is a statement about `lau.a` only, not a conclusion that no other component validates the token.
- Client-side prepare outcomes explicitly distinguish `fallback`, `context_mismatch`, `no_prepare`, `no_completion`, `reservation_unavailable`, `success_without_token`, `prepare_failed`, and `already_consumed`. These are internal prepare-state results, not HTTP status codes or account-entitlement outcomes. `s9u` telemetry names the operation `fast_conversation_prepare`, tracks `conversation_session_id`, model ID, whether a conduit token was returned, prepare count, request path `f`, and prepare/round-trip timing. This confirms Conduit Prepare is a short-lived per-conversation request-preparation mechanism, distinct from ChatGPT account OAuth refresh.
- The source confirms that the value passed as `x-conduit-token` is a `conduit_uuid` claim, with a fallback string if prepare does not yield one. The producer of `X-Sentinel-Payload` is still unknown; `dnd` is the next focused target because `h1t` passes the `f5n0` callback into that worker.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced X-Sentinel-Payload to the conversation integrity-token provider

- Focused DND JADX run `50033262928`, job `154236219533`, completed SUCCESS. Artifact `17105762531`; ZIP SHA-256 `97b3f9c2fd57a7aa3adcebb0e91be401e5bb3a06a203c4da00d67c601b05293d`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `e38fd78f3ef620130dd795862085af5d5ddfc36b61d5287c5760be04f6190c2a`, fallback `b981215dc515855d155bb9705b75666a86df61b85423720b55d0983765eed44f`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `dnd` is the coroutine worker created by `h1t`; it receives `f5n0` as a Function1 callback plus `qq0`, conversation ID, and parent-message ID. In the normal conversation-send branch it checks feature flag `kbv.s0`. When the flag is false, it signals `px91.IntegrityToken` through the state callback, calls `dgt.c(conversationId, parentMessageId)`, and converts the result into the String passed to `f5n0.invoke`. This is the previously unknown producer path for header parameter 1 / `X-Sentinel-Payload`.
- On integrity-token success (`e7p0` containing `uft`), `dnd` serializes a `p3b` containing the two strings returned by `uft.a()` and `uft.b()`, wrapped in `r3b`, using the `q3b` serializer. On provider failure (`z6p0`), it serializes an `l3b` error object instead. If `kbv.s0` is true, it passes null to `f5n0` without calling `dgt.c`. Thus `X-Sentinel-Payload` is a serialized client integrity result/error envelope, not the Conduit JWT or ChatGPT account access token. Exact JSON property names and newline semantics remain pending serializer export.
- The canonical active task already records `dgt` as the app's conversation integrity-token provider using Play Integrity Standard API with cached/refreshable tokens. This callsite now proves that provider is wired into the main `POST /backend-api/f/conversation` send path. No attestation bypass, identity substitution, or live integrity request was performed.
- Next focused serializer run `50033773358` targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, and `kbv`; this will map the exact payload schema and the controlling feature flag.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — HTTP requester diagnostics and session identity config mapped

- HTTP client/session config JADX run `50032925181`, job `154235045152`, completed SUCCESS. Artifact `17106450013`; ZIP SHA-256 `e5ccf8951082175a3dc83c6890b06aa7aafbe78498014c51acb3c26359030625`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `qx9` auto exit 3 with output/fallback 0; `wbr`, `k90`, `n90`, `xf8`, `c751` auto exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rgc0` is the configured Ktor HttpClient and plugin registry; `plc0` adapts `rjc0` request-builder state into `rgc0.c` execution; `p5k1` is the app request wrapper over that client. The already confirmed base remains `https://android.chat.openai.com/backend-api`; this export does not alter that conclusion.
- `qx9` common requester records structured request diagnostics: `server_request_id`, `http_status_code`, `api_error_code`, request path/method, queue duration, request duration, transport, and request outcome. On failures it walks wrapped causes to identify Ktor `ResponseException` and OpenAI `ApiServiceError`; it separately captures whether a DPoP header was present and whether Authorization used `DPoP`, `Bearer`, another scheme, or was absent. It also distinguishes cancellation, prefetch suppression, other result wrappers and HTTP/API errors. This supports separating authorization, API, network and streaming failures rather than treating every HTTP error as `invalid_grant`.
- `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it carries a `k90` identity/profile plus session metadata. `k90` wraps profile/account state and app identity; `n90.a` combines the identity prefix and session identifier with `__` only when its Boolean mode is enabled. These classes describe client session identity; they do not themselves expose the account access token or prove a successful authorization.
- The next auth-context export is run `50034136555` (targets `z9k0`, `qdx`, `ibk0`, `xkc0`, `wkc0`), focused on the `ConversationRequestId`/`ProjectRequestId` middleware consumers and their interaction with `MixedAuth`. The integrity-payload schema export `50033773358` (targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) remains in progress; the raw DEX xref update `50034287977` adds `h1t`, `dnd`, and `dgt.c` callsites and is in progress.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — integrity payload model and feature gate verified

- Integrity payload JADX run `50033773358`, job `154237990824`, completed SUCCESS. Artifact `17106955081`; ZIP SHA-256 `ff95f2545acd3e84e5c183395a13ca418c4021d6b99d4a14461b0551ca81aa92`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All six source-index hashes independently verified; every target (`uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) auto JADX exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Success payload structure: `uft` exposes two Strings through `a()` and `b()`; `p3b` stores those two optional Strings; `r3b` wraps `p3b`; the wrapper is serialized by `q3b`. Exact JSON property names are defined in serializer descriptor classes `n3b/m3b`, not yet exported, so they remain open rather than guessed.
- Failure payload structure: `l3b` wraps `j3b`, containing exception message and stack-trace text. The client truncates the stack-trace text to 1,000 characters before serialization. Thus the `X-Sentinel-Payload` value can be a serialized error envelope when the integrity-token provider fails, rather than an absent header. Exact error JSON property names are still pending descriptor export.
- Event enum `px91` has `IntegrityToken("integrity_token")` and `RequestSse("request_sse")`; the send worker emits the integrity-token event to its callback before calling the provider.
- The controlling `kbv.s0` feature flag is not a descriptive named flag in this APK: it is registered by opaque remote-config identifier `3594657685`. Source proves the branch behavior only: when `kbv.s0` is false, call `dgt.c(conversationId,parentMessageId)` and serialize its success/error result; when true, skip the provider call and pass null to the header builder. Do not invent a friendly flag name or assume its default value.
- Next serializer-descriptor export should target `n3b`, `m3b`, `k3b`, `g3b`, and `j3b` to resolve exact JSON keys. Auth-context export `50034136555` remains in progress; DEX xref `50034287977` remains in progress with h1t/dnd/dgt callsites.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or integrity requests.


### 2026-12-17 — raw DEX xrefs identify u4t as the conversation orchestration entry

- Raw DEX xref run `50034287977`, job `154239748637`, completed SUCCESS. Artifact `17106555772`; ZIP SHA-256 `f6ce7de02c9a2221a17c291007dbf2b86cd2966bec3dc3d7a2414d17e68ab61f`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It scanned all 11 DEX files.
- `h1t.<init>` has two callsites: its generated `create` copy and the real external constructor call in `u4t.H0` (classes.dex, offset 1362). `u4t.H0` has a long parameter list containing the strings later captured by `h1t`; this is the next high-level orchestration method to decompile to identify the origin/meaning of the session, turn-trace and conduit-fallback strings.
- `dnd.<init>` has 12 callsites across unrelated coroutine variants; the conversation-send construction is `h1t.invokeSuspend` (classes6.dex, offset 534). `dgt.c` has two callsites: the main conversation-send worker `dnd.invokeSuspend` (classes5.dex, offset 190) and a second integrity-token caller `agt.invokeSuspend` (classes5.dex, offset 24). The latter is a separate path and should be inspected only after the main send path is complete.
- The next focused JADX run `50035050022` targets `u4t`; it is in progress at checkout/setup. No live integrity request or DSH runtime change.


### 2026-12-17 — request-context validation middleware distinguished from wire serialization

- Auth/context JADX run `50034136555`, job `154239227973`, completed SUCCESS. Artifact `17105934800`; ZIP SHA-256 `9e37b8c51309d53b1870b3adc021824efd21bee626dbc1d0fca357b056095008`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All eight source-index hashes independently verified. `ibk0`, `wkc0` auto exit 0; `z9k0`, `qdx`, `xkc0` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `z9k0.b(rjc0, ibk0)` is a request-context/path consistency validator. It checks that a supplied conversation ID agrees with the typed `ConversationRequestId` and/or URL `conversation_id` path segment; for project requests it checks the typed `ProjectRequestId`, `Chatgpt-Project-ID` header, URL `project_id`, or `gizmo_id` path segment. It returns an allow/deny Boolean for the plugin. This confirms these typed attributes are used to validate request-target context; it does not establish that they become URL query parameters or headers on the wire.
- `qdx` implements `AuthenticatedValdiApiService`, a separate Valdi API bridge rather than the native conversation sender. It conditionally sets `MixedAuth` on certain Valdi POST requests, applies route-specific timeout and sensitive-route context, and for `/backend-api/widget_server_action` extracts a project/request ID from the request body and stores it in the typed `ConversationRequestId` context. Do not conflate this Valdi bridge with the native `vav.b` conversation request.
- `xkc0` defines request retry metadata: `RequestRetryPolicy`, `RequestRetryObserver`, and `RequestBodyReplayAllowed`. `wkc0` has `None`, `Standard`, and `NonIdempotentConservative` policies. The effective retry policy selected for the main conversation POST is still unverified; do not assume POST is retried.
- This resolves one earlier open point: `ConversationRequestId` and `ProjectRequestId` are definitely consumed for context/path consistency and Valdi bridging, but their exact downstream representation in the native `vav.b` request remains open. Next focus is `u4t.H0` (the sole real caller of `h1t`) and the native auth/client plugin path, not further repeated analysis of `z9k0`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — original APK submit-preparation callback and nested message DTO export verified

- Completed JADX run `50030236174`, job `154225818476`, SUCCESS. Artifact `17103567424` (`chatgpt-request-helpers-8320712b098bb1c1600473e90a1efedb81dc79c5`), ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matches GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both JADX outputs for `f5n0` were retained; auto JADX exited 3 with partial Java source and fallback exited 0. Both source-index hashes independently verified. Strict secret scan across both Java exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Completed nested message DTO run `50029966775`, job `154224891458`, SUCCESS. Artifact `17105275200` (`chatgpt-request-helpers-c33f85e07ef32626273216a7f64cc3418dbba728`), ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matches GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matches `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All nine source-index hashes verified. All nine targets exported successfully (JADX exit 0). Strict secret scan across source files found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0` branch 0 is a submit-preparation/orchestration callback, not the HTTP serializer itself. It takes a `j5n0` owner, two String identifiers, an `fxu` request, another String, `ay0`, and `qq0`; removes pending preparation state from a synchronized map; merges/derives a prepared request context; emits preparation telemetry; updates `fxu` via copy with a prepared state value; invokes a callback with the updated `fxu` and a Boolean; reads Android display density relative to stable density; adds the resulting density value to another `fxu` copy; constructs `rav` with that request and transport. The path catches ordinary exceptions and serialization/timeout errors into typed results, while cancellation is rethrown. Exact semantics of the two String IDs and the prepared state remain open pending `j5n0`/owner inspection. `f5n0` has a second synthetic lambda branch for layout/scroll work; do not confuse it with branch 0's conversation submit-preparation path.
- `zs4` is the serialized message DTO with ten properties. Confirmed fields/types/defaults from constructor: required `id: String`, required `author: ct4`, optional `user: xt4`, `content: yr4` defaults to an empty/sentinel `i46.INSTANCE`, optional `create_time: wgf0`, `status: ut4` defaults to `FinishedSuccessfully`, optional `end_turn: Boolean`, optional `channel: String`, optional `recipient: String`, and `metadata: rt4` defaults to an all-null/default instance. The earlier label `InProgress`/other status enum names were corrected: `ut4` values are `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; default is `FinishedSuccessfully`.
- `ct4` author DTO contains required `ht4` author enum plus optional String and optional `ft4` field. `xt4` is a one-String user DTO. `yr4` is a content interface with a polymorphic serializer (`xr4`), so its concrete content variants are not yet identified. `wgf0` is a seconds+nanos timestamp value type. `wwm0` wraps a MessageId String. `ixu` is an enum with `Next`, `Variant`, `Continue`; exact containing field/property still to be mapped. `rt4` is a large metadata DTO (many typed optional fields); exact JSON names/types require its serializer companion `qt4` and related serializers.
- Current follow-up JADX workflow run `50036583300`, job `154247661891`, was observed in progress after workflow commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; it targets `j5n0`, `ay0`, `qq0`, `qt4`, `ys4`, `wt4`, `tt4`, `gxu`, `ht4`, `ft4`, `wr4`. No artifact was available at the time of this record. An attempted exact target-list replacement expected a prior `vav/hy` list but the live workflow had already moved to `ix61`; no write was made by that failed attempt. Re-fetched the current file, confirmed its actual target list, then updated it with a new distinct concurrency group and the above focused targets.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Work remains static analysis of the verified original APK.


### 2026-12-17 — UUID helper inspected; do not equate UUID utility with session-ID provenance

- Successful JADX run `50036295541`, job `154246667922`, artifact `17107811318` (`chatgpt-request-helpers-1d5ece50350220b82bfbae0ba549ee1affb4be3e`). Artifact ZIP SHA-256 `5a0f5159840b3611c79d924f62bf32d7b95e1337db2d803873d890504378d5e7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Strict secret scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Class `ix61` is a general utility, not yet proven to be a ChatGPT conversation/session ID generator. Its method `g()` creates a random UUID v4 from 16 random bytes; `j(String)` parses a UUID; `h(String)` lowercases a string; other methods handle unrelated layout, byte conversion, logging-route checks, and utility operations. The run/workflow label mentioning session-ID generation is not evidence that `ix61.g()` supplies the conversation session ID. Caller xrefs for `ix61.g()` and `ix61.j()` are now a follow-up requirement before attributing any generated UUID to session/request identifiers.
- Raw DEX scan run `50036915780`, job `154248822374`, is active on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`; checkout, APK assembly/hash verification, Python 3.11 and pinned Androguard 4.1.3 setup passed; scanning all 11 DEX files for qav/rav/f5n0/j5n0 and transport/request-context callers is in progress. JADX run `50036583300`, job `154247661891`, is active on commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; checkout, APK verification, Java 17 and pinned JADX 1.5.7 setup passed; focused export of submit owner, message serializers, metadata serializer and related enums is in progress. No artifacts yet for either active run. A direct attempt to fetch logs before job completion returned GitHub `404 BlobNotFound`; job-step summaries remain available, so this is a log-access limitation, not evidence of job failure.
- Next DEX targets include the `f5n0` and `j5n0` constructors; add `ix61.g()` and `ix61.j()` caller scans on the next DEX pass. Next serializer pass should inspect `xr4/zr4` (polymorphic message content), `at4/bt4` (author serializer), and concrete content implementations after identifying them.


### 2026-12-17 — direct DEX caller chain for submit-preparation callback confirmed

- Raw DEX workflow run `50036915780`, job `154248822374`, completed SUCCESS on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`. Artifact `17107777687` (`chatgpt-dex-direct-callsite-44a25ef505209a6d339a6726cab9230ebaf5638b`), GitHub digest and downloaded ZIP SHA-256 both `012caf5c44d57e04ad402b54c21b65ab62be4476d055e15928c31fb4afeb5e4b`; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 11 DEX files scanned. Strict scan of the redacted evidence found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX callsite counts: `qav.<init>` 2; `rav.<init>` 6 (three overload families); `f5n0.<init>` 2; `j5n0.<init>` 1; `h1t.<init>` 2; `dnd` method `c` 12; `vav.b` 3; `vav.e` 2; `vav.h` 2; `vav.c` 1; request-context typed key field refs `wrr.j/k/f/i/m` respectively 36/12/96/39/8.
- The conversation-specific `f5n0` constructor callsite is `h1t.invokeSuspend` in classes6.dex, offset `0x1f8` (decimal 504), descriptor `f5n0(j5n0, String, String, fxu, String, ay0, qq0)`. The other `f5n0` constructor callsite is a separate Compose/layout callback in `v8n1.F`; do not conflate it with conversation submission.
- `f5n0.invoke` constructs the conversation `rav(fxu, vav, ...)` coroutine at classes6.dex offset `0x530` (decimal 1328). Its outer owner `j5n0` is constructed at the only `j5n0.<init>` callsite, `k5n0.invoke` in classes.dex offset `0xd0`, with dependencies `vav`, Android `Application`, `dgt`, `lau`, `bs60`, and `yk91`. This is now the next source-level branch to inspect: `h1t` input construction and `k5n0/j5n0` ownership/state.
- `qav.<init>` remains constructed in two places: the self-copy inside `qav.G` and the real conversation caller `rav.invokeSuspend` in classes6.dex offset `0x57c` (decimal 1404). This confirms the end-to-end caller chain `h1t -> f5n0 -> rav -> qav -> vav.b` from DEX references, while the corresponding Java sources separately confirm request preparation and final HTTP serialization.
- The DEX workflow's next run `50037361196` (run #17) adds `ix61.g()` and `ix61.j()` caller scans to verify whether the generic UUID helper participates in any session/request ID path; it was queued after run #16 because both use the same concurrency group. A separate JADX run `50036583300` (run #36) remains in progress on the `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4` target set. Follow-up helper runs are being queued for alternate send paths/content serializers and then `h1t/k5n0/v8n1/dnd` preparation ownership.
- Two tooling errors were handled without changing project source: the first helper workflow edit failed because the update call omitted the required current blob SHA; re-fetched the file and retried with the exact SHA successfully. An earlier attempt to fetch logs for an active GitHub job returned `404 BlobNotFound`; job-step summaries and final run status were available and the DEX run ultimately passed.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — ConversationCoordinator session/turn IDs traced to concrete fields and callsites

- Successful JADX run `50035050022`, job `154242374315`, artifact `17105328850` (`chatgpt-request-helpers-bbcbbae8b5d8d6d8abfbfc0e97fa5e7eb53c8a88`). ZIP SHA-256 `d1517ed806e210193d50eb8cf39ba238a0e3090815746a565f25d2d25b927213`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Auto JADX exit 3 with output; fallback exit 0. Strict secret scan of both source exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `u4t` is the official app's `ConversationCoordinator` implementation. Its constructor assigns final field `Z1 = ix61.g().toString()`; interface method `w()` returns `Z1`. Within this class, `Z1` is used as the conversation-level session ID, including an explicit analytics `session_id` property and calls into `lpd1.g`.
- The same coordinator has a separate turn ID state in field `a2`. Method `S()` (interface `c0t.S`) returns the current `a2`, creating a UUID with `ix61.g()` when absent and logging `ensureTurnId new_turn_session_id=`. Method `b0()` begins/rotates a turn ID, reusing a prepared turn ID when appropriate or generating a new UUID; logs distinguish `beginTurnId`, `rotated_turn_session_id`, and `reusing_prepared_turn_session_id`. These are different scopes: `Z1` is the conversation session ID, `a2` is the turn session ID. Do not call both simply "session ID" in the adapter contract.
- In `u4t.H0`, the conversation session ID `Z1` is passed as an explicit argument into the `h1t` submit callback. The method also prepares a turn identifier and writes `turn_trace_id` into analytics metadata. The exact mapping of `a2`/turn ID, the other three String values, and Sentinel/conduit values into `h1t -> f5n0 -> rav -> vav.b` arguments and final headers is still pending the active `h1t` source export. This confirms the origin of the conversation session ID but does not yet prove every HTTP header value.
- Raw DEX workflow run `50037361196`, job `154250343681`, completed SUCCESS. Artifact `17107961358`, GitHub digest and downloaded ZIP SHA-256 both `2cf2081f5c772cfec837b270fdad7258f16a5b0a66f763c9b4971cad2df82b3d`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX files scanned; strict scan found no JWT-like, Bearer credential, OpenAI-key-like or access/refresh-token assignment literals. `ix61.g()` has 600 callsites across the APK and `ix61.j(String)` has 10; this high count confirms `ix61` is a generic UUID utility, not a session-specific API. The source-level `u4t` references above identify the concrete conversation/turn-ID uses. `ix61.j` is used for parsing/validation in assorted UUID consumers; it is not itself the source of IDs.
- Current follow-up JADX runs `50036583300` (#36), `50037508146` (#37), and `50037672159` (#38) are still in progress at the export step. Run #36 targets `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4`; #37 targets alternate send paths and polymorphic content serializers; #38 targets `h1t/k5n0/v8n1/dnd/tyw/dau/eau/bau/cau/z9u`. No artifacts yet. These overlapping evidence-only runs do not change DSH source or the phone.
- The previous note that `ix61` was not yet proven to participate in session IDs is superseded by this source evidence; the generic UUID utility itself is not session-specific, but `u4t` uses it for both conversation and turn session IDs. Earlier history is retained unchanged.


### 2026-12-17 — j5n0 service role and message serializer enums clarified

- Completed JADX run #36 50036583300, job 154247661891, SUCCESS. Artifact 17106424762 (chatgpt-request-helpers-26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5), GitHub digest and downloaded ZIP SHA-256 both b41d44d06fe17ea43bff0c8f4fdc72a3444028e007be764943255ab1e8d8832f; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. j5n0/ay0/qq0 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- j5n0 is a ConversationCoordinator dependency/service, not the owner of the conversation session ID. It stores vav, Application, dgt, lau, bs60 and yk91 dependencies; its methods perform message lookup/retrieval operations through the conversation API. The actual conversation/session state owner is u4t (ConversationCoordinator), whose Z1/a2 fields were established above. DEX shows k5n0.invoke constructs j5n0 once; u4t receives it as a dependency. This corrects the earlier shorthand calling j5n0 the outer owner; retain the old wording only as history, not as the current interpretation.
- Message author enum ht4 values include user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card and unknown. ft4 is a nested optional author field containing an optional ht4 plus a Boolean; exact JSON property names still require its serializer companion. Message status ut4 values are InProgress, FinishedSuccessfully and FinishedPartialCompletion; default is FinishedSuccessfully. The ixu enum's JSON values are next, variant and continue (confirmed in gxu case 0); these are not the same as message status values.
- Serializer companions still need one level deeper: qt4.serializer() returns pt4 for rt4 metadata; ys4.serializer() returns xs4 for zs4 message; wt4 returns vt4 for xt4 user; tt4 returns ut4 for status. Author ct4 requires at4/bt4/kt4/et4 and polymorphic content yr4 requires xr4/zr4 plus concrete implementations. wr4 is a two-property DTO (List and sr4) not yet mapped to a semantic name. These serializer targets are in the next focused pass.
- Current follow-up JADX runs #37 50037508146 and #38 50037672159 remain in the export step with no artifacts. #37 targets alternate send paths and polymorphic content serializers; #38 targets h1t/k5n0/v8n1/dnd/tyw and preparation-state classes. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — alternate send entry points and polymorphic message-content discriminator decoded

- Completed JADX run #37 50037508146, job 154250829530, SUCCESS. Artifact 17108292130 (chatgpt-request-helpers-49d5e3dfda8f03f2ee5e2cae468b474c5326883f), GitHub digest and downloaded ZIP SHA-256 both bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. fav/jav/kav/at4 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Author DTO ct4 serializer at4 confirms JSON keys: required role (ht4 enum), optional name (String), optional metadata (ft4). ht4 role values: user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card, unknown. ft4 has an optional ht4 and Boolean; its JSON keys are still pending et4 serializer export.
- Message content yr4 is polymorphic. zr4 selects the concrete serializer using the JSON discriminator content_type: text -> m46; error -> t05; execution_output -> z05; code or tether_browsing_code -> im4; multimodal_text -> wg5; system_error -> i46; user_editable_context -> w66; model_editable_context -> bg5; thoughts -> s46; reasoning_recap -> zv5; developer_content -> px4; computer_output -> wp4; unrecognized/default -> s56. i46 is an empty system_error content singleton. Concrete payload property names/types remain to be exported.
- DEX callsite evidence confirms three distinct direct callers of vav.b: fav.invokeSuspend, jav.invokeSuspend and qav.invokeSuspend. qav is the already-established main conversation send path; fav/jav are additional callers whose business meaning remains unassigned. vav.e has two direct callers, kav.invokeSuspend and z9v.invokeSuspend. Do not assume these alternate paths are equivalent to normal message submission until their owner and payloads are mapped.
- The current follow-up JADX run #38 50037672159/job 154251397483 remains at the export step, targeting h1t/k5n0/v8n1/dnd/tyw and preparation-state classes; no artifact yet. Its purpose is to map the conversation/session, turn-trace, Sentinel and conduit strings passed into rav/vav.b.


### 2026-12-17 — nested message serializers and 239-field metadata inventory committed

- Completed JADX run #40 50039340845, job 154257133531, SUCCESS. Artifact 17108576543 (chatgpt-request-helpers-792ab5c3fa2a31a95205fea324e54604fbce78e2), GitHub digest and downloaded ZIP SHA-256 both 6d0de871797efde020eb6a5076c59964fe54589785e8664e9aa4ac3fca2e86e2; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. pt4 and xs4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- xs4 message serializer confirms the exact 10 JSON keys: id, author, user, content, createTime, status, endTurn, channel, recipient, metadata. id uses the MessageId wrapper; author uses ct4; user uses xt4; content uses polymorphic yr4; createTime uses timestamp p95; status uses ut4; metadata uses rt4. xt4 user serializer vt4 confirms required JSON key name. ut4 values/default are InProgress, FinishedSuccessfully (default), FinishedPartialCompletion. ct4 serializer at4 confirms role/name/metadata.
- pt4 is the rt4 metadata serializer with exactly 239 optional JSON properties. The complete ordered property-name inventory is now committed separately at docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md (commit 14149125a4021e5b50d762141182903eae0a4ae6). This is optional message metadata, not a second set of top-level fxu request fields; the default all-null rt4 is omitted by xs4. The inventory intentionally records names/optionality, not all nested runtime types. ft4's dt4 serializer and author enum fallback still await a focused pass.
- New follow-up evidence runs: #38 50037672159 succeeded, artifact 17108042541, and was analyzed to map h1t/f5n0; #39 50039327465 remains in export for 12 concrete content types; #41 50040021133 remains in export for Sentinel/conduit origin; DEX #18 50040044143 remains scanning u4t.Z0/dgt.c callsites; #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These runs all assemble and verify the same original APK hash before analysis.
- No DSH source/build/runtime or device/account/settings changes. Header mapping is now source-confirmed: vav.b's four string arguments flow to X-Sentinel-Payload, x-conduit-token, oai-session-id plus x-oai-convo-session-id, and x-oai-turn-trace-id respectively. Exact token value origins are being documented in the next entry from h1t/f5n0/dnd source.


### 2026-12-17 — HTTP header argument values traced through h1t/f5n0/lnb

- Completed JADX run #38 50037672159, job 154251397483, SUCCESS. Artifact 17108042541 (chatgpt-request-helpers-2e522422ba428dd8822572fc70f2dee6504d1a40), GitHub digest and downloaded ZIP SHA-256 both d85e6b9a29359b0d9b383b9f5ec81f77b319031358182d779e564065f81ea383; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 15 source-index hashes verified. h1t/k5n0/v8n1/dnd/tyw auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Source-level parameter mapping is now closed across vav.b -> lnb case 3 -> f5n0 -> rav -> qav:
  1. qav first string (from rav.s, the Function1 argument supplied by dnd) is written to HTTP header X-Sentinel-Payload. dnd passes a serialized result from j5n0.dgt.c(conversationId, parentMessageId) into f5n0; the call is tagged with px91.IntegrityToken telemetry. This is the app's integrity/sentinel payload path, not an OAuth access token.
  2. qav second string (rav.v, from dau.b) is written to x-conduit-token. f5n0 takes it from the prepared conversation state cau.a, falling back to the H0 str15 value when no tracked preparation exists. h1t stores pending eau/p9u preparation state in lau.l keyed by the H0 first string, then f5n0 consumes it and updates fxu.clientPrepareDispatch separately. Exact token internals still await s9u/lau/dgt serializers.
  3. qav third string (rav.t) is the H0 second String argument, which the callsite passes as u4t.Z1. This is the ConversationCoordinator's conversation-session UUID; vav.a writes it to both oai-session-id and x-oai-convo-session-id.
  4. qav fourth string (rav.u) is the H0 first String argument. H0 passes this through h1t and f5n0 to vav.a as x-oai-turn-trace-id. H0 is called from u4t.Z0; the exact upstream source of Z0's str4 is the remaining DEX #18 caller-trace task.
- Keep these identifiers distinct: u4t.Z1 = conversation session ID; u4t.a2 = turn-session ID maintained/rotated by ConversationCoordinator; H0's first String = x-oai-turn-trace-id header value. No source evidence equates the turn-session ID a2 with the turn-trace header value.
- f5n0 consumes the dnd-generated integrity payload and the prepared-state/conduit string, constructs rav, and passes the four strings to qav. qav calls vav.b; vav.b constructs lnb case 3, which writes Cache-Control no-cache, Connection keep-alive, X-Sentinel-Payload, x-conduit-token, both session headers, x-oai-turn-trace-id, and OAI-Echo-Logs (last ten internal echo entries). This exact header mapping supersedes earlier uncertainty about the four string arguments.
- Remaining verification runs: #39 50039327465 still exports concrete message content types; #41 50040021133 still exports dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes; DEX #18 50040044143 scans u4t.Z0 and dgt.c callers; #42 is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These are evidence-only jobs. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — concrete message content classes exported; turn-trace callsites confirmed

- Completed JADX run #39 50039327465, job 154257091151, SUCCESS. Artifact 17109401709 (chatgpt-request-helpers-e18763eeadca8a6fe21e2c3401d19bfec6289fa3), GitHub digest and downloaded ZIP SHA-256 both fe261e03436088d14fa4a89c339fa3e2d43cb6aa227a97f942eb73539571b05c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 12 source-index hashes verified. All 12 content classes exported with JADX exit 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Concrete yr4 content classes are now source-confirmed: m46(text) carries List<String> parts; im4(code/tether_browsing_code) carries two String properties; z05(execution_output) carries two Strings; wg5(multimodal_text) carries a list; w66(user_editable_context) carries three optional Strings; px4(developer_content) carries a list; s46(thoughts) carries a list; zv5(reasoning_recap) carries a String plus type; wp4(computer_output) carries required ffd0 and optional up4; t05(error) is a structured object; bg5(model_editable_context), i46(system_error), and s56(unknown/default) are singleton/sentinel variants. Exact JSON property names for each nontrivial variant are still pending their companion serializers (k46/gm4/y05/vg5/v66/etc.).
- DEX workflow run #18 50040044143, job 154259546291, completed SUCCESS. Artifact 17108982391, GitHub digest and downloaded ZIP SHA-256 both a57b206a2686747dc40ad02d61901c6a7b5b3a6f64bfe65fab4a11dfcfb255dd; ZIP integrity passed; original APK expected/actual SHA-256 matched 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; all 11 DEX files scanned. Strict scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX confirms u4t.Z0 has two callsites: u4t.Y0 (normal coordinator submit method) and w2t.invokeSuspend (a separate coroutine path). Z0's H0 call passes its argument str4 as the x-oai-turn-trace-id source; u4t.Z1 remains the conversation session ID. Next inspect w2t and trace the Y0 caller to determine how str4 is produced. dgt.c has four DEX callsites across dnd.invokeSuspend (the conversation submit path) and agt.invokeSuspend (another path); the two conversation-specific dnd callsites pass fxu.conversationId and fxu.parentMessageId to the integrity provider.
- Current evidence run #41 50040021133 remains exporting dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes. Run #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. Follow-up run #43 will export content serializer companions and w2t/agt to finish field and caller mapping.
- No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — nested author metadata and timestamp/message-ID wire encodings confirmed

- Completed JADX run #42 50040290701, job 154260401412, SUCCESS. Artifact 17108148776 (chatgpt-request-helpers-f7593778980cf98b1f1d128658739dc3c42346af), GitHub digest and downloaded ZIP SHA-256 both 013299d46cfd7b988698963670497bd3692953c0401f368ec4e6fcabf2c2e01c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. dt4 and st4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Nested author metadata ft4 JSON keys are realAuthor (optional ht4 enum) and isSystemInitiatedConversation (optional Boolean, default false). ct4 remains role/name/metadata. This completes the message author nested schema.
- Message timestamp p95 serializes wgf0 Instant as a numeric Unix timestamp in seconds (not an object with seconds/nanos). MessageId wrapper wwm0 is serialized as a primitive JSON string; uwm0's internal descriptor name value does not mean the wire form is an object.
- lt4 is the polymorphic content serializer wrapper for yr4, with JSON property content and default singleton i46. The inner content object uses its own content_type discriminator. st4 is a custom rt4 metadata serializer: it normalizes special object-valued parent_id/async_completion_id cases and handles elicitation_metadata.plugin_data separately before returning the metadata object. The full 239 optional metadata property names remain inventoried in docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md.
- kt4/jt4 implement special author-enum deserialization normalization for one enum ordinal. JADX reports an enum visitor error and labels Critic as a fake field, so do not infer which semantic role that ordinal maps to without a raw bytecode check; the visible role names are known, but that one normalization edge is not yet resolved.
- Follow-up runs: #41 50040021133 remains exporting Sentinel/conduit helpers; #43 50041315370 is exporting concrete content serializer companions plus w2t/agt; DEX #19 was just queued to trace u4t.Y0/w2t entrypoint callers. No DSH source/build/runtime or device/account/settings changes.


---

## Latest checkpoint — 2026-12-17T12:57Z — run #41/#43 reviewed; next targeted run active

The prior checkpoint's statement that run #41 and #43 were still exporting is superseded.

- Run #41 `50040021133` / job `154259469253` completed SUCCESS; artifact `17109975565`, SHA-256 `4625360bb0ac82035455b80574a05295694d18f7a43d2c97c6056f791fcf8909`. Base APK SHA-256 verified; 15/15 source-index hashes matched; ZIP integrity passed; independent sensitive-pattern scan 0 hits.
- Run #43 `50041315370` / job `154263913555` completed SUCCESS; artifact `17109518387`, SHA-256 `a231cf08ad12e746285e2d0d917e0af3d88cf00fd3f5433de58cf0c8e046ef1f`. Base APK SHA-256 verified; 25/25 source-index hashes matched; ZIP integrity passed; independent sensitive-pattern scan 0 hits.
- New evidence: `dgt` Play Integrity Standard API request construction/cache/refresh; `lau` Conduit token parsing, context/reservation validation and single-use handoff; complete JSON property names for the exported polymorphic content serializers; `w2t` is an alternate coroutine path into `u4t.Z0`, not yet proven to be normal submission.
- DSH source seam audit confirms the existing `llm-pi-ai` custom route is API-compatible (OpenAI Completions/Responses and Anthropic Messages), while `appAuth` currently wires ChatGPT sign-in to `openai-codex` SIWC. Neither is the selected ChatGPT consumer adapter. Generic OAuth grant storage remains a security gap; do not store a consumer refresh token in the current plaintext Host grant file.
- No DSH implementation source was changed. No live account login/generation or device/app/settings changes occurred.

### Next exact step
Poll run #44 / workflow run `50058962564`, job `154324434103`. It targets `u4t`, `kk11`, `ldc1`, Conduit prepare DTO/state classes, `fxu`, `cpm0`, `qft` and `dn11`. Validate the artifact, APK hash, ZIP, every source-index hash and redaction before using any source output. Then trace the normal `u4t.Y0` caller and inspect the actual Conduit request DTO/service boundary. Do not start a parallel export or move to live login/generation yet.

### Run #44 live status — 2026-12-17T13:05Z

- Workflow `50058962564`, job `154324434103`: `in_progress` at targeted JADX export step 6; setup, original APK verification, 11-DEX inventory, Java 17 and JADX checksum/setup steps passed. No artifact yet.
- Job-log retrieval returned HTTP 404 Azure `BlobNotFound` while the job was active. This does not mean the workflow failed. Avoid repeated unchanged log retrieval; poll status/artifact.
- DSH branch verified at HEAD `c586b637f23bb074c847a51b0ae18d1e40724398`; comparison to this SHA is identical. Since the source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9`, the changed paths remain documentation/progress only; no DSH implementation source changes.
- Next: wait for run #44 artifact, verify APK hash/ZIP/source-index/redaction, then inspect `u4t.Y0` caller and `ldc1` request boundary.

### 2026-12-17T13:18Z — pinned adapter boundary and DEX artifact revalidated

- Re-downloaded DEX run #18 artifact `17108982391`; ZIP SHA-256 `a57b206a2686747dc40ad02d61901c6a7b5b3a6f64bfe65fab4a11dfcfb255dd` matches GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched; 11 DEX files present. Direct DEX evidence confirms `u4t.Y0 → u4t.Z0` and separate `w2t.invokeSuspend → u4t.Z0`; does not yet expose Y0's body or turn-trace argument origin.
- Pinned source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` confirms the Host LlmAdapter contract through historical `app/assets/engine/auth/siwc/provider.mjs`: `providerInfo`, `listModels`, `resolveModel`, `prepareCall(provider,id,signal)` returning `{model, stream(options)}`, `stream(options)`, and `llm.registerAdapter([providerId], adapter)`. This is API-shape evidence only; do not activate SIWC or reuse its OAuth/token/endpoints.
- Same pinned source confirms current ChatGPT appAuth bridge is `openai-codex` / `llm-pi-ai`, and its generic grant store is `$DSH_HOME/.credentials.yaml`. Android `provider_key_<id>` secure vault is only a custom API-key recovery copy, not the Host OAuth grant store. A separate secure grant backend is required before consumer refresh-token persistence.
- Run #44 `50058962564` / job `154324434103` still in progress at single-class JADX step 6; no artifact. Do not launch an overlapping export.
- No DSH implementation source, build, runtime, device, app, account or settings changes.

## Latest checkpoint — 2026-12-17 — Run #44 validated; Run #45 fallback in progress

- DSH branch HEAD before this documentation update: `16efed3144dae2160bcefc9a42f2d7e5bfce406d`. Compare from source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9` reports seven changed paths, all documentation/progress; no implementation source/test/build/runtime changes. No device/account/app/settings/network changes.
- Run #44 `50058962564` / job `154324434103` completed SUCCESS. Artifact `17120396721`; ZIP SHA-256 `b4a8710ad66cc58724772d12c9ad6b78b269645f57f8b656da6f8a51de383a0a` matched GitHub digest; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX; 18/18 source-index hashes; redaction self-test 6/6; 44 text files redacted. `u4t.Y0` remains incomplete in auto mode due JADX type-inference overflow.
- DEX callers of `u4t.Y0`: `e3t.invokeSuspend`, `u4t.b`, `v2t.invokeSuspend`. `u4t.H0` creates the lazy request through `m1t` and enters `I0` / `streamConversation` through `h1t`.
- **Correction:** `ldc1` is a monotonic time provider (returns `unp` time marks), not the Conduit network client. `lau.a` parses returned JWT `iat/exp` and creates `bau` prepare state; `lau.e/l` reserve/validate state; `s9u` records telemetry.
- DEX suggests `vav.e` → `kav/z9v` and `mnw0` → `lau.a` as the leading Conduit prepare path. This is not yet a confirmed endpoint; request URL/method/body/response remain unknown.
- Focused fallback workflow added in `webmany1985-a11y/telefon-kanal`, commit `2c6fdb31148ed1558ef5529c16370b787e40ba23`. Run #45 `50067663497` / job `154354549809` is in progress at fallback export; setup, original APK verification, 11-DEX inventory, Java 17 and pinned JADX checksum passed. No artifact yet. One active-job log retrieval returned Azure `BlobNotFound` 404; do not repeat while active. Run #45 includes redundant `j5n0/ay0/qq0` targets already covered by Run #36; do not repeat their analysis.
- **Next exact step:** poll Run #45 to completion; validate ZIP digest/integrity, original APK hash, source-index hashes and redaction; inspect new fallback output for `u4t/e3t/v2t/f5n0/ik11`. Then run a non-overlapping focused export for `vav/mnw0/m1t/dxu/zom0` and relevant request/response classes to confirm Conduit prepare HTTP contract. No live login/generation until source gaps and secure grant storage are resolved.
- Detailed append-only record: `docs/session-log/2026-12-17-chatgpt-run44-45-analysis.md`.


## Latest checkpoint — Run #45 validated; Run #46 Conduit boundary active

- Run #45 `50067663497` / artifact `17124087417` SUCCESS. ZIP digest matches GitHub; ZIP integrity passed; original APK SHA-256 matched; 11 DEX; 8/8 source-index hashes; all eight fallback exports exited 0; independent secret-pattern scan 0 hits.
- `u4t.Y0` is now restored by fallback JADX. `e3t` variant 0 is the real caller and passes the `cpm0` message into the coordinator; `u4t.b` delegates and `v2t` is only a continuation. `Y0` reaches `Z0` then `H0/I0` request/stream setup.
- `ik11` confirms Play Integrity request-hash keys: `accountId`, `conversationId`, `deviceId`, `parentMessageId`. `dgt.a` serializes/base64-encodes this DTO and passes it to Play Integrity Standard API provider `tyu0.a`.
- `f5n0` consumes the prepared Conduit state/token and constructs `rav` for `vav.b`; it does not mint the token. `ldc1` is a monotonic clock provider, not a network client. Conduit prepare endpoint remains unconfirmed; `vav.e` and `mnw0` are the candidate request/response path.
- Run #46 `50069310758` / job `154360303154` is in progress at checkout. Workflow commit `a96803419b01811fef907dde24e44c894acca30b`; targets `vav/mnw0/zbt/m1t/dxu/zom0/pdd0/txu/b0x0/w9u`. No artifact yet.
- **Next exact step:** poll Run #46; verify ZIP/digest/APK/source hashes/redaction; inspect `vav.e` and `mnw0`, plus `m1t` and `dxu/zom0` serializers. Keep the Conduit endpoint status as unknown until source confirms it. No DSH provider source or live ChatGPT account request has been changed/performed.
- Detailed append-only record: `docs/session-log/2026-12-17-chatgpt-run44-45-analysis.md`.
## Latest checkpoint — 2026-12-17T14:10Z — Run #46 validated; Run #47 caller audit in progress

- Current DSH repository/branch: `webmany1985-a11y/qwen` / `dsh-go-russian-integration`; verified HEAD `e680fbf2c26018d8b51b02bdc48d5160ea646758`. This commit only appends Run #45 evidence to `providers/chatgpt/PROGRESS.md`. Compare from source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9` shows documentation/progress changes only; no DSH implementation source/test/build/runtime changes.
- Run #46 in `webmany1985-a11y/telefon-kanal`: run `50069310758`, job `154360303154`, SUCCESS; artifact `17123303631`; downloaded ZIP SHA-256 `7f2364ee31f4278ee8519ffdf8e82c9a0a84b99115df8c65b440540760a56b06` matched GitHub digest; ZIP integrity passed; base APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX; 10/10 source-index hashes; 10/10 fallback JADX exit 0; independent secret-pattern scan 0 hits.
- Confirmed: `vav.j` filters HTTPS/443 requests to `android.chat.openai.com` under `/backend-api` or `/backend-anon` (host/path filter only). `vav.b`/`zbt` are on the conversation send path and attach `x-conduit-token` when a prepared token is present. `dxu` confirms conversation request metadata fields `clientPrepareState`, `clientPrepareDispatch`, `clientPrepareSource`. `mnw0` processes a prepare result and passes the returned string to `lau.a`; this is token state handling, not the token-minting endpoint.
- Not confirmed: the actual Conduit prepare endpoint URL, method, request body, response DTO semantics, account/plan authorization, entitlement, live generation, streaming, remote cancellation and quota attribution. `vav.e` is orchestration/callback dispatch, not a confirmed network endpoint.
- Run #47 evidence workflow commit `a243e698e68b6c74c3d50e32bc03bcf08f7cf834`; run `50073002686`, job `154373195880`, in progress at checkout. It exports `kav/t651/kvu/xzb/fau/rau/kow0/i8x/j5u/rnb1` to trace the caller and dispatch contract.
- Next exact step: poll Run #47 to completion; validate all evidence independently; inspect the `kav` callback and request DTOs. Do not start live login/inference or change DSH runtime until the approved source and secure grant-storage gates are closed.



## Addendum — existing Android secure OAuth-grant vault found in pinned Host source (2026-12-17)

- Read-only audit of pinned Host source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` found a native AndroidKeyStore-backed grant vault that was not represented in the earlier “secure grant backend missing” summary.
- `SiwcStoreBridge.kt` (blob `f08ef37ae536e481248d8c3b302acd6a4afccf28`) uses a same-UID abstract local socket, per-launch random endpoint secret, HMAC-SHA256 challenge-response, bounded 64 KiB grant payloads, and native AES-256-GCM encryption with a key in AndroidKeyStore. Ciphertext is stored with `AtomicFile` under `context.noBackupFilesDir`; clear deletes both ciphertext and the key alias. The Node side (`store.mjs`, blob `c7275b74b5dd146395a90052a9cb24f0483c24bb`) validates the launch endpoint, removes the secret from its environment, and exposes load/save/clear with bounded data and acknowledgement-loss readback.
- `RuntimeController.kt` (blob `1df1a0e50f1bf790111946ab5aaaea51893f98a5`) starts this bridge only when the normal-mode `appAuth` overlay and SIWC guest files are successfully written; it publishes the endpoint only for that engine launch and closes the bridge on process exit/start failure. `AppAuthGuest.kt` (blob `9fc751c2068f87368b491e066847eaf99a43df8c`) confirms the SIWC modules are optional and separately installed.
- **Correction / precise status:** DSH does have an AndroidKeyStore-backed secure OAuth-grant storage implementation, but it is hard-coded to one SIWC grant (`openai-siwc.grant`, alias `dsh-app.openai-siwc.v1`, endpoint namespace `dsh-app.siwc.*`) and is mounted only with the SIWC route. It is not currently a generic ChatGPT consumer grant store and must not silently activate SIWC OAuth as the inference route.
- **Promising reuse candidate:** extract/generalize the native vault and socket protocol into a provider-scoped grant store (atomic per-provider records, independent namespaces, explicit logout/rotation, bounded payload, lifecycle/readback tests), then let the separate ChatGPT consumer adapter use that store. This is a design option, not implemented or tested for the target route. Do not write a ChatGPT refresh token into the plaintext `$DSH_HOME/.credentials.yaml` generic grant store.
- No DSH source/runtime changes or live account operations were made during this audit.


### Scope clarification — pinned Host source vs DSH patch workspace

The AndroidKeyStore SIWC vault findings above are from the pinned upstream Host source commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442 in ccch1mneyyy/dsh-go. The active webmany1985-a11y/qwen repository is a DSH patch/workflow workspace and its current tree does not contain those base app source paths. Therefore this is confirmed in the pinned upstream source reference, not yet independently verified in a built APK from the current qwen branch. Reuse requires checking the exact base revision used by the target DSH build and adapting the patch workflow; do not assume the vault is present in every installed/current build.


### 2026-12-17T14:19Z — Run #47 decompilation active; live log endpoint unavailable

- Re-polled evidence run 50073002686 / job 154373195880. Checkout, original APK verification, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 setup all completed successfully; targeted fallback decompilation is still in_progress. Redaction and artifact upload are pending.
- One attempt to retrieve the active job log returned HTTP 404 Azure BlobNotFound: “The specified blob does not exist” at 2026-12-17T14:19:26.5859620Z. This is a log-availability failure, not evidence that the workflow failed. Do not retry the same live-log endpoint while the job remains active; poll run/job/artifact status instead.
- No DSH source/build/runtime, device, app, account or settings changes. No live ChatGPT account request or inference.


## 2026-12-17 — Run #47 caller/dispatch export validated; Run #48 callback implementation export active

- Run #37 `50037508146` / job `154250829530` was independently re-downloaded and validated: artifact `17108292130`, GitHub digest and ZIP SHA-256 `bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 13/13 source-index hashes matched; independent sensitive-pattern scan found 0 JWT/Bearer/OpenAI-key/access-refresh-token assignment matches. Existing `kav` source was already in this artifact; no need to repeat its export.
- Run #47 `50073002686` / job `154373195880` SUCCESS; artifact `17127080620`, GitHub digest and downloaded ZIP SHA-256 `0736467c2888f50005b081a70785667ff1c5769d118ee5263b2304c6cede72a2`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 10/10 source-index hashes matched; all 10 fallback JADX exports exited 0; redaction self-test 6/6 passed; 24 text files redacted; independent sensitive-pattern scan 0 hits.
- `kav` fallback source confirms it is a Function5 coroutine wrapper around `vav.e`; it forwards an external Function1 callback and does not contain an HTTP endpoint.
- `xzb` is an internal coroutine channel, not the HTTP client. `kvu` is a serialized internal data object with a boolean, two strings, `b821`, and `j5u`; `vav.e` sends it through the channel, then invokes Function1 to obtain `lic` and calls `lic.B`. This identifies the next concrete missing layer: the callback/function implementation and `lic` type.
- `t651` is a configuration/context object. Its constructor carries `com.openai.chatgpt`, app version `1.2026.342`, Build.DEVICE and the string `android.chat.openai.com/ces/v1`. This is not proven to be the Conduit prepare endpoint; do not infer URL/method from it.
- `kow0.M` builds `mnw0`, which creates the `zbt` conversation-send lambda and uses `vav.b`; this is the normal conversation send path, not proof of the prepare endpoint. `fau` pairs `w9u`/`q9u`; `rau` contains a returned string used in downstream token/state handling.
- The first active-job log retrieval for Run #47 returned HTTP 404 Azure BlobNotFound; after the job completed, the same log endpoint became available and confirmed all fallback exports, redaction self-test and artifact upload succeeded. Record the transient failure; do not repeat it.
- Run #48 workflow added to `telefon-kanal`: commit `1b789e35fbd542e022235ac0352b18093487a365`; run `50074626077`, job `154378889918`, in progress at fallback export. Targets: `mav`, `lic`, `kpz0`, `b821`, `mk1`, `fwu`, `gcr`.
- Next: validate Run #48 artifact and inspect `mav`/`lic` callback implementation. The Conduit URL, HTTP method, request body and response DTO remain unresolved. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — New HTTP-dispatch branch identified; Run #49 queued

- Re-read Run #46 vav source around static method d: it constructs u9v and v9v, then dispatches them through p5k1.l. Unlike vav.e (coroutine/channel/callback orchestration), this is a direct HTTP-client execution branch candidate. The endpoint and purpose are not yet established; this is a hypothesis requiring u9v/v9v/p5k1 source inspection.
- Added read-only evidence workflow in telefon-kanal: .github/workflows/chatgpt-apk-conduit-http-dispatch-audit.yml; workflow commit 271eeb1c52ab00d73ac9cf2b0dcf8aa7dfda016b; Run #49 50075331488 is queued. Targets: u9v, v9v, p5k1, plc0, lnb, c20, xsu, n9a, uav.
- Run #48 50074626077 / job 154378889918 remains in fallback export for mav/lic/kpz0/b821/mk1/fwu/gcr. Run #49 is separate and read-only; no DSH source/build/runtime or device/account/settings changes.
- Next: validate Run #48 when complete; inspect mav/lic for the vav.e callback path. Then validate Run #49 and inspect u9v/v9v for the direct HTTP request path. Keep both endpoint hypotheses open until concrete URL, method, body and response types are proven.


## 2026-12-17 — Run #48 callback implementation validated

- Run #48 50074626077 / job 154378889918 SUCCESS; artifact 17126831747; GitHub digest and downloaded ZIP SHA-256 `5604d98d04dfb38562f6d66b7ff5f0aa451239725e4044188d193766f8e4ca7b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 7/7 source-index hashes matched; all 7 fallback JADX exports exited 0; redaction self-test 6/6 passed; 18 text files redacted; independent sensitive-pattern scan 0 hits.
- `lic` is a stream/control interface (Throwable/cancel/error state, `czb`, suspend `g(int, ...)`, boolean state), not an HTTP endpoint. `pdd0.B(lic, b0x0, continuation)` delegates to `u9g0.e` with a `com.openai.feature.conversations.impl.conversation.stream.a` consumer; this is stream consumption, not the Conduit URL.
- `mav` is a coroutine wrapper that constructs `lav` and calls `vav.c`; it does not expose a URL/method/body. `kav` remains a wrapper around `vav.e`, and `vav.e` sends `kvu` to the internal `xzb` channel before calling the external callback. This callback branch is orchestration/stream handling, not yet the HTTP prepare request.
- Run #49 50075331488 / job 154381368606 remains in fallback export for `u9v`, `v9v`, `p5k1`, `plc0`, `lnb`, `c20`, `xsu`, `n9a`, `uav`. This is the more direct HTTP-client candidate because `vav.d` constructs `u9v`/`v9v` and calls `p5k1.l`; still only a hypothesis pending source.
- Next: validate Run #49 artifact and trace its concrete URL/method/body/response. No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #49 slow; isolated request-builder fallback Run #50 queued

- Run #49 50075331488 / job 154381368606 remains in fallback JADX step 6 with no artifact. A single attempt to fetch its active job log returned HTTP 404 Azure BlobNotFound at 2026-12-17T14:29:51.2745486Z. As with Run #47, this is log availability, not workflow failure. Do not retry the active log endpoint; poll job/artifact.
- To avoid waiting on unrelated large helper classes, created a smaller read-only isolation workflow targeting only u9v and v9v: workflow commit daa394c3bad417e46d2b81dfb7f27f0e5c417a6f; Run #50 50076524657 / job 154385575442 queued. This is a reduced-scope fallback, not a replacement for the broader Run #49 evidence.
- No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.
- Next: collect Run #50 request-builder sources first if it finishes earlier; continue Run #49 independently and validate whichever artifacts arrive. Do not claim a Conduit endpoint until source proves URL, method, body and response.


## 2026-12-17 — Run #49 conversation-create branch excluded; Run #51 stream trace active

- Run #49 50075331488 / job 154381368606 SUCCESS; artifact 17127806606; GitHub digest and downloaded ZIP SHA-256 `7c6c2ea680d614d1d89d647dc3c09fcaa014e87ea22ce052ac5438a4de26cd52`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 9/9 source-index hashes matched; all 9 fallback JADX exports exited 0; redaction self-test 6/6 passed; 22 text files redacted; independent secret-pattern scan 0 hits.
- `u9v` constructs a Ktor request whose relative route is `conversations`; it adds `Chatgpt-Project-ID` and `Chatgpt-Conv-Owner-ID` headers. `v9v` executes the request through the `qx9`/`p5k1` Ktor client wrapper and records timing/response details. This is conversation creation, not the Conduit token mint/prepare endpoint; the host/base path is not proven by this export.
- `uav` is a continuation that calls `vav.m`; `vav.m` delegates to `vav.g` and handles the `persisted_final_available` error. `xsu` is an internal stream loop. No Conduit token-minting route was found in these classes.
- Run #50 50076524657 / job 154385575442 SUCCESS; artifact 17127571162; downloaded ZIP SHA-256 `3af5ce533b073f86525e9cc732aec571ef796f924c70649e3c6e97bf869b6a76`; ZIP integrity passed; original APK hash matched; 2/2 source-index hashes matched; both fallback exports exited 0; independent secret-pattern scan 0 hits. It duplicates Run #49's u9v/v9v sources and adds no new findings; no repeated analysis needed.
- Re-downloaded prior Run #44 artifact 17120396721: ZIP digest `b4a8710ad66cc58724772d12c9ad6b78b269645f57f8b656da6f8a51de383a0a` verified; 18/18 source hashes, APK hash and ZIP integrity matched; independent sensitive-pattern scan 0 hits. Three auto JADX classes had exit 3 as already recorded; Run #45 fallback restored u4t and f5n0 successfully.
- Re-downloaded prior Run #45 artifact 17124087417: ZIP digest `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f` verified; 8/8 source hashes, APK hash and ZIP integrity matched; all 8 fallback exports exited 0; independent sensitive-pattern scan 0 hits.
- Run #51 stream preparation trace workflow commit `e270dbca8c7ea4f6bcb60adc11f294227aa43d99`; run `50077448660`, job `154388805889`, in progress at private evidence checkout. Targets: `lav`, `q9v`, `z7f`, `ta1`, `u93`, `qau`, `jvu`, `mod1`, `w031`. This traces vav.c's stream/callback path and response serializers, the next candidate for the token-bearing response.
- Run #49 active-log fetch had returned HTTP 404 Azure BlobNotFound at 14:29:51.2745486Z while running; after completion, log retrieval succeeded and confirmed all 9 exports, redaction self-test and artifact upload. No need to retry.
- Current open items: identify where the initial/rotated Conduit token is minted or emitted; confirm the exact request URL, method, body, response DTO/event and token rotation semantics. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #51 slow; smaller stream-callback isolation Run #52 queued

- Run #51 50077448660 / job 154388805889 has completed APK assembly/hash verification, DEX inventory, Java 17 and JADX 1.5.7 setup, but remains in fallback decompilation step 6 with no artifact yet. No failure conclusion; continue polling.
- Added reduced-scope read-only workflow to isolate the highest-value stream callback and token response classes: commit `09a2f392f6f6044c607a76e34bcbb7e8d0c9c268`; Run #52 `50077987974` queued. Targets: `lav`, `q9v`, `mod1`, `qau`. This is a focused alternative while Run #51 continues, not a replacement.
- Next: validate whichever artifact completes first; inspect `lav/q9v` callback path and `mod1/qau` response schema. Determine whether the token is returned as a stream event or minted by a separate request. Exact endpoint URL/method/body remains unresolved.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #53 token-response DTO isolation queued

- Run #51 `50077448660` / job `154388805889` and Run #52 `50077987974` / job `154390711585` both remain in fallback decompilation step 6 after APK/JADX setup; neither has uploaded an artifact yet. No failure conclusion; keep polling.
- Added a smaller DTO-only read-only workflow to bypass potentially large stream classes and identify the response field name: commit `2c4e500d3f16bdeec28e78bd3847a15661b534c4`; Run #53 `50078552519` queued; targets `mod1` and `qau` (the response wrapper and serializer for the one-string `rau` value handled by mnw0).
- This is a focused isolation while Runs #51/#52 continue. It is intended to determine whether the returned string is explicitly named as a Conduit token in the response schema; it does not by itself prove a separate prepare endpoint.
- Next: validate Run #53 artifact first if it finishes earlier; inspect serializer descriptors. Continue Runs #51/#52 and inspect lav/q9v for the callback path. Keep token issuance/rotation semantics unresolved until source confirms them.


## 2026-12-17 — Stream retry/callback path mapped; factory callers queued for export

- Run #51 `50077448660` / job `154388805889` SUCCESS; artifact `17126979199`, digest/ZIP SHA-256 `e955a39ae6bbe5461550f0f8e71498737dd98db24f980ba6ea514a8a9206f38d`; ZIP integrity, APK SHA-256, 9/9 source-index hashes and all 9 fallback exports verified; redaction self-test 6/6; 22 text files redacted; independent secret-pattern scan 0 hits.
- Run #52 `50077987974` / job `154390711585` SUCCESS; artifact `17127464941`, digest/ZIP SHA-256 `1f2b7723e0825dc979f0b6c23650d59de4046b468036619557f552739d37c22c`; ZIP integrity, APK SHA-256, 4/4 source-index hashes and all 4 fallback exports verified; redaction self-test 6/6; 12 text files redacted; independent secret-pattern scan 0 hits. It duplicates Run #51's lav/q9v/mod1/qau sources; no second analysis required.
- `lav` creates `kav` and invokes an externally supplied Function5 callback. `q9v` is retry orchestration: increments attempt count, invokes `l0u` and `lav`, and on exceptions sends a `kyu` retry/error event through the internal `xzb` channel. Neither is the HTTP request itself.
- `mod1` is a generic success wrapper containing an Object; `qau.serializer()` returns `pau`, so the actual serialized field names for `rau` are not in qau. `jvu.serializer()` returns `ivu`, so the kvu field names are likewise not in jvu. Run #53 isolated mod1/qau but did not expose the serializer descriptor.
- DEX callgraph from Run #44 resolves the two callers of `vav.h`: `b3t.invokeSuspend` and `l9c.invoke`. These are the next factory callers to inspect because vav.h accepts the Function5 callback that lav invokes. Run #55 targets these classes.
- Run #53 `50078552519` / job `154392704714` SUCCESS; artifact `17127584538`, digest/ZIP SHA-256 `fcfe75f572299530846e8772060482eacb0a5ba1bd51c8bbad42e1786a3fb926`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits. It confirmed mod1 is generic and qau is only the serializer provider.
- Run #54 serializer isolation commit `ec76fc761aeb4167177d809f35114b9b8c60b41f`; run `50078847105`, job `154393752149`, in progress at fallback export; targets `pau` and `ivu` to expose actual serialized field names.
- Run #55 callback factory audit commit `3686499348d11c263ce25078d2f1369fca5ba54c`; run `50079177664` queued; targets `b3t` and `l9c` to identify the Function5 callback implementations supplied to vav.h.
- Current conclusion: no confirmed Conduit token mint endpoint yet. vav.d is conversation creation (`conversations`); vav.b/zbt is conversation send with optional x-conduit-token; vav.c/e/lav/q9v are stream/callback/retry orchestration. The exact Function5 callback and token response serializer remain open.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Token response schema confirmed; stream-resume path distinguished

- Run #54 `50078847105` / job `154393752149` SUCCESS; artifact `17127929501`, GitHub digest/ZIP SHA-256 `9a5063677ffefcd14b312e1b9fd1c03a161ef3f7e2d747f8968221990edf1f84`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- `pau` serializer definitively maps the `rau` string to JSON property `conduitToken`. `mnw0` extracts `rau.a` from the successful result wrapper and passes it to `lau.a`; `zbt` attaches the stored value as `x-conduit-token` on the next conversation send. This strongly supports a response-token rotation flow; the exact route/method still needs confirmation.
- `ivu` serializer definitively maps `kvu` to fields `isResume`, `modelSlug`, `requestId`, `resumeTransport`, and `networkTimings`; `resumeTransport` uses the `b821` enum values WebSocket/Sse. Therefore the earlier vav.e/kvu branch is stream-resume metadata, not a Conduit prepare request body. `jvu`/`qau` are only serializer providers; `ivu`/`pau` contain the actual descriptors.
- Run #55 `50079177664` / job `154394919816` SUCCESS; artifact `17129335757`, GitHub digest/ZIP SHA-256 `ca918f4685e43139a5d6d787610106044ccacddd1f52d39615feb77f7cd58aea`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- Run #55 shows `b3t` constructs `gav` and calls `vav.h`; `l9c` variant 4 constructs `fav` and calls `vav.h`. These are the two callback factories supplying the Function5 callback. Run #57 exports `gav`/`fav` plus their helper closures.
- Run #56 HTTP method/route audit commit `7705fef6bea03b03c17805da130b3826e932522e`; run `50079711174`, job `154396805086`, in progress at fallback export. Targets `wrr`, `sf9`, `vjc0`, `aq91`, `rjc0`; intended to prove method and route builder for vav.b's `f` request.
- Run #57 callback implementation audit commit `29976328cf36777592c7ef47f03c43ecf22bf2e4`; run `50079919024`, job `154397550605`, in progress/checkout. Targets `gav`, `fav`, `e510`, `whu`, `hos`.
- Strong working model (not yet final): the conversation-send response contains `conduitToken`, which is stored and reused in the next request's `x-conduit-token` header. No separate token-mint endpoint is currently evidenced. Need confirm vav.b's HTTP method, full base URL/path, request/response semantics, and how the first response issues the token.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Conversation prepare route path decoded; scheme/method still under verification

- Run #56 `50079711174` / job `154396805086` SUCCESS; artifact `17128283640`, GitHub digest/ZIP SHA-256 `d1655b4f71c329d97a428aab4e7b30091f6bfbbf275f1dba1aa1e528231027e2`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 10 text files redacted; independent secret-pattern scan 0 hits.
- `wrr.f` is the `MixedAuth` request feature flag, not an HTTP method. `rjc0.b` is a `zic0` method field; `vav.b` sets it to `zic0.c`. Method value remains pending Run #59.
- `zbt` calls `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends the `f` path segment; because mask `7` omits the optional scheme override, it leaves the existing request-builder scheme unchanged. `sf9.g` appends path segments `conversation` and `prepare`. Confirmed relative route: `/f/conversation/prepare`.
- The full base prefix/host is not yet fixed by this callsite. `vav.j` checks requests for host `android.chat.openai.com`, port 443, and base path `/backend-api` or `/backend-anon`; this establishes the accepted base prefixes but not which one the active client selects. Do not yet write a definitive `wss://` URL or assume a WebSocket handshake.
- Run #57 `50079919024` / job `154397550605` SUCCESS; artifact `17129020971`, GitHub digest/ZIP SHA-256 `9c742115b3243fcfdddb35886b590e51b8614b5ea852ab7ea4311b640ff0b41d`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- Run #57 shows `fav` invokes `vav.b` (the send/prepare route with the `x-conduit-token` header), while `gav` invokes `vav.f` (the separate resume path). This aligns `kvu`'s `isResume`/`resumeTransport` metadata with stream resume, not token issuance.
- Run #58 WebSocket scheme/base URL audit commit `7c8ce4a192a96ffc0c5d9f3236b013bb44f60ed4`; run `50080685882`, job `154400301514`, in progress at fallback export. Targets `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`.
- Run #59 request method enum audit commit `dddc5b8ca185743cd7eb18e236c597430c93c565`; run `50081004557`, job `154401431633`, in progress at checkout. Target `zic0` to decode `zic0.c`.
- Current strongest model: request path `/f/conversation/prepare`; request builder sets `x-conduit-token` from stored state; successful response carries JSON field `conduitToken`, which `mnw0` stores for the next send. The path is confirmed, but scheme, HTTP method/upgrade semantics, selected base prefix and exact response event framing remain pending.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — POST method confirmed for conversation prepare route

- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits.
- `zic0` is the HTTP method value class; static field `zic0.c` is explicitly `POST`. `vav.b` assigns `rjc0.b = zic0.c`, confirming POST for the `vav.b` request.
- `zbt` invokes `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends `f`; `sf9.g` appends `conversation` then `prepare`. Combined with `zic0.c=POST`, the source-confirmed request is **POST `/f/conversation/prepare`**. The body is the `fxu` conversation request; the optional `x-conduit-token` header is attached by `zbt`.
- The response path yields `rau` whose serializer field is `conduitToken`; `mnw0` extracts it from the successful result and stores it in `lau`, and `f5n0` retrieves that stored value for the next send. This is a source-confirmed token return/store/reuse cycle. No separate token-mint endpoint is evidenced.
- `vjc0.b` call mask 7 leaves the request-builder scheme unchanged; `wrr.f` is MixedAuth, not a method. Therefore scheme and selected base prefix still require Run #58. `vav.j` checks `android.chat.openai.com:443` with base prefixes `/backend-api` or `/backend-anon`; do not claim a definitive full URL until the base client is inspected.
- Run #58 `50080685882` / job `154400301514` remains in fallback export for `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`; it should resolve scheme/base URL selection.
- Validation note: one local optional secret-regex scan command had a Python quoting SyntaxError; it was rerun with simpler patterns. ZIP integrity, APK hash, source-index hash and the corrected JWT/Bearer/OpenAI-key scan all passed (0 matches). No source-analysis result was affected.
- Current protocol model: POST `/f/conversation/prepare` (full base URL pending), `fxu` body, optional `x-conduit-token` header; streamed/structured response contains `conduitToken`; persist per conversation and send it on the next request. Exact base URL scheme/prefix and first-request/no-token behavior remain to be verified.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — HTTPS POST confirmed; WebSocket interpretation rejected

- Run #58 `50080685882` / job `154400301514` SUCCESS; artifact `17127749883`, GitHub digest/ZIP SHA-256 `02d204bbe3ff3a6109aa69a78bdcf1d393154bc60ea6cc17e16aa2eaa3af690c`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- `ywd1` explicitly maps `http`→80, `https`→443, `ws`→80, `wss`→443. `vav.j` compares the request scheme with `ywd1.d` (HTTPS), requires port 443 and host `android.chat.openai.com`, and accepts base paths `/backend-api` or `/backend-anon`.
- This rejects the earlier WebSocket interpretation for the prepare call: `vjc0.b` is invoked with mask 7, so it leaves the existing scheme unchanged; `vav.j`'s matching scheme is HTTPS. Combined with `zic0.c=POST`, the supported protocol is HTTPS POST, not a WebSocket handshake. The stream response is consumed by the Ktor HTTP client path.
- `wwd1` is the Ktor URL builder and defaults to `http://localhost` when unconfigured; `rgc0` is the Ktor client wrapper. These files do not themselves hardcode the final service base URL. The exact selected base prefix remains pending the DefaultRequest/client configuration audit in Run #60.
- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits. `zic0.c` is explicitly `POST`.
- Confirmed route/method at this stage: HTTPS POST `/f/conversation/prepare`, host filter `android.chat.openai.com:443`, base prefix accepted as `/backend-api` or `/backend-anon`. The authenticated consumer route is expected to use `/backend-api`, but the actual selected prefix has not yet been confirmed from the client default URL config.
- Run #60 default client base URL audit `a1933f3acf9ddb77fa20447d45048aa0a7312617`; run `50081785211`, job `154404217355`, in progress at private evidence checkout. Targets `xgc0`, `yjc0`, `qkc0`, `flc0`, `kjc0`, `cke1` to identify the base URL and prefix selection.
- Correction: earlier partial wording described the route as WebSocket. That was premature; source now supports HTTPS POST with streamed response. Keep SSE/stream framing distinct from WebSocket resume metadata (`kvu.resumeTransport`).
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## Latest continuation checkpoint — 2026-12-17T15:11:14Z

Read the full evidence and exact verification results in `docs/session-log/2026-12-17-chatgpt-continuation-151114Z.md`.

- Current verified DSH branch HEAD before this documentation update: `f33678a29815c5a143ba8c923959ee6f289dd78f`. Changes since source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9` are documentation/progress only; no implementation source/test/build/runtime changes.
- Evidence Run #60 `50081785211` completed SUCCESS but its six targets were tracing/URL-value classes, not the DefaultRequest config; it did not resolve URL selection. Do not repeat it.
- Revalidated Run #23 artifact: coordinator cancels/replaces its local stream coroutine job; the 20-minute `ConversationStreamingService` is a keepalive/failsafe stopped after stream completion. This does not prove a remote cancellation API. Remote cancel semantics remain open.
- Keep Conduit `POST /f/conversation/prepare` and its short-lived `conduitToken` separate from the main consumer generation route `POST /backend-api/f/conversation`.
- Next exact task: trace `h1t` → `pdd0.B` / `lic` → Ktor request/task to prove whether cancellation closes the active HTTP/SSE request, then map resume/terminal events. No live auth/inference and no DSH source changes yet.


## Latest stream/cancellation checkpoint — 2026-12-17T15:23:30Z

Full artifact hashes, workflow failure cause and source analysis: `docs/session-log/2026-12-17-chatgpt-stream-cancel-152330Z.md`.

- Run #61 `50085819548` produced a partial artifact despite FAILURE: `pdd0`, `u9g0`, `h1t` exported; `f0t` is marked DONT_GENERATE and exposed a missing-output-directory bug in the audit script. Redaction/upload succeeded; the APK itself verified. Do not classify as a DSH/APK failure.
- `pdd0.B` → `u9g0.e` → `u9g0.g` is the stream-consumer path. Bytecode-oriented output shows line-based SSE parsing of `event:`, `data:`, `data: [DONE]`, JSON/delta decoding and EOF/error handling. JADX hit a StackOverflowError in this method, so the decompile is partial.
- `plc0` ties the HTTP request to a coroutine, propagates cancellation, then runs `ikc0.b()` → `jcr.l(lic)` cleanup; callgraph shows `jcr.l` calls `lic.b(Throwable)`. Exact cleanup helper and Ktor wrapper sources are being exported in Run #62.
- Run #62 `50087018628` / job `154423233413` in progress; Run #63 `50087457395` queued with corrected workflow targeting `z7f/k1t`.
- Confirmed: local coroutine/stream cancellation and SSE completion parsing. Not confirmed: exact Ktor transport abort semantics and any separate server-side cancel endpoint. No DSH source changes or live ChatGPT requests.
- Next: inspect Run #62/#63 artifacts, then update the gap matrix with the final cancellation boundary.


## Latest Ktor cancellation proof — 2026-12-17T15:26:56Z

Full source/artifact verification: `docs/session-log/2026-12-17-chatgpt-ktor-cancel-152656Z.md`.

- Run #62 `50087018628` SUCCESS; artifact `17133321134`, ZIP SHA-256 `de0ae8d9ae11e1ebc6bc1fbcc734ea01ed77200fffc094a0b568970bdc5aa5c1`; APK identity, 5/5 source hashes, redaction and strict secret scan passed.
- `ikc0` is Ktor HttpResponse; `tgc0` is HttpClientCall; `rgc0` is HttpClient pipeline. `plc0` executes requests in a coroutine, cancels the Job on request cancellation/error and calls `jcr.l(lic)`; exact source says `jcr.l` sets `IOException("Channel was cancelled")` on the stream-control channel. The SSE parser sees the terminal error through `lic.c()`.
- Confirmed client-side Ktor/request/stream cancellation. No separate server-side cancel endpoint identified; server-side generation stop remains unproven.
- Run #63 `50087457395` / job `154426558450` is still exporting `z7f/k1t`; inspect its artifact next.


## 2026-12-17T15:46Z — Conduit prepare caller-chain continuation

Full source and artifact verification: `docs/session-log/2026-12-17-chatgpt-conduit-prepare-callsite-1546Z.md`.

- Re-read the approved provider roadmap, ChatGPT execution plan, active task, integration decision, gap matrix, continuation ledger and provider progress. Continued only the ChatGPT token/auth source audit; did not inspect the pending cancellation auxiliary artifact or switch provider.
- Revalidated source artifacts #38/#41/#45/#46/#47/#55. ZIP integrity and pinned APK identity passed. Selected source-index hashes for `h1t`, `lau`, `f5n0`, `mnw0`, and `zbt` independently match their indexes.
- Confirmed `kow0.Q` calls `lau.p(fxu,...)` to reserve a local prepare attempt; when a `fau` reservation is returned it calls `kow0.M`, which constructs and executes `mnw0`.
- `mnw0` builds `zbt`; `zbt` is the request builder for HTTPS POST `/f/conversation/prepare` with `fxu` body and optional existing `x-conduit-token`. Successful response `rau` serializes its string as `conduitToken`; `mnw0` passes that string to `lau.a` to complete the reservation.
- `h1t` registers pending `eau/p9u` state for the main submission. `f5n0` consumes it through `lau.l`; context and reservation are checked, and `lau.m` extracts `conduit_uuid` from the returned JWT. Single-use duplicate use is rejected. The header value is the extracted UUID, not the complete JWT. If no tracked prepare is available, the main callsite uses its explicit fallback string.
- The prepare endpoint is separate from main generation `POST /backend-api/f/conversation`. Conduit state is not OAuth access/refresh state and is not DPoP.
- New evidence workflow in `webmany1985-a11y/telefon-kanal`: file `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml`; commits `4b5e8b11135b3d185cc82d3ca5b12f52bf223d6b` and `e24a52ba56f9a1e1c9005ca14d079993012462bb`. Run `50092613515` / job `154442562345` has passed APK verification, DEX inventory, Python and Androguard setup; xref analysis is still in progress. Duplicate run `50092689063` is pending; do not repeat analysis.
- Next exact step: validate the DEX xrefs for `kow0.Q/M` and `lau.p/e/j/l/m/k/q` to identify the actual prepare trigger and its order relative to main submission. Then proceed to the separate account OAuth/DPoP token chain. No DSH implementation/build/runtime, device/account/settings, or live ChatGPT requests changed.


## 2026-12-17 — Conduit prepare caller audit correction

- Recovered the last 15:46Z checkpoint and verified branch HEAD `532dacd119c93f06c9c79143f212e67c3e20d726`; comparison from source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9` remains documentation-only (21 commits, 0 behind, 13 paths).
- Original DEX xref workflow run `50092613515` / job `154442562345` completed successfully but artifact `17137726739` contained `TARGET_METHOD_NOT_FOUND` for every requested target. APK SHA-256 matched the pinned original and all 11 DEX files were present; this is a false-negative audit output, not proof the methods have no callers.
- Inspected workflow source and found it matched JADX's `Ldefpackage/...` names as exact Androguard descriptors. The descriptor mismatch is the leading cause; exact DEX class descriptors remain to be confirmed by corrected run.
- Fixed evidence workflow `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml` in `webmany1985-a11y/telefon-kanal`, commit `ce0f757deaf56f130ba677ef511e0bac3c832208`. It now matches by the final simple class descriptor segment, independent of package prefix.
- Corrected workflow run `50113335284` / job `154515840377` was in progress at the last poll (checkout step). Next: poll run `50113335284`, validate APK hash/DEX inventory and artifact, then inspect xrefs. Do not treat the first run's empty xrefs as evidence.
- No DSH implementation, tests, build, runtime, device, account, app, network, region, timezone, VPN or settings were changed. No live ChatGPT login/inference was performed.


## 2026-12-17 — Conduit xrefs closed; OAuth/DPoP source follow-up

- Corrected DEX xref workflow run `50136739789` / job `154598204371` SUCCESS; artifact `17155492612`, SHA-256 `c5d517ea4a0fd90145a934a19a9b1e2c7d0404cfb2df82f0b8d4f41771e854f1`. Pinned APK hash matched and 11 DEX were scanned. The earlier zero-match was a root-descriptor matcher bug; corrected scan confirms 41 callsites across all 12 target methods.
- Confirmed prepare chain: `e7v.invokeSuspend -> kow0.Q -> lau.p -> kow0.M -> mnw0 -> zbt -> POST /f/conversation/prepare`; successful `rau.conduitToken` completes the reservation through `lau.a`. The main conversation POST is separate and consumes one-time context-bound state through `h1t/f5n0/lau.l/lau.m`; header value is extracted `conduit_uuid`, not the complete JWT.
- Cancellation in `kow0.M` cleans local prepare-job/reservation state. `kow0.O/S` are conversation-state/expiry predicates; these do not prove a persistent Conduit socket lifecycle. Main generation and streaming are separate.
- OAuth/DPoP source re-read: per-account `ci8/di8` credential records; `py2/gax` manages AndroidKeyStore EC P-256 signing keys and local key self-check; `oy2/jy2/jan1` build/sign DPoP; serializers confirm protected header `typ/alg/jwk` and payload `htm/htu/iat/jti/ath?`; `k68` attaches DPoP header. `p68` refresh uses `https://auth.openai.com/oauth/token` and adjusts DPoP clock offset from HTTP Date for classified failures before retry. This does not establish that the previously observed invalid_grant was caused by clock skew.
- Remaining gaps: exact `iy2` proof claim builder, complete auth transport/token-exchange serializers, refresh/revoke/logout and concurrency lifecycle, account-bound conversation middleware, live login/generation/streaming/cancel/quota validation.
- Full evidence: `docs/session-log/2026-12-17-chatgpt-conduit-xrefs-oauth-dpop-1921Z.md`.


## OAuth/DPoP follow-up export — in progress

- Read-only helper workflow commit e034cc0064b35b6e405bafdfe9fd3502c8793c07; run 50137938608 / job 154602405863 is in progress at checkout.
- Focused export targets include the missing DPoP proof coroutine iy2, clock helper gy2, signer/result wrappers and refresh/network request serializers.
- No DSH provider implementation, live account activity, phone or settings changed. Poll this run and inspect the artifact before making further claims.


## Latest OAuth/DPoP checkpoint — 2026-12-17

Full evidence and independent validation: `docs/session-log/2026-12-17-chatgpt-oauth-dpop-followup-1940Z.md`.

- Run #25 `50137938608` / job `154602405863` SUCCESS; artifact `17154789520`, SHA-256 `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1`. ZIP integrity, pinned APK SHA-256, 11-DEX inventory and all 16/16 source-index hashes passed.
- Redaction self-test PASS 6/6; 40 text files redacted; independent JWT/Bearer/OpenAI-key/PEM scan 0 hits. Callgraph exit 0.
- `iy2` is the DPoP signing coroutine; `p171` carries KeyPair + signing bytes + context; `jan1.n` signs. `l171` forms the compact signed value. `qby0` defaults to `typ=dpop+jwt`, `alg=ES256`; payload serializer `rby0` and header serializer `oby0` still need direct export.
- `zvz0`/`xvz0` definitively serialize refresh request fields `clientId`, `refreshToken`, optional/default `grantType=refresh_token`; `p68.g` sends to `https://auth.openai.com/oauth/token`.
- Correction: `p68.i` explicitly permits a 400 `invalid_grant` response to enter the DPoP Date-skew correction retry if skew exceeds 30s server-ahead / 300s client-ahead. This does not prove a specific invalid_grant was clock-caused, but previous categorical exclusion was too strong.
- `z5j1` confirms DPoP key-provider acquisition and `SigningKeyUnavailable` error mapping; it does not close key persistence/deletion/logout lifecycle.
- Next: export/inspect `py2`, `gax`, `oy2`, `jan1`, `jy2`, `k68`, `oby0`, `rby0`, `yhc1`, `sn8`, `hg81`, `zp`, `ob8`, `vnw`. Follow-up workflow definition is prepared but not run; no dispatch action is available in the connected GitHub tools.
- DSH source remains unchanged; no build/runtime/device/account changes or live ChatGPT requests.


## DPoP key lifecycle callgraph checkpoint — 2026-12-17

Full callgraph mapping: `docs/session-log/2026-12-17-chatgpt-dpop-key-lifecycle-callgraph-1945Z.md`.

- Parsed the verified run #25 DOT callgraph. `py2.b(String)` loads/generates a per-identifier KeyPair via `gax.d/f`, may delete stale alias via `gax.e`, self-checks with `jan1.u`, and constructs `oy2(alias, keyPair, jy2)`.
- `py2.c(String)` uses `gax.f`; `py2.a(String)` deletes through `gax.e`. `ci8.g(Set)` invokes `py2.a` for account-related identifiers. This proves an account-repository key deletion path exists; exact logout/account-removal trigger still requires direct source.
- `oy2.a` calls `jy2.a` and `l171.b`; `oy2.c` uses `jan1.r` to build a public JWK. Key/proof orchestration is now substantially mapped.
- Revoke candidate: `p68.c(zp,...)` is called by `com.openai.feature.auth.impl.b.a`; `zp` is built by `com.openai.feature.auth.impl.a.G(ob8)`. Route/method/serializer remain unproven. `yhc1` serializes `aic1`, not proven `zp`.
- Follow-up workflow prepared for 22 source targets but not run; connected GitHub tools have no dispatch action. Do not report its sources as inspected.


## 2026-12-17 — Full auth/storage/revocation and first-party onboarding audit

Detailed evidence: `docs/session-log/2026-12-17-chatgpt-auth-storage-first-party-2010Z.md`. Implementation boundary: `docs/DSH-CHATGPT-CONSUMER-IMPLEMENTATION-DESIGN-2026-12-17.md`.

- Verified the full-source run #15 artifact `17039468587` (SHA-256 `55dec62d3a8b2f6d2f3e46f7f0c2e9f4fce5a4f15b3eaf0a9c5e1b5b6b9f3c7d`): ZIP/APK/11-DEX checks passed; all 6,247 indexed Java-source hashes matched; redaction self-test 6/6; 95,818 text files redacted; independent secret scan 0 hits. Nine DEX JADX jobs still exited 3, so selected coroutine bodies remain partial.
- Confirmed native login route `POST /api/accounts/authorize/native` with `mte1`; `gcp0/rcp0` orchestrate `/api/first_party_authorize/next`; `rg8` includes email/password/OTP/MFA/workspace/social/token-exchange steps. Exact request/response serializers remain open.
- DPoP key lifecycle confirmed: AndroidKeyStore P-256; `gax` load/generate/delete; `py2` per-alias lifecycle and self-check; `ci8` account association/cleanup; `nve1/jy2/oy2` signer cache; `jan1.n` DER-to-raw 64-byte ES256 conversion.
- Confirmed refresh-token revocation: `POST https://auth.openai.com/oauth/revoke`, body `{clientId, token}`, serializer `yhc1`; `nf8` persists logout and pending refresh-token revocations, then dispatches `de` → `p68.h`. Correction: `p68.c` is workspace-token switching, not revocation.
- Official Auth0 token storage `bg8/zf8` is app-private SharedPreferences mode 0 with no encryption wrapper in that code path. DSH must use its own encrypted store, not copy this.
- Native authorize flow can conditionally include `app_hash` derived from package/signing identity. DSH applicationId is `io.github.ccch1mneyyy.dsh_app`; no official package/signature/app_hash impersonation. Server acceptance of DSH's actual identity is unknown.
- `GET /backend-api/wham/usage` and `OAI-App-Brand: chatgpt` confirmed; nested quota serializers still missing. `/backend-api/models` was not found in the 6,247-source export.
- Main `POST /backend-api/f/conversation` attaches `X-Sentinel-Payload` and single-use `x-conduit-token`; exact sentinel-generation binding and SSE mapping remain open. Internal `/backend-api/sentinel/chat-requirements` is not a public route.
- Prepared 31-class follow-up export; not run because no workflow-dispatch tool is exposed. No DSH source/build/runtime/device/account changes or live ChatGPT requests.


## 2026-12-17 — Patch delivery and Host integration recovered

Detailed record: `docs/session-log/2026-12-17-chatgpt-patch-pipeline-host-integration-2040Z.md`. The qwen branch contains the ordered `dsh-go-russian/patches` series (118 patches) and `.github/workflows/dsh-go-russian-apply.yml`; implementation will be delivered as patch 0119+ against the pinned upstream source, not direct upstream edits. `[runtime-only]` is the first safe CI trigger: tests, ARM64 runtime build and auth smoke, no NDK/APK packaging. The workflow hardcodes 118 and README count, so both need updating with the new patch.

Current Host architecture: `auth/index.mjs` registers `appAuth` plus SIWC; `bridge.mjs` supports Codex/Claude generic OAuth and SIWC. `Subscription` wire IDs are `openai-codex` and `openai-siwc`; neither is consumer ChatGPT. New provider ID proposed `openai-chatgpt-consumer`. Existing Codex usage path is web `chatgpt.com/backend-api/wham/usage`; consumer must use Android `android.chat.openai.com/backend-api/wham/usage` with `OAI-App-Brand: chatgpt`. AppAuthGuest/RuntimeController show how to mount a separate provider asset subtree and native store bridge. The always-applied `chatgpt-anon` overlay is legacy and not the approved Free-account route.

Evidence workflow `50148131423`, job `154638197361`, is now running after workflow-file push commit `7bb00a7e...`; step 6 was still in progress at last poll. Earlier checkpoint wording that the follow-up workflow had not run is superseded; no overlapping duplicate started. The exact owner-approved app-substitution mechanism remains absent from accessible notes; do not infer it.


## Refresh/DPoP deep audit — 2026-12-17 20:05Z

Evidence: `docs/session-log/2026-12-17-chatgpt-refresh-dpop-deep-audit-2025Z.md`.

- Verified run #25 artifact ZIP SHA-256 against GitHub digest; APK SHA-256 and 11-DEX inventory passed. Detailed source review of `iy2`, `p68`, `md8`, `vdp0`, `zvz0`, `xvz0`, `l171`, `tnw`, `qby0`, `gy2` recorded.
- `iy2` confirms local signing retry semantics; `p68.d/i` confirms bounded Date correction retry for refresh and the exact thresholds. HTTP 400 `invalid_grant` can be included, but this is not causal proof. `vdp0` is PKCE/token exchange and must remain distinct from refresh grant.
- JADX nonzero exits for 7 classes and callgraph log `0 of 0` are explicit completeness limitations; do not overstate them.
- Independent evidence run `50148131423` / job `154638197361` still in progress at targeted decompilation step 6; no artifact yet. Do not duplicate.
- No DSH implementation/build/runtime/device/account/live requests. Next: verify run `50148131423`, inspect remaining auth/quota/conversation serializers and continue DSH Host integration audit.


## Host auth bridge integration gap — 2026-12-17 20:20Z

Direct pinned-source audit: `docs/session-log/2026-12-17-chatgpt-host-auth-bridge-gap-audit-2020Z.md`.

- `AuthBridge.PROVIDERS` supports Codex/Anthropic only; `#spec` special-cases SIWC and rejects other IDs. `appAuth/index.mjs` owns only `#siwc`; `subscriptions_api.dart` has no consumer enum. Consumer requires a distinct native-auth/store path through engine and Flutter contract, not generic Host OAuth or SIWC.
- `AppAuthGuest` copies only base bridge modules plus separate SIWC modules; `RuntimeController` starts only `SiwcStoreBridge`. A consumer asset subtree and separate native bridge lifecycle are missing.
- SIWC `LlmAdapter` gives reusable Host event-stream/cancellation patterns only; its Responses API, OAuth, `/models`, and usage route are not consumer protocol.
- No source modifications. Next: continue active evidence workflow and close Android conversation sentinel/SSE and quota serializers before patch 0119 implementation.


## 2026-12-17 — Subscription UI and prompt safety audit

Detailed record: docs/session-log/2026-12-17-chatgpt-subscription-ui-integration-2055Z.md. Existing Subscription wires are Codex openai-codex, SIWC openai-siwc, and Claude; new consumer route must be distinct openai-chatgpt-consumer. SubscriptionBackend already supports begin/poll/answer/cancel/signOut. However LoginStep has no secret flag and the current prompt TextField is unmasked; do not collect passwords there. Prefer OTP, or add secret flag + obscured UI + tests before password support. planEnabled is SIWC entitlement metadata and must not gate a real Free consumer account. Existing SIWC adapter tests are only a test harness reference; Responses API route is excluded. Evidence run 50148131423 job 154638197361 remained at step 6 with no artifact; one log retrieval attempt returned Azure BlobNotFound.


## 2026-12-17 — Play Integrity cookie and model picker audit

Detailed record: docs/session-log/2026-12-17-chatgpt-play-integrity-cookie-audit-2115Z.md. Official auth uses Standard Play Integrity preparation with cloudProjectNumber 4906872596 (see0 -> asa0), then cnf0 sends integrity token via b70/llq0 to path segments playintegrity or preauth_playintegrity and z5j1 attaches the returned preauth_cookie to authorization. Full base URL remains unknown because un6 is missing. This is distinct from main conversation X-Sentinel-Payload and internal sentinel/chat-requirements. DSH package io.github.ccch1mneyyy.dsh_app produces a different app identity; do not use OpenAI's cloud project number, spoof identity or fabricate tokens. Google docs confirm requestHash and requestPackageName/package-signing metadata binding; backend acceptance of DSH's own project is unknown.

ModelPickerViewModel aqf0 consumes y3u/e3u model-picker data; those classes and d2o0/n3u are missing, so catalog endpoint remains unknown. Add to a later export after current 31-class run. Evidence run 50148131423/job 154638197361 still decompiling; no artifact.


## 2026-12-17 — Play Integrity requestHash origin

Detailed record: docs/session-log/2026-12-17-chatgpt-integrity-requesthash-model-catalog-2130Z.md. tyu0 passes its requestHash String unchanged to the StandardIntegrityTokenRequest builder; cnf0 receives it from z5j1, and callgraph traces skg.r -> z5j1.i -> z5j1.c -> cnf0. Upstream string source is through missing pf91/o7j1/lnk0 classes. Do not substitute email, password, account ID or constant. Model picker aqf0 uses missing y3u/e3u; exact catalog route remains unknown. Export these missing classes after current run 50148131423 completes; do not modify active run.

---

## Continuation checkpoint — 2026-12-17T20:42:06Z

- Latest qwen branch HEAD observed: `900911407d9382538b74b00cc10870f3213b67a6`; compare against prior known checkpoint `b8ce7d933bc1609e74fa387554a0422dfa275f8b` reports 18 ahead, 0 behind, documentation-only changed paths. No DSH app/provider source was changed.
- Run #26 `50148131423` / job `154638197361` is confirmed by run metadata to use `.github/workflows/chatgpt-dpop-key-lifecycle-audit.yml` at evidence-repo commit `7bb00a7e97fbf1377792103e5c2e4b8080098b9f`, with 31 default target classes. Latest poll: steps 1–5 passed; step 6 still running; callgraph/redaction/artifact pending; no artifact. Do not launch an overlapping run. The separate `chatgpt-apk-targeted-analysis.yml` is not this run.
- Delivery pipeline audit: `dsh-go-russian/patches` contains 118 numbered patches. `.github/workflows/dsh-go-russian-apply.yml` hardcodes 0001–0118; README says 118. New consumer work requires patch 0119+ and synchronized pipeline/README updates. Patch 0117 capability contract and 0118 Codex label regression patch were reviewed. 0089/0090 are intentionally empty no-op placeholders.
- The apply workflow currently executes `scripts/apply-chatgpt-anon.py` twice unconditionally. That script injects a separate Anonymous route, UI/tests, local session-header hook and Anonymous compaction changes. This legacy overlay is not the owner-approved genuine ChatGPT Free integration; do not claim it as a substitute. No removal or workflow change was made pending product-boundary reconciliation.
- Exact status, limitations, and next actions are recorded in `docs/session-log/2026-12-17-chatgpt-continuation-20261217-204206Z.md` and `providers/chatgpt/PROGRESS.md`.


---

## Runtime-only CI gate clarification — 2026-12-17T20:42:57Z

- Apply workflow blob `8b51c235c46663e32d6ace0f1bf8327bcc6c2f50`: `[runtime-only]` applies all patches, runs Flutter/Node regression suites, builds ARM64 Android runtime and runs host DSH auth smoke. It skips NDK, signing, Gradle APK packaging, packaged APK checks, artifact/release and the Android runtime engine-upgrade regression task. This gate does not validate an APK or device.
- Existing CI includes Codex/SIWC, Anonymous, general diagnostics, cross-provider/model switching and model-capability tests. Patch 0119 must add ChatGPT consumer-specific mock/protocol and native bridge tests; SIWC/Anonymous tests cannot establish consumer Free behavior.
- Full record: `docs/session-log/2026-12-17-chatgpt-runtime-only-gate-20261217-204257Z.md`.


---

## Latest continuation — Run #26 verified / Run #27 expanded — 2026-12-17

Run #26 is no longer in progress. It completed SUCCESS and its artifact was downloaded and independently verified: artifact 17161542784, SHA-256 `d7e9f80e7dbff5c9cb0141e2d795274d6126e07ef8c0426b641fcca8739f37d9`; ZIP integrity, pinned original APK SHA-256, 11 DEX, 31/31 source-index hashes, redaction self-test 6/6 and independent zero-hit secret scan passed. Direct parsing confirms the callgraph contains 306,823 nodes and 1,075,859 edges; the old JADX progress line `0 of 0` is not a valid empty-graph conclusion.

Run #26 confirms DPoP protected header serializer fields typ/alg/jwk (defaults dpop+jwt/ES256), EC/P-256 JWK public coordinates, and proof payload fields htm/htu/iat/jti/optional ath. It also confirms the Conduit prepare lambda `zbt` adds optional x-conduit-token, while `vav.a` sets session/conversation/trace headers and `vav.b` provides the HTTP/SSE transport. The main request callback `txq(vav, whu)` is not exported yet; the exact X-Sentinel-Payload producer remains unknown.

JADX quality caveat: 15/31 classes exited 3 but emitted partial source. Current workflow fallback checks only whether a Java file exists, not whether auto JADX exited nonzero. Correct this for later targeted exports; do not treat these partial sources as complete.

Run #27 targets 33 unresolved classes covering native onboarding, nested usage serializers, model picker, Play Integrity requestHash origin and base network client. Evidence run 50155489297/job 154664139655 was in progress at last poll; corrected run 50155596550 was pending. See `docs/session-log/2026-12-17-chatgpt-run26-verified-run27-targets-2100Z.md`.

Next: validate Run #27 artifacts, inspect these missing DTOs/services, then target txq/whu and only proven dependencies to close the Sentinel/header gap. Once static gaps are closed or individually classified, implement a distinct `openai-chatgpt-consumer` adapter as patch 0119+; do not substitute Codex, SIWC, Anonymous or API billing. No DSH implementation source, APK build, runtime, device, account or live ChatGPT request has changed.


---

## Sentinel and Play Integrity chain — newly recovered from existing Run #15 artifact

The old Run #15 artifact was reopened and verified (artifact 17039468587; SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf; 6,247/6,247 source hashes). This closes the question of where the header is injected, but not yet which value the main conversation caller supplies.

- `lnb` case 3 injects `X-Sentinel-Payload` and `x-conduit-token` into `vav.b` requests, plus no-cache/keep-alive/session/trace/OAI-Echo-Logs headers.
- `vav.b` is called by `fav`, `jav`, `qav`; `fav` and `jav` pass `txq(vav, whu)` as an additional callback. `l9c` creates `fav`; `wt11` creates `jav`. Export those classes after Run #27 to map argument provenance.
- Public-app Play Integrity generator `com.openai.integrity.impl.g` creates `hhc1` with package, caller-supplied requestHash, Play Integrity token and metadata. Provider preparation uses OpenAI's hardcoded project number 4906872596. `tyu0.a` passes requestHash unchanged; `cnf0` exchanges the `qyu0` body through playintegrity/preauth_playintegrity and reads the cookie. `p8e` and `zxl` attach `X-Sentinel-Payload` from `hhc1.c`; the failure sentinel is `oai-android-play-integrity-token-failed`.
- Separate Valdi `DeviceIntegrityService` is internal-debug-only and explicitly requires package `com.openai.chatgpt.internal`; do not use it as DSH's public consumer route.
- The DSH package's acceptance with an independently owned Play Integrity project is unknown. Do not reuse OpenAI's project number or spoof package/signature. This is a platform dependency requiring an approved live test after implementation.
- Next: target `l9c`, `wt11`, `txq`, `whu`, `uhu` and any proven requestHash caller/serializer. Do not claim the main request's Sentinel value is confirmed until that chain is mapped.
- Full evidence: `docs/session-log/2026-12-17-chatgpt-sentinel-integrity-chain-run15-2108Z.md`.


---

## Conversation Integrity requestHash — confirmed; send-site forwarding still open

The existing verified Run #15 artifact plus Run #26 serializer source now confirms the conversation-specific requestHash:

- `dgt` is `ConversationIntegrityTokenGenerator`. It builds `kk11(accountId, conversationId, deviceId, parentMessageId)`; `ik11` serializer confirms those four JSON field names/order. AccountId, conversationId and parentMessageId are nullable; deviceId is required.
- The JSON is SHA-256 hashed over UTF-8 bytes by `pnb1.Q`, formatted as hex, and passed unchanged to `tyu0.a` with source=4. This is not base64-encoded JSON.
- `fof0` stages: ConversationOpen, ComposerActivity, AfterSubmission, Submission. `u4t.U0` uses dgt.f for the AfterSubmission stage.
- `fgt/xft` implement `uft`: `a()` returns the Play Integrity token `hhc1.c`; `xft.b()` returns the optional cached `qdh.a` value if `qdh.b` is still valid. `dgt.e` refreshes qdh via wft/p5k1.
- `lnb` case 3 writes its first argument to X-Sentinel-Payload and its second to x-conduit-token. The uft two-value interface matches those headers, but `l9c` and `wt11` still need source export to prove the exact main-send forwarding.
- The auth/first-party requestHash chain through z5j1/pf91/o7j1/lnk0 is separate and remains open in Run #27.
- OpenAI project number 4906872596 is hardcoded in the official Standard Integrity provider. DSH-owned package/project acceptance remains unknown; do not spoof or reuse OpenAI identity.
- Full record: `docs/session-log/2026-12-17-chatgpt-conversation-integrity-requesthash-2115Z.md`.

After Run #27 is terminal, target `l9c`, `wt11`, `txq`, `whu`, `uhu`, `qdh`, `wft` and only proven dependencies. Then resolve the separate auth/first-party requestHash and quota/model/integrity results before implementation.


---

## Host adapter seam confirmed — implementation can follow the existing LlmAdapter contract

Pinned upstream `app/assets/engine/auth/siwc/provider.mjs` is the concrete adapter example: extends `LlmAdapter`, registers with `llm.registerAdapter`, implements providerInfo/retry policy/listModels/resolveModel/prepareCall/stream, and handles normalized attachments, stream events, usage and AbortSignal cancellation.

Only the interface/lifecycle is reusable. SIWC uses `api.openai.com/v1/responses`, Responses conversion/decoder, OAuth and SIWC plan gating; none of those are the consumer protocol. `auth/index.mjs` currently registers SIWC only; no consumer adapter exists.

Implementation target is a separate `openai-chatgpt-consumer` adapter with Android ChatGPT consumer routes, native auth/DPoP, encrypted provider-scoped grants, Conduit/Sentinel/SSE and Free usage/quota mapping. Existing `chatgpt` subscription is Codex and `chatgptOfficial` is SIWC; do not relabel either as consumer. Full seam audit: `docs/session-log/2026-12-17-chatgpt-llm-adapter-seam-2121Z.md`.


---

## Run #27 findings — auth, usage and model picker

Artifact `17165421824` from run `50155489297` is usable even though the job concluded failure: callgraph generation, redaction and upload passed; only the validation regex was over-escaped. Verified SHA-256 `7a4a2bd53b2d1cf120d55ee31a9aa7c14df33be95c6ec8be4f300e3ec63c622a`, 33/33 source hashes, 306,823 graph nodes / 1,075,859 edges, redaction self-test 6/6 and independent secret scan 0. 13/33 targets have auto_exit=3 and need fallback. Corrected run `50155596550` was pending at last poll.

### Native auth route distinction

- Default email/OTP route: GET `/api/accounts/authorize` (request object `vn8`).
- Google social token exchange only: POST `/api/accounts/authorize/native` with `mte1` (request object `un8`), used after `rg8.SocialTokenExchange` with Google subject token type.
- Step transitions: POST `/api/first_party_authorize/next` with `td8(step=rg8,data=gg8)`.
- GET authorize uses PKCE verifier/state/nonce, S256 challenge, client_id/redirect_uri/scope, audience, app version/locale, android_device_id, workspace flags and app_hash. app_hash is computed from package name + signing-certificate hash; DSH must use its own identity and backend acceptance is unknown.
- Response may include `eaz(type,purpose,data)`, where `daz` carries challengeId/challenge/purpose/issuedAt/expiresAt/signature. `axk0` AuthStepData includes JWK + challenge + string; `kg81` is Google subject token/type.
- An authorize response with `cf-mitigated: challenge` raises AuthorizeChallengeException. It is an interactive gate; do not bypass.

### Usage/model evidence

- `soe1` usage schema: rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell, premiumExhaustedAt, premiumExhaustionStateKnown, showUnifiedUsageInSettings. Credits contains unlimited/balance; rateLimitUpsell is UI metadata. No plan type in this DTO, so Free attribution is still unproven.
- Model picker is `aqf0/y3u/e3u`; e3u contains model config, `tbh` plan type, selected model and flags. `d2o0` uses ModelsRepository/fetchModelData and a `models` data key. Exact catalog service/endpoint remains open.
- Detailed record: `docs/session-log/2026-12-17-chatgpt-run27-auth-quota-model-findings-2130Z.md`.

Next export must include the 13 nonzero decompilation classes as fallback, main-send wiring, first-party serializer envelopes and missing model/quota serializers. Do not start patch 0119 until those gaps are closed or explicitly classified.


---

## Existing Host login UI and secure prompt requirement

Exact source paths are `packages/dsh_client/lib/src/subscriptions_api.dart`, `app/lib/state/subscriptions_state.dart`, `app/lib/ui/providers/subscription_sheet.dart`.

- Existing enum routes: `chatgpt -> openai-codex`, `chatgptOfficial -> openai-siwc`. Add a separate `openai-chatgpt-consumer` subscription; do not repurpose either.
- SubscriptionBackend/LoginSession already supports list/begin/poll/answer/cancel/signOut, open/device/prompt phases, 1s polling and cancellation. Reuse it for first-party login.
- LoginStep currently has no secret flag and the prompt TextField is unmasked with a paste button. Before accepting any password prompt, add a secret property to the wire model and UI (obscureText, no copy/selection, no paste) with tests. OTP prompts can still support paste.
- SubscriptionUsage contract is status + windows(id,usedPercent,resetAt,windowSeconds) + plan/reason. Map verified quota only; consumer Free must not depend on SIWC planEnabled.
- Detailed record: `docs/session-log/2026-12-17-chatgpt-login-state-machine-secret-input-2138Z.md`.


---

## Native auth route classification correction

The default email/OTP flow uses `vn8` = GET `/api/accounts/authorize`. The `un8` = POST `/api/accounts/authorize/native` request is constructed only after `rg8.SocialTokenExchange` for Google login. Both flow through the same `gcp0` native login client; step transitions are POST `/api/first_party_authorize/next`.

The native response wrapper `tn8` contains polymorphic `ug8`, PKCE-verifier/nonce-like values and optional `eaz`; final token/code response mapping and the `ug8` subtype registry remain open.

Do not conflate the separate `vdp0/p68/o7j1/pf91/z5j1` WebLogin token-exchange branch with the approved `gcp0` native flow. No callsite currently proves they are the same path; browser/WebLogin fallback remains inactive.

Evidence: `docs/session-log/2026-12-17-chatgpt-native-auth-route-classification-2145Z.md`.

---

## Latest execution status — 2026-12-17T22:00Z

- Run #27 corrected evidence is complete and verified: artifact 17167051275, SHA-256 06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad; local ZIP checksum and unzip integrity passed; callgraph 306,823 nodes / 1,075,859 edges, usable.
- 13/33 targeted classes still have JADX auto_exit=3. Prioritize fallback for np,qoe1,bne1,lle1,aqf0,y3u,d2o0; do not re-export known separate WebLogin/overlap classes without a concrete gap.
- Patch 0119 first CI attempt failed due promptTitle context missing Russian ссыл/адрес; follow-up commit d86498868a952021c5d9baaff442ddd0c528b775 corrected it.
- Runtime-only run 50166007221 has applied all 119 patches and passed resource validation, dependency resolution and L10n generation. Kotlin source compile is running; tests and runtime/host smoke are pending. It is not building an APK; APK packaging steps are skipped by the marker.
- No live anonymous probes were triggered; they require separate explicit commit markers.
- Detailed log: docs/session-log/2026-12-17-chatgpt-run27-corrected-patch119-status-2200Z.md.

---

## 21. Current continuation correction — 2026-12-18

Correction to the 2026-12-17T22:00Z status above: runtime-only run `50166007221` is terminal **failure**, not still compiling. Patch application and resource/L10n steps passed, but step 18 failed before Kotlin source compilation because Aliyun Google Maven returned HTTP 502 for Gson 2.13.2; 38 other dependency failures had the same mirror/network cause. Later tests, runtime build and host smoke were skipped. Exact record: `docs/session-log/2026-12-18-chatgpt-continuation.md`.

Commit `c65f8c7cde43d422b4d210a84b946f7d283dab76` reorders Central mirrors before Google mirrors, adds named direct fallbacks for Central/Google and adds up to three retries only for transient 5xx/network failures. Runtime-only run #1539 (`50167389838`, job `154706129329`) is now verifying that change; at last poll it had applied all 119 patches and was setting up Flutter. The run is not an APK build.

Evidence run #9 (`telefon-kanal` run `50165568686`, job `154699728422`) is in progress on commit `2ff6adb1e0bf97c37440fb6908b5112e47f71d7b`, at the 38-class targeted decompilation step. Fallback now triggers on any nonzero JADX auto exit. The `vdi1` class remains to be included in a subsequent export if not covered.

Patch 0119 is a narrow secure-login-prompt UI prerequisite only; it is not the consumer provider. It adds `LoginStep.secret`, masking, selection/paste suppression and tests. Its patch application is confirmed, but its tests have not run yet because run #1538 failed earlier at dependency resolution.

Package substitution remains unresolved: DSH source uses `io.github.ccch1mneyyy.dsh_app` (side build `.test`), while official ChatGPT is `com.openai.chatgpt`. Android in-place updates require matching application ID and signing certificate/proof-of-rotation; otherwise uninstall is required and erases app data. Do not invent the owner-approved substitution mechanism or change package/signing/device state.

Checkpoint: `DSH-CHATGPT-CHECKPOINT-2026-12-18.md`. Latest session log: `docs/session-log/2026-12-18-chatgpt-continuation.md`.


---

## 2026-12-20 continuation checkpoint — authoritative current status

### Current route and boundary

The owner-approved primary route remains the official ChatGPT Android application as a technical reference, followed by a distinct DSH-owned `openai-chatgpt-consumer` adapter. SIWC/browser OAuth, Anonymous/guest/WebView, Codex and developer API billing remain excluded as active ChatGPT solutions. Do not implement the consumer adapter until the missing official auth/session, first-party onboarding, usage/quota, integrity and conversation send/stream contracts are grounded or explicitly classified as blockers. Do not spoof OpenAI app identity or integrity assertions. No live OpenAI requests or device/account/settings changes.

### DSH runtime CI

- Run #1566 `50615461886`, source SHA `5549e9d5b2f51e85ee3cd245c5bf3785fcb9be00`, terminal SUCCESS. 124 patches applied; Kotlin compile, DPoP key/proof tests, OAuth regression, API contracts, targeted secret-prompt tests, localization, provider-switch/capability tests, ARM64 runtime build, runtime-upgrade contract and Host auth smoke passed.
- Full subscription UI diagnostic is `continue-on-error`: 34 passed / 8 failed. Exact same eight test names failed in pre-0124 run #1559, so this is not a new patch-0124 regression. Seven failures relate to inactive legacy provider/UI expectations; one retry-cancel expectation was corrected in patch 0099 and awaits a new run. Do not revive inactive SIWC/Anonymous/Codex routes to satisfy the legacy tests.
- Patch 0099's retained-browser-session production logic was already in #1566. A later test-only patch updates the stale retry-cancel assertion. Run #1569 failed at patch application because an unprefixed blank line separated two hunks; commit `c05e5bc8cacd524751340b0ff3cf3af838b1c097` removed it. A hunk-count parser confirms the current patch has no count mismatches.
- New run #1573 `50617606607`, source SHA `c05e5bc8cacd524751340b0ff3cf3af838b1c097`, is IN_PROGRESS. Step 5 all 124 patches PASS; resources, Flutter setup/dependencies and Russian L10n PASS; Gradle 9.3.1 setup is IN_PROGRESS. This run must validate the corrected retry-cancel test and re-check the diagnostic count. It is runtime-only; APK packaging is excluded.

### Official APK evidence

- In `webmany1985-a11y/telefon-kanal`, focused Run #26 `50616690504`, source SHA `fd6e6380745761dbbdf43f16e57fc6c47da47a0a`, remains IN_PROGRESS at step 7 (52 targeted auth/quota/identity classes). Steps 1–6 pass: private mailbox checkout, base APK hash/ZIP verification and 11-DEX inventory, manifest/signing metadata, Java 17 and pinned JADX 1.5.7. No artifact yet; callgraph, redaction and upload are pending. Active job log download returned Azure BlobNotFound; use step polling and retry logs only after step 7 advances or the job terminates.
- Runs #22–#25 were cancelled after workflow optimization. Run #22 partial artifact is diagnostic only (47/80 targets) and does not replace Run #26.

### Next actions

1. Poll Run #1573 steps/logs; confirm Kotlin compile, DPoP tests and the updated retry-cancel test. Inspect the 34/8 diagnostic suite's new exact counts and names; do not treat wrapper SUCCESS as every UI test passing.
2. Poll official APK Run #26 via steps/artifacts. Once complete, verify ZIP digest, base APK hash, 11 DEX, source-index hashes, redaction self-test/independent scan, per-class JADX auto/fallback exits and callgraph integrity. Inspect only the targeted missing auth/quota/identity classes; reconcile them against the existing gap matrix without repeating Run-31 coverage.
3. Close the static official flow map (auth/session, DPoP, first-party DTO/body, secure credential storage, model catalog, usage/quota, Play Integrity requestHash/Sentinel, consumer conversation request/response/stream/cancel). Only then implement the independent consumer adapter in the normal DSH chat.
4. Keep APK package/sign/publish, physical-device installation, account login, live OpenAI authorize/generation and phone settings out of scope until the owner explicitly directs those actions.

The append-only session ledger and dated continuation checkpoint contain the detailed run IDs, commit SHAs, errors and verification evidence. Always verify branch HEAD and the latest ledger entry before continuing.


## 2026-12-20 status correction after run #1573 completion

- Run #1573 is terminal SUCCESS, not still running. Steps 18–48 passed, including ARM64 runtime build and real-runtime auth bridge smoke. UI diagnostic produced 35 passed / 7 failed; the retry-after-Host-failure assertion is fixed by patch 0099. Seven legacy/inactive route UI tests remain failed and the diagnostic is continue-on-error. Steps 49–61 were skipped; no APK.
- Current branch has 124 active patches, with the retry test-title rename merged into patch 0099 and patch 0125 removed. Run #1591 on SHA `56825195373c54add1ddcaae555b9e9f27ba12bd` is the authoritative current-patch validation: patch apply/resource/Flutter/L10n/Gradle setup passed; Kotlin compile step 18 is still IN_PROGRESS. Run #1588 is an older 125-patch snapshot and is not authoritative.
- Official APK evidence Run #26 remains IN_PROGRESS at step 7, decompiling the remaining auth/quota/identity classes. No artifact yet. Keep polling it; do not implement the consumer adapter before evidence closure.


## 2026-12-20 latest CI correction — focused retained-browser test

- Workflow commit `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18` added a dedicated, gating step 28: `flutter test --reporter expanded --plain-name 'retry after Host failure keeps the new attempt' test/providers/subscriptions_test.dart` with a 5-minute timeout. This avoids relying only on the continue-on-error full UI suite to validate the retained-attempt behavior.
- New run #1592 `50618756904` / job `156191358187`, source SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`: all 124 patches PASS; resources, Flutter stable/dependencies, Noto CJK fonts, Russian L10n, Gradle setup and mirror configuration PASS; Android Kotlin compile step 18 IN_PROGRESS. This is the authoritative run for the focused regression step.
- Run #1591 `50618636278` / job `156190989388` uses the same 124-patch source but predates the focused test step; Kotlin compile PASS and DPoP unit tests IN_PROGRESS. Run #1588 `50618488990` is an older 125-patch snapshot with redundant patch 0125; do not use it as final evidence.
- Run #1573 is terminal SUCCESS with 35/7 diagnostic UI counts, ARM64 runtime build and host auth bridge smoke passed. The seven remaining UI failures are legacy inactive-route tests; no APK packaging occurred.
- Official APK evidence Run #26 in `telefon-kanal` remains IN_PROGRESS at step 7, decompiling 52 remaining auth/quota/identity classes; no artifact yet.


## 2026-12-20 evidence progress — Run #26 class extraction complete

In `webmany1985-a11y/telefon-kanal`, Run #26 `50616690504` / job `156185034841`, SHA `fd6e6380745761dbbdf43f16e57fc6c47da47a0a`: step 7 successfully decompiled the remaining 52 targeted auth/quota/identity classes. Step 8 DEX call graph generation is now IN_PROGRESS. Steps 9–10 redaction validation and artifact upload are pending. Do not use the class dump as evidence until callgraph generation, file hashes, redaction self-test and independent scan pass.

Current DSH runtime run #1592 `50618756904` / job `156191358187`, SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`: focused retry test step 28 PASS; steps 29–44 PASS (including source artifact/cache); step 45 ARM64 runtime build IN_PROGRESS. Artifact ID 17363194801, SHA-256 `d8d5bb1f07e4abb49cb928a53e21f97679bb0844849c87f0529e0d46848eecf4`. No APK packaging.


---

## Актуальный checkpoint продолжения — 2026-12-20 19:36Z

Это дополнение supersedes старые указания вверху файла о Run #23 и старый статус Run #26. Историю выше не переписывать.

- Проверенный DSH branch HEAD до этого документационного обновления: `1dfad3c233c92f4fe9460a027dd1845e6d72a701`; branch `dsh-go-russian-integration`. Последний source/runtime marker commit: `28f3fe65c5b98319e392ec4301059f6bda5fbd13`.
- Официальный APK Run #26 `50616690504` завершён; artifact `17363289874` SHA-256 `64e96bcdae06efb5d537ad51a9913ae10d90044473ad7deba6a881a5da8b26a3`. Независимо проверены ZIP, исходный APK hash, 11 DEX, 52 класса, source hashes, callgraph, redaction и secret scan. Полный протокол проверки в `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`.
- Официальный APK Run #27 `50662254071` SUCCESS; artifact `17382053270`, SHA-256 `bab237abbb10b78d55514c4fa63be37f5d8b99aaf605f8223d32b9d66a95daf0`. Независимо проверены 46/46 source hashes, 11 DEX, callgraph 306,823 nodes / 1,075,859 edges, redaction self-test 6/6, 107 redacted files, zero independent secret-scan hits.
- Официальный APK Run #28 `50667613971` / job `156344186624`, source SHA `ad8adabf7121c543d51060b43ed9171e8e71e3b0`: steps 1–6 PASS, step 7 targeted decompilation IN_PROGRESS; 78 target classes include `gcp0/np/dw/td8`, `wg8/tg8`, `rg8/gg8`, device-key proof dependencies and generated subtype serializers. No artifact yet.
- DSH runtime-only Run #1598 `50670026885` / job `156351733661`, source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`: all 125 patches applied; resources, Flutter/deps/fonts/L10n, Gradle and Maven mirror steps PASS; Kotlin compile step 18 IN_PROGRESS. Do not infer success until terminal. Active log endpoint returned Azure BlobNotFound at 19:35:14.969Z; do not retry until step advances or job terminates; poll job steps.
- Patch 0125 is a native encrypted storage/DPoP bridge primitive only. It is not a consumer provider: no `provider.mjs`, no first-party login/token exchange, plan/model discovery, Sentinel/Conduit, conversation inference/SSE/cancel/history or quota. Store currently has one grant file and does not support multiple accounts. Node fake-bridge tests are in the workflow; Android LocalSocket/AndroidKeyStore/AtomicFile runtime behavior still needs dedicated Android tests.
- Owner-approved route remains official Android consumer app architecture → separate ChatGPT consumer adapter in ordinary DSH chat. SIWC/DCR/browser OAuth, Anonymous/guest/WebView, Codex and API-key billing are not active routes. No live OpenAI requests, credentials, APK package/install or device/account/settings changes.

### Next actions

1. Poll Run #28 steps 7–10, then download and independently verify artifact digest, source-index hashes, redaction and callgraph before inspecting `gcp0/np/dw/td8/wg8/tg8`.
2. Poll DSH Run #1598 via steps endpoint until Kotlin compile, DPoP tests, Node 22/24 consumer-store tests, UI diagnostics and runtime smoke reach terminal states. Keep the 7 known legacy UI diagnostic failures visible if unchanged.
3. Close the exact native first-party request/response serializer map, challenge transitions, usage/quota serializer and conversation send/stream/cancel transport. Only then design provider code.
4. Add Android-side tests for encrypted grant storage, keystore invalidation, AtomicFile recovery, socket UID/HMAC and lifecycle before using patch 0125 as production storage. Design multi-account grant indexing/rotation.
5. Do not claim real ChatGPT Free login/inference until the ordinary-chat end-to-end criteria are actually exercised.


## 2026-12-20 current status — Run #27 verified, consumer vault patch 0125 in CI

- Official APK Run #27 `50662254071` / job `156327458871` / source `d47ee7741e25aacbea8dc183a6bff07b5747c911` completed SUCCESS. Artifact `17382053270`, SHA-256 `bab237abbb10b78d55514c4fa63be37f5d8b99aaf605f8223d32b9d66a95daf0`; local ZIP test and base APK hash passed, 11 DEX files, 46/46 source hashes, redaction self-test 6/6, independent secret scan 0. See the append-only ledger and `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md` for the detailed class findings.
- Official APK Run #28 `50667613971` is still IN_PROGRESS at targeted decompilation step 7 (78 auth/quota classes). Do not repeat its target set; wait for callgraph, redaction, hashes and artifact upload.
- Patch series is now 125 ordered patches. Patch 0125 adds a separate ChatGPT consumer AndroidKeyStore/AES-GCM vault and local-socket/HMAC bridge, public JWK/DPoP proof/key-delete operations, Node client and six protocol tests. It does not reuse SIWC storage. The bridge is intentionally dormant until `chatgpt-consumer/provider.mjs` is added; no consumer provider exists yet.
- Local checks for patch 0125: Node protocol tests 6/6 PASS; Kotlin syntax compile with Android stubs PASS; patch apply-check against minimal exact-context fixtures PASS. These are not Android Gradle or device verification.
- DSH runtime-only Run #1598 `50670026885`, source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`: all 125 patches applied, resources/Flutter/L10n/Gradle setup passed; Android Kotlin compile step 18 IN_PROGRESS at last poll. DPoP tests, Node 22/24 consumer-store tests, runtime build and smoke remain pending. Runtime-only means no release APK.
- Root cause of the reported general chat freeze remains UNKNOWN. Run #1592 smoke-tested Codex and Anthropic, not the consumer ChatGPT adapter; no physical-device reproduction has been performed.

### Immediate next steps

1. Poll Run #1598 through terminal completion. If Kotlin compile or new Node 22/24 tests fail, fix only the proven defect and rerun against the new HEAD.
2. Poll official APK Run #28; verify artifact digest, original APK hash, 11 DEX, source-index hashes, redaction and callgraph before reading new source.
3. Use Run #28 output to close the exact `gcp0` first-party request/response serializers and challenge mapping. Keep email/OTP separate from the Google `SocialTokenExchange` route; do not infer missing DTO fields.
4. Add the actual `chatgpt-consumer/provider.mjs` only after request/response, token/refresh, challenge, entitlement, model catalogue and conversation transport contracts are sufficiently grounded. Then the existing gated native store bridge can be activated and tested.
5. Keep APK package/sign/publish, device install, account login and device/network/region/time/VPN changes out of scope unless explicitly requested.


## Run #1598 progression — 2026-12-20 19:41Z

Run `50670026885` / job `156351733661` / source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`: step 18 Android Kotlin source compilation **SUCCESS**. Step 19 DPoP keystore self-check and proof-builder JVM tests **IN_PROGRESS**. No later test, runtime, APK or device status is inferred. See latest append-only ledger and `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`.


## Run #1598 DPoP and metadata regression progression — 2026-12-20 19:42Z

Run `50670026885` / job `156351733661` / source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`: step 18 Kotlin compile SUCCESS; step 19 DPoP key/proof JVM unit tests SUCCESS; step 20 Antigravity metadata contract SUCCESS; step 21 Node 22 setup IN_PROGRESS. DPoP tests cover pure-JVM JCA/JOSE behavior, not hardware AndroidKeyStore or patch 0125 vault. See latest append-only session log for exact scope.


### DSH Host integration seam discovered — 2026-12-20

Pinned upstream confirms two separate extension points: custom authorization flows through `ctx.authorization.registerFlow`, and direct provider adapters through `ctx.llm.registerAdapter([providerId], adapter extends LlmAdapter)`. The generic DSH stream event contract is known. Current `AuthBridge` route management assumes `llm-pi-ai` settings and credential grants, so a direct consumer adapter needs explicit direct-adapter handling and a distinct client `Subscription` enum/UI route. A candidate wire ID is `openai-chatgpt-consumer`; this is not yet committed. Keep tokens only in the native vault, not the default YAML credentials file. The synthetic authorization fixture proves only the Host seam, not the OpenAI login protocol. See design section 24 and the updated gap matrix.


### Run #1598 failure isolated and corrected — 2026-12-20

- Run #1598 `50670026885` ended FAILURE only at step 23, “Run OAuth bridge and SIWC regression tests”. Android Kotlin compile step 18 and DPoP self-check/proof-builder step 19 both PASSED. The Node 22 suite reported 88 passed / 6 failed; all six new consumer-store tests failed because their relative import looked for `app/tool/engine_auth/store.mjs`, while the module is correctly located under `app/assets/engine/auth/chatgpt-consumer/store.mjs`. Node 24 and downstream steps were skipped as a consequence. This was a test-path defect, not a Kotlin/DPoP failure.
- Corrected the patch 0125 test import to `../../assets/engine/auth/chatgpt-consumer/store.mjs`. Re-ran the tests in a mirrored `app/tool/engine_auth` + `app/assets/engine/auth/chatgpt-consumer` tree: 6/6 PASS. Updated patch blob SHA: `4d54f9284aa6431962d3260a5b3763daf5dd0770`.
- Run #1599 `50671184652`, source commit `45da042b15d49109ce8cfbb1a322abd8d2e127ae`, was triggered by the patch correction. At last poll all 125 patches applied SUCCESS and resource validation passed; Flutter setup step 10 was IN_PROGRESS. Wait for this run to finish; do not treat the earlier #1598 failure as unresolved.


## Run #1598 failure and #1599 correction — 2026-12-20 19:44Z

Run #1598 50670026885 / source SHA 28f3fe65c5b98319e392ec4301059f6bda5fbd13 terminal FAILURE at Node 22 step 23: 95 tests, 88 pass, 6 fail, 1 skipped. All six new consumer-store tests shared one ERR_MODULE_NOT_FOUND: the test imported ./store.mjs beside the test, but the asset lives under app/assets/engine/auth/chatgpt-consumer/store.mjs. Steps 5, 18, 19 and 20 passed; Node24 and later steps skipped.

Fixed without weakening tests in commit 45da042b15d49109ce8cfbb1a322abd8d2e127ae; relative import now points to ../../assets/engine/auth/chatgpt-consumer/store.mjs. Rerun #1599 50671184652 / job 156355362527 is in progress. See session log for exact failure and correction.


## Run #1599 network failure and plugin repository correction — 2026-12-20 19:47Z

Run #1599 50671184652 / source SHA 45da042b15d49109ce8cfbb1a322abd8d2e127ae failed at Kotlin compile step 18 before source compilation could proceed. The Gradle plugin marker org.gradle.kotlin.kotlin-dsl:org.gradle.kotlin.kotlin-dsl.gradle.plugin:6.4.2 was not resolved: Central mirrors returned Resource missing; direct Maven Central returned HTTP 429 on all three attempts. Patch application and setup passed. This is a network/repository resolution failure, not a Kotlin compile diagnostic.

Corrected repository order in workflow commit 4e3e5bb7e4ad764b36b2674101655c5811e35b21: Gradle Plugin Portal now precedes direct Maven Central for plugin markers in injected pluginManagement and the Flutter fallback settings. Awaiting new run. Details and public repository evidence are in the append-only session log.

## Run #1600 progression — 2026-12-20 19:48Z

Run 50671598249 / job 156356676315 / source SHA 4e3e5bb7e4ad764b36b2674101655c5811e35b21: all 125 patches applied; Flutter dependencies, fonts, L10n, Gradle setup and mirror configuration PASS. Android Kotlin compile step 18 IN_PROGRESS. Plugin Portal repository-order fix is not yet validated until compilation completes. See append-only session log.


### Run #1599 Gradle plugin-resolution diagnosis and Run #1601 correction — 2026-12-20

- Run #1599 50671184652 failed at Android Kotlin compile step 18 before source compilation. Gradle could not resolve org.gradle.kotlin.kotlin-dsl:org.gradle.kotlin.kotlin-dsl.gradle.plugin:6.4.2: Google Storage and Aliyun Central returned Resource missing, while repo.maven.apache.org returned HTTP 429 on each retry. The effective repository list in the log did not contain Gradle Plugin Portal, despite the prior init-script intent. This is a dependency-resolution/network failure, not a proven Kotlin source defect.
- Public repository metadata confirms the 6.4.2 marker and implementation module are published in Gradle Plugins repository. Workflow commit a576901c247d063faa34a83b1193931da19bf001 explicitly adds https://plugins.gradle.org/m2, Aliyun public and repo1.maven.org to plugin/buildscript/Flutter settings repositories; readback confirmed all entries. Existing network retry remains.
- Run #1601 50671731285, source commit a576901c247d063faa34a83b1193931da19bf001, job 156357092556 was IN_PROGRESS at checkout step 3 at last poll. Do not claim the Gradle resolution fix until this run reaches step 18 and downstream tests.


## Prior APK artifact deduplication — 2026-12-20 19:50Z

Reopened official APK Run #15 artifact 17039468587 (source SHA 134e892aaee475087cbefd6c588802ea4fc9181a; SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf). ZIP valid; independently verified 6,247/6,247 source-index hashes. The old full-Dex decompile has errors in classes.dex–classes9.dex; targeted single-class debug mode is still required for damaged classes. Run #28 covers gcp0/rg8/ki8; missing quota/model/transport targets for a later non-overlapping Run #29 are bpe1/nle1/jne1/noe1, y3u/e3u/d2o0/n3u, l9c/wt11/txq/whu/uhu/vdi1, plus targeted re-decompile of aqf0/x9e as needed. Do not change the evidence workflow until Run #28 terminates (concurrency cancels prior run). See session log for detailed inventory and limitations.

### Run #1601 latest poll — 2026-12-20

Run #1601 50671731285 / job 156357092556 has passed patch application, resource validation, Flutter setup/dependencies, L10n, Gradle setup and mirror configuration. Android Kotlin compile step 18 is still IN_PROGRESS. A job-log retrieval attempt at 19:52:54Z returned Azure BlobNotFound HTTP 404 (RequestId 735aa31b-401e-001b-10bb-90cc6c000000). Do not retry the active log endpoint unchanged; poll job steps until step 18 advances or the job terminates. The explicit Plugin Portal mirror correction remains unverified until compile and downstream tests finish.


## Run #1600 consumer-store validation progression — 2026-12-20 19:55Z

Run 50671598249 / job 156356676315 / source SHA 4e3e5bb7e4ad764b36b2674101655c5811e35b21: Kotlin compile, DPoP JVM tests, metadata regression, Node 22 setup, route-scope check and Node 22 OAuth/SIWC regression suite all SUCCESS. The Node 22 suite validates the corrected consumer-store import path. Node 24 setup is IN_PROGRESS; Node 24 tests pending. This does not test AndroidKeyStore hardware or real device behavior. Parallel run #1601 and APK Run #28 remain active; see session log.


## Run #1600 Node 24 progression — 2026-12-20 19:56Z

Run 50671598249 / job 156356676315: Node 24.22.1 setup and Node 24 regression suite SUCCESS; DSH subscription API contract tests SUCCESS. Full subscription UI suite step27 IN_PROGRESS (diagnostic; legacy fixture failures are tracked separately). Both Node 22 and 24 consumer-store test suites have passed. No AndroidKeyStore hardware/device validation. See session log.


## Run #1600 offline UI regression progression — 2026-12-20 19:57Z

Run 50671598249: steps27–31 SUCCESS (subscription UI diagnostic, retained browser attempt after Host failure, secret-prompt UI, unified provider diagnostics, anonymous DSH session-header seam). Step32 anonymous bridge protocol/integration compile IN_PROGRESS; step33 pending. Live probes 34–37 remain gated off; no live OpenAI request. Anonymous adapter remains unregistered. Steps38–49 pending.


## 2026-12-20T19:59:10.123Z — Active-build scope correction: Anonymous route excluded

- **Confirmed mismatch:** the active workflow previously ran `dsh-go-russian/scripts/apply-chatgpt-anon.py` twice. That script copied the Anonymous Dart provider/runtime/UI/tests/live probes into the pinned DSH tree, added the provider card and startup hook, forwarded DSH session IDs through the bridge, and patched runtime compaction policy/revision. The workflow then required those integration markers and ran Anonymous seam/protocol tests plus optional live probes. This contradicted the controlling 2026-12-16 ChatGPT decision, which explicitly excludes Anonymous/guest as an active solution.
- **Corrected:** workflow commit `bf006fee9c43af819ef7a8299bf301f926885fbb` removes the Anonymous research path trigger, duplicate path entry, both installer invocations, old integration source gate, Anonymous tests/live probes, and obsolete `anon-reference-transport-ci` conditions. It adds a negative source gate that fails if Anonymous provider/UI/test/probe files, bridge hooks or runtime compaction policy enter the active DSH build. Readback confirms no installer/test/probe/trigger/marker references remain; the negative gate is present.
- **Documentation corrected:** `dsh-go-russian/chatgpt-anon/README.md` commit `12e7a6b70fb61a69b554afbe85e59a860e9915b5` now labels the directory historical research only and preserves the existing evidence without presenting it as an active provider.
- **Validation:** runtime-only Run #1602 `50672694514`, job `156360159456`, source commit `bf006fee9c43af819ef7a8299bf301f926885fbb`: all 125 patches applied SUCCESS (step 5). The new negative gate is inside that step; step 5 success means it did not detect forbidden Anonymous files/hooks. SIWC guard step 6 was IN_PROGRESS at last poll. New run has no Anonymous test or live-probe steps. Commit marker is `[runtime-only]`; APK packaging is excluded.
- **Superseded in-flight runs:** #1600 `50671598249` and #1601 `50671731285` started before the correction and still use the old workflow. #1600 has Kotlin/DPoP/Node22/Node24/API/UI checks through step 31 SUCCESS, but step 32 is still running the obsolete Anonymous bridge tests; live probes 34–37 are gated off by absent markers. #1601 remains at Kotlin compile step 18 IN_PROGRESS. Do not use either run as proof of the corrected active build. They are runtime-only; no APK/device operation is authorized or performed.
- Official APK evidence Run #28 `50667613971`, job `156344186624`, remains at targeted decompilation step 7 IN_PROGRESS. Do not start overlapping Run #29 until #28 terminates.
- **Failed log retrieval recorded:** fetching Run #1602 job logs at 2026-12-20T19:58:12.5461872Z returned Azure `BlobNotFound` HTTP 404 (RequestId `bbd036bd-001e-0090-33bc-90947a000000`). Do not retry the same log endpoint unchanged while the job is active; use the job-steps endpoint.
- No DSH provider implementation source, Android device, account, installed app, network, region, time, VPN or settings were changed. No live OpenAI request was made.


### Run #1600 latest poll — 2026-12-20

Run #1600 50671598249 / job 156356676315: Node 22 and Node 24 regression suites, DPoP tests, model metadata contract, subscription API contract, retained-browser, secret-prompt and unified diagnostics steps are SUCCESS. Full subscription UI step 27 is now completed with SUCCESS conclusion, but it is continue-on-error; the actual assertion summary has not been recovered, so keep its test-level status unverified. Step 31 anonymous session-header seam tests are IN_PROGRESS. Live anonymous probes remain gated off. Runtime build/smoke still pending; no APK/device test.


## 2026-12-20T20:00:01.208Z — CI advancement after Anonymous scope correction

- Corrected-build Run #1602 `50672694514` / job `156360159456` / source `bf006fee9c43af819ef7a8299bf301f926885fbb`: patch application (125 patches plus the negative Anonymous-exclusion gate) SUCCESS; transformed SIWC guard SUCCESS; Qwen-only steps skipped. Kotlin source compilation step 18 is IN_PROGRESS. No Anonymous test/probe steps exist in this run. Runtime-only; APK packaging skipped.
- Pre-correction Run #1601 `50671731285` / job `156357092556`: Android Kotlin compile step 18 SUCCESS; DPoP proof/key self-check JVM unit tests step 19 IN_PROGRESS. It still uses the old workflow that integrates Anonymous; its artifact is not clean active-build evidence. No APK packaging.
- Pre-correction Run #1600 `50671598249` / job `156356676315`: Anonymous offline protocol/bridge tests steps 32–33 SUCCESS; live Anonymous probes 34–37 SKIPPED (no explicit markers). Job has progressed to step 43 Upload integrated source tree. It remains superseded for active-build proof because it includes the old Anonymous transform. No APK packaging.
- Official APK evidence Run #28 `50667613971` / job `156344186624` remains IN_PROGRESS at step 7 targeted class decompilation; Run #29 must wait for its terminal result.
- These CI results validate compilation/test seams only; no live ChatGPT account, plan, model catalog, prompt generation, streaming, cancellation, quota attribution, AndroidKeyStore hardware behavior, or physical-device behavior has been proven.


## 2026-12-20T20:00:35.672Z — Latest CI and official APK audit poll

- Corrected-build Run #1602 `50672694514` / job `156360159456`: steps 1–17 completed successfully, including all 125 patches, the negative Anonymous-exclusion gate, SIWC guard, resource validation, Flutter/L10n and Maven setup. Kotlin source compilation step 18 remains IN_PROGRESS. No Anonymous tests or live probes are present in this run; runtime-only, no APK.
- Pre-correction Run #1601 `50671731285` / job `156357092556`: Android Kotlin compile step 18 SUCCESS; DPoP key/proof JVM unit tests step 19 SUCCESS; model metadata step 20 SUCCESS; Node 22 and 24 OAuth/SIWC regression suites steps 23 and 25 SUCCESS; subscription API step 26 is IN_PROGRESS. It still uses the old Anonymous-integrating workflow and cannot prove the corrected build. DPoP tests use JVM JCA keys, not a physical AndroidKeyStore.
- Pre-correction Run #1600 `50671598249` / job `156356676315`: all offline tests through step 43 source-tree upload SUCCESS, including Anonymous research tests. Anonymous live probes 34–37 were SKIPPED. Runtime download cache step 44 is IN_PROGRESS. This is not active-route proof because the old workflow injected Anonymous; no APK packaging.
- Official APK Run #28 `50667613971` / job `156344186624`: targeted single-class decompilation step 7 SUCCESS; DEX callgraph step 8 IN_PROGRESS; redaction and artifact upload pending. Run #29 remains blocked on this workflow's completion to avoid concurrency cancellation.
- No live ChatGPT account login, model catalog, prompt generation, streaming, cancellation, quota attribution, AndroidKeyStore hardware, or physical-device behavior has been proven.


## 2026-12-20T20:09:32.059Z — Official APK Run #28 verified; native first-party auth flow mapped

### Artifact integrity and evidence
- Evidence repo `webmany1985-a11y/telefon-kanal`, Run #28 `50667613971`, job `156344186624`, source commit `ad8adabf7121c543d51060b43ed9171e8e71e3b0`; terminal conclusion SUCCESS. Artifact `17384379181`, downloaded as `chatgpt-targeted-analysis-run28.zip`; SHA-256 `89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527`; ZIP integrity passed.
- Base APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files. 78 unique targets; 50 JADX auto runs exit 0, 28 exit 3 but each fallback run exit 0 and emitted one Java file. Source index has 106 rows; independently verified 106/106 hashes, zero missing/mismatch. DEX callgraph exit 0. Job log: redaction self-test 6/6 and 227 text files redacted. Independent scan of 106 Java files: zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals.

### Confirmed native login / device-key facts
- `gcp0` is the native first-party authorization next-step client. Its path is `api/first_party_authorize/next`. It builds the request state through `ysq0`, executes through `ytp0`, parses a `ro8` response containing `ug8` step data and optional `qo8` challenge/error data, and decodes `qo8.a` as `eaz`. It returns a `tn8` carrying the next step, OAuth state/nonce data and optional device-key challenge.
- The `gcp0` allowlist includes `LookupKeyAuthentication`, `CombinedStart`, `CreateAccountPassword`, `EmailVerification`, `PhoneNumberVerification`, `AboutYou`, `Workspace` and `PushAuthVerification`. The `rg8` enum also documents login/password, contact/identity verification, MFA, passkey, external URL, social-token exchange, token exchange/response, reset and terminal/error states. These are distinct state types; do not conflate email/OTP with Google/SocialTokenExchange.
- `eaz.a()` accepts only challenge type `DEVICE_KEY`; it requires non-empty challenge ID and signature, `issuedAt < expiresAt`, and a 43-character Base64URL challenge matching `[A-Za-z0-9_-]{43}`. `gaz` rejects an invalid challenge and delegates to `oy2.c`.
- `oy2.c` decodes the lookup-key nonce, requires exactly 32 bytes and canonical unpadded Base64URL re-encoding, constructs a public EC JWK, and delegates signing. The resulting `fxk0` is wrapped into `axk0`, whose fields are JWK (`g150`), original challenge metadata (`daz`) and signature/proof string. `g150` serializes `kty=EC`, `crv=P-256`, `x`, `y`.
- The `baz` serializer shows `daz` fields: `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`. The data class itself was not emitted by Runs 15/24/27/28 and is added to Run #29.
- DPoP is separate from the lookup-key nonce proof. `vk1.L` builds a JWK-bearing header and claims; `qby0` defaults `typ=dpop+jwt`, `alg=ES256`, and carries `jwk`; `tby0` carries `htm`, `htu`, `iat`, `jti`, optional `ath`. `jan1.n` converts ECDSA DER signatures to JOSE raw R||S. `p171` is the signing input wrapper (KeyPair, bytes, context).
- The official lookup-key signing key is generated/loaded through AndroidKeyStore: `gax.d` creates an EC `secp256r1` key with SHA-256; `py2.b` creates if absent and self-checks, while `py2.c` only loads an existing key. `ci8` stores a key-pair alias with user/session metadata and pending-deletion state; `sh8` verifies user ID/session association and deletion state before loading. `bik0` manages the login-signing-key lease and has explicit reauthentication/account-selection constraints. Separately, `gax.c` defines an AES/GCM key requiring user authentication and invalidation on biometric enrollment; its caller/purpose is not yet traced, so do not equate it with the DPoP key or ChatGPT refresh-token store.
- `ysq0` builds an app-bound authorization request with audience, scope, public client ID, package-derived redirect URI, PKCE S256, state, nonce, app version, locale, Android device ID and workspace-selection flag. In its app-specific mode it additionally derives `app_hash` from package name plus signing-certificate data and adds issuer, client capabilities, `screen_hint=login_or_signup` and `hydra_flow=condense`. `gcp0` calls this builder with app-specific mode enabled. DSH package/hash acceptance by the service remains UNKNOWN; do not spoof package/signature identity or infer registration.

### Remaining gaps and Run #29
- Run #28 plus earlier verified artifacts still lack the `daz`, `xwk0`, `wwk0`, `uwk0`, `ey`, `osb0` and `n10` sources. `swk0` indicates `xwk0` carries `type`, `payload` and optional `errors`; `wwk0` is its payload. The `gcp0` constructor references the native-login HTTP client registration/interceptor, while `ey` is the next-step request lambda. These are high-value missing DTO/request/header pieces.
- Run #29 was prepared in evidence repo commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; run `50673756148`, job `156363491176`, started on main. Its 21 unique targets are `daz,xwk0,wwk0,uwk0,ey,osb0,n10,bpe1,nle1,jne1,noe1,y3u,e3u,d2o0,n3u,l9c,wt11,txq,whu,uhu,vdi1`. The 7 auth additions close the lookup-key DTO and HTTP request/interceptor gaps; the remaining 14 cover usage/quota, model picker, conversation transport and integrity. At last poll the run was at target decompilation step 7.
- Still unproven: backend acceptance of DSH package identity/app_hash, successful real login/token exchange, Free entitlement attribution, model catalog, generation, streaming, cancellation, quota/reset behavior, server-side challenge acceptance and physical-device/AndroidKeyStore behavior. No live request or login was performed.


## 2026-12-20T20:10:57.565Z — DSH CI terminal results and corrected-build continuation

- Pre-correction Run #1601 `50671731285`, source `a576901c247d063faa34a83b1193931da19bf001`, job `156357092556`: terminal SUCCESS. Android Kotlin compile, DPoP proof/key JVM tests, metadata contract, Node 22/24 OAuth/SIWC tests, subscription API/UI diagnostics, localization, provider capability, runtime build, upgrade contract and host auth-bridge smoke all completed successfully. Anonymous offline seam/protocol/source-analysis steps also passed; live Anonymous probes 34–37 were SKIPPED. This run still used the old Anonymous-integrating workflow, so it is useful for compile/runtime evidence but not clean active-build proof. Runtime-only; no APK packaging.
- Pre-correction Run #1600 `50671598249`, source `4e3e5bb7e4ad764b36b2674101655c5811e35b21`, job `156356676315`: terminal SUCCESS. Node 22/24 consumer-store regression, Kotlin/DPoP JVM checks, provider tests, runtime build and host smoke passed. It likewise used the old workflow and its source artifact contains the obsolete Anonymous transform; live probes were skipped. Runtime-only; no APK packaging.
- Corrected Run #1602 `50672694514`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`, job `156360159456`: steps 1–17 SUCCESS, including 125 patch application, negative Anonymous-exclusion gate, SIWC guard and setup. Kotlin compile step 18 remains IN_PROGRESS; DPoP, Node22/24, runtime build and host smoke are pending. The corrected workflow has no Anonymous tests/probes. Runtime-only; no APK.
- Official APK Run #29 `50673756148`, source `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`, job `156363491176`: checkout, base APK verification, package/signing metadata setup, Java 17 and pinned JADX 1.5.7 setup SUCCESS; 21-class single-class decompilation step 7 IN_PROGRESS.
- Failed log retrieval: after #1602 advanced from step 6 to step 18, a second `fetch_workflow_job_logs` attempt still returned Azure `BlobNotFound` HTTP 404. The tool result did not expose a request ID for this second attempt. Do not retry the same log endpoint while step 18 remains unchanged; continue using job-step polling and retry only after progress/termination.
- The 2026-12-20 root cause of the general chat freeze remains UNKNOWN. Run #1602 is build/test validation only; no physical-device reproduction, consumer-account login or real ChatGPT generation has occurred.


## 2026-12-20T20:12:12.396Z — Continuation checkpoint published

Self-contained checkpoint: `docs/DSH-CHATGPT-CHECKPOINT-2026-12-20-RUN29-AUTH-AUDIT.md`, created in commit `9f8f7a7633b96855ade33e290d5e6acecbbd9f5b`. It records the current repo refs, patch/source state, Anonymous workflow correction, Run #1600–1602 status, verified Run #28 artifact and native auth findings, Run #29 target list, remaining unknowns, failed log retrievals and the exact first message for a new continuation. Read this checkpoint before repeating any research.


## 2026-12-20T20:12:59.393Z — Corrected DSH run passes compile and core regression gates

- Corrected Run #1602 `50672694514` / job `156360159456` / source `bf006fee9c43af819ef7a8299bf301f926885fbb` has now passed: step 18 Android Kotlin compilation; step 19 ChatGPT DPoP keystore self-check/proof-builder JVM tests; step 20 exact model metadata; step 22 route-scope verification; steps 23 and 25 Node 22/24 OAuth/SIWC regressions; step 26 subscription API contracts. Steps 1–17 (including the negative Anonymous-exclusion gate) also passed.
- Step 27 full subscription UI suite is IN_PROGRESS and explicitly diagnostic with legacy fixture failures tracked separately. Steps 28–35 remain pending. The corrected run contains no Anonymous test or live-probe steps. Runtime-only; APK packaging excluded.
- Official APK Run #29 `50673756148` / job `156363491176` remains at 21-class targeted decompilation step 7 IN_PROGRESS. No new artifact yet.
- This confirms compilation and the current JVM/Node regression seams only. It does not prove real ChatGPT login, DSH app_hash acceptance, Free entitlement, model catalog, generation, streaming, cancellation, quota, AndroidKeyStore hardware behavior or physical-device behavior.


## 2026-12-20T20:15:52.369Z — Exact caller confirmed for POST /api/accounts/authorize/native

- The earlier checkpoint statement that this endpoint follows `rg8.SocialTokenExchange` is now directly verified in the decompiled caller, not merely inferred from the endpoint allowlist.
- In `com.openai.feature.onboarding.impl.next.repository.a.d(String)`, the code first obtains `rg8.SocialTokenExchange` via `i(...)`, then constructs `new un8(str, (mte1) objI)`. `un8.getMethod()` returns POST and `un8.i()` returns `api/accounts/authorize/native`; the method then passes this request into the common `a.c(...)` path.
- In `a.a(...)`, the `un8` branch acquires the login signing-key lease through `whk0`, builds the request coroutine `kcp0`, and passes it through the common API client. `kcp0` calls `gcp0.a(..., this.p, ...)`; `gcp0` builds the URL from `wn8Var.i()`, so it sends the `un8` path rather than always using only its default `api/first_party_authorize/next` path. Its default path remains `api/first_party_authorize/next` for other next-step states.
- The actual request lambda `ey`, HTTP interceptor `osb0`, and named native-login client registration `n10` remain missing and are included in Run #29. This is why exact headers/body and server acceptance are still open.
- Separate flow warning: `rj60` also triggers `SocialTokenExchange`, but then `vdp0` proceeds through `oauth/token` with `rg8.TokenExchange`. Do not conflate that path with the `un8` native-authorize path.
- A guessed patch path `dsh-go-russian/patches/0123-chatgpt-dpop-keystore.patch` returned GitHub 404; fetching a directory path via `fetch_file` returned UNKNOWN. No source was assumed from either failed lookup; continue with exact known patch paths/artifacts.


## 2026-12-20T19:28:00Z — Current continuation after Run #1602 and patch #0126

- Run #1602 is terminal SUCCESS (50672694514 / job156360159456 / source bf006fee...). Corrected workflow applied 125 patches and passed the negative Anonymous-exclusion gate. Kotlin compile, DPoP JVM tests, Node22/24 OAuth/SIWC, subscription API/UI diagnostic, localization, same-session model switching, provider capability, ARM64 runtime build, upgrade contract and offline host smoke passed. Runtime-only; APK packaging steps skipped; no live OpenAI/Anthropic requests or device installation.
- Run #28 official APK artifact 17384379181 SHA-256 89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527 verified: ZIP integrity OK, 106/106 source-index hashes match, 78 targets, 227 redacted files, 6/6 redaction self-tests, zero secret-scan hits, callgraph 306,823 nodes / 1,075,859 edges / 6,414 target edges.
- Patch0126 adds DEVICE_KEY_PROOF=8: strict canonical base64url 32-byte challenge decode, same per-account AndroidKeyStore P-256 signer, raw 64-byte JOSE signature encoded base64url, JWK+signature response. Node API is dpop.signDeviceChallenge. Patch blob SHA 75376d0ce54f244728c8a26eb6d1cff7dc3f6477; commit chain ends at 4f7c8680a5da7aac4a2ff2c61eb604261ac9c99f.
- Run #1606 50674813706 / job156366811018 has applied all 126 patches and passed SIWC guard and localization; Kotlin compile step18 is IN_PROGRESS; DPoP and Node22/24 tests pending. Do not claim patch0126 fully validated until this run completes.
- Run #29 official APK analysis 50673756148 / job156363491176 is still at 21-class targeted decompilation step7. Await artifact; do not repeat earlier class work.
- Next: poll #1606 through terminal; inspect Run29 artifact and close ey/osb0/n10 request/interceptor/client-registration gap; then target missing axk0 serializer (ywk0/zwk0) if not present. Only after exact DTO mapping, wire the provider. No live OpenAI request or physical-device action without explicit authorization.


## 2026-12-20T20:32:21.668Z — Run #1602 terminal evidence; patch #0126 test/DTO gaps identified

### Run #1602 final result
- Corrected workflow run `50672694514`, job `156360159456`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`: terminal SUCCESS. Kotlin compile, DPoP keystore/proof tests, metadata, route-scope, Node22/24 OAuth/SIWC, subscription API contracts, browser-attempt, secret-prompt, provider diagnostics, localization, same-session model switching and provider capability checks passed. Runtime build completed: ARM64 `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, zero wrong-architecture objects, zero warnings; upgrade-path contract and host auth-bridge smoke passed. APK steps 43–50 were skipped by `[runtime-only]`; no APK packaged.
- Kotlin compile log contained transient Maven Aliyun HTTP 502 failures on earlier attempts; retry logic recovered and the final compile step passed. This was not a runtime-build failure.
- Full subscription UI diagnostic step27 reported 36 passed / 6 failed. The six failures are the official OpenAI UI cases: local Android OpenAI row/shared sheet; three previous-registration actions (cancel/original account/other account); official catalog/no pi-ai overrides; disabled-plan/revocation state. The step is `continue-on-error`, so the overall run can succeed despite these failures.
- Likely test-fixture cause (not yet verified): `providerOverrides` pins a fake local `activeConnectionProvider` but does not pin `activeHostProvider`; `ActiveHostController` asynchronously restores the saved host from SharedPreferences. If a remote host is restored, `readListConnection` rejects the fake local connection and `officialChatGptStatusProvider` hides the OpenAI row. A targeted patch should pin `activeHostProvider` to `HostRef.local` using existing `FixedActiveHost`, then rerun the suite. Do not mark this as root cause until the rerun proves it.

### Patch #0126 — Device-key bridge and verification gap
- Patch `0126-chatgpt-device-key-challenge-proof-bridge.patch` adds bridge operation 8 (`DEVICE_KEY_PROOF`), strict canonical 43-character Base64URL/32-byte challenge validation, JWK and 64-byte JOSE signature encoding, Node-side account/challenge validation, and Node bridge tests. Run #1606 applied all 126 patches; Kotlin compilation and step19 passed; Node22/24 suites passed.
- Important coverage gap: workflow step19 currently runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; it does NOT run the new `ChatGptDeviceKeyProofTest`. Add that class to step19 before claiming its Kotlin unit tests passed.
- The bridge method returns JWK + signature only. Official `axk0` is serializable and contains three fields: `g150` JWK, `daz` challenge metadata, and signature. `axk0.Companion` references missing serializer classes `zwk0/ywk0`. The Node provider must validate the full `eaz` DEVICE_KEY challenge object and combine the unchanged `daz` metadata with the bridge's JWK/signature; exact JSON keys/order are still unknown until `zwk0/ywk0` are decompiled. Add `ywk0` and `zwk0` to a later non-overlapping Run #30 if Run #29 does not cover them.

### Current parallel runs
- Run #1606 `50674813706`, job `156366811018`, source patch #0126: 126 patches applied; Kotlin compile, DPoP tests, metadata, route scope, Node22/24, API and provider regressions passed. ARM64 runtime step38 passed; step39 Android/runtime upgrade contract is IN_PROGRESS; host smoke and runtime-only APK-skip confirmation remain pending.
- Official APK Run #29 `50673756148`, job `156363491176`: 21-class target decompilation step7 remains IN_PROGRESS; no artifact yet.
- Planned next patch #0127 after Run #1606 terminates: pin provider test active host to local via `FixedActiveHost`, and add `ChatGptDeviceKeyProofTest` to workflow step19. Keep the UI suite diagnostic until a clean rerun confirms all tests pass.


## 2026-12-20T20:33:43.899Z — Run #1606 terminal SUCCESS; patch0126 coverage clarified

- Run #1606 `50674813706`, job `156366811018`, source includes patch0126 and 126 active patches: terminal SUCCESS. Step18 Kotlin compile passed; step19 DPoP keystore/proof tests passed; Node22/24, metadata, route-scope, API/provider regressions passed. ARM64 runtime completed at `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f`, 835 ELF objects, 0 wrong-arch, 0 warnings; runtime upgrade-path contract and host auth-bridge smoke passed. APK steps skipped by `[runtime-only]`.
- Important precision: the test source list contains `ChatGptDeviceKeyProofTest.kt`, but workflow step19 command runs only `ChatGptDpopKeyStoreTest` and `ChatGptDpopProofTest`; the new Kotlin device-key test class was NOT executed. Step18 compiles main Kotlin source; Node22/24 bridge tests exercise the Node operation. Add `ChatGptDeviceKeyProofTest` explicitly to step19 in next workflow update.
- Step27 full subscription UI diagnostic again reports 36 passed / 6 failed, same official OpenAI UI cases listed above. The step remains non-blocking; test fixture active-host hypothesis is still unproven.
- Host auth-bridge smoke logs `[dsh-app auth] OpenAI channel initialization failed` but the host smoke tests themselves report zero failures. This is expected with no ChatGPT consumer provider module yet; it is not evidence of a working ChatGPT login/generation path.
- Official APK Run #29 `50673756148` / job `156363491176`: target decompilation and callgraph passed; redaction/validation step9 is IN_PROGRESS. No final artifact yet.


## Current continuation checkpoint — 2026-12-21 (supersedes older parallel-run/UI status below)

### Official APK evidence
- Runs #23, #29 and #30 are terminal and independently verified. Run #30 `50783685320` / job `156716223050` / source `9e16989ab2c0265b7984792e87942ac788022196`; artifact `17430828988`, 8,390,610 bytes, SHA-256 `4009f65ed76610178ca43f8da5f592b28fcd53a43a6013eeadf475910095071d`. Original APK SHA-256 matched; 11 DEX; 43 source hashes matched 43/43; callgraph exit0; redaction self-test 6/6; 101 text files redacted; independent conservative scan found zero JWT/Bearer/token-assignment pattern hits.
- Run #30 adds: DEVICE_KEY response fields `publicKey`, `challenge`, `deviceSignature`; DPoP header `typ/alg/jwk` and claims `htm/htu/iat/jti/ath`; credits fields `unlimited/balance`; SSE handoff markers `resume_sse_endpoint` and `subscribe_ws_topic`. It also confirms that generic Ktor HttpClient/request-builder classes are not the concrete OpenAI executor.
- Remaining exact targets: `baz/caz/z9z`, `xme1/yme1`, `zoe1`, `gne1/hne1`, and conversation request/event classes `j5n0`, `kvu`, `pdd0`, `b0x0`, `mwu`, `jwu`, `ciu`. Official APK Run #31 `50787922911` / job `156730572385` is active at targeted decompilation; do not start an overlapping audit.

### DSH CI and exact test scope
- DSH CI #1607 `50783763673` / job `156716500521` / source `7d4df643e57813098091fecfcbd5a2ca7c5379dd` completed SUCCESS. All 126 patches applied; Kotlin compile, DPoP keystore/proof JVM tests including `ChatGptDeviceKeyProofTest`, Node22/24 regressions, API contract, ARM64 runtime build and runtime upgrade contract passed. APK/release steps skipped; no APK artifact, signing, install or device operation.
- The 48 passing Node tests are the existing OpenAI subscription/SIWC Responses-adapter suite; it is the legacy `openai-siwc` route and is not the selected Free-account solution. It does not validate the Android consumer endpoint or a separate consumer adapter.
- Host smoke used a seeded fake grant and exercised `openai-codex` and Anthropic only. The log `OpenAI channel initialization failed` comes from the legacy SIWC initializer in `auth/index.mjs` (`openSiwcStore` → `createSiwcOAuth` → `registerSiwcProvider`), not from a ChatGPT consumer adapter. No live consumer login, grant or inference was performed.
- Patch 0125's native AndroidKeyStore consumer grant/DPoP bridge and patch 0126's DEVICE_KEY proof primitive compile and their selected tests pass, but the bridge is activated only when `chatgpt-consumer/provider.mjs` exists. That file is still absent. The finished consumer adapter does not exist yet.

### Correction to the six UI diagnostic failures
The 36/42 subscription UI diagnostic result is not six regressions in the active ChatGPT consumer UI. The six failing tests in `app/test/providers/subscriptions_test.dart` use `_officialProfile.route = 'openai-siwc'` and an `_officialCatalog` containing the same legacy route. They cover the SIWC sign-in sheet, previous-registration dialog, catalog/override behavior and disabled-plan/revocation state. This route is inactive under the current owner-approved decision. This supersedes the older unverified hypothesis that the failures were caused by an asynchronously restored active host; do not implement an active-host pin as a presumed fix for these legacy SIWC tests. The active consumer UI still has no end-to-end implementation test.

### Immediate next work
1. Finish and independently verify Run #31; map the nested DEVICE_KEY challenge, rate-limit and credits serializers and conversation request/event callsites.
2. Update the gap matrix from source evidence, separating known field shapes from unknown server acceptance, Free quota semantics, challenge completion and WebSocket/cancel behavior.
3. Implement `chatgpt-consumer/provider.mjs` as a separate direct `LlmAdapter` plus provider-scoped auth flow using the native secure store bridge; do not reuse SIWC/Codex credentials or routes. Begin with injected fetch/store mocks and contract tests.
4. Keep real login, live OpenAI requests, device operations, APK package/signing/install and account/settings changes gated. Do not claim completion until real Free entitlement, model list, prompt, streaming, cancellation, continuity, refresh/logout and quota attribution are separately proven.


## 2026-12-21 — consumer transport foundation (mock-only)

- Added `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/transport.mjs` with the verified Android model catalog route, account headers, conditional DPoP proof, conversation `current_node` lookup, and a fail-closed requirements/challenge gate. No login, generation or live request is performed by this module.
- Added `sse.mjs` as a bounded SSE frame reader with chunk handling and AbortSignal support. It does not decode message deltas or claim WebSocket/remote-cancel support.
- Added mock-only transport/SSE tests and expanded the consumer Node workflow. Run `50812546174` / job `156814078074`, source `f72f4d94b3ec500029804f4d9622b68718560201`, terminal SUCCESS: 23/23 tests passed, 0 failed.
- Full scope and test history: `docs/session-log/2026-12-21-chatgpt-consumer-transport-foundation.md`.
- These are qwen research-branch modules only. `provider.mjs`, first-party login/refresh, generation request construction, Conduit/Sentinel header pipeline, message-event decoding and production auth lifecycle remain unimplemented. No live OpenAI request, APK, device or account operation.


## 2026-12-21 correction — verified consumer usage transport / patch 0127

- The first transport draft's `/backend-api/models`, `/backend-api/sentinel/chat-requirements`, generic `ChatGPT-Account-Id` header and conversation lookup were unverified and have been removed. Do not rely on the earlier draft/report text describing them.
- Current transport exposes only the source-confirmed Android consumer usage route `GET https://android.chat.openai.com/backend-api/wham/usage` with `OAI-App-Brand: chatgpt`; it returns raw DTO data and does not infer Free limits or reset semantics. The confirmed nested window serializer is insufficient to map full `soe1` entitlement semantics.
- SSE framing remains bounded and tested but is not a message-delta decoder or WebSocket implementation.
- Consumer mock CI Run #11 `50813438464`, job `156817202570`: SUCCESS, 17 passed, 0 failed.
- Ordered patch 0127 adds the confirmed usage transport/test; the apply workflow now expects 127 patches. Main workflow Run #1609 `50813581450` was started with `[runtime-only]` for patch/runtime validation, without APK packaging/install intent.
- Still no `provider.mjs`, first-party auth coordinator, proven token exchange/refresh sequence, complete conversation body/Conduit/Sentinel pipeline, delta decoder or remote cancellation. No live OpenAI requests or device/account changes.
- Full corrected checkpoint: `docs/session-log/2026-12-21-chatgpt-consumer-transport-foundation.md`.


## 2026-12-21 — per-account encrypted consumer vault (patch 0128)

- The original patch 0125 had one encrypted grant file and one AES-GCM key, which would let one account overwrite another. Patch 0128 corrects this before provider activation: each stable account ID maps to a SHA-256-derived opaque filename and its own AndroidKeyStore AES-GCM key alias; the account ID is also AES-GCM AAD and is checked against the decrypted grant.
- Native LOAD and CLEAR now require an account selector; SAVE derives and validates accountId from the complete grant. The JS store API is `load(accountId)`, `save(grant)`, `clear(accountId)`. Lost SAVE acknowledgement still performs one account-scoped read-back and never replays the rotating-token write.
- Mock CI Run #13 `50814024713`, job `156819224743`: SUCCESS, 18 passed, 0 failed, including two-account coexistence/isolation and account-scoped clear.
- Ordered patch 0128 updates the Kotlin native bridge, JS client and store tests. The earlier attempt Run #1612 `50814302030` failed at patch application because the diff was generated against the pre-DEVICE_KEY (0125) files rather than the post-0126 state. That patch was regenerated against the exact post-0126 source; Run #1613 is the required strict-apply/Kotlin/runtime verification.
- No provider/login/live API/phone/APK work is claimed. Native vault remains dormant until the separate consumer provider is implemented.


## 2026-12-21 — strict usage-window decoder (patch 0129)

- Added `usage.mjs` to decode only the APK-confirmed `rateLimit` / `codeReviewRateLimit` window structures: nullable `primaryWindow`/`secondaryWindow`, nullable finite `usedPercent`, required integer `limitWindowSeconds` and `resetAfterSeconds`.
- It deliberately does not infer a Free plan, remaining messages, which window gates requests, or reset policy. The raw `/backend-api/wham/usage` DTO remains available unchanged from transport.
- Consumer mock CI Run #15 `50816234659`, job `156826829098`: SUCCESS, 22 passed, 0 failed. This includes secure-store/account isolation, confirmed usage endpoint, strict window decoder and bounded SSE framing.
- Patch 0129 adds `usage.mjs` and its test to the ordered patch series; count is now 129. Main runtime-only workflow Run #1618 `50816342940` is validating the 129-patch application and native/runtime checks. APK packaging/install remains skipped.


## 2026-12-21 correction — public Valdi route contract restored

- The public Valdi bundle audit (docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md; later consolidated in design checkpoint section 26) confirms GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, GET `/backend-api/conversation/{id}`, POST `/backend-api/sentinel/chat-requirements`, POST `/backend-api/f/conversation`, and GET `/backend-api/wham/usage` on `https://android.chat.openai.com`.
- The earlier transport-only-usage revision was over-restrictive and has been superseded. Current transport restores model discovery, current-node lookup and requirements-token retrieval. It sends `Authorization: Bearer` and `ChatGPT-Account-Id`; usage also sends `OAI-App-Brand: chatgpt`.
- Requirements flow is safe/fail-closed: return the sentinel token only when no `turnstile`, `proofofwork`, or `so` challenge is present; if a challenge or `cf-mitigated: challenge` appears, surface an explicit blocker. No challenge is solved, spoofed or bypassed. The internal-only `DeviceIntegrityService` for `com.openai.chatgpt.internal` is not copied.
- DPoP proof generation remains separate from consumer API transport until per-endpoint attachment and `ath` policy are source-confirmed. DSH sends truthful package/User-Agent identity only.
- The updated transport and tests are included in patch 0127; main runtime-only Run #1620 `50817829600` validates the refreshed 129-patch chain. The dedicated consumer mock suite for this exact revision is running separately.
- Generation body, Conduit/Sentinel header provenance, full SSE delta decoder, resume handoff and remote cancellation still require implementation/verification; no live ChatGPT request or APK/device operation is claimed.


## 2026-12-21 latest transport checkpoint — public Valdi routes restored

- Current `transport.mjs` now covers the Valdi-confirmed Android API surface needed for the first adapter slice: model catalog GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, existing-conversation GET `/backend-api/conversation/{id}` returning `current_node`, requirements POST `/backend-api/sentinel/chat-requirements`, and usage GET `/backend-api/wham/usage`.
- Requests use Bearer plus `ChatGPT-Account-Id`; usage adds `OAI-App-Brand: chatgpt`. The model response validates unique slugs and the default slug. The requirements response returns a token only when no `turnstile`, `proofofwork`, or `so` challenge is present; Cloudflare challenge headers also fail closed. No integrity challenge is solved, no OpenAI identity is spoofed, and the internal-only `DeviceIntegrityService` is not copied.
- Current transport tests CI Run #17 `50817731015`, job `156831999049`: SUCCESS, 28 passed, 0 failed. It covers model catalog, conversation parent lookup, requirements gate, usage DTO, error handling, store/account isolation and SSE framing.
- The 129-patch runtime-only Run #1616 `50815999971` has passed ordered patch application, Android Kotlin compilation and DPoP keystore/proof JVM tests; later regression/runtime steps are still running. Run #1618 `50816342940` and refreshed Run #1620 `50817829600` are also validating the latest 129-patch series. No APK packaging or device install.
- Public consumer conversation generation body, Conduit/Sentinel header provenance, full SSE delta decoding/resume and remote cancellation remain to implement. First-party auth/token exchange still needs exact DTOs and identity acceptance; no live ChatGPT login or inference is claimed.


## 2026-12-21 — text conversation request and SSE resume implementation

- Added `conversation.mjs`: the public Valdi text-only request body (`action=next`, primary-assistant mode, `history_and_training_disabled=false`, user message envelope, parent message ID, model slug, stream flag and timezone offset) plus a bounded delta-event decoder.
- `transport.streamConversation()` now resolves the selected model against the active account catalog, obtains the public requirements token, sends `POST /backend-api/f/conversation`, and emits text deltas plus conversation-state updates. It filters tool/visually-hidden/reasoning-only messages; attachments remain explicitly unsupported.
- The decoder handles delta-encoding metadata, message JSON-patch operations, terminal events, `resume_conversation_token`, and `stream_handoff`. Resume uses `/backend-api/f/conversation/resume`, `{conversation_id, model, offset, stream:true}` and the `x-conduit-token` header, with a maximum of three handoffs. Early SSE exit now cancels the local reader; this is not a claim of remote server cancellation.
- The requirements-token header is `OpenAI-Sentinel-Chat-Requirements-Token`; `x-conduit-token` is used only for the confirmed resume handoff. The internal-only Play Integrity provider and `X-Sentinel-Payload` generation remain excluded; challenge responses fail closed.
- Consumer mock CI Run #25 `50820196685`, job `156840452338`: SUCCESS, 37 passed, 0 failed. It covers the store, model catalog, conversation lookup, requirements gate, usage windows, text generation body, delta decoding, SSE framing and resume handoff.
- Patch 0130 adds the conversation body/decoder tests; patch 0127 carries the final direct transport and SSE implementation. Main runtime-only Run #1627 `50820583758` is validating the final 130-patch chain, Kotlin compilation, native tests and ARM64 runtime. No APK packaging/install or live OpenAI request.
- Remaining: first-party login/token exchange/refresh, approved app/device integrity enrollment, attachments, reasoning/tool/DIL event handling, complete cancellation semantics and real account/server acceptance.


## 2026-12-21 — Run #38 serializer audit closed; onboarding repository audit running

- Run #38 (`telefon-kanal`, `50815672049`) succeeded; artifact `17445772105`, SHA-256 `61aa2d0e16fdf0b835ab97d2d01d4f5ab3696e0450ee247d06f6a21b7c680f60`. Base APK hash matched; all 11 DEX files and call graph validated; 31 targets, 14 fallback decompilations.
- It reconfirmed DEVICE_KEY wrapper `eaz` and proof subtype `axk0` (JWK + challenge + device signature), and that `fg8`'s AuthStepData serializer cannot deserialize. DPoP header/claims DTOs are `oby0` (`typ`,`alg`,`jwk`) and `rby0` (`htm`,`htu`,`iat`,`jti`, optional `ath`).
- Usage root `qoe1` includes rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell and premium state fields. `zme1` confirms window fields; `lle1` credits `unlimited`/`balance`; `bne1` is upsell UI metadata. `ine1` exposes only `scope`, semantics unknown.
- Model picker `y3u` is UI/analytics and `d2o0` internal ModelsRepository; neither replaces the public Valdi `/backend-api/models` evidence. No new OAuth authorize/OTP/token-exchange sequence was established.
- Full report: `docs/session-log/2026-12-21-chatgpt-apk-run38-targeted-results.md`. Run #40 (`50821633606`) is targeting the actual onboarding repository `com.openai.feature.onboarding.impl.next.repository.a` and AuthStep state/data classes after Run #38's call graph identified those exact dependencies.


## 2026-12-21 — usage DTO decoder extended; mock CI Run #27 PASS

- `parseChatGptConsumerUsage()` now decodes the confirmed `credits.unlimited` boolean and optional string `credits.balance`, while preserving `additionalRateLimits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown` and `showUnifiedUsageInSettings` as source values. It still makes no Free-plan or remaining-message inference.
- Consumer mock CI Run #27 `50823635775`, job `156852384255`: **39 passed, 0 failed**.
- Patch 0129 has been refreshed to include the expanded credits/metadata decoder. The ordered patch count remains 130; the next runtime-only pass will validate this exact patch content.


## 2026-12-21 — direct LlmAdapter core added; CI Run #33 PASS

- Added `adapter-core.mjs`, a host-injected `LlmAdapter` implementation core. It reads the active account's grant from the Android-backed store, exposes text-only model metadata, and maps transport events to `block-start`, `text-delta`, `block-end` and `finish` chunks.
- Conversation continuity is durable: `finish.replayState.response` stores ChatGPT `conversationId`, `parentMessageId`, system-prompt hash and model; the next DSH turn recovers this from the prior assistant message's `source.replayState`. It refuses cross-provider transcripts, changed system prompts, tools, images/attachments and unsupported generation options rather than silently dropping them.
- The observed ChatGPT conversation endpoint has no native system-role slot in the public Valdi request builder; the adapter includes the leading DSH system prompt as an explicit text prefix on the first user turn and verifies it has not changed on later turns.
- `attributionHeaders()` is injected into the transport and invoked for every HTTP request, including resume requests. Mock CI Run #33 `50825448362`, job `156858701902`: **50 passed, 0 failed**.
- Patch 0131 adds the adapter core and its tests; the ordered chain now has 131 patches. Runtime-only Run #1632 `50825707620` is validating patch application and Android/Kotlin/runtime integration. No `provider.mjs` registration, first-party login, token exchange or live account request is claimed yet.


## Superseding checkpoint — 2026-12-21T15:27Z — Run #44 inspected, Run #45 queued

This checkpoint supersedes the older Run #40 / Run #31 status text above where it conflicts. Canonical route and product decisions remain those in `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` and `docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md`.

- Current qwen branch: `dsh-go-russian-integration`. The latest append-only technical record is `providers/chatgpt/PROGRESS.md`; the matching session record is at the end of `DSH-SESSION-LEDGER.md`.
- Runtime-only Run #1634 `50828636493` passed on source SHA `7a1b89f863112ae05bc0289a0488e11a521e884e`; all 131 patches and runtime/Kotlin/DPoP/OAuth/UI/provider/ARM64/host-smoke gates passed. It is not APK packaging, Consumer login, token exchange or live inference.
- Consumer mock Runs #35 `50828557817`, #36 `50828618404`, #37 `50828626345` passed. Run #37 tests the Consumer adapter core/transport mocks only; it does not prove first-party authentication or server acceptance.
- APK Run #44 `telefon-kanal` `50831207509` is SUCCESS; artifact `17451007831`, digest `f7a006ca08f3623255c64abfc3bd49df249612cda1b4e36ee9d80b0fa4803775`, downloaded and independently verified. It confirms OTP serializers (`code`, `intent`, optional `usernameKind`), profile DTO serializer (`loginHint`, `providerConnection` plus optional fields), and serialized auth-step values. It also corrects the interpretation of `oy2`: it is the lookup-key/DPoP signing helper, not the transition response.
- Successful token-response/refresh schemas and the complete server-accepted transition graph remain unknown. `gcp0` is the `/api/first_party_authorize/next` client; the inspected parser path is an error DTO, not proof of a success token DTO. No Consumer auth coordinator/provider registration exists.
- APK Run #45 `telefon-kanal` `50833714186`, source `872bc93c7fad0edb221aa9f789d1ec29be8f854d`, was QUEUED at launch. It targets `tn8`, `ug8`, `mg8`, `eaz`, `daz`, `gaz`, `axk0`, `ro8`, `qo8`, `dng`, `xep0`, `hvm1` to close transition-state, DEVICE_KEY challenge/proof, HTTP response and network-executor gaps. Inspect its artifact before implementing auth.
- No live authorization/token exchange/inference, challenge bypass, device action, APK packaging/install, app identity substitution, or phone/account/settings change has occurred.

### Immediate next step

Poll APK Run #45 to terminal completion. Verify artifact digest, original APK hash, 11 DEX, source outputs, per-class exit/fallback status, callgraph and redaction. Then update the gap matrix and decide whether remaining auth/token DTO gaps are closed or concrete blockers. Do not start provider activation before that evidence gate.


## Superseding checkpoint — 2026-12-21T19:58+03:00 — APK Run #45 inspected

This checkpoint supersedes the Run #45 queued status and corrects the earlier tentative classification of `eaz` in the Run #44 checkpoint. The latest detailed technical record is `providers/chatgpt/PROGRESS.md`.

- Active qwen branch: `dsh-go-russian-integration`; repo `webmany1985-a11y/qwen`. GitHub access to this repository and branch has been revalidated.
- Runtime-only Run #1634 `50828636493` remains SUCCESS on its recorded source SHA; it validates the 131-patch runtime integration, not APK packaging, Consumer login, token exchange or live inference.
- Consumer mock Runs #35/#36/#37 remain SUCCESS; these are mock adapter/transport tests, not first-party auth/server acceptance.
- APK Run #44 `50831207509` remains SUCCESS; artifact `17451007831` digest verified. OTP serializers `pm50`/`oeu0` and profile serializer `kte1` are known; `oy2` is the lookup-key/DPoP signer, not a transition response.
- APK Run #45 `50833714186` is now SUCCESS and inspected. Artifact `17451214115` digest `04f445cec3c627ecb16d0f84c346c328e9a1946eb8d4ffd6d35fb89d65756f06` independently verified; original APK hash matches; all 11 DEX and call graph verified; all 12 target sources present, with four fallback decompilations succeeding.
- Correct response interpretation: `gcp0` parses the successful `ro8` envelope, including required polymorphic `ug8` next-step state and optional `qo8` JSON additional data. That JSON is decoded as `eaz`; it can carry a `DEVICE_KEY` challenge. `eaz` is not established as an error-body DTO. The result is packaged as `tn8(ug8, contextA, contextC, eaz?)`.
- DEVICE_KEY proof creation is now mapped: challenge validation in `eaz.a()`, proof signing through `oy2.c()`, and output `axk0(g150, daz, String)`. The 43-character Base64URL-like challenge constraint is observed. No challenge bypass or live server acceptance is claimed.
- `dng` and `xep0` are telemetry/validation-event helpers, not the HTTP executor. `mg8` carries optional validation/error structures. Concrete token/refresh response schemas, complete transition graph, and provider/auth coordinator remain unknown and unimplemented.

### Immediate next step

Inspect generated serializers for the DEVICE_KEY and next-step envelope classes, then trace `rcp0` and repository handling of `tn8` through the `token_exchange` and `token_response` steps. Do not register/activate `provider.mjs` until successful token and refresh schemas are evidenced and isolated coordinator tests pass. No live login, token exchange, inference, APK installation or device/account change has occurred.


## Superseding checkpoint — 2026-12-21T20:12+03:00 — APK Run #46 token-step types recovered

Run #46 in evidence repo webmany1985-a11y/telefon-kanal (50852584315) completed SUCCESS; artifact 17459204689 independently hash-verified against 0c66bbd58fb1ad3310f44bd9ab4bca3378c5483805a82bfd45cfd1867679860e. It directly maps the serialized first-party auth step discriminators: token_exchange -> nhc1, token_response -> xhc1; their constructor payload types are mhc1 and thc1 respectively, with shared mg8 validation data. Run #46 also recovered exact DEVICE_KEY challenge/proof serializer fields and exported the onboarding repository flow. Detailed evidence is appended to providers/chatgpt/PROGRESS.md.

This does NOT yet establish token payload wire fields, access/refresh token names, expiry/rotation, secure persistence or logout/revoke semantics. Run #47 (50855427550) is in progress targeting nhc1/xhc1/mhc1/thc1 and related classes. Do not implement/activate first-party auth or provider registration until these payload and refresh contracts are directly evidenced and isolated tests exist. No live login, challenge bypass, token exchange, device operation, APK installation or inference has occurred.


## Correction — 2026-12-21T20:18+03:00 — Run #47 failed before decompilation; Run #48 queued

Run #47 (telefon-kanal 50855427550) is a failed audit attempt, not a SUCCESSFUL evidence run: its target Bash step had a syntax error caused by speculative nested-class names, callgraph was skipped, and artifact 17460393140 is only 394 bytes. No conclusions may be drawn from it. The workflow was corrected in commit 8ec0a2b3a22876042efe1ba85086d61a2b12d118; Run #48 (50855725842) is QUEUED against only observed top-level class names. Keep the token DTO/refresh evidence gate open. See providers/chatgpt/PROGRESS.md for details.


## Correction — 2026-12-21 — Run #48 parse failure and Run #49 retry

Run #48 (50855725842) failed before decompilation because the `default_targets=(...)` Bash array declaration omitted its closing `)`. APK verification and JADX setup passed, but no target classes were decompiled; callgraph was skipped and artifact 17461152520 (394 bytes) is unusable. This supersedes the prior Run #48 in-progress checkpoint and the earlier mistaken diagnosis about escaped dollar signs. The workflow was corrected in `telefon-kanal` commit `98d60305097cc237d0a195d3e6441cf918a43f63`, with only observed top-level targets retained. Run #49 (`50866053478`) is queued. Token payload/refresh contracts remain unproven; do not implement or register the provider yet.


## Run #49 execution checkpoint — 2026-12-21

Run #49 (telefon-kanal 50866053478; commit 98d60305097cc237d0a195d3e6441cf918a43f63) is IN_PROGRESS. APK hash/11-DEX verification, package/signing metadata extraction, Java 17 and pinned JADX 1.5.7 verification passed. Targeted decompilation of ten observed top-level auth DTO/state/repository classes is running; callgraph, redaction and artifact verification remain pending. Run #48 was a pre-JADX Bash syntax failure and contributes no new evidence. Do not implement provider/auth coordinator until token payload and refresh lifecycle are directly established.


## Run #49 evidence checkpoint — 2026-12-21

Run #49 (telefon-kanal 50866053478; commit 98d60305097cc237d0a195d3e6441cf918a43f63) completed SUCCESS. Artifact 17465698730 (8,325,560 bytes) passed independent SHA-256 verification: 196598ce23034610b6c255af1fcfa386db98a680b400f7f07dad417c79d1d142; ZIP integrity passed. All ten targeted classes were decompiled (three via fallback); callgraph, redaction and upload passed.

The evidence confirms `token_exchange` -> `nhc1(mhc1)` and `token_response` -> `xhc1(thc1)`, both as polymorphic `ug8` steps with optional `mg8` metadata. The observed payload structure is one required String in `mhc1` and one required `whc1` object in `thc1`; serialized wire names and token semantics remain unverified. `gcp0` parses successful `ro8` envelopes into `tn8` with required next-step state and optional `eaz` additional data. This does not establish access/refresh token fields, expiry, rotation, secure storage, revoke/logout or live inference.

Run #50 (50867776553) is queued against evidence workflow commit f49da5fca0dda6568864d41877e15befc4fc57fa. Its targets include the missing payload class `whc1`, serializer companions/descriptors, response envelope types and `xep0`. Provider implementation/registration remains blocked pending exact serialized token and lifecycle contracts.


## 2026-12-21T18:40Z — Host registration seam audited; Consumer integration still blocked

Pinned upstream DSH source at `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` confirms the existing integration seam: auth plugin owner uses `ctx.inject(['llm'])`, imports host `LlmAdapter/LlmError`, registers via `llm.registerAdapter([providerId], adapter)`, and binds `dispose/invalidate` to owner lifecycle. Current Consumer `adapter-core.mjs` is only an injected factory and does not perform host registration or lifecycle cleanup. Its active grant path loads a record by account ID but has no proven expiry/refresh/rotation/revoke handling. Android store/key bridge operations are present, including account-scoped grant storage, DPoP and DEVICE_KEY proof; this is not credential lifecycle evidence.

APK evidence Run #50 (`50867776553`) remains IN_PROGRESS: targeted 23-class decompilation is step 7; steps 8–10 and artifact upload are pending. No duplicate run started. Main branch HEAD at this checkpoint: `7764f43d8cbb8de87f8d267dba3a1324f26e9792`. No source code was changed. Next gate remains exact serialized token response plus expiry/refresh rotation/revoke semantics from Run #50; then add auth coordinator tests and host registration wrapper. No live auth/device action/inference.

## 2026-12-21T18:41Z — Run #50 poll update

- Run #50 latest poll: step 7 (23-class targeted decompilation) completed successfully. Step 8 (DEX callgraph generation) is in progress; steps 9–10 and artifact upload are pending. No artifact is available yet. Do not start a duplicate run. When uploaded, independently verify archive SHA-256 and ZIP integrity before inspecting the whc1/token-response serializer evidence.

## Run #50 result — next evidence gate

Run #50 succeeded and its artifact was independently hash- and ZIP-verified. Token-exchange DTO serializer confirms outer fields type, payload, optional errors, with payload field code. Token-response DTO serializer confirms the same outer envelope and payload field tokenResponse. That object is whc1, with two required Strings and five optional values (String/Integer/String/String/Long). The critical whc1 serializer companion uhc1 was not targeted, so JSON wire names and credential meanings remain unknown. No access/refresh/expiry mapping is approved yet.

Next: targeted APK audit for uhc1, all constructors/consumers of whc1, and refresh/revoke request/response models. Then document exact token lifecycle. Only after that implement auth coordinator and host registration wrapper with tests. No live login, challenge action, device/account mutation or inference.

## 2026-12-21T21:xxZ — Run #51 queued

Run #50's `whc1.java` establishes `Companion = new vhc1()` and its constructor's required/optional field masks, but not serialized names. `uhc1` is the actual serializer class, as shown by its deserialize/serialize methods and descriptor reference. Expanded `telefon-kanal` audit targets to `uhc1` and `vhc1`; workflow commit `01db6b29756bee7b9ff816af1144ea8dd1a2bb2f`; Run #51 (`50872608642`) queued. Continue waiting for artifact and inspect serializer descriptor plus surrounding call sites. No implementation/live auth.

## Run #51 failure and Run #50 graph follow-up

Run #51 (`50872608642`) failed on attempts 1–3 without accessible job steps, logs or artifacts. Cause remains unknown; no more blind retries. Local Run #50 DOT graph independently confirms serializer decode chain: `uhc1.deserialize` -> `whc1` constructor; `rhc1` -> `thc1`; `phc1` -> `xhc1`; `ihc1` -> `nhc1`; `khc1` -> `mhc1`. It does not contain serializer descriptor names. `whc1` property types/order/optionality are known, but wire keys and meanings are not. Next evidence gate is the actual `uhc1` descriptor/serialize implementation and repository consumers, plus separate refresh/revoke DTO tracing. No implementation/live auth.

## Follow-up audit scope and protocol boundary

Workflow default in `telefon-kanal` narrowed to `uhc1`/`vhc1` only, commit `ff7b5a872201871f43ce4c5c3207e27b87209837`; prior targets remain available via manual input. No run is currently associated with this commit; connector has no dispatch action. Run #50 onboarding source shows `tn8` next-step/context/eaz feed onboarding state/UI; a separate authorize 403 challenge detector maps to `AuthorizeChallengeException`. This is not token lifecycle evidence. Continue obtaining serializer descriptor and actual credential lifecycle call sites before implementation.

## Run #50 onboarding-state-machine evidence

`gcp0.a` calls `/api/first_party_authorize/next`, decodes `ro8` required polymorphic `ug8` plus optional JSON wrapper `qo8`, optionally maps its JSON to `eaz`, and returns `tn8` with next state and two String context values. The onboarding repository updates UI state and routes the next state. Polymorphic dispatch maps `token_exchange` to `nhc1` and `token_response` to `xhc1`; however, no direct credential persistence/refresh consumer was established. Include `cmp0` next-state router in next static targets; continue to avoid guessing token semantics.


## 2026-12-21T18:55Z — Evidence gate reaffirmed after Runs #52/#53

Current qwen branch HEAD verified as 1f0b1c5862adcfea85d83631dcb233e58a51b632. Consumer foundation is present, but no provider.mjs or auth coordinator exists.

Runs #52 (50873488035) and #53 (50873696019) of the read-only APK audit both failed without job steps, logs URLs or artifacts. Root cause is unknown; do not blame the targets or make more blind retries. The workflow's current default target set is uhc1, vhc1, cmp0.

Run #50 callgraph scan confirms cmp0.c references onboarding step-handler constructors, while xhc1 and whc1 have only DTO constructor/equality/hash references in the available graph. No actual consumer of token-response fields, serializer wire names, token storage, refresh rotation or revoke path is proven. Keep the implementation blocked until those contracts are recovered from source/evidence. Do not invent token field mappings or build an incomplete provider.


## 2026-12-21T19:05Z — Reprioritized APK evidence target: actual credential repository found

Run #50 DEX callgraph now exposes the first-party auth repository (`com.openai.feature.auth.impl.a`) and workspace exchanger (`com.openai.feature.auth.impl.b`). The auth repository's methods `w`, `x`, and `l` connect to `TokenRefreshInBackgroundException` and `InvalidRefreshTokenException`; methods `F`/`E` connect to `AuthError.SaveCredentialsFailed` and `dyv.b(...)`; method `z` connects to `CredentialPersistenceException` and `WorkspaceSelectionFailure`. The workspace exchanger method `b.b(ob8,zp,e5k1,Continuation)` can raise `WorkspaceTokenAccountMismatchException`.

These graph edges establish a concrete refresh/persistence/exchange investigation path, but not the wire schema or token semantics. Next decompile the auth repository, workspace exchanger, credential model `ob8`, storage/repository `dyv`, key helper `kh8`, and supporting DTOs. Read method bodies before mapping access/refresh/expiry fields or implementing rotation.

The evidence workflow defaults were updated in `telefon-kanal` commit `81325966063431141e165e63c81810f54ff031c8`. Wait for a real run/artifact; do not assume dispatch or success. No provider implementation/live auth/inference until token lifecycle is proven.


## 2026-12-21T19:08Z — Run #54 failure recorded; auth refresh/persistence paths confirmed in callgraph

Run #54 (`50875755402`) failed before job steps/logs/artifacts were exposed; its logs endpoint returns BlobNotFound. Root cause is unknown; do not blame targets or shell syntax.

Run #50 graph confirms: `a.w` in `com.openai.feature.auth.impl.a` reaches `TokenRefreshInBackgroundException`; `a.x` and `a.l` reach `InvalidRefreshTokenException`; `a.F`/`a.E` reach `SaveCredentialsFailed` and `dyv.b`; `a.z` reaches `CredentialPersistenceException` and `WorkspaceSelectionFailure`; `com.openai.feature.auth.impl.b.b` can raise `WorkspaceTokenAccountMismatchException`. This gives a concrete first-party refresh, credential persistence and workspace-token exchange trail. Exact fields/endpoints/rotation/storage ordering remain unknown until source is decompiled. Current evidence workflow targets these auth/storage classes but produced no artifact. No provider code or live auth.


## 2026-12-21T19:12Z — Isolated Actions runner uncertainty without changing the project workflow permanently

- Added a temporary push trigger to the existing qwen `runner-smoke.yml` solely to check whether this repository would start a minimal ubuntu-latest job, then checked the commit's workflow-run list. No run was created for that commit. Restored the workflow to its original `workflow_dispatch`-only configuration in commit `a6fde1d257a764026067cdfee16dfa806fea6a53`; no persistent runner-smoke behavior change remains.
- This does not prove GitHub Actions are disabled or that billing/limits are the cause. It only confirms the connector observed no push-triggered smoke run for that commit. Combined with Run #52–#54's missing job steps/log blobs in telefon-kanal, the Actions execution gap remains unexplained. Do not attribute it to user limits without account-side evidence.


## 2026-12-21T19:20Z — Credential persistence graph narrowed to kh8

A deeper scan of the Run #50 DOT graph changes the storage investigation target. kh8 is the concrete credential-store coordinator; dyv delegates to it.

kh8.h(String) reads one ob8 record via yt91.b(). kh8.n(String) reads a collection/filter through bg8.d() and di8.o(...). kh8.j(ob8,Set,String,callback) is the save/update route: it invokes ci8.h(...), checks old/new/account consistency through kh8.e(...), and can produce AuthError.SaveCredentialsFailed. kh8.l(ob8,ob8) is a credential validation/comparison path. kh8.m(String,Function2) wraps a serialized/locked read-and-callback operation. dyv.b(...) delegates to kh8.j(...); dyv.a(yxv) returns the ob8 record.

ob8 is the first-party credential model. Its constructor/update factory carries mixed String, time-wrapper, Set and Integer members; ob8.b(wgf0,long,String) is a validity predicate used by auth paths. No member has been mapped to access token, refresh token, expiry or account ID: the graph alone does not establish that.

The auth repository routes a.i(yxv) to credential lookup, a.F/a.E to credential save, a.w to background refresh handling, a.x/a.l to invalid-refresh-token paths, and a.o/b.b to workspace exchange. a.G(ob8) constructs zp, which is passed to the workspace exchanger. The workspace mismatch exception is explicit evidence of account consistency checking.

Next required evidence: decompile kh8, ci8, di8, bg8, yt91, ob8, dyv, wgf0, zp and relevant serializers; identify actual token fields, refresh endpoint/request/response, rotation ordering, and logout/revoke path. Keep implementation blocked until those contracts are established. No live auth/inference/provider code.


## 2026-12-21T19:24Z — Local credential persistence backend established

The Run #50 callgraph traces the local store to bg8: it receives Android Context, obtains SharedPreferences through bg8.g(), and exposes the stored Map through bg8.d(). di8.i(bg8,String) decodes an entry into yt91; yt91.b() reconstructs the ob8 credential model. di8.j(String,Map) constructs yt91 from map data. ci8 is the repository layer that reads/writes these records; ci8.J/v reach bg8/di8 update operations and SaveCredentialsFailed, while ci8.H/s reconstruct records. ci8.v also invokes nh8 validation. The com.openai.auth.b.b(ob8) -> pb8 conversion is a separate projection and is not established as the persisted credential format.

Known: SharedPreferences-backed local persistence and a Map -> yt91 -> ob8 decoding chain. Unknown: exact serialized field names, whether sensitive values are encrypted before preference storage, token refresh payload/rotation, and revoke/logout lifecycle. A graph edge to gax.f(String):KeyPair alone is not enough to claim encryption. Keep provider implementation blocked pending method-body and serializer evidence.


## 2026-12-21T19:32Z — Refined storage security investigation

Correction: ob8's full data constructor contains 15 members; persisted yt91 contains 20. yt91.b() converts yt91 to ob8, while di8.j(String,Map) and di8.i(bg8,String) build yt91 from stored representations. Field meanings and wire names remain unknown.

bg8 is the SharedPreferences wrapper, but don't describe the stored values as plaintext: Run #50 graph shows a separate cipher helper path, i8k0.c() -> gax.b(String,byte[]) -> Cipher and i8k0.e(Cipher) -> p1a1.t(byte[]) -> String; i8k0.d() -> gax.c(String) -> Cipher. ci8.J(...) also calls gax.f(account-key) for KeyPair. However, KeyPair operations may serve DEVICE_KEY signing, and the graph does not yet prove the Cipher output is the credential Map value. Follow i8k0's coroutine callers and the exact dataflow before stating whether credentials are encrypted at rest.

The next decisive audit is i8k0/c8k0/d8k0/e8k0 and serializer companions for yt91/ob8/rt91. No access/refresh token field mapping, refresh payload, rotation order or revoke path is established. Keep provider implementation gated.


## 2026-12-21T21:xxZ — Followed the i8k0 Cipher callsites; credential-encryption link remains unproven

Re-opened the local Run #50 callgraph and enumerated incoming/outgoing edges for i8k0, cbk0, ybk0 and coroutine wrappers. This narrows the crypto question but does not close it:

- i8k0.c(Continuation) is reached by coroutine wrappers d8k0 and k490; it calls gax.b(String, byte[]) -> Cipher and then returns through i8k0.a(...).
- i8k0.e(Cipher, Continuation) is reached by e8k0 and ubk0 coroutine wrappers; it calls p1a1.t(byte[]) -> String and then returns through i8k0.a(...).
- i8k0.d() -> gax.c(String) -> Cipher is called by ybk0.Q(). i8k0.f(Cipher, Continuation) is another Cipher/byte-array path. The constructor dependency is i8k0(g73,j8k0,gbk0,c30).
- The i8k0 methods are also invoked from cbk0.t(String,Continuation) and cbk0.w(lbk0,boolean,Continuation), while ybk0 is constructed with i8k0 and cbk0. This identifies a distinct application/service call chain, but obfuscated class/method names and graph edges alone do not establish that its input/output is the credential Map entry.
- The wider graph separately shows ci8.J(...) -> gax.f(account-key) -> KeyPair and py2/oy2 DEVICE_KEY signing. That path may be signing-key management; it must not be conflated with i8k0 Cipher use.
- Correct conclusion: the APK contains Cipher-based byte/string operations and account-key/DEVICE_KEY operations, while credential persistence is SharedPreferences-backed through bg8/di8/yt91/ob8. No direct dataflow edge yet joins the i8k0 Cipher result to bg8 SharedPreferences writes or yt91 serialization. Therefore at-rest encryption of the ChatGPT credentials remains UNKNOWN; neither plaintext nor encrypted should be claimed.

The latest remote state was rechecked before this note: qwen branch `dsh-go-russian-integration` HEAD remains `0d82f0b0fa073335bb52fe281c42ba034c884675`; telefon-kanal main remains `81325966063431141e165e63c81810f54ff031c8`. Run #54 remains failed with no job steps/logs/artifact; its cause is unknown. No blind retry was started and no workflow was changed.

Next decisive work: inspect the actual serializer implementations for yt91/ob8/rt91 and the concrete i8k0 caller coroutine bodies (d8k0/e8k0/ubk0 plus cbk0.t/w and ybk0.Q); trace values across the call boundary into SharedPreferences. In parallel, recover the auth repository and refresh method bodies without repeating the failed Actions run blindly. No provider implementation, live login, device operation or inference.


## 2026-12-21 — Corrected attribution of the i8k0 Cipher path

A deeper incoming/outgoing callgraph check materially changes the previous interpretation. The i8k0 Cipher chain is associated with ChatGPT Locked Chats, not demonstrated credential storage:

- `ybk0.Q()` calls `i8k0.d() -> gax.c() -> javax.crypto.Cipher`, then constructs `p8k0(Cipher, boolean)` and emits/updates `protobuf_analytics_events.v1.ChatgptLockedChatsAction`.
- `ybk0` is constructed with both `cbk0` and `i8k0`; `cbk0.t/w` are in the same feature call graph and emit locked-chat analytics. The coroutine wrappers `d8k0/e8k0/f8k0/ubk0` invoke the corresponding Cipher methods.
- This is strong evidence that the observed Cipher operations belong to the Locked Chats feature. They must not be used as evidence that credential values in SharedPreferences are encrypted.
- The actual credential persistence graph remains `SharedPreferences -> bg8 -> Map -> di8 -> yt91 -> ob8`, with `kh8` coordinating updates and `dyv` delegating. The encryption status of those credential records remains unestablished; inspect the serializer and storage implementation directly instead of inferring a relationship from unrelated crypto code.

This corrects the prior note that treated i8k0 as a possible credential-encryption path. No provider/auth implementation or APK build was performed. The qwen branch HEAD at time of this correction was `eab904aabcf165eed3eef32b4b2a6c411c03df0d`.


## 2026-12-21T21:xxZ — Run #50 serializer/storage callgraph follow-up

- Rechecked live branch refs: qwen `dsh-go-russian-integration` HEAD is `6251485c96c6a73f7d2f94423831700a87392f02`; telefon-kanal `main` HEAD is `81325966063431141e165e63c81810f54ff031c8`.
- Rechecked Run #54 (`50875755402`): failed; latest job payload still has `steps=null` and `logs_url=null`; artifact list is empty. Cause remains unknown. No retry.
- Reopened the locally verified Run #50 DOT graph and identified the exact serializer methods for the credential record: `mb8.serialize/deserialize/childSerializers/getDescriptor` are the serializer for `ob8`; `mb8.deserialize` constructs the 13-argument ob8 constructor variant. `pt91.serialize/deserialize/getDescriptor` is the serializer for `rt91`; `pt91.deserialize` constructs `rt91(int,String,wgf0,String,Set)`. Serializer descriptor element names are not represented in this DOT graph, so no wire keys can be recovered from it.
- The callgraph further confirms `bg8.d()` reads through `bg8.g()` (Android SharedPreferences), and `di8.i(bg8,String)` reads a stored entry and constructs the 20-member `yt91`; `ci8.s/v` and `kh8.h` consume that decoder. `ci8.z(String,Map)` calls `di8.j(String,Map)`, `di8.a/f/g/o` to construct/update stored records. This narrows the concrete mapping methods but does not expose their string keys or prove at-rest encryption.
- Workflow inspection confirms the targeted audit workflow is a separate read-only JADX workflow with push trigger on workflow/script/APK-part changes and manual `target_classes` input. The assets workflow is unrelated and must not be mistaken for a class-decompilation run.
- No source implementation, provider registration, auth coordinator, live login, device/account mutation, inference, or APK build was performed. Next step: recover actual method bodies/serializer descriptors for `mb8`, `pt91`, `di8`, `bg8`, `ci8`, `kh8`, and the refresh repository without repeating the opaque failed run blindly.


## 2026-12-21T21:xxZ — Consumer source-tree inventory rechecked

- Re-read the recursive Git tree at exact branch commit `01d89f093be8fb3b9c20592e4cdb78307d887919` (585 paths; response not truncated). Consumer directory contains only `adapter-core.mjs`, `conversation.mjs`, `sse.mjs`, `store.mjs`, `transport.mjs`, `usage.mjs`, plus their focused tests and patches 0125/0127–0131. No `provider.mjs`, no auth coordinator, and no Consumer registration module exists in this branch tree. `providers/chatgpt` contains plan/README/progress docs; `providers/chatgpt-anon` is the separate legacy Anonymous provider and is not the Consumer implementation.
- This independently confirms the integration remains foundation-only; no implementation claim is made. No source files changed in this inventory action.

## 2026-12-22 correction — patch 0132 superseded by public Valdi evidence

The public Valdi asset audit in `docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md` is the authoritative source for the Android consumer JS routes. It confirms model catalog GET `/backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`, conversation-parent GET `/backend-api/conversation/{id}`, requirements POST `/backend-api/sentinel/chat-requirements`, generation POST `/backend-api/f/conversation`, and usage GET `/backend-api/wham/usage`. The requirements-token fallback proceeds only when no `turnstile`, `proofofwork`, or `so` challenge is required; otherwise the client fails closed. No challenge is solved or bypassed.

The later DEX-string-index observation that these route strings were absent from the DEX export does **not** invalidate the independent Valdi bundle evidence. Patch 0132 incorrectly conflated those evidence sources and disabled confirmed functionality. Patch 0133 exactly reverses patch 0132 and restores the route implementation and regression tests. The main workflow now applies 133 ordered patches. Run #1637 still validates the prior 132-patch chain only; a fresh runtime-only run must validate patch 0133 on Node 22 and Node 24 before this correction is considered CI-verified.

Do not revive the unsupported internal-only `DeviceIntegrityService`, fabricate app identity/attestation, or bypass any returned challenge. The production Consumer `provider.mjs`/auth coordinator remains blocked on exact first-party auth/token lifecycle contracts and tests.

## 2026-12-22 — Migrated read-only APK audit pipeline status

The migrated qwen audit workflow on `main` is now scheduled/push-triggered and was automatically exercised by run `50679454446`. Its secret-presence gate passed, but private `telefon-kanal` checkout failed three times with HTTP 403, “Write access to repository not granted”; the audit stage was skipped and no artifact was produced. This is a source-repository authorization issue, not an APK/JADX failure. The migration record was updated on both `main` and this branch. To unblock it, the qwen Actions secret `TELEFON_KANAL_READ_TOKEN` must be replaced with an active fine-grained token scoped to `webmany1985-a11y/telefon-kanal` with Contents: Read. No secret value was accessed or exposed, and no private data was copied. This is an external configuration dependency; continue the DSH runtime-only validation independently.

## 2026-12-22 — Public-app OAuth PKCE login flow recovered from Run #50 APK sources

This materially advances the auth investigation. Static audit of verified per-DEX source artifact `telefon-kanal` artifact `17038290516` (SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`; ZIP integrity passed) recovered `zsq0`, `ib8`, `xsq0`, `m5j1`, `WebAuthenticationActivity`, `k5j1`, `p68`, `sn8`, and `v6j1`.

Confirmed: 32-byte SecureRandom PKCE verifier/state/nonce values encoded Base64URL without padding; S256 challenge; auth request parameters include scope, audience `https://api.openai.com/v1`, response_type=code, client_id, redirect_uri, code_challenge/method, state, nonce, app-version metadata, UI locale, android_device_id, and optional workspace-selection flag. Default scope set: `openid email profile offline_access model.request model.read organization.read organization.write`. The normal login path uses the non-alternate generator branch.

The public app launches browser/Custom Tabs through `m5j1` and `WebAuthenticationActivity`; callback scheme/host/path and OAuth state are validated, and missing code/OAuth errors are handled. Then `k5j1` invokes `p68.a(clientId, code, verifier, ...)`, which creates `sn8` with client ID, code, verifier, redirect URI, optional context and default grant type `authorization_code`, posting through the shared auth pipeline to `https://auth.openai.com/oauth/token`.

ID-token claim checks recovered: issuer `https://auth.openai.com`, nonempty subject, audience contains client ID, matching `azp` for multiple audiences, exp/iat present, 60-second expiry skew; separate nonce equality check. This does not yet prove JWT signature verification.

Still unresolved: exact configured client ID and redirect URI; generated serializer `qn8` and exact JSON property names for `sn8`; exact token-response JSON keys/serializer; complete JWT signature/JWKS verification chain; durable pending-auth state across process death. No production auth coordinator or provider registration should be implemented until these remaining contracts are verified. Full source-level record: `docs/session-log/2026-12-22-chatgpt-consumer-oauth-pkce-flow.md`.

### OAuth client/redirect constants recovered — third-party callback still unverified

Followed the PKCE config provider `z68.invoke()` to `t9h`:
- Official OpenAI OAuth client ID: `app_xwBKzt04752TTSfXnki17hmB`.
- Authorization endpoint: `https://auth.openai.com/api/accounts/authorize`.
- Official redirect template: `{packageName}://auth.openai.com/android/{packageName}/callback`; for the audited public package `com.openai.chatgpt`, the concrete URI is `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`.
- The second configured ID in `t9h.f` is a Google OAuth client ID, not the OpenAI client ID.
- DSH must use truthful DSH identity and cannot impersonate the official package or copy its package-specific callback/User-Agent. Whether the official OpenAI OAuth client accepts a DSH-owned package callback is still unverified and is a hard blocker before implementing or testing login.

Full addendum: `docs/session-log/2026-12-22-chatgpt-consumer-oauth-pkce-flow.md`.

### Corrective Run #1639 progress update

- Corrected 133-patch chain application: **success**.
- Android Kotlin source compilation: **success**.
- Current active step: ChatGPT DPoP keystore/proof-builder Android unit tests.
- Node 22/24 Consumer transport regression, ARM64 runtime build and DSH AuthBridge smoke are still pending. The workflow is runtime-only; no APK packaging or device install.

### Corrective Run #1639 — application regression suite completed

Additional gates in run `50902183294` / job `157125193481` completed successfully:
- Russian localization regression tests (step 32).
- Cross-provider same-session model switching (step 33).
- DSH client provider-capability contract (step 34).
- Unified provider diagnostics (step 30), ChatGPT secret-prompt UI (29), browser retry lifecycle (28), full subscription UI diagnostic suite (27), subscription API contract (26).

Qwen-only tests (steps 31 and 35) were skipped by the workflow's disabled feature flag and are outside the active ChatGPT task. The integrated source-tree artifact upload (step 36) is currently active; after it, the workflow must still build the ARM64 runtime, verify runtime-upgrade contract and smoke-test the auth bridge. No APK packaging is enabled.

## Corrective Run #1639 — SUCCESS (133-patch revision)

Run `50902183294`, job `157125193481`, source commit `bc1af345035d7f127a6dfab56b103fb039170680` completed successfully:
- All 133 ordered patches applied, including patch 0133 restoring the public-Valdi-confirmed Consumer routes.
- Android Kotlin source compilation and ChatGPT DPoP keystore/proof/Device Key unit tests passed.
- OAuth/AuthBridge/SIWC plus Consumer store and transport regression suites passed under Node 22 and Node 24.22.1.
- DSH subscription API, full subscription UI diagnostic, browser retry, ChatGPT secret-prompt UI, provider diagnostics, Russian localization, same-session model switching and provider capability tests passed.
- ARM64 Android runtime build passed.
- Runtime-upgrade contract passed; unsupported Antigravity provider assets were confirmed excluded.
- Host DSH installed in the runner and AuthBridge smoke test against the real DSH runtime passed.
- APK-specific steps (NDK, signing, release APK build, APK verification, upload/release) were all skipped by design because this was `[runtime-only]`. No APK was created or published.

Scope: this is a green runtime and integration-foundation validation, not proof of a completed ChatGPT Consumer production provider, live OAuth login, or live inference. The new adapter-core unit test was not included in this run's Node lists; a follow-up workflow correction commit `2eece8764fd31823b3daa05cf8421b38aad831e8` adds it to both Node 22 and Node 24 and triggers Run #1640.

### DSH package callback identity check completed

Inspected the pinned upstream DSH Go manifest/build config (`ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`):
- Release package: `io.github.ccch1mneyyy.dsh_app`.
- Side-by-side test package: `io.github.ccch1mneyyy.dsh_app.test`.
- If the official app's package-derived callback template were accepted for DSH, candidate URIs would be `io.github.ccch1mneyyy.dsh_app://auth.openai.com/android/io.github.ccch1mneyyy.dsh_app/callback` and `io.github.ccch1mneyyy.dsh_app.test://auth.openai.com/android/io.github.ccch1mneyyy.dsh_app.test/callback`. Server acceptance remains unverified.
- The current DSH manifest has no ChatGPT OAuth callback intent filter; its existing `dshgo` VIEW/BROWSABLE filter is only for the share-code LinkTrampoline. No source or manifest change made.
- Full record: `docs/session-log/2026-12-22-chatgpt-consumer-oauth-pkce-flow.md`.

### Run #1639 log-level detail and smoke-test scope

- Node 22 regression output: `# tests 110`, `# pass 109`, `# fail 0`, `# skipped 1`; the command included Consumer store and transport tests. Node 24.22.1 equivalent step completed successfully.
- Real DSH AuthBridge smoke output confirms the existing bridge and Codex/Anthropic paths: fresh `appAuth/list` exposed only `openai-codex` and `anthropic`; cancellation, seeded fake grants, model listing and sign-out passed. **This smoke did not expose or exercise `openai-chatgpt-consumer`**, because production Consumer provider registration/auth coordinator are not implemented.
- This distinction is important: real DSH Host bridge smoke is green; Consumer provider end-to-end smoke remains pending implementation.

### Consumer host-registration seam recovered from pinned DSH source

Audited `app/assets/engine/auth/index.mjs` and `siwc/provider.mjs` in the pinned DSH source. The supported host seam is `ctx.inject(['llm'], owner => ...)`, with registration via `owner.llm.registerAdapter([providerId], adapter)` and deterministic dispose/invalidate lifecycle. Existing SIWC is separately registered as `openai-siwc`; Codex remains `openai-codex`. The Consumer adapter must register as `openai-chatgpt-consumer`, with its own account-scoped vault and auth lifecycle. Do not reuse SIWC's dynamic client, `/api/accounts/oauth/token`, plan-sharing scope, or Responses API flow, and do not conflate Consumer with Codex. Full integration boundary: `docs/session-log/2026-12-22-chatgpt-consumer-host-registration-seam.md`.

### Run #1640 — Node/Kotlin gates green; real-host smoke blocked by existing Claude loopback mismatch

Run `50905715611` / job `157137272440` completed with overall **failure**. Exact status:
- All 133 patches applied successfully.
- Kotlin source compilation and DPoP/Keystore/Device Key proof tests passed.
- Node 22 and Node 24.22.1 regression command passed with `122 tests`, `121 pass`, `0 fail`, `1 skipped`. This run explicitly included `chatgpt-consumer-adapter-core.test.mjs`; its adapter catalog, stream/replay, and fail-closed tests all passed.
- The full legacy subscription UI diagnostic suite still reports 6 pre-existing fixture/UI failures under its continue-on-error diagnostic step; unrelated to Consumer adapter-core.
- The only fatal workflow step was real DSH host auth smoke. On Anthropic/Claude browser callback, the authorization URL advertised `http://localhost:40407/callback`, while the callback listener was actually bound on port `53692` (both IPv6 and IPv4 probes to 53692 failed). The same smoke path passed on Run #1639 where the advertised and bound ports both equaled 53692. This is a reproducible evidence of a nondeterministic Claude callback-port mismatch in the existing host smoke path, not a Consumer transport or adapter-core regression. The command aborts before the following host-provider Node tests run.
- The smoke log also contains the generic `[dsh-app auth] OpenAI channel initialization failed` line, which was present in Run #1639 as well even though that run's smoke step concluded success. Its catch intentionally suppresses the underlying exception; exact cause remains unresolved and must not be presented as a Consumer registration failure.
- No Consumer provider registration/auth coordinator, live OAuth, or APK build was exercised by this run.

Next validation work: isolate the Claude callback port allocation/URL source and make the smoke assert the actual URL/listener pair without hiding a real mismatch; separately expose a safe error code/name for the suppressed OpenAI-channel initialization exception. Do not disable either check or mislabel this run green.

### Run #1640 follow-up — Claude callback smoke corrected

Run #1640's only fatal step was a smoke-test assumption, not an observed Consumer transport failure: Claude's pi-ai callback prefers port 53692 but may bind a different free port; the URL correctly advertised fallback port 40407 while the smoke test incorrectly required 53692 and probed only that preferred port. The bridge's documented fallback behavior confirms the URL's port is authoritative.

Updated active patch `0096-claude-browser-callback-login.patch`: validate the advertised callback URI's HTTP/localhost/path/valid-port, probe and verify release of the actual advertised port; keep Codex's fixed 1455-port assertion. This retains a real callback-listener check and does not mask a broken redirect.

Validation note: `docs/session-log/2026-12-22-chatgpt-consumer-run1640-smoke-followup.md`. Generic `OpenAI channel initialization failed` remains a separate unresolved host-runtime diagnostic and appeared in the passing Run #1639 too. Consumer production host registration/auth coordinator remain unimplemented. Tests-only rerun is pending.


## New evidence checkpoint — 2026-12-22 Run #46 / targeted Run #57

- Run #46 artifact `telefon-kanal` `17459204689` was downloaded and inspected. ZIP SHA-256 `0c66bbd58fb1ad3310f44bd9ab4bca3378c5483805a82bfd45cfd1867679860e`; public APK base expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Newly source-confirmed lookup-key DEVICE_KEY DTO: `axk0` serializer `ywk0` has required `publicKey`, `challenge`, `deviceSignature`. Public JWK `g150`: EC/P-256, x/y. Signed challenge envelope `daz`: challengeId, challenge, purpose, issuedAt, expiresAt, signature. Polymorphic `AuthStepData` maps `lookup_key_authentication` to `xwk0`; outer response is `page` + `data`; first-party state is posted to `api/first_party_authorize/next`.
- Current DSH bridge operation 8 only accepts a bare challenge string and returns JWK/signature. It does not preserve the full challenge envelope or construct the exact three-field `axk0` object. The exact signing preimage and handler/callsite remain to be verified; no speculative implementation.
- Started targeted static-only Run #57 to decompile `xwk0`, `axk0`, `daz`, `g150`, `e150`. Run ID `51009679740`, job `157482516385`, currently queued. It uses the same hash-verified public APK base; no live auth/network request.
- Full artifact and code comparison: `docs/session-log/2026-12-22-chatgpt-consumer-run1650-oauth-serializer-audit.md`.


### Latest narrow DEVICE_KEY correction

- The public `eaz.a()` source requires a nonblank inner challenge purpose. Patch `0134` and its regression test now enforce this, and the added test hunk count has been corrected.
- Run #1659 was launched from the initial patch commit before that hunk correction; it must not be used as evidence for the final patch. Await a fresh tests-only validation from the corrected branch head.
- Key scope is now confirmed by full public-perdex source: UUIDv4 is a persistent local AndroidKeyStore handle stored in the account credential; the same account-scoped P-256 signer is reused by DPoP and DEVICE_KEY. DSH's stable account-scoped shared-key design is aligned. Do not split stores; only account-credential replacement/rotation semantics remain.


### 2026-12-22 — Run #1662 completed successfully

- Run #1662: `51012682295`, job `157492656701`, commit `3e2e68f254102f0c44c3fd3af1da15ff7ada59d9`. Final workflow conclusion: `success`.
- All 134 active patches applied; Android Kotlin source compilation passed. DPoP keystore self-check and proof-builder unit tests passed. OAuth bridge/SIWC suites passed on Node 22 and Node 24.22.1. The DEVICE_KEY DTO tests ran on both Node versions, including exact DTO shape, preservation of the inner signed challenge, blank-purpose rejection, malformed nonce rejection, P-256 JWK validation and JOSE signature-width checks.
- DSH subscription API contract passed. The dedicated retry-after-Host-failure UI regression passed. ChatGPT secret-prompt UI tests passed. Unified provider diagnostics, Russian localization, same-session provider switching and DSH client provider-capability tests passed. The real DSH runtime auth-bridge smoke passed.
- The full subscription UI diagnostic is explicitly non-blocking/continue-on-error and reported 36 passed / 6 failed. All six failures are stale legacy official-OpenAI UI fixtures: OpenAI under DeepSeek/shared sheet; three old official-registration dialog variants; old catalog count; old disabled-plan/revocation count. They assert the superseded official OpenAI route/UI and do not indicate failures in the targeted DEVICE_KEY/OAuth tests. The dedicated current retry and secret-prompt tests passed separately.
- Build/runtime packaging and release steps were skipped by the `[siwc-tests]` marker: no APK was built, hashed, uploaded or published. This run validates source/tests only, not a release artifact.


## 2026-12-22 latest checkpoint — token DTO and UI test fixture

- Run #1664 `51014341781` succeeded with 135 patches; the new token-request DTO builder tests passed on Node 22 and Node 24. This does not yet execute the token endpoint.
- Full public-perdex source confirms `wh8` persists a UUIDv4 AndroidKeyStore alias in the account credential and `bi8`/ `p68`/ `gaz` share the same `oy2` P-256 signer for DPoP and DEVICE_KEY. The prior open question about per-login vs account-scoped key was resolved; only credential replacement/rotation remains.
- The six UI diagnostic failures trace to the test helper not overriding `readListLiveConnectionProvider`, required by `officialChatGptStatusProvider`. Patch 0136 injects the same fake connection into both providers. This is test-only. Run #1667 (`51018094693`) is pending; do not call the fixture fixed until CI proves it.
- Next implementation boundary: use the confirmed token request DTOs with the persisted shared signer in a DSH-owned Consumer auth coordinator, while keeping official package-bound callback/client identity out of DSH. No live request until an authorized DSH OAuth registration/callback is established.


### 2026-12-22 — UI fixture patch retry status

- Run #1667 `51018094693` failed at patch 0136 application because the first version targeted `app/test/providers/support.dart`; its expected helper context did not match the transformed checkout. No compilation or tests ran.
- Reworked patch 0136 to target `app/test/providers/subscriptions_test.dart` directly: added the explicit `readListLiveConnectionProvider` override helper and applied it to all five official OpenAI fixture setups (the reconnect test loop covers three dialog variants). The shared support helper remains unchanged.
- Run #1668 `51018910181` successfully applied all 136 patches, validated resources, resolved Flutter dependencies and reached Android Kotlin compilation. It has not yet reached the Node/UI test steps; six UI cases remain unconfirmed until the full subscription UI diagnostic completes.


### 2026-12-22 continuation — reconcile Run #1668 final state

- Re-read the live branch copy and independently re-fetched Run #1668 job summary. The only job is terminal `completed/success`; this supersedes the older interim paragraphs above that say Kotlin/UI steps are still running or that the six UI fixtures remain unconfirmed.
- Final validated scope is tests-only: 136 patches applied; Kotlin compile, DPoP/Keystore, OpenAI route guard, Node 22/24 OAuth/SIWC, subscription API contract, full subscription UI, retry/secret-prompt/provider diagnostics, Russian localization, same-session provider switching and capability contract passed.
- The UI fixture correction is test-harness-only and does not add or prove production Consumer login. No APK/package/release, approved DSH OAuth client registration, live ChatGPT login, token exchange or inference occurred.
- Reconfirmed implementation boundary: before adding network behavior, the Consumer coordinator needs a supported DSH-owned OAuth client/callback contract and a secure refresh-token persistence decision. The official package-bound callback/client identity must not be copied or impersonated. Existing token DTO builders and shared account-scoped P-256 signer are primitives, not an end-to-end session.
- Next source task is to inspect the exact DSH provider registration/adapter contract and credential-vault interfaces, then implement only a mock-backed coordinator surface that can be validated without contacting OpenAI. Do not send live requests or claim provider readiness until OAuth registration is authorized.


### 2026-12-22 — Run #50 token-response serializer audit and Run #60 runner outage

- Downloaded and inspected `telefon-kanal` Run #50 artifact `17467043951` (8.3 MB; artifact digest `sha256:85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`). Original base APK hash remains verified as `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Recovered additional native onboarding wire structure: polymorphic step envelope serializer has `type`, `payload`, optional `errors`. `token_exchange` maps to `nhc1` whose required payload object `mhc1` contains one required string `code`. `token_response` maps to `xhc1` whose required payload wrapper `thc1` contains nested `whc1` token-response data.
- The nested `whc1` DTO has seven serialized properties: two required strings, then optional string, optional integer, two optional strings, and optional long. The serializer companion `uhc1` (which defines their exact wire names and field-to-type mapping) was not included in the Run #50 artifact, so token/expiry field semantics and names remain unknown. Do not interpret these fields as access/refresh tokens or implement a guessed response parser.
- This confirms the Android app's internal first-party onboarding state machine, not a supported DSH third-party OAuth contract. DSH must not copy official package-bound client identity or assume that replaying these first-party steps is authorized.
- Targeted evidence Run #60 (`51025623283`) was triggered with the serializer/handler target list but failed before runner allocation; no steps/log blob were produced. This is the same infrastructure failure pattern as Runs #57–#59, not a source/decompilation failure. Stop automatic retries until runner allocation recovers.
- Run #1669 (`51018967950`) also completed SUCCESS with all 136 patches and the same tests-only gates as #1668; it is a repeat validation, not an APK build or a new production integration milestone.


### 2026-12-22 — DSH host registration boundary recovered

- Audited the pinned DSH source at `ccch1mneyyy/dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029`. `app/assets/engine/auth/index.mjs` constructs the existing `AuthBridge` and independently initializes only the SIWC OAuth/store/provider path. It does not open the new ChatGPT Consumer store or register `openai-chatgpt-consumer`.
- The existing `AuthBridge` `PROVIDERS` allowlist is specifically `openai-codex` and `anthropic`; those flows delegate to `ctx.authorization.begin` and the `llm-pi-ai` credential namespace. SIWC is a separate special case. Adding Consumer to this allowlist would incorrectly route it through a missing `llm-pi-ai/openai-chatgpt-consumer` flow and store, so do not do that.
- Patch 0125's native Consumer socket is intentionally mounted only when `chatgpt-consumer/provider.mjs` exists. Patch 0131's `adapter-core.mjs` already provides the LlmAdapter behavior but explicitly expects a host-specific registration module to inject `LlmAdapter`, `LlmError`, account selection and the native store. The missing integration point is therefore a distinct Consumer auth/registration path, not another Codex route.
- A valid implementation needs a separately authorized DSH OAuth client and redirect URI, a confirmed authorization URL/parameter contract, token response serializer field names/semantics, and an account selection/sign-out lifecycle. Official Android package-bound client identity and callbacks must not be copied. Without those inputs, wiring a guessed OAuth flow would be unsafe and likely fail at `invalid_grant`.
- Current source evidence is sufficient to specify the host registration seam, but not to implement or claim live Consumer login. Keep provider disabled/absent until the OAuth client registration and response contract are grounded.


### 2026-12-22 — DSH host lifecycle independently verified

- Pinned source checkout reviewed: `ccch1mneyyy/dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029`.
- `app/assets/engine/auth/index.mjs` injects `credentials` and `authorization`, then registers SIWC only under `ctx.inject(['llm'], owner => ...)`; owner disposal withdraws the registration. The adapter registers through `llm.registerAdapter([PROVIDER], adapter)`. Host module resolution uses the running DSH install, not arbitrary package imports.
- `AuthBridge.PROVIDERS` currently contains only `openai-codex` and `anthropic`. Codex routes through `ctx.authorization.begin` and `llm-pi-ai` grant storage. Do not add Consumer there: it would select the wrong auth flow and credential namespace.
- SIWC native storage uses a distinct authenticated socket protocol and a `load/save/clear` interface; this does not prove Consumer store API compatibility. SIWC's dynamic OAuth client, loopback callback and token lifecycle are documented SIWC mechanics, not permission to replay first-party Consumer endpoints.
- No code or live request changed. Next: recover exact Consumer patch/transform source and native store API; implement mock-only registration/session coordination only after those interfaces are grounded. OAuth client registration and callback authorization remain a hard gate.


### Route-decision precedence correction — do not revive DCR/browser OAuth

The host-registration audit above identifies the missing DSH seam; it does **not** authorize a new Dynamic Client Registration or generic browser-OAuth solution. The owner-approved decision in `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` explicitly excludes SIWC/DCR/browser OAuth as the active solution. The next research task is to finish the official public-app auth/client-identity and callback analysis, then establish whether there is a legitimate non-impersonating route for DSH. Do not reuse the official Android client ID, package-derived callback, signing identity or app-hash. If no supported route exists, record the exact blocker and proceed only with the reserved client/protocol compatibility investigation; do not silently substitute DCR. Token DTO builders remain isolated, tested building blocks and are not permission to send requests with an unapproved client identity.


### 2026-12-22 — credential contract refinement from host source

- Follow-up inspection of the pinned host `app/assets/engine/auth/bridge.mjs` confirms that the credential API is not wholly unknown: `ctx.get('credentials')` exposes `readRecord(key)` and `deleteRecord(key)`; the existing app bridge reads records at `llm-pi-ai/<provider>`, accepts only `kind: 'grant'`, and deletes only grant records on sign-out. The documented backing shape is `{kind: 'grant', payload}` in the DSH credentials store.
- Crucial boundary: existing OAuth grant writes are performed by the registered `ctx.authorization.begin({key, method:'oauth', ...})` flow and the pi-ai adapter's credential writer, not by the app bridge directly. The reviewed source does not establish a general public `writeRecord` API for arbitrary plugin code. Therefore a Consumer coordinator must not invent one or write YAML/credential files directly.
- The current ChatGPT Codex route is `llm-pi-ai/openai-codex`; that grant and route are owned by the Codex login implementation. Consumer cannot simply read/relabel that grant or reuse the Codex authorization flow: its token audience, scopes, refresh semantics and entitlement path differ.
- Registration lifecycle and credential read/delete surface are now source-confirmed; the generic DSH authorization writer is confirmed via registerFlow/session.commit; Consumer-specific grant reading and token refresh ownership remain open. Next design should either use a documented DSH authorization flow/credential writer dedicated to Consumer, or add a host-supported scoped credential capability with explicit tests. Do not ship a parallel unencrypted store or mutate the existing Codex grant.


### 2026-12-22 — DSH authorization writer contract confirmed

- Pinned host source plus its real-host fixture `runtime/tests/app-auth-live.py` establish a supported write path that was previously missing from the audit: a plugin with `inject = ['authorization']` can call `ctx.authorization.registerFlow({ key, label, methods, run(session) })`; the flow commits a credential via `await session.commit({ kind: 'grant', payload })`. The real DSH Host/RPC fixture exercises this flow, verifies `appAuth/list` sees the grant, and verifies sign-out removes it. It is synthetic-only and performs no external OAuth.
- This resolves the generic credential-write question: do not call a guessed `credentials.writeRecord`; use the DSH authorization flow's session commit mechanism. The existing built-in route is registered under `llm-pi-ai/openai-codex`; a Consumer implementation can use a separate, explicitly owned key and its own flow, but must not overwrite or relabel Codex's grant.
- Important constraints still open: current AppAuth bridge has a fixed `PROVIDERS` allowlist and hardcodes `llm-pi-ai` record scope/settings namespace. The live fixture registers synthetic flows for the existing Codex/Claude keys only. It does not prove a Consumer key, a production Consumer OAuth exchange, token refresh, or the provider's entitlement. Consumer support therefore requires a distinct record scope and provider ID, explicit bridge/list/sign-out handling, and an adapter that reads only its own grant.
- Safe next implementation boundary: add isolated, mock/local-only tests for a dedicated Consumer authorization flow and grant lifecycle before any external OAuth transport. Keep all endpoints, client registration, token semantics and access eligibility blocked until independently source-confirmed; no app impersonation, attestation bypass, or entitlement bypass.


### 2026-12-22 — Independent LLM adapter registration contract confirmed

- Pinned DSH source `ccch1mneyyy/dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029` confirms the SIWC adapter registers with `llm.registerAdapter([PROVIDER], new SiwcAdapter())`; the provider identity is supplied by the adapter's own `providerInfo().id` (currently `openai-siwc`). The registration API accepts an independent provider ID list and returns an unregister function with a `.replace(nextIds)` operation, as exercised by `app/tool/engine_auth/siwc-provider.test.mjs`.
- DSH examples and runtime fixtures independently register adapters under synthetic IDs (for example `web-fixture`, `synthetic`, and `setup-fixture`). This confirms the LLM routing ID is not inherently restricted to the built-in `llm-pi-ai` provider namespace. A dedicated ID such as `chatgpt-consumer` is technically compatible with the adapter registration contract, subject to collision checks and the app's model/provider configuration.
- Lifecycle evidence: AppAuth already injects the `llm` owner and disposes the registration when that owner is replaced. A Consumer adapter can follow this lifecycle independently of SIWC; it must not share SIWC's OAuth object, provider ID, token cache, or grant namespace.
- This closes the adapter-ID feasibility question only. It does not establish a Consumer credential reader, Consumer token exchange/refresh protocol, official endpoint eligibility, or a working ChatGPT login. Next safe step is a mock-only end-to-end fixture proving a separate Consumer authorization key, isolated grant read, adapter model discovery, and sign-out/disposal without any OpenAI network request.


### 2026-12-22 — Consumer grant wiring audit: adapter ID is independent, AppAuth is not

- Re-read pinned `dsh-Go@77e63ba86aace810860b0326ae175c14d09f6029` source: `app/assets/engine/auth/bridge.mjs`, `index.mjs`, and `runtime/tests/app-auth-live.py`.
- Confirmed distinction: `llm.registerAdapter([providerId], adapter)` can register an independent LLM routing ID, but the current AppAuth bridge is not generic. Its `PROVIDERS` allowlist contains only `openai-codex` and `anthropic`; `#spec(provider)` gates begin/usage/signOut; `list()` iterates only that allowlist plus SIWC; and `recordKeyFor(provider)` hardcodes the `llm-pi-ai/` credential namespace. `#run()` asks authorization for that exact key, while `signOut()` removes that route and deletes only that key's grant.
- The real-host synthetic fixture `runtime/tests/app-auth-live.py` likewise registers only `llm-pi-ai/openai-codex` and `llm-pi-ai/anthropic`; it does not exercise a Consumer key or a separate credential scope. Therefore the previous wording that Consumer can simply choose a separate credential namespace was too strong: DSH's generic `registerFlow/session.commit` write contract is confirmed, but production AppAuth read/list/sign-out integration for a new key is not.
- Safe architecture requirement: preserve the independent LLM adapter ID (e.g. `chatgpt-consumer`) while explicitly designing and testing a dedicated AppAuth provider spec, credential key/scope, list/begin/sign-out handling, and adapter grant reader. Do not alias Consumer to `openai-codex`, do not reuse its grant, and do not infer that changing only `PROVIDERS` is sufficient; settings route ownership and grant lifecycle need coordinated tests.
- No production code, external endpoint, or live auth was changed/run. Next work is to derive a minimal local-only bridge fixture with a fake credentials/authorization service and verify key isolation, lifecycle cancellation, route registration, and sign-out before any production integration.


### 2026-12-22 — Route precedence rechecked; do not pivot to generic AppAuth OAuth fixture

- Re-read canonical owner-approved decision `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` and active task. Primary route remains read-only official Android app architecture research followed by a separate DSH Consumer adapter. SIWC/DCR/browser OAuth, Anonymous/WebView, Codex and API-key billing remain explicitly excluded as active routes.
- Correction to the previous continuation's proposed next step: a generic mock AppAuth OAuth flow is not the next implementation milestone and must not become a substitute login architecture. Host `registerFlow/session.commit` is useful DSH lifecycle evidence, but it does not authorize or solve the Consumer account's client identity, callback, token exchange or official-app state machine. Keep any future mocks narrowly scoped to verifying already source-grounded storage/adapter contracts, not inventing an alternative OAuth route.
- Rechecked `webmany1985-a11y/telefon-kanal` Actions history through Run #60 (run ID `51025623283`, commit `366f847cc7778fa397a0a526228cf21e63dd24cb`): failed before producing evidence; Runs #56–#60 all failed in the same runner-allocation/infrastructure phase (no usable audit artifact). Latest successful detailed token-response audit remains Run #50 (run ID `50867776553`): outer `token_response` envelope and seven-property nested DTO shape recovered, but serializer companion with exact field names/types and token semantics is still missing. Do not retry the same workflow while runner provisioning remains broken.
- Active evidence gap remains specific: recover the missing token-response serializer descriptor and the caller/handler that consumes it, then map only source-confirmed token fields/lifecycle to DSH. Existing DTO builders remain offline/test-only; no request to OpenAI was made.
- No production code, provider wiring, external auth, APK build, or release changed in this checkpoint.


### 2026-12-22 — Run-50 token_response schema narrowed from envelope to nested DTO

Re-opened and locally inspected the successful read-only Run-50 artifact (`telefon-kanal`, run ID `50867776553`, artifact ID `17467043951`; SHA-256 digest reported by GitHub: `85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`). This corrects an ambiguity in earlier summaries:

- The polymorphic discriminator `token_response` maps to `xhc1` (the `ug8` AuthStepData subtype), not directly to a flat token DTO.
- `xhc1` serializes `type`, required `payload`, and optional `errors`. Its payload is `thc1`.
- `thc1` contains one required property named `tokenResponse`, whose value is `whc1`.
- `whc1` is exactly a seven-property DTO: two required String properties; five optional properties with Java types String, Integer, String, String, and Long. The decompiled model shows the required-bit mask `3` and optional-bit handling for bits `4, 8, 16, 32, 64`.
- The exact seven JSON property names are declared by generated serializer `uhc1` (and its companion `vhc1`), which were not included in the Run-50 artifact. Therefore names, meanings, and whether any field is an access/refresh/ID token remain unverified. Do not infer them from Java field order or generic OAuth conventions.
- The workflow's later target list already includes `uhc1` and `vhc1`, but Run #60 (ID `51025623283`) failed before checkout/steps and yielded no new artifact; its job log retrieval currently returns BlobNotFound. This is infrastructure evidence only, not a decompilation failure.
- No production code, live authentication, endpoint call, APK build, or release changed.

Next evidence step when runner provisioning is healthy: retrieve `uhc1` and `vhc1` serializer sources, then target the actual consumer of `xhc1.b.a` / `thc1.a` to establish how the tokenResponse fields are persisted or exchanged. Until then keep all seven field names and token semantics explicitly unknown.


### 2026-12-23 — Run-50 callgraph narrowed the missing token-response consumer

- Re-downloaded the original Run-50 artifact (artifact 17467043951) into the current working session and independently rechecked its ZIP SHA-256: 85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c. This is the same successful evidence artifact, not a new APK extraction.
- Inspected the 46 MB callgraph and target-edge export around the generated DTO constructors. The only recovered incoming constructor edges for this chain are serialization/deserialization scaffolding: phc1.deserialize → xhc1.<init>, rhc1.deserialize → thc1.<init>, and uhc1.deserialize → whc1.<init>. The graph does not expose an application-level consumer of xhc1 / thc1 / whc1 in the selected target set.
- This narrows the next target: the missing work is not another pass over the already-exported DTO classes. It is the native auth-step dispatcher/handler that receives the polymorphic token_response state and decides what happens to payload.tokenResponse. Run-50's onboarding repository export shows the generic next-step request loop but does not decompile that handler path sufficiently to identify the consumer.
- This is a bounded negative finding, not proof that no handler exists in the APK: the artifact is a targeted source export and the callgraph's recovered edges do not identify its source class. Do not infer persistence, exchange, or token semantics from the DTO names or field order.
- Rechecked the evidence repository's latest Actions history: Run #60 remains the newest attempt and failed before checkout/runner allocation; Runs #56–#60 still provide no newer artifact. No retry was started because runner availability has not changed.
- No production code, external auth request, device operation, APK build, or release changed.

Next: when evidence runners recover, target the concrete dispatcher/handler classes on the onboarding repository's step-result path, alongside uhc1/vhc1; preserve the seven DTO field names and semantics as unknown until their serializer and consumer are both source-confirmed.


### 2026-12-23 — Onboarding dispatcher targets isolated from the generic next-step loop

- Continued local inspection of the Run-50 source export and full callgraph. The exported `com.openai.feature.onboarding.impl.next.repository.a` confirms a generic next-step coroutine loop (`rcp0.invokeSuspend` → repository `i(...)` / request coordination), while `rg8` includes distinct `social_token_exchange`, `token_exchange`, and `token_response` discriminators. The exported repository helper `i(rg8, ...)` handles only selected analytics/error conditions (lookup-key, combined-start, social-token-exchange); it is not the consumer of the `token_response` payload.
- Callgraph review also identifies `com.openai.feature.onboarding.impl.next.action.a` as a separate action/handler class with methods `b/c/f/g` and multiple coroutine lambdas (`fy8`, `gy8`, `hy8`, `iy8`, `ky8`, `ly8`). The current targeted artifact does not contain its Java source, so its role cannot yet be stated as the token-response consumer. Its graph edges do not directly reference the `xhc1`/`thc1`/`whc1` DTO constructors; therefore it is a candidate target, not a confirmed handler.
- The polymorphic `AuthStepData` chain remains exact: discriminator `token_response` → `xhc1` → `thc1.tokenResponse` → `whc1`. The selected graph shows the constructor call for `xhc1` from `phc1.deserialize`, `thc1` from `rhc1.deserialize`, and `whc1` from `uhc1.deserialize`; no application-level consumer edge is present in the selected export. This is a bounded coverage gap, not evidence that the full APK lacks a consumer.
- Updated `webmany1985-a11y/telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` on its `main` branch (commit f7a5b0d) to add focused read-only targets: `com.openai.feature.onboarding.impl.next.action.a`, `defpackage.rcp0`, `ug8`, `mod1`, `nod1`, `gg8`, `mte1`, and `god1`, retaining the existing serializer and auth targets. No workflow run was triggered because Runs #56–#60 still show runner-allocation failures; wait for runner health before retrying.
- No production DSH code, external OpenAI request, live authentication, device state, APK build, or release changed.

Next evidence step: export the newly added onboarding action/step-result classes and inspect the callsites that dispatch `ug8` / `mod1` response values. Only after finding the concrete `token_response` consumer should the seven `whc1` fields be named or mapped to credential semantics.


### 2026-12-23 — Run #61 dispatcher-target attempt: runner provisioning still unavailable

- Checked the evidence repository's Actions history after the dispatcher-target workflow change. Run #61 (ID 51272335398, commit f7a5b0dac6bef13e1dfc09d1c8af9fd23609a3a5) was queued and then failed in 8 seconds.
- The job record confirms `runner_id=0`, empty runner name/group, and `steps=[]`; the steps endpoint also returns an empty list and log download returns Azure `BlobNotFound`. This is a runner allocation/infrastructure failure before checkout, not a JADX, target-selection, or source-analysis failure. No artifact was produced.
- The new workflow target set remains committed and focused on `com.openai.feature.onboarding.impl.next.action.a`, the generic step dispatcher/coroutine classes, and the missing `uhc1/vhc1` serializers. Do not retry until runner provisioning changes; repeated immediate retries would not produce new evidence.
- No production DSH code, external OpenAI request, live authentication, device operation, APK build, or release changed.

Next: wait for a workflow job with a nonzero runner ID and actual checkout/decompile steps; then inspect the action/step-result classes and `uhc1/vhc1` before assigning names or token semantics to the seven `whc1` fields.


### 2026-12-23 — Public Actions runner probe succeeded; private-repo quota remains a leading hypothesis

- The public-repository diagnostic workflow in `webmany1985-a11y/qwen` completed successfully: Run #51272848701, job #158381565609, conclusion `success`; all three job steps completed, including the hosted-runner allocation/probe step. This confirms that GitHub-hosted Actions runners are available to this account/repository at least for a minimal public-repository job.
- Contrast: private evidence repository `webmany1985-a11y/telefon-kanal` Run #61 (ID 51272335398) completed as failure with `runner_id=0`, no runner name, and `steps=[]`. The public probe's success makes a private-repository-specific restriction, billing/minutes/quota exhaustion, or repository/organization Actions policy a stronger hypothesis than a general GitHub-hosted runner outage. It does not uniquely prove quota exhaustion; GitHub billing/Actions usage and repository/organization policy still need checking in account settings.
- The public runner probe was intentionally minimal and did not receive private APK data. The original APK parts and full targeted-analysis workflow remain in the private evidence repository. Do not copy the APK or decompiled proprietary evidence into the public repository without explicit authorization. A public runner can be used for safe non-sensitive checks, but the actual JADX analysis still needs authorized access to the private artifact/source.
- Re-downloaded the existing Run-50 artifact (ID 17467043951) and verified its SHA-256 against GitHub's artifact digest: `85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`. This is the previously known 8.3 MB redacted text/callgraph artifact, not a new APK extraction; no new token-response consumer or serializer evidence was produced by it.
- No production code, live auth, device operation, APK build, or release changed.

Next: check private repository/organization Actions billing and policy (Actions minutes included/consumed, spending limit, private-repository Actions enablement, runner availability). If the private repo is blocked by its quota/policy, arrange a permitted private runner/billing fix or explicitly authorize a safe transfer of only necessary redacted text evidence; do not make the APK or decompiled proprietary source public by default.


### 2026-12-23 — Secure-store account-binding regression added; CI trigger not observed

- Reviewed the existing ChatGPT Consumer secure-store implementation and its account-scoped vault patch 0128. The Kotlin bridge derives per-account grant filenames and AndroidKeyStore aliases from SHA-256(accountId), binds AES-GCM with accountId as AAD, verifies the decrypted grant's accountId, and scopes clear/delete to that account. The Node bridge independently rejects a loaded grant whose embedded accountId differs from the requested account.
- Added a focused adversarial regression to `dsh-go-russian/app/tool/engine_auth/chatgpt-consumer-store.test.mjs`: a deliberately misbehaving fake native peer returns account-beta's grant for a load(account-alpha) request; expected result is rejection with `chatgptConsumerStoreFailed`. Commit: `a45de86b613a1d4c742b4215518d0962dc509fb0`.
- The change is committed and read-back confirmed. No matching Actions run appeared for this commit in the repository's recent runs or commit-workflow-runs query. The test therefore remains **unexecuted**; do not report it as passing. Likely explanation: GitHub suppresses workflow-triggering events caused by the installation/App token used for the contents API write. This is distinct from runner allocation/quota and does not invalidate the earlier successful public runner probe.
- Run #51272848701 still proves only that a minimal public job can allocate a hosted runner. Private Run #61 still failed before job setup with runner_id=0 and no steps. Billing/minute exhaustion or private-repository Actions policy remains plausible but not proven; account billing/settings cannot be read through the available GitHub connection.
- Run-50 source review reconfirms that the `token_response` discriminator maps to `xhc1`, whose payload nesting is `tokenResponse` → `whc1`; the seven DTO fields' exact JSON names and semantics remain unavailable because serializer `uhc1`/companion `vhc1` were not emitted. Callgraph edges currently show serializer construction/decoding, not the application-level token-response handler. No new auth or token semantics inferred.
- No production provider/auth coordinator code, live OpenAI request, device operation, APK build, or release changed.

Next: recover the token-response serializer and dispatcher consumer from the private evidence workflow once its runner/billing/policy blocker is resolved. Separately, arrange a workflow_dispatch through an authorized user-driven GitHub action or a credential/event path that legitimately triggers CI; then run the secure-store suite and record its actual result. Do not retry blindly or claim this regression passed.


### 2026-12-23 — Private evidence workflow retry after public runner probe

- Retried only the failed job from private `telefon-kanal` Run #51272335398 after the minimal public `qwen` runner probe had succeeded. GitHub accepted the retry; attempt 2 created job #158387476965.
- Attempt 2 again completed as failure before any runner/step execution: job steps endpoint returned an empty list and job-log download returned Azure `BlobNotFound`. No artifact was produced. This repeats attempt 1's pre-checkout failure. Do not describe it as a JADX, APK, or test failure.
- The comparison is now stronger: public `qwen` hosted runner job succeeds, while private `telefon-kanal` evidence job fails before runner assignment on two attempts. This points to a private-repository-specific Actions availability/policy/billing/runner issue, but the exact cause remains unverified because account/organization billing and Actions settings are not readable through the connected GitHub integration.
- Do not retry this same private job again until repository/organization Actions policy, included minutes/spending limit, and runner availability are checked or changed. Keep the six private APK chunks and original APK private.
- Separately, the cross-account vault negative test is committed as `a45de86b613a1d4c742b4215518d0962dc509fb0`; no workflow run was created by the contents-API push. The secure-store workflow already supports manual `workflow_dispatch`; an authorized UI/manual dispatch is needed to execute the new commit's tests. The test is not yet verified by CI.

Next: restore private Actions runner eligibility or use a properly authorized private runner, then rerun the focused Run-61+ target set (onboarding dispatcher/handler, token-response serializers and related auth classes). In parallel, manually dispatch the secure-store workflow on `dsh-go-russian-integration` to validate the new account-binding regression. No production auth, device operation, APK build, or release changed.


## 2026-12-23 source audit — adapter exists, host registration does not

A fresh directory-level audit of `dsh-go-russian/app/assets/engine` on `dsh-go-russian-integration` confirms that the only subtree is `auth/chatgpt-consumer/`, containing the transport, SSE, conversation, usage, secure-store, and dependency-injected adapter-core modules. There is no `auth/index.mjs`, no consumer `index.mjs`, and no host-facing provider registration module in the current assets tree. The adapter-core requires injected `LlmAdapter`, `LlmError`, Android store, and active-account callback; it does not register itself.

This is now a confirmed independent blocker, not just a missing auth flow: the research adapter cannot be selected by ordinary DSH chat until a verified host registration layer constructs and registers it. The adapter/transport unit tests do not establish that registration or end-to-end readiness. The secure-store workflow exists on this branch, but the available GitHub connector exposes no workflow-dispatch operation; no CI run or test result was produced in this audit.

**Next implementation gate:** inspect the real DSH provider registry and active-account/store APIs in the pinned upstream/runtime integration, write down their exact contracts, then add a narrow host registration module with tests. Do not invent interfaces or alter production auth while the private token-response handler and OAuth/session coordinator remain unverified. No production code, device, live request, APK, or release changed in this audit.


## 2026-12-23 — upstream provider-registration lifecycle recovered

Read the pinned upstream DSH source at `0f53cf56cb44e3d912c1d78902e93770c911a2f8`, specifically `app/assets/engine/auth/index.mjs` and `app/assets/engine/auth/siwc/provider.mjs`. The real pattern is explicit: the auth plugin injects the current `llm` owner, then calls `registerSiwcProvider({ llm: owner.llm, oauth, getAttachments })`; that function registers an `LlmAdapter` instance with `llm.registerAdapter([PROVIDER], adapter)` and returns `dispose/invalidate`. The owner effect disposes registration on LLM-owner replacement, while the OAuth object is retained across replacement.

This resolves the previously open host-registration *shape* for the existing SIWC provider, but not the consumer-specific implementation. The current consumer `adapter-core.mjs` is a factory around injected dependencies, not an `LlmAdapter` subclass and not a registration function. The consumer branch still lacks a host module, verified active-account selector, and auth/session coordinator. Do not copy the SIWC OAuth lifecycle blindly: consumer OAuth and account grant lifetimes differ and must be designed against their own store/account semantics.

No code or device state changed. No tests were run. Next inspect the pinned runtime's actual `LlmAdapter` abstract contract and how the host resolves active credentials/accounts; then decide whether to wrap or refactor the consumer core. Auth coordinator remains blocked on private token-response handler evidence.


## 2026-12-23 — adapter subclass confirmed; active-account host seam remains missing

Compared the complete consumer `adapter-core.mjs` with the upstream SIWC registration and test harness at `ccch1mneyyy/dsh-Go` commit `3ceb5a92500a3d6f7888b100c023e9b7eacccabf`. The consumer core already returns an `LlmAdapter` subclass implementing provider info, model listing, model resolution, and streaming. It receives `LlmAdapter`, `LlmError`, account-scoped `store`, and `getActiveAccountId` by injection.

The missing piece is therefore not the adapter class; it is production host wiring. Upstream confirms `llm.registerAdapter([providerId], adapter)` and owner-bound dispose/invalidate lifecycle. The consumer implementation still needs a verified source for the canonical active DSH account ID and a host registration module that supplies that ID and the existing Android-backed store. Repository searches did not locate a current `getActiveAccountId` implementation. Do not guess from UI selection or reuse SIWC OAuth's account model.

Next audit AuthBridge and app account-state services to identify the canonical identity mapping. No code or runtime state changed; no tests, CI, live auth, device action, APK build, or release occurred.


### 2026-12-23 — account identity boundary audit

Inspected the complete current engine asset tree and the consumer vault implementation, then compared the result with pinned upstream DSH AuthBridge source (`ccch1mneyyy/dsh-Go` at `0f53cf56cb44e3d912c1d78902e93770c911a2f8`). The consumer store does not select an account: every vault and DPoP operation is keyed by a caller-supplied `accountId`. The current branch contains no consumer bridge, auth index, or host account selector. Upstream AppAuth reads legacy `llm-pi-ai/<provider>` credential records and derives an email/plan label from a Codex JWT; that is not evidence of a canonical active DSH account ID and must not be reused as the Consumer vault key.

Searches for `getActiveAccountId`, `activeAccountId`, account selector, `AuthBridge`, and `credentials.readRecord` in the current branch found no implementation. Conclusion: active-account identity mapping remains unproven. Do not guess from UI selection, email, SIWC state, or an arbitrary ID. Next inspect Android app account/profile state and runtime credential APIs outside the engine asset tree; only then define the Consumer account key and host registration callback. No code/tests/CI/live auth/device/APK/release changed.


### 2026-12-23 — identity domains and Android startup gate

A deeper source comparison separates three identities: the DSH DeepSeek profile ID (`AccountProfile.id` from `account/getProfile`), the ChatGPT consumer account ID (`grant.accountId`, sent as `ChatGPT-Account-Id` and used for per-account vault/DPoP keys), and the installation-level consumer host UUID (`getHostId()`). They are not interchangeable. The adapter's `getActiveAccountId()` must return the selected ChatGPT consumer grant ID. The upstream DSH `AccountController` is explicitly a DeepSeek account controller; its profile ID cannot be used for a ChatGPT grant.

Found a second concrete blocker in patch 0125: `AppAuthGuest.writeChatGptConsumerFiles()` returns true only when `provider.mjs` is present, and RuntimeController starts the Android Consumer store socket only when that function returns true. The current branch asset directory contains no `provider.mjs`, so the native store is not started through this gate. Before a live provider can work, the project needs (1) a ChatGPT-account registry/selection/auth contract, (2) a host provider module that registers the adapter and supplies that selector, and (3) the expected provider asset so Android mounts the native store. No code or runtime state changed; no tests/CI/live auth/device/APK/release performed.


## 2026-12-23 continuation — account registry and host mounting gap

A fresh source audit confirms three distinct Consumer integration gaps:

1. The encrypted Android vault is account-keyed, but has no enumeration or active-selection API. Node `store.mjs` exposes `getHostId()` plus `load/save/clear(accountId)`; the native protocol has no list-accounts/active-account operation. The host UUID is installation identity, not user identity.
2. `adapter-core.mjs` requires `getActiveAccountId()`, but the current Consumer assets contain no canonical ChatGPT account selector. The existing DeepSeek profile ID and legacy `llm-pi-ai/openai-codex` credentials record must not be substituted.
3. Patch 0125 gates native bridge startup on the presence of `provider.mjs`. That host registration module is absent, so the bridge is not mounted through the current Android startup path.

The upstream DSH host pattern is now source-confirmed: import runtime classes from the installed DSH package, register within the injected LLM owner lifecycle, and dispose the adapter when that owner is replaced. This can ground a future `provider.mjs`, but account identity must first be recovered from the Consumer auth/token-response contract. Do not transplant account identity from Codex or infer it from unverified JWT claims. No production code or runtime state changed.

Next: recover the exact Consumer token-response serializer/handler and establish where its account ID originates; then design a Consumer-owned metadata/active-account registry and implement host registration with fail-closed behavior.


## 2026-12-25 — request/response boundary clarified

The current branch contains patch files 0134 and 0135, but not their proposed modules in the active Consumer asset tree. Patch 0134 is a proposed DEVICE_KEY response DTO builder; patch 0135 is a proposed set of outbound authorization-code/refresh/revoke request DTO builders. Neither is the missing token-response parser/handler and neither establishes the Consumer account ID. They must not be described as integrated or tested code.

The account-registry blocker therefore remains unchanged: the Android vault is keyed by a caller-provided account ID, while no source-confirmed selector or token-response identity mapping exists. Next evidence must establish how the token-response payload is decoded and which exact response field (if any) is the canonical account ID. Keep host provider registration and production auth blocked until that evidence is recovered. No runtime, CI, device, APK or release action occurred in this step.


## 2026-12-25 — token-response identity candidate

The existing serializer evidence gives a narrower lead: `ob8` has required `accessToken` and optional `idToken`; it does not expose a top-level `accountId`. Its constructor decodes the ID-token payload and requires `user_id` when an ID token is present, and derives expiry from `exp`. Therefore `idToken.user_id` is a plausible stable ChatGPT identity candidate, but not yet a proven Consumer vault key. The schema allows idToken to be absent, the reviewed path establishes claim decoding rather than signature/JWKS verification, and the code that consumes `ob8` and assigns the persisted grant's `accountId` remains unavailable.

Do not wire `user_id` into `grant.accountId` until the token-response handler, absent-ID-token behavior, workspace/account mapping and ID-token trust boundary are confirmed. The private evidence workflow's focused targets are `defpackage.mod1` and `defpackage.qau`; no new artifact is available because previous private runner attempts failed before executing steps. No production code or runtime state changed.
undefined

### 2026-12-25 — deeper token-response conversion path recovered
- Followed the Run #50 callgraph beyond the three methods accepting `ob8`. `jjk0.f(ob8, qb8, ki8)` calls `com.openai.auth.b.b(ob8) -> pb8`, which is the strongest concrete candidate so far for the model-to-auth-state conversion boundary. It also calls `oc8.e(pb8, String, qb8)`, while `vdp0.b(ob8, String, qb8, vim0, ki8)` calls `jjk0.f` and constructs `mod1(Object)`; `vdp0.c` is a coroutine caller. This is now a narrow, source-backed path to inspect rather than a speculative DTO guess.
- Other graph neighbors include `pnb1.Q(String)`, `shk0.a()`, and `vim0.t(...)`; their precise role is not yet established. `pb8` is the return type of the auth conversion method, not yet proven to contain the canonical account ID.
- Expanded the private read-only workflow a second time to export `com.openai.auth.b`, `defpackage.pb8`, `defpackage.oc8`, `defpackage.jjk0`, `defpackage.vdp0`, `defpackage.hjk0`, `defpackage.mod1`, `defpackage.qau`, and adjacent helper classes `pnb1`/`shk0`, in addition to the prior DTO targets. Private workflow commit: `ee7145e5c288ae0fa97608398fd9d51a1f9fa50c`; mirrored spec commit: `e8bea473e8e25fd03dc62ecf0d099e85a3855978`.
- First run after the workflow update (`51763650730`) failed with an empty job step list, consistent with the previously observed pre-runner failure. The expanded run `51763760829` was queued at the last poll; no decompilation result is available yet. Do not treat queued as running or successful.
- Still no account-ID mapping change, production adapter enablement, live auth attempt, or APK build. Once source is available, inspect `com.openai.auth.b.b` and `pb8` first, then trace persistence and account selection. 

### 2026-12-25 — auth conversion and persistence targets expanded
- Additional callgraph inspection shows `com.openai.auth.b.b(ob8)` returns a newly constructed `pb8` object. It invokes the `pb8` constructor with 14 parameters, so `pb8` is a structured auth/account model produced from the token-response model; its exact field mapping still requires source decompilation.
- `com.openai.auth.a.f(pb8, k90, continuation)` is a downstream coroutine consumer of `pb8` and is a high-priority candidate for the point where converted auth state is persisted/applied. Other `pb8` consumers include `w6m1.d/e/f`, `si8.b`, `oc8.e`, and `bue1.l/m`; their role is not yet confirmed. This is a more precise investigation plan: `ob8 -> com.openai.auth.b.b -> pb8 -> com.openai.auth.a.f`.
- Added `com.openai.auth.a`, `defpackage.bue1`, `defpackage.w6m1`, and `defpackage.si8` to the private evidence export targets, preserving the prior DTO, converter, and response-handler targets. Private workflow commit: `42173d2d1498aaa466ff90e00cd05930a1f31ae6`; mirrored spec commit: `647ff5332a737abeb12dd928e989b72d542eb921`.
- The preceding two focused runs (`51763650730`, `51763760829`) ended with no job steps; the newest expanded run `51763888784` was queued at the last poll. This remains a private runner allocation blocker, not a decompilation/test failure. No source artifact from the new targets exists yet.
- No production code was changed. Do not assign `pb8` fields or `idToken.user_id` to the vault account ID until the converter and persistence source are recovered and the account-selection contract is verified.

### 2026-12-25 — canonical identity comparison path found in retained callgraph
- Re-examined the complete callgraph in retained private artifact `17467043951` locally rather than relying only on the abbreviated target-edge list. The native method `com.openai.auth.b.a(ob8): String` is called by `com.openai.feature.auth.impl.b.b(...)`, which can throw `WorkspaceTokenAccountMismatchException`; it is also used by `kh8.e(ob8, ob8, String)` to compare token-response identities and by `ob8.b(...)` for response validity/identity checks. This establishes that `auth.b.a` is the native identity-extraction function used for account-mismatch protection in the workspace-token flow.
- The same callgraph shows the `ob8` constructors call `jbg0.a(String)` and can throw `AuthCredentials.MissingUserIdException`; the already recovered `ob8` model source shows that the ID-token payload's `user_id` claim is required when ID-token identity is processed. Together, this is strong evidence that the native account identity derives from the ID-token `user_id` claim, not from an invented `accountId` field in the token-response DTO.
- Important remaining boundary: the callgraph alone does not expose the body of `com.openai.auth.b.a`, its exact null/error behavior, nor cryptographic verification of the ID token. It therefore identifies the correct native identity function and likely claim, but is not yet enough to ship a production mapping or to claim signature verification. We must decompile `com.openai.auth.b`, `ob8`, and `jbg0` together and then compare the native result with the Consumer `ChatGPT-Account-Id` contract.
- The callgraph also distinguishes `com.openai.auth.b.b(ob8): pb8` (conversion to native auth metadata) from `com.openai.auth.b.a(ob8): String` (identity extraction). The two must not be conflated. The `pb8` 14-argument constructor is not itself proof of the account-ID field.
- New evidence targets now include `com.openai.auth.a/b`, `pb8`, `ob8`, and nearby conversion/persistence classes. The latest private workflow run still fails before any job step and has no artifact; job-log retrieval returns `BlobNotFound`. No new decompilation was produced. Do not retry the same private runner workflow unchanged.
- No production code, APK, or live authentication flow was changed/run. The next viable step is to find an alternate authorized decompilation execution path for the same private APK evidence (without copying APK bytes into the public repository), or resolve the private Actions runner allocation issue.

### 2026-12-25 — moved the next decompilation run to the public qwen runner
- Following the explicit instruction to stop spending attempts on the private `telefon-kanal` runner, continued in the public `qwen` repository. The public branch already contains the pinned APK migration inputs and the `dsh-chatgpt-public-apk-audit.yml` workflow; no new private-runner attempt was made.
- Expanded the `targeted` class list to include `ob8`, `jjk0`, `vdp0`, `hjk0`, `pb8`, `mod1`, `qau`, `oc8`, `pnb1`, `shk0`, `bue1`, `w6m1`, `si8`, `com.openai.auth.a`, `com.openai.auth.b`, and `jbg0`, preserving the existing auth/quota targets.
- Public workflow change commit: `aa25f1c70c32e296f1b7227ad89fed9ce53448fd`. Push-triggered public workflow run: `51768525546` (`https://github.com/webmany1985-a11y/qwen/actions/runs/51768525546`). At the latest poll, the public `acquire` job had allocated a runner and was executing `Set up Android build tools`; checkout, APK integrity reconstruction, and targeted decompilation were still pending. This is a real allocated public runner, unlike the private jobs that failed before their first step.
- Do not report the analysis as complete until the workflow finishes and its artifact is inspected. No APK build or live login was run.

### 2026-12-25 — bounded the public identity audit after the first run stalled
- Public run `51768525546` remained stuck in the serial targeted JADX step for over three hours; GitHub continued reporting that same step as in progress, while job-log retrieval returned `BlobNotFound`. No evidence artifact was available from that run, so no new source conclusions were drawn.
- To avoid another unbounded run, changed the public audit workflow to use a separate concurrency group, narrowed the targeted identity set to 16 high-value classes (`ob8`, `jjk0`, `vdp0`, `hjk0`, `pb8`, `mod1`, `qau`, `oc8`, `pnb1`, `shk0`, `bue1`, `w6m1`, `si8`, `com.openai.auth.a`, `com.openai.auth.b`, `jbg0`), and imposed a 90-second per-class JADX timeout with fallback retained.
- Workflow change commit: `ae58f18b441d22127cd088ae90732abed35147cc`. New public run: `51770380889` (`https://github.com/webmany1985-a11y/qwen/actions/runs/51770380889`). At the latest check, its public `acquire` job had allocated a runner and was setting up Android build tools; APK reconstruction and the bounded targeted audit were still pending.
- No private workflow was started. No APK build, production auth change, or live login was run. Identity mapping remains unverified until the new artifact is inspected.

- Follow-up checkpoint: run `51770380889` has now completed the public `acquire` job successfully, including APK reconstruction and full SHA/certificate/version verification. Its `audit` job has started; checkout is in progress and the bounded JADX step has not begun yet.

- Additional guardrail commit `42922382e4ccbfe0f0cd96088e0318dfed668625` applies the same 90-second timeout to JADX fallback mode; without it a fallback invocation could still hang indefinitely. This queued public run is `51771010102`; it waits behind run `51770380889` because the audit concurrency group intentionally serializes APK analyses. The active run's targeted step remains in progress, and no new source artifact is available yet.

### 2026-12-25 — native account claim resolved; Consumer mapping still gated
- Public APK audit run `51770380889` produced and uploaded targeted evidence artifact `17843481362` (57,673,053 bytes; SHA-256 `95042df86f27ea8f57cc06fd66de2d91c6b88044ae9d729e1db1ab784fa4c5fe`). Artifact inspection confirms `com.openai.auth.b.a(ob8): String` decodes the required access-token field `ob8.a` and reads JWT claim `chatgpt_account_id`. This is the native ChatGPT account identity used by account-mismatch/workspace-token logic.
- `ob8.p` is separately derived from ID-token `user_id`; it is not the value returned by the native account-ID extractor. Do not use `idToken.user_id` as `grant.accountId`. `com.openai.auth.b.b(ob8): pb8` is a separate profile metadata conversion.
- Evidence proves native extraction behavior, not by itself the Consumer API header contract or cryptographic JWT verification. Before wiring: compare the official Consumer `ChatGPT-Account-Id` requirement with this claim, trace absent/malformed claim handling and relevant callsites, and preserve fail-closed behavior. No fallback to user_id, DeepSeek ID, or host UUID.
- Run `51771010102` audit job `160050725145` is currently in the targeted JADX stage; no run-18 result yet. No production code/test/device/live-auth/APK-release change in this checkpoint.


### 2026-12-25 — public audit run 18 completed; native account claim callsites confirmed
- Public run `51771010102` succeeded end-to-end (acquire `160050412730`, audit `160050725145`) at commit `42922382e4ccbfe0f0cd96088e0318dfed668625`. Targeted artifact `17842674970` was downloaded and inspected; SHA-256 digest reported by GitHub: `eec35e026066e5d8812961e7764790c0fc62c46d76649ee10b31e678fefbc946`. The targeted JADX fallback succeeded; full DEX export was intentionally skipped.
- `com.openai.auth.b.a(ob8)` reads `chatgpt_account_id` from the decoded access-token payload. `ob8.b(..., expectedAccountId)` calls this extractor and compares its result with the expected account ID, confirming the native account-mismatch check. Extraction errors are logged and result in null.
- `ob8.p` is separately derived from ID-token `user_id`; `vdp0.b` uses that value to compare the user identity during lookup-key login. It is not the account ID. This is now supported by callsite evidence.
- Consumer API equivalence and JWT signature/JWKS verification remain unproven. Do not map the claim into `grant.accountId` or the `ChatGPT-Account-Id` header until the exact Consumer endpoint contract is verified. No production implementation or APK/release changed.


### 2026-12-25 — Consumer header trust-boundary comparison
- Current `transport.mjs` sends `ChatGPT-Account-Id` from `grant.accountId`; `adapter-core.mjs` selects a vault record using `getActiveAccountId()` and forwards the stored grant without cross-validating its account ID against the access token. No account-ID derivation is performed in the request path.
- Native APK evidence from run 18 shows first-party code derives its account identity from the access-token `chatgpt_account_id` claim and uses it in an expected-account mismatch check. Therefore DSH's stored grant ID is a security-sensitive trust boundary; an incorrect or stale value could cause the wrong account header to be sent.
- Do not add a bare JWT payload decode in JS as a “verification” fix. Trace the token exchange and Android-backed persistence path to establish where `grant.accountId` originates and whether it is bound to a verified native claim. If not, require a native bridge resolver and fail closed. No code change yet.


### 2026-12-25 — account-scoped vault confirmed; token DTO builders added
- Patch 0128/current store bridge is account-scoped: per-account hashed filename and AndroidKeyStore alias, AES-GCM AAD bound to accountId, and native save/load validation that grant.accountId matches the requested account. Node load/save uses the caller-supplied ID. This confirms encrypted per-account isolation, but **not** active-account selection: OP_IDENTIFY returns only an installation host UUID; the bridge has no account enumeration/selection or verified identity resolver.
- Activated the previously deferred pure OAuth DTO builder from patch 0135 in active assets: `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/token-request.mjs`; added six Node regression tests in `dsh-go-russian/app/tool/engine_auth/chatgpt-consumer-token-request.test.mjs`. Commits `1e9ea2bc5771b0c521361f0fa2c006599d806309`, `e865ad94f711f9f43c44da14739013170fbbc1f5`. Workflow-name trigger adjustment: `685f918285aa2608b0afa621a93742d355680926`.
- CI run lookup did not return a matching run, so no passing test claim is made. Builders do not perform network requests or auth, and do not resolve accountId. DSH OAuth redirect acceptance remains unproven; production login remains disabled until registration/callback and verified native identity binding are established.


### 2026-12-25 — OAuth DTO tests passed on public runner
- Run `51773824277` (commit `685f918285aa2608b0afa621a93742d355680926`) completed SUCCESS: https://github.com/webmany1985-a11y/qwen/actions/runs/51773824277. Node 22 reports 58 tests, 58 passed, 0 failed. New authorization-code/refresh/revoke DTO cases passed alongside the existing Consumer store, transport, adapter and stream suites.
- Scope is strictly pure DTO/unit regression; no live OAuth, redirect acceptance, JWT signature validation, account selection or inference was tested. Do not equate this with a working ChatGPT login.


### 2026-12-25 — expanded native OAuth audit launched
- Public APK workflow now targets 30 native classes, adding the PKCE, OAuth config, token exchange, ID-token validation, token response serializer and callback chain (`v6j1`, `sn8`, `qn8`, `p68`, `k5j1`, `zsq0`, `ib8`, `t9h`, `xsq0`, `r6j1`, `j5j1`, `m5j1`, `WebAuthenticationActivity`). Commit `86e5f06d2ebdb0b0633d96993dd3bf23cb4a2f67`; run `51773992941` is active. It is intended to settle JWT verification and persistence mapping; no new conclusion until the artifact is available.


### 2026-12-25 — run 19 completed; native OAuth callback validation narrowed
- Public run `51773992941` completed SUCCESS (audit job `160058032803`). Targeted artifact `17845185410`, digest `sha256:f82b588db93210207ab9814823f9d5a03ac1036e36451990eb4135b24ec9405d`, was downloaded and inspected. Targeted JADX exported 29 classes; `WebAuthenticationActivity` did not export under the requested target name; full DEX export remained intentionally skipped.
- `zsq0.b` builds the first-party authorization request with code response, PKCE S256, state, nonce, redirect URI, client ID and OpenAI API audience. `sn8/qn8` model the code exchange with client ID, authorization code, verifier and redirect URI. `p68.a` invokes the auth API for code exchange; `p68.b` handles refresh.
- `k5j1` consumes the resulting `ob8` token response and checks the decoded ID-token claims using `v6j1.a`: issuer, subject, audience, azp for multiple audiences, exp (60-second skew), and iat presence. The callback also checks ID-token nonce against the authorization request nonce.
- No cryptographic JWT signature/JWKS check is visible in `v6j1`; it receives decoded claims. This is not proof no verifier exists elsewhere, but signature trust remains unresolved until `pc91` and the token-response path are traced.
- Native identity split is now clear: access-token `chatgpt_account_id` (extracted by `com.openai.auth.b.a(ob8)`) versus ID-token `user_id` (stored as `ob8.p` and used by lookup-key consistency). Never substitute one for the other.
- `jjk0.f` passes the completed token response through native profile conversion and credential-manager persistence. Exact relationship to DSH's vault grant and active account selection is still unknown.
- Next: target `ppk0`, `pc91`, `jbg0`, and the native credential manager to establish signature verification, exact token mapping, and account persistence semantics. No DSH production auth, live login, APK build or release changed.


### 2026-12-25 — next native trust-boundary audit launched
- Workflow commit `a4d54b8609989f419c671decd7b915c69feccdc4` adds `ppk0`, `pc91`, and `lqk0` to the public targeted class audit. Run `51779668983` has started (acquire job `160075928254` in progress).
- This pass is specifically for JWT decode/signature trust, token response field mapping and native credential persistence. Until the artifact is inspected, signature verification and DSH vault identity binding remain open.


### 2026-12-25 — PKCE DTO edge coverage added
- Added boundary tests for RFC 7636 verifier lengths/alphabet and malformed top-level inputs across all three token DTO builders. Commit `a43919c38bf6739b9ac74064a7afba684cb85f52`; Node workflow run `51779991628` started, awaiting test conclusion.
- This remains pure input/DTO validation; it does not advance live OAuth eligibility or grant persistence.


### 2026-12-25 — OAuth DTO edge tests passed
- Public Node 22 run `51779991628` completed SUCCESS; 61 tests passed, 0 failed, 0 skipped. The new RFC 7636 maximum-length and invalid-input boundary cases are green alongside the existing Consumer suite.
- Scope remains unit tests only; no live auth, redirect eligibility, JWT signature verification or account binding is implied.


### 2026-12-25 — public APK audit run 20: JWT parser and native credential boundary
- Public workflow run `51779668983` completed SUCCESS on branch `dsh-go-russian-integration`, source commit `a4d54b8609989f419c671decd7b915c69feccdc4`. APK acquisition and integrity checks succeeded; targeted JADX, redaction and artifact upload succeeded. Audit job `160076140779`; artifact `17846964656`, 57,774,413 bytes, SHA-256 `66492ddb013862bda8505add38a09c4f76b3fc35c609e0c93425a102f8d6b1db`. Artifact downloaded and inspected locally at `/mnt/data/chatgpt-run20-targeted.zip`, extracted to `/tmp/run20`. APK identity remained SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- Direct source finding: `defpackage.pc91.p(String)` splits a JWT into three segments, base64url-decodes the header and payload, parses JSON claims, validates claim types and audience shape, then returns a `jbg0` payload wrapper. In the inspected method it does not decode or verify the signature segment, consult JWKS, or call a cryptographic signature verifier. This proves that this helper is a parser, not a signature verifier; it does not prove that no separate verifier exists elsewhere in the full app/token exchange chain.
- `jbg0.a(String)` reads a namespaced claim from `https://api.openai.com/auth`. `com.openai.auth.b.a(ob8)` uses `pc91.p(ob8.accessToken)` and extracts `chatgpt_account_id`; parse/claim errors yield null. `ob8` separately parses ID-token `user_id` into `ob8.p`; these identities remain distinct.
- `com.openai.auth.b.b(ob8)` is not a token-response-to-vault mapper. It parses access-token claims for profile and MFA metadata, reads ID-token profile claims, and builds a 14-field `pb8` profile object. `jjk0.f` converts `ob8` to `pb8`, then calls the `oc8.e(pb8, account-hint, qb8)` persistence/observation interface. The actual `oc8` implementation and account-selection semantics remain unresolved. `defpackage.ppk0` is an unrelated generic UI/flow holder in this APK mapping; `lqk0` is only an empty subclass of a generic base. Those names are not evidence of token mapping or persistence.
- The audit therefore narrows the trust boundary but does not close it: the visible JWT helper is unverified payload decoding, the native identity extractor returns a claim, and the actual credential store implementation is still to be traced. Do not copy this decoder into DSH or bind an unverified claim to the Android vault key. Keep production sign-in gated.
- Follow-up public audit workflow updated to target the concrete native credential/account collaborators (`ckk0`, `thk0`, `vhk0`, `mmp0`, `xep0`, `z58`, `q7j1`, `m5j1`, `o5j1`, `nml1`, `ite1`, `f851`, `k90`, `hue1`, `mte1`, plus existing onboarding classes). Workflow commit `123c1466cbd6af55ef7ad6d949660e4012275c7f`; the resulting run is expected from the push and has not yet been inspected.
- No production auth code, live login, device mutation, APK build or release was performed. Next: inspect the new targeted artifact for the concrete `oc8` implementation, account registry and any verifier upstream of the token-response model.


### Public APK audit run #21 — 2026-12-25
- Public workflow run `51783326637` completed successfully: acquire and audit jobs both succeeded. Targeted artifact `17849440194` (57,763,622 bytes; SHA-256 `2a2ce8825686e703e30e9398bc8989c071562ddba4ad455a8f57fa30d1d8956f`). Verified official APK identity remains SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Targeted decompilation emitted Java sources for the account/auth collaborators. `oc8` is confirmed to be an interface only, with profile/session callbacks (`e(pb8, String, qb8)`, etc.); this artifact did not identify its concrete implementation. Do not treat the interface as the credential store.
- `bue1` is explicitly `UserAccountRegistry` (`implements o1k0`), not an `oc8` implementation. It holds a `hue1` dependency, exposes account-list selection helpers, filters records by identifier and flags, and contains coroutine operations for account removal/selection. This is a separate account-registry lead; exact persistence backend and mapping to the ChatGPT consumer vault remain unresolved.
- `ckk0` is an auth-flow coordinator (`implements shk0`) with synchronized lifecycle state, cancellation and pending-result handling. It is not by itself evidence of token persistence.
- The 44-class target set produced 43 named Java outputs; `WebAuthenticationActivity` did not decompile under that class name. Full-DEX export remained skipped by workflow design. Next audit should trace `hue1`/registry collaborators and enumerate actual `oc8` implementers from DEX class/interface metadata, rather than guessing from nearby class names.
- No production auth code, live login, APK build or release was performed. Production sign-in remains gated pending verified identity, credential persistence and supported authorization eligibility.


### Public APK audit run #22 — 2026-12-25
- Public workflow run `51784626472` completed successfully; targeted artifact `17848551651` (57,653,818 bytes; SHA-256 `66797a96df45d905dc35db35dab83cc09e42bef26de7b7d7e180d537887ded94`).
- New concrete persistence lead: `hue1` is a `bu6`-backed store constructed with the key `last_logged_out_auth`, serializer `iue1.b`, and the label `UserAccountStore`; it exposes a `w031` flow. This is strong evidence for a DataStore-backed user-account persistence component, but the inspected class alone does not establish that it stores access/refresh tokens.
- `bue1` (`UserAccountRegistry`) directly depends on `hue1`, plus `qsa0`, `zog0`, `do2`, `bs60`, `gi6`, and `sz61`. It filters saved-account records by identifier and flags, chooses an eligible record for selection, and routes removal through a suspend operation with a "Failed to forget the saved account" error path. Its collaborators and record type `mte1` now need tracing.
- `f851` handles remembered-account update after an auth/profile flow: it obtains a `pb8` profile, then invokes `bue1.f(...)` with a `pb8`-based update operation. This supports that registry persistence currently observed is profile/remembered-account state; it does not yet prove token-secret storage or active Consumer grant mapping.
- Run #22 used 18 targets and all produced source; the full-DEX export remained skipped. The new targeted follow-up run #23 is now in progress with collaborators and account-record types added.
- Production sign-in remains gated. Do not equate `last_logged_out_auth` or the remembered-account profile registry with the Consumer token vault until the remaining collaborators and data flow prove the relationship.


### Public APK audit run #23 — account registry and Block Store traced (2026-12-25)
- Public run `51787533733` completed SUCCESS. Acquire job `160101037156`, audit job `160101266992`; targeted artifact `17850930746`, 57,699,314 bytes, digest `sha256:a103100571303ccabe522cd807b28a3606f84ab5fa161685f93d5ff4db0db7fe`. Artifact inspected from `/mnt/data/chatgpt-audit-23-results.zip`, extracted to `/tmp/audit23-results`. Verified base APK identity remains SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- Targeted summary reports 39 class targets (not 40); all 39 emitted Java source. JADX fallback was used for several complex classes. Full-DEX export remained skipped by design.
- `mte1` is a nine-field saved-account record: two required strings, an optional enum-like `kb8`, several optional strings, one boolean flag, and additional optional strings. Its methods implement account matching, eligibility/disabled checks and record equality. The visible record is account/profile metadata, not a token response model; no access/refresh token fields or token persistence are shown in this class.
- `bue1` (`UserAccountRegistry`) reads and updates lists of `mte1` through `hue1`; its update path is driven by `pb8` profile data. The `ob8` token response is an input to one update overload, but the inspected decompilation does not establish that token secrets are copied into the registry. Do not infer token storage from the presence of that parameter.
- `qsa0` is a distinct Android Block Store restoration/deletion helper. It uses key `com.openai.chatgpt.last_logged_out_auth.v1`, serializer for `isa0`, and a no-backup marker file `last_logged_out_auth_block_store_attempt_v1`. Its restore path constructs an `mte1` record from a reduced `isa0` payload; its save path constructs `isa0` from selected `mte1` fields and writes through the Android Block Store abstraction. This is remembered-account restoration metadata, not evidence of access/refresh token persistence.
- `hue1` remains a DataStore-backed `UserAccountStore` using key `last_logged_out_auth`; `w031` is its flow adapter. `zog0` is another `bu6`-backed store but the targeted export did not expose its constructor/configuration, so its data purpose remains unknown. `o1k0` is only a single-method interface; it does not identify a credential vault.
- Result: the traced remembered-account registry and Block Store paths are profile/account metadata and restore-selection mechanisms. They do not close the missing bridge from native OAuth token response to DSH Consumer grant vault or active-account selection. Do not use these records as `grant.accountId`, and do not write tokens into them.
- No production auth changes, live login, device mutation, APK build or release. Next audit: inspect `isa0` plus its serializer, `bu6`/DataStore superclass and `zog0` initialization/callers; then enumerate actual `oc8` implementers or credential persistence implementation from bounded DEX metadata.


### Public APK audit run #24 — DataStore and restore DTO boundary (2026-12-25)
- Public workflow run `51791381678` completed SUCCESS. Acquire and audit jobs completed successfully; audit job `160113514326`. Targeted artifact `17851670206`, 57,634,169 bytes, SHA-256 `504d488972c600e094b153fed6f8ecaccd10d08914f1122cfc9d3954c957a424`. Artifact downloaded to `/mnt/data/chatgpt-audit-24-results.zip`, extracted to `/tmp/audit24-results`. Verified base APK remains SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- All 15 requested classes emitted Java source; JADX fallback was used for `kte1`, `dex`, `tu6`, `ob8`, and `yq81`. Full-DEX export remained skipped by design.
- `isa0` is a five-field Block Store DTO: integer version (default 1), two required strings, optional `kb8` enum and optional string. This matches the already-traced reduced remembered-account restoration payload; it is not an OAuth token response or a Consumer grant.
- `iue1` is a JSON normalization/migration adapter for a list of `mte1` account records. It unwraps an `accounts` property, accepts a singleton legacy object, and filters JSON null entries. It does not reveal token persistence.
- `bu6` is a thin DataStore wrapper over `vjw0`: it prefixes the persisted key with `global_` and passes the supplied serializer/default value. This confirms the storage abstraction but not the contents of every subclass. `hue1` remains the known `UserAccountStore/last_logged_out_auth` instance. `zog0` is another `bu6` subclass implementing `djo0` and `o1k0`, but its target source exposes no fields or purpose; do not label it a credential vault without its constructor/callsite.
- `pb8` is a 14-field profile/account metadata object. `oc8` remains an interface whose methods accept profile/session metadata; no concrete implementation or token-vault write path was identified in this run. `ob8` still parses ID-token `user_id` into a separate identity property; it must not be conflated with access-token `chatgpt_account_id` or inferred as the Consumer grant's canonical account key.
- `tu6` is a generic file/stream helper with coroutine/provider-factory overloads, not an account credential store. `dex` is a Google Play Services Block Store availability/read wrapper. These names do not establish OAuth credential storage.
- Net result: this run further separates DataStore account metadata, Block Store restoration metadata, and the still-missing OAuth-token-to-Consumer-vault bridge. No native credential-store implementation, canonical active Consumer account selector, or verified account-ID mapping was found. Keep production sign-in gated; do not reuse profile/restore DTOs as `grant.accountId`.
- No production auth changes, live login, device mutation, APK build or release. Next audit targets the underlying `vjw0` DataStore implementation and its constructor/configuration, plus the registry/store collaborators that may reveal the purpose of `zog0` and concrete `oc8` implementers.


### Public APK audit run #25 — DataStore implementation boundary (2026-12-25)
- Public workflow run `51795138567` completed SUCCESS on the public `qwen` repository; acquire job `160125297160`, audit job `160125474580`. Targeted artifact `17853190397`, 57,643,474 bytes, digest `sha256:abb9d789e5a256707aa438193491094f71d5321a11d6d2770581c676f45ea335`; downloaded to `/mnt/data/chatgpt-audit-25-results.zip`, extracted to `/tmp/audit25-results`. APK identity remains SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- All 17 requested classes emitted Java source; JADX fallback was needed for `vjw0`, `bue1`, `qsa0`, `mte1`, `dex`, and `ob8`. Whole-DEX export remained skipped by design.
- `vjw0` is the generic serialized PreferenceStore/DataStore implementation behind `bu6`. It receives a serializer and default object from its caller, constructs a DataStore flow using the supplied key, and exposes read/update operations. It does not itself define an OAuth token schema or account selection. `bu6` prefixes keys with `global_` and forwards the serializer/default; therefore subclass semantics depend on their constructor callsites.
- `au6` is only a dependency bundle (store context, `gi6`, and `zr00`); `zr00` supplies coroutine dispatcher/context dependencies. Neither reveals a credential format.
- `zog0` is an empty subclass of `bu6` implementing `djo0` and `o1k0`; its own decompiled class has no fields, constructor configuration, serializer, or key. The interface methods mean it is a read/update PreferenceStore, not proof of a credential vault. Its instantiation/callers remain unknown, so no token-storage claim is justified.
- `djo0` and `o1k0` are generic PreferenceStore read/update interfaces. This explains the previously observed store abstraction but does not identify the data held by `zog0`. `hue1` remains the only identified concrete subclass with a known key/serializer: `last_logged_out_auth` and remembered-account metadata.
- Net result: run #25 confirms the storage engine is generic and caller-configured; it does not close the native OAuth token persistence path, active Consumer account selector, or verified identity-to-vault mapping. Do not write credentials into `zog0` or any remembered-account store based on this evidence.
- No production auth changes, live login, device mutation, APK build or release. Next: targeted audit of native DEVICE_KEY/DPoP key-manager classes and exact consumer request-signing callsites; keep production sign-in gated until trusted account identity and request proof semantics are established.


### Public APK audit run #26 — native DPoP signing-key lifecycle (2026-12-25)
- Public workflow run `51796887800` completed SUCCESS; acquire job `160130851956`, audit job `160131049781`. Targeted artifact `17853307922`, 57,603,714 bytes, digest `sha256:7cb4cf98cc09b2097e81aeec3c8f0a2bba6ec66f0fd7e0d977a7b3d69453d135`; downloaded to `/mnt/data/chatgpt-audit-26-results.zip`, extracted to `/tmp/audit26-results`. All six target classes emitted Java source (fallback JADX for `nve1`, `oy2`, `ix61`, `dik0`). APK identity unchanged: SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`.
- `py2` is the synchronized key-pair manager facade. Given a string alias, it asks the backing `g73/gax` provider for an existing KeyPair; if absent it creates/persists one, and returns `oy2(alias, keyPair, cryptoExecutor)`. Its lookup-only method returns null when no key exists; deletion removes by alias.
- `oy2` binds a stable alias to a Java `KeyPair`. It can sign a supplied structured payload through the crypto executor and can produce a lookup-key challenge response from a canonical 32-byte base64url nonce, returning the public P-256 JWK plus signature. This is native key-handle/signing behavior, not an account identifier.
- `dik0` is explicitly named/logged `LoginAuthSigningKeyManager`. It creates a DPoP key alias as `openai.login.dpop.<UUID>`. For a remembered account it looks up the saved account record's field `mte1.i` and attempts to reopen the corresponding key; if absent/unavailable it falls back to a newly generated alias. This proves native login DPoP keys are addressed by a dedicated persisted key alias associated with remembered-account metadata, not by using the raw ChatGPT account ID as the alias.
- `ix61.g()` is the UUID-producing helper used in that alias construction. The result is installation/flow key-handle material, not proof of the canonical ChatGPT Consumer account ID.
- `nve1` is a signing/proof coordinator around `py2` and the crypto executor. It caches/invalidates an in-memory signing-key result and returns a structured result from a signing operation; its helper callbacks and exact proof serialization still need targeted inspection before mapping to DSH's DPoP transport.
- Important boundary: this run identifies native login DPoP key alias lifecycle, but does not yet prove the backing `g73/gax` persistence implementation, whether DEVICE_KEY and DPoP share the same KeyPair/alias in a given flow, or which resource endpoints require DPoP. It does not justify wiring the current DSH account-scoped DPoP store directly to the native alias.
- Production gap remains: DSH `transport.mjs` still does not call `store.dpop.createProof()` or emit a DPoP header; native proof payload/endpoint semantics must be traced first. No production auth changes, live login, APK build or release.
- Next: trace `gax` backing store and the native proof callback/DTO classes (`sje1`, `unw`, `yes0`, `l171`, related lambdas), then follow the native callsites to establish proof format and request coverage.


### Public APK audit run #27 — AndroidKeyStore and DPoP signing boundary (2026-12-25)
- Public run #27 completed successfully: https://github.com/webmany1985-a11y/qwen/actions/runs/51810834826. Targeted artifact ID 17858208290, SHA-256 `6d054927f8ea73a8b0a674451de444bc2400b7be435cfe987c4f4156dbf8dbf7`. All 19 requested classes emitted Java source (fallback used for several complex classes). Pinned APK identity remains package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- `gax` is the concrete Android Keystore provider behind `py2`: it opens `AndroidKeyStore`, enumerates aliases, retrieves a `PrivateKeyEntry`, generates EC keypairs under caller-supplied aliases using `secp256r1` and SHA-256, and deletes aliases. This confirms native DPoP signing keys are persisted in AndroidKeyStore, not SharedPreferences/DataStore. The DPoP EC keygen spec enables sign/verify; it does not set user-authentication-required on this EC key. A separate AES-GCM helper in the same class does require user authentication/biometric enrollment invalidation; do not conflate that AES path with the DPoP EC key.
- Native DPoP proof callsite is now partially reconstructed. `nve1` delegates to `jy2` with callbacks; its request callback resolves the remembered key alias, retrieves the KeyPair from AndroidKeyStore, derives the URL scheme and canonical request URL, validates host/port, obtains HTTP method and request headers, then calls `vk1.L(keyPair, request, timestamp, ...)`. The callback returns a signed result wrapper. This establishes that proof generation is request-bound (method/URL/headers), not a bare nonce signature.
- `sje1` is the normalized request descriptor passed into signing: URL components, HTTP method/port-related data, request headers and optional metadata. `l171` is a compact signed-result holder: it stores a string plus timestamp; its `b(signatureBytes)` forms a second string by appending a dot and base64url-encoded signature bytes. `tnw` carries that compact string and timestamp. `c171` carries signing context plus bytes; `unw` carries outcome/status metadata. These class shapes alone do not prove the final wire header name or exact serialized JWT claims.
- `oy2` lookup-key challenge signing is a separate operation: it accepts a canonical base64url 32-byte nonce, derives a P-256 JWK, signs the nonce and returns `fxk0`. Do not reuse this lookup-key response as the DPoP request proof.
- Important unresolved point: `vk1.L` is the next critical signer implementation. The exact signed bytes/claims, signature algorithm/encoding, DPoP header placement, and which endpoint families invoke this request-bound signer remain unverified. No transport patch is justified yet.
- Next audit targets: `vk1` and its request/proof serialization collaborators, plus the caller that attaches the returned `tnw` value to HTTP requests. Continue tracing endpoint coverage before changing DSH transport.


### Public APK audit run #28 — DPoP compact signing input (2026-12-25)
- Public workflow run #28 completed successfully: https://github.com/webmany1985-a11y/qwen/actions/runs/51841330597. Targeted artifact `17870793203` (SHA-256 `74263fba29c41c0105a61d1b26f3b176a5d92d68e92f7953f0d3299e0ebffacb`). Verified APK remains `com.openai.chatgpt` 1.2026.342 / versionCode 2634224 / SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- `vk1.L` is now decoded. It generates a fresh UUID-like `jti`, builds a public-key header DTO from the request KeyPair's EC public JWK, and builds a request payload DTO from HTTP method, canonical `scheme://host/path`, optional access-token string hash (SHA-256 then base64url), and timestamp. The two DTOs are serialized separately, base64url-encoded, and concatenated with a dot to form the signing input. The final compact value is that input plus a dot and base64url-encoded signature bytes via `l171.b`. This is a JWT-shaped, request-bound proof construction; the exact JOSE field names, algorithm identifier and payload claim names still require the DTO/serializer audit.
- `fbd` supplies request-derived method, URL, headers and optional token-like value to `vk1.L`; `nve1` then signs the returned preimage with the selected AndroidKeyStore key and wraps the result in `tnw`. `p171` is a keypair + signing-input byte array + context holder. This is separate from the lookup-key nonce signature in `oy2`.
- Still unproven: where `tnw` is attached to an outgoing HTTP request, the actual header name, endpoint coverage, nonce handling, and exact DTO JSON field names. Do not yet add a guessed `DPoP` header or apply the proof to every endpoint. The next audit targets the DTOs `qby0`/`tby0`, the `jy2` coordinator, `o171` result flow and request adapter collaborators.


### Public APK audit run #29 — DPoP DTO and request-context trace (2026-12-25)
- Public workflow run [#29](https://github.com/webmany1985-a11y/qwen/actions/runs/51843944646) completed successfully. Acquire job `160280913294`, audit job `160281121948`; targeted artifact `17871749793`, 57,732,843 bytes, SHA-256 `137823cf9f0b47bd48a86c0af6df83d6a68f0818e6a03bc523cadc7dfdeb807a`. The original verified base APK identity remains unchanged: `com.openai.chatgpt` 1.2026.342 / versionCode 2634224 / SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Targeted JADX emitted 27/27 requested classes (fallback used for complex classes); whole-DEX export was skipped by workflow design.
- The DTO constructors now establish the JOSE header defaults exactly: `qby0` defaults `typ=dpop+jwt`, `alg=ES256`, and contains the public EC JWK object. `tby0` contains five fields passed in this order: HTTP method, canonical HTTPS request URI, timestamp, a nullable token hash, and a fresh UUID-like identifier. In `vk1.L`, the token hash is SHA-256 then base64url; the identifier is freshly generated for each proof. The serializer companions are `oby0` and `rby0`; their serialized JSON property names still need to be read from those companion serializers before writing a byte-compatible DSH proof.
- `fbd` is a request-signing callback: it validates request host/port, extracts request URL/method/headers and an optional token-like value, invokes `vk1.L`, then packages the signing input and KeyPair for the native signer. `nve1` signs that preimage and wraps the resulting compact proof in `tnw`. This confirms the proof is constructed for a concrete request context, not as a generic static token.
- The inspected `u81` export includes a lookup-key challenge signing callback that also invokes `vk1.L`, but this callback alone does not establish which consumer resource requests receive a DPoP header. The returned `tnw` header-attachment callsite and endpoint coverage are not yet identified. Do not add a guessed header to every request. Next targeted trace is serializer companions `oby0/rby0` plus the HTTP request adapter/interceptor that consumes `tnw`.
- This run closes the exact JOSE header defaults and token-hash construction, but does not yet close wire JSON claim names, proof header attachment or endpoint coverage. No live login/inference or APK build was performed.


### Continuation checkpoint — public APK audit run #30 started (2026-12-25)
- Verified branch HEAD is `8a3f5d01967a79c651599d1eeff6f7df15b50650` (message: inspect native DPoP JSON serializers); repository remains public `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`.
- Push-triggered workflow run #30: `51846770579`, https://github.com/webmany1985-a11y/qwen/actions/runs/51846770579. Acquire job `160290017767` completed SUCCESS, including reconstruction of the pinned APK parts and APK hash/certificate/package/version checks. Audit job `160290218517` was still running at this checkpoint; step 7 (targeted JADX export) remained in progress. No artifact/result from this audit has yet been claimed.
- Run #30 targets serializer companions `oby0/rby0` plus DPoP and request-adapter collaborators. The active DSH branch still has no production `provider.mjs`; current consumer tree contains adapter-core, transport, store, token-request, conversation, SSE and usage modules. The startup gate/host registration path therefore remains incomplete.
- Current transport still sends Bearer + `ChatGPT-Account-Id`, obtains Sentinel requirements token and streams conversation, but has no confirmed DPoP proof/header integration. Do not add a guessed DPoP header or apply it to all endpoints before run #30 and caller/endpoint coverage evidence are inspected.
- No production code, device state, APK installation, login, inference or release was changed/performed in this checkpoint. Next: finish run #30, download/inspect its redacted artifact, extract exact serializer JSON keys and trace the consumer of `tnw` to identify header attachment and endpoint coverage; then implement only confirmed DPoP wiring and tests.


### DEVICE_KEY response DTO added to the active consumer asset tree (2026-12-26)
- Promoted the previously deferred, source-derived patch 0134 into active files: `dsh-go-russian/app/assets/engine/auth/chatgpt-consumer/device-key.mjs` and `dsh-go-russian/app/tool/engine_auth/chatgpt-consumer-device-key.test.mjs`.
- The pure builder validates the outer `DEVICE_KEY` envelope, the six signed challenge fields, P-256 public JWK coordinates, and 64-byte JOSE-format device signature, then emits the native three-field response contract: `publicKey`, `challenge`, `deviceSignature`. It copies only approved public DTO fields and preserves the server-signed challenge envelope rather than rewriting it.
- Commits: implementation `d379cbdc669fd6c818b7acb78a84346d448365e1`; regression tests `08167a7414f13d67789d70cc74ba3e1963b4be41`.
- This is a pure DTO builder, not a live challenge signer or auth coordinator. The exact native signing preimage and DEVICE_KEY key lifecycle are still unresolved; no claim is made that the new helper is wired into login. The ChatGPT consumer Node test workflow is configured for these paths, but no run was returned for the two commits at the time of this checkpoint, so test success is not claimed.
- Public APK audit #30 remains in progress at the targeted JADX export step. No APK build, install, live login or inference was performed.


### DEVICE_KEY DTO regression CI — passed (2026-12-26)
- The active ChatGPT Consumer test workflow ran on the DEVICE_KEY helper/test commits: run `51848635510`, https://github.com/webmany1985-a11y/qwen/actions/runs/51848635510. Node 22 job `160295994393` completed SUCCESS.
- Full job log confirms `# tests 67`, `# pass 67`, `# fail 0`, `# skipped 0`. This includes the new DEVICE_KEY DTO tests plus the existing Consumer store, transport, adapter, SSE, usage and token-request regressions.
- This validates the pure response DTO contract only; it does not validate native signing, live login, DPoP transport, or an Android APK. Audit #30 remains separate and was still in its targeted JADX step at last check.


### Public APK audit run #30 — exact DPoP JSON serializer contract (2026-12-26)
- Public audit run #30 completed SUCCESS: https://github.com/webmany1985-a11y/qwen/actions/runs/51846770579. Acquire and audit jobs passed; targeted artifact `17872776954`, 57,742,769 bytes, SHA-256 `304bb66bc2d8fbce5c966dbde38d5bb9df37bda609727d752ee9cc9fdbd8e931`. Verified base APK remains `com.openai.chatgpt` 1.2026.342 / versionCode 2634224 / SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Targeted artifact exported all 31 requested classes (fallback used for complex classes); whole-DEX export was skipped by workflow configuration.
- Serializer `oby0` confirms JOSE header JSON keys and order: `typ`, `alg`, `jwk`; defaults are `dpop+jwt` and `ES256`, and `jwk` is required. Serializer `rby0` confirms payload keys and order: `htm`, `htu`, `iat`, `jti`, optional `ath`. This closes the exact serialized claim names that were unknown after run #29. Optional `ath` is omitted when null; when present it is the base64url SHA-256 hash of the access-token string.
- Request signer trace: `fbd` selects the signer key by the key alias held in the native AccessToken object, validates request URL/host/port context, calls `vk1.L`, and returns a signing preimage + key pair. `nve1` signs that preimage with AndroidKeyStore and produces the compact JWT carried by `tnw`; its result is wrapped in `unw`. `zp` identifies an AccessToken carrying an optional DPoP signer. The 31-class artifact still does not expose the HTTP adapter/interceptor that consumes the returned `tnw`; the exact wire header attachment and endpoint coverage remain open. No DPoP header has been guessed or applied indiscriminately.
- The active DSH branch now has `dpop-proof.mjs`, a small facade that validates request context, strips query/fragment from the RFC 9449 `htu`, and calls the existing AndroidKeyStore bridge with `accountId`, `htm`, `htu`, `iat`, `jti`, and optional `accessTokenForAth`. It intentionally does not attach a header or call the helper from transport until endpoint coverage is established. Implementation commit `e218bcce829ee984c72af2e425f9a1af52e7ca27`; tests commit `e5234fb56c61ad80e2b84c688e0290977f7e64bd`. Node regression workflow run `51848953296` was in progress at checkpoint; no pass claim yet.
- No production provider registration, OAuth coordinator, live login/inference, APK build/install or release was performed. Next: finish the new Node run; expand the APK trace around `nve1.c`/AccessToken consumers to identify the native HTTP interceptor and DPoP header placement, then wire only the confirmed request classes.


### Request-bound DPoP facade regression CI — passed (2026-12-26)
- Public Node 22 workflow run `51848953296`, https://github.com/webmany1985-a11y/qwen/actions/runs/51848953296, completed SUCCESS. Job `160297017953` reports `# tests 72`, `# pass 72`, `# fail 0`, `# skipped 0`.
- The new request-bound DPoP facade tests cover URL normalization (query/fragment removed from `htu`), uppercase method, Unix-seconds `iat`, generated `jti`, opt-in `ath`, invalid request context and native signer failure handling. The helper is deliberately not yet wired to transport; endpoint coverage and the native HTTP header consumer are still under audit.

### Full APK source trace enabled on public workflow pushes
- Workflow commit `5cffe9d40b52ac7d27e53b14102382f43c18eb80` changes the public APK audit's push profile to `full` while retaining the selectable `identity/assets/targeted/full` profiles for manual dispatch. This enables whole-DEX source export and embedded asset indexing for the next request-interceptor trace.
- Full run `51849089097`, https://github.com/webmany1985-a11y/qwen/actions/runs/51849089097, was in progress at checkpoint. No full-source artifact or result is claimed yet.


### DEVICE_KEY signing preimage confirmed from the existing native bridge patch (2026-12-26)
- Re-inspected the active patch 0126 implementation rather than inferring the signature input: it decodes the canonical 43-character base64url lookup-key challenge into exactly 32 raw bytes and signs those raw bytes with the AndroidKeyStore P-256 key. The returned JOSE signature is fixed-width 64-byte `R || S`, base64url-encoded alongside the public JWK. This confirms the bridge's current `signDeviceChallenge(accountId, challenge)` shape is consistent with the patch's native signing preimage.
- The full outer signed challenge envelope is still passed unchanged into the response DTO builder; only its inner `challenge` nonce is the device-signature preimage. This does not imply the server-provided challenge signature is locally re-created or replaced.
- Boundary: patch 0126 remains a patch in the repository's patch series; this note verifies the patch's implementation contract, not that a built APK currently contains it. The next full APK audit is intended to trace the native request interceptor and DPoP header usage.


### DPoP facade validation tightened; CI fixture corrected (2026-12-26)
- Tightened `dpop-proof.mjs` to match native bridge constraints before IPC: account ID maximum 1024 characters, `includeAth` must be a boolean, and `jti` rejects ASCII control characters and DEL. Commit `8626be169ff556f280bf5174a6efab70c04d6fc5`.
- First regression run `51849574181` exposed one test-fixture error, not a production failure: the NUL test used a literal backslash-u sequence, so the string contained printable characters. Corrected the fixture to contain an actual NUL. Fix commit `87b5e2ad04f72399da636f733442e7917f95f862`; rerun `51849759484` was queued/in progress at checkpoint. Do not claim the new test has passed until its run concludes.

### Full-source APK audit: failure isolated and workflow made resilient (2026-12-26)
- Full-profile run `51849089097` verified the APK and exported manifest/embedded assets, but its all-DEX JADX step exited nonzero on the first DEX after JADX reported 322 per-class decompilation errors. Because the shell used `set -e`, later DEX files and the source-export script never ran. The artifact therefore contained APK/asset evidence but no exported Java source; it is not a successful full-source audit.
- Fixed the public workflow: each DEX now records JADX exit status and emitted Java-file count, continues even when JADX reports per-class errors, and runs the priority source exporter if any Java sources were emitted. Added `full-decompile-summary.txt` to the redacted artifact. Commits `2eb2b110721c86ac34925a8159433e1db6fe6b5c` and `ab62be9c5074ca6a145105957823c844bf005f5c`.
- Retry run `51849705182` is in progress on the public branch. Its acquire job succeeded; audit job is running. No decompilation/source-export success is claimed yet.
- No production transport DPoP header, provider registration, OAuth coordinator, APK build/install or live inference was changed/performed in this checkpoint.


### DPoP facade validation regression CI — passed (2026-12-26)
- Corrected run `51849759484`, https://github.com/webmany1985-a11y/qwen/actions/runs/51849759484, completed SUCCESS on Node 22: `# tests 73`, `# pass 73`, `# fail 0`, `# skipped 0`. This includes the new NUL/control-character, account-ID length and strict boolean-option checks.
- Full APK source retry `51849705182` passed acquisition and APK/asset checks; the all-DEX JADX/source-export step is still running. No result or source trace claim yet.
