# DSH ChatGPT consumer checkpoint — 2026-12-19

## Goal
Deliver the original DSH Go Android app with a native ChatGPT consumer sign-in and subscription-backed chat provider. Keep consumer login, DPoP, account persistence, conversation transport, streaming, quota and models as real implementations. Do not substitute SIWC/Anonymous, Codex or API-key access.

## Repository state
- Main patch repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Verified HEAD: `c3301a0bfcf0360e8cda3f787722fa2dfe004957`
- Current branch HEAD after checkpoint creation: `58af1f956000b1b30cf6ccf9ebd086d370f23d59` (checkpoint-only commit; code tree unchanged).
- Pinned DSH source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`
- Evidence mailbox/workflow repository: `webmany1985-a11y/telefon-kanal`, branch `main`
- Pinned original ChatGPT APK SHA-256: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`
- 122 ordered patches are present, numbered 0001–0122. The workflow count and loop are both 122.

## Implemented code
- Patch 0121: localized flow helper filter covers Cyrillic and CJK; secret prompt regression expectation is hidden for untranslated English helper. The workflow's semantic-anchor handler preserves the filter and inserts the Russian helper test.
- Patch 0122: `ChatGptDpopKeyStore.kt` creates per-account AndroidKeyStore P-256 keys, returns public EC JWK coordinates, signs ES256 input and converts DER ECDSA signatures to JOSE R||S. Account aliases use SHA-256 of account ID; private key is never exported. Includes JVM unit tests for DER conversion, alias separation, coordinate padding and malformed DER rejection.
- Workflow adds `:app:testArm64DebugUnitTest --tests io.github.ccch1mneyyy.dsh_app.runtime.ChatGptDpopKeyStoreTest`.
- This is only the key primitive. There is no consumer vault/socket bridge, Node client, DPoP proof builder, auth provider, token/refresh DTOs, conversation transport, SSE, quota mapping or model catalog yet.

## Latest CI
- Run `50539381381`, code SHA = checkpoint HEAD, job `155943498683`: 122 patch apply passed; Android Kotlin compile, DPoP unit test, API tests, UI tests and prompt regression pending at checkpoint creation.
- Run `50538408890`, code SHA `2b4a247936102817110fd2bc9d5608713863a7b7`: 122 patches applied; Android Kotlin source compilation passed; DPoP unit test failed to compile because patch 0122 test hunk declared 51 lines but contained 52, dropping the final closing brace. Fixed patch header to `@@ -0,0 +1,52 @@` in commit `c3301a0bfcf0360e8cda3f787722fa2dfe004957`. The current run 50539381381 must verify the fix.
- Run `50538187840`: Kotlin compilation and API contract tests passed; prompt regression test failed to load because a workflow write used literal backslash-n, producing `Missing definition of main method`. Corrected to actual newline escaping in workflow commit `d2df4384bf72559b4fb16331052a9c29639caff2`. Current run 50539381381 includes both the newline fix and the corrected 0122 hunk.
- Run `50539157003` was started before the 0122 hunk count fix; it may fail at the DPoP test step and is superseded by 50539381381.
- Earlier run `50440565171` applied 121 patches and compiled Kotlin/API successfully; full subscription UI diagnostic reported 33 passed / 9 failed. Targeted secret prompt test originally had a stale expectation that English helper text remained visible. These legacy diagnostic failures are tracked separately.

## Verified APK evidence
All three ZIP artifacts matched their GitHub SHA-256 digest and passed ZIP integrity checks. Their source indexes verified:
- Run #25 `50137938608`, artifact `17154789520`, ZIP SHA-256 `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1`, source 16/16.
- Run #26 `50148131423`, artifact `17161542784`, ZIP SHA-256 `d7e9f80e7dbff5c9cb0141e2d795274d6126e07ef8c0426b641fcca8739f37d9`, source 31/31.
- Run #27 `50377017667`, artifact `17265792534`, ZIP SHA-256 `3930ae9c9a4a25171e4761a510a84fbcc44dab13e19d9275f53d8e3e8e16e7e1`, source 29/29; unqualified `AuthError` target absent, actual class reference `com.openai.auth.AuthError`.

Confirmed from serializers:
- DPoP header: `typ=dpop+jwt`, `alg=ES256`, required `jwk`.
- JWK: `kty=EC`, `crv=P-256`, `x`, `y`.
- Payload: required `htm`, `htu`, `iat` long, `jti`; optional `ath`.
- Signing input is UTF-8; compact JWS appends Base64URL signature. `iy2` retries once after `InvalidKeyException`; `SignatureException` retry is feature-flag gated.
- `ob8` derives `user_id` and expiry from access JWT; `ob8.n` carries DPoP alias. `ci8.E(alias)` resolves signer through `py2`, raising `SigningKeyUnavailable` for absent alias; `ci8` persists per-account `key_pair_alias`. `ci8` source is partial (JADX auto exit 3).
- `ib8` confirms native authorize URLs `https://auth.openai.com/api/accounts/authorize` and alternate `https://auth.api.openai.org/api/accounts/authorize`, plus declared scopes.
- `vav.j` checks HTTPS `android.chat.openai.com:443` and path prefixes `/backend-api` or `/backend-anon`; this is an origin guard, not proof of the main request route. `vav.b` invokes a header callback; `zbt` has an `x-conduit-token` header path. Exact callback provenance/values remain open.
- Exact production values/rules for `htm`, `htu`, `iat`, `jti` and `ath` inclusion are not yet established.

## Ongoing read-only audit
- Fixed `telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` in commit `a5bef5bca3848451a100fadd987aea06abd87619`: fallback now runs on any nonzero auto-decompile exit, even if partial Java exists. Expanded default targets to 57 classes, including `gax/py2/jan1/oy2/jy2`, native auth serializers and conversation header callsites.
- Run `50539035860` was in progress in target decompilation at last poll. Verify its artifact digest, ZIP, base APK hash and every source index hash before using it. Fallback sources take precedence over partial auto sources for affected classes.

## Files to consult first
- `providers/chatgpt/PROGRESS.md`
- `DSH-SESSION-LEDGER.md`
- `docs/DSH-CHATGPT-CONSUMER-IMPLEMENTATION-DESIGN-2026-12-17.md`
- `docs/session-log/2026-12-19-chatgpt-dpop-artifacts-and-first-implementation.md`
- `dsh-go-russian/patches/0122-chatgpt-dpop-keystore-primitives.patch`
- `.github/workflows/dsh-go-russian-apply.yml`

## Immediate next actions
1. Poll run `50539381381`. If compile/test fails, capture the exact error, fix the patch/source, and rerun. Verify DPoP unit tests, prompt test and Russian helper test.
2. Poll read-only APK audit run `50539035860`. Inspect fallback outputs for `gax/py2/jan1/oy2/jy2`, `gcp0/vn8/un8/mte1/td8/gg8/ug8`, `l9c/txq/whu/lnb`, and quota/model serializers.
3. After patch 0122 passes, implement a separate native consumer store bridge: per-account encrypted grant storage, DPoP key operations, authenticated local socket, Node client, lifecycle wiring and tests. Do not reuse SIWC namespace or storage keys.
4. Implement DPoP proof construction only after claim-value and `ath` rules are directly confirmed from fallback source.
5. Continue native first-party auth only after DTO serializers, request/response transitions and account-state handling are directly verified.
6. No live OpenAI request without the user's explicit approval. No APK install, phone/account/settings changes without explicit approval.

## Safety and verification state
- No APK packaged or installed.
- No phone, account, region, time, network or VPN settings changed.
- No live OpenAI requests sent.
- No tokens, cookies, passwords or private keys saved in this checkpoint.
- Do not claim native consumer login or DSH completion.


## First message for the next chat

Continue DSH from this checkpoint; do not restart the research. First verify current branch HEAD and the latest states of runs `50539381381`, `50539157003`, and `50539035860`. The last code-bearing checkpoint SHA is `c3301a0bfcf0360e8cda3f787722fa2dfe004957`; commits after it are documentation-only. Confirm the corrected 0122 test hunk, finish the DPoP unit and prompt regression tests, then inspect the Run-31 fallback artifact. Continue with the native consumer store bridge only after those checks; no live OpenAI requests or device changes without explicit approval.
