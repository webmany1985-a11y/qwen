# ChatGPT consumer APK evidence refresh and DPoP primitive milestone

Date: 2026-12-19  
Repositories:
- Evidence mailbox: `webmany1985-a11y/telefon-kanal`, branch `main`
- DSH patch pipeline: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`
- Pinned DSH source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Evidence artifact integrity

Three read-only artifacts were downloaded from completed GitHub Actions runs. All three contain the same pinned official APK, SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

| Evidence run | Artifact ID | ZIP SHA-256 | Source index |
|---|---:|---|---:|
| Run #25 / 50137938608 | 17154789520 | `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1` | 16/16 |
| Run #26 / 50148131423 | 17161542784 | `d7e9f80e7dbff5c9cb0141e2d795274d6126e07ef8c0426b641fcca8739f37d9` | 31/31 |
| Run #27 / 50377017667 | 17265792534 | `3930ae9c9a4a25171e4761a510a84fbcc44dab13e19d9275f53d8e3e8e16e7e1` | 29/29 |

For every ZIP: GitHub artifact digest matched the downloaded ZIP SHA-256 and `unzip -t` passed. Run #27 requested 30 targets, but `AuthError` was not found under the unqualified name; its source log says `Input class not found: AuthError`. The real class is referenced as `com.openai.auth.AuthError`. All 29 emitted source hashes match the artifact index.

## Confirmed DPoP serialization

Direct source in Run #25 and Run #26 confirms the official protected header and payload field names:

- Header serializer `oby0` and model `qby0`: `typ`, `alg`, `jwk`; defaults are `dpop+jwt` and `ES256`; `jwk` is required.
- Public JWK model `g150`: defaults `kty=EC`, `crv=P-256`; public coordinates are `x` and `y`.
- Payload serializer `rby0` and model `tby0`: required `htm`, `htu`, `iat` (long/integer), `jti`; optional `ath`.
- `l171.a()` returns the signing-input string as UTF-8 bytes. `l171.b(signature)` forms the compact value as signing-input, dot, and Base64URL signature.
- `iy2` calls `jan1.n(signingInputBytes, keyPair)`. It retries once after `InvalidKeyException`; retry after `SignatureException` is feature-flag gated. Cancellation is rethrown. This establishes local signing retry behavior, not a network retry.

The exact production rules for constructing `htm`, `htu`, `iat`, `jti`, and when `ath` is included remain open. DTO field names/types alone do not authorize inventing those values.

## Account/key lifecycle evidence

Run #27's `ci8` source is partial (`auto_exit=3`) but provides useful account-repository evidence:

- `ob8` derives `user_id` from the access-token JWT and derives expiry from its `exp` claim.
- `ob8.n` carries a DPoP key alias; `ci8` persists per-account credential preferences including `key_pair_alias`.
- `ci8.E(alias)` resolves the signer through `py2` and returns `SigningKeyUnavailable` if the alias is absent.
- `ci8.g(Set)` is an unused-key cleanup path that delegates key deletion to `py2`; its full cleanup semantics need direct source verification because this class did not decompile cleanly.
- `ib8` directly confirms the authorize endpoint `https://auth.openai.com/api/accounts/authorize`, an alternate `https://auth.api.openai.org/api/accounts/authorize`, and the declared OpenID/email/profile/offline_access/model/organization scopes.

Run #27's `vav.j` checks HTTPS, port 443, host `android.chat.openai.com`, and path prefixes `/backend-api` or `/backend-anon`. This is an origin guard, not proof of the main request route or server acceptance. `vav.b` invokes a header callback (`lnb`) and `zbt` has a branch that adds `x-conduit-token`; the callback argument provenance and exact main-send header values remain open.

## Decompilation quality correction

The Run #27 artifact contains partial Java for `ci8`, `jav`, `wt11`, `tp`, `md8`, and other targets with nonzero JADX exits. The previous evidence workflow ran fallback only when no Java file was emitted, so these partial sources were not accompanied by fallback output.

Fixed `.github/workflows/chatgpt-apk-targeted-analysis.yml` in `telefon-kanal` commit `a5bef5bca3848451a100fadd987aea06abd87619`: fallback now runs when auto-decompilation exits nonzero even if a partial Java file exists; the default target set was expanded to 57 classes, including missing DPoP key helpers, first-party serializers, conversation header callsites and usage/model DTOs. New evidence run `50539035860` was queued at last poll. Do not treat it as completed until its artifact and source hashes are verified.

## DSH implementation milestone

Added active qwen patch `0122-chatgpt-dpop-keystore-primitives.patch`:

- `ChatGptDpopKeyStore.kt` creates per-account AndroidKeyStore P-256 keys, returns only public EC JWK coordinates, signs ES256 input and converts DER ECDSA signatures to JOSE 64-byte R||S; it supports per-account key deletion.
- Account aliases use a SHA-256 digest of the stable account identifier; the private key is never exported.
- `ChatGptDpopKeyStoreTest.kt` covers DER conversion, alias separation, unsigned coordinate padding and malformed DER rejection.
- qwen workflow was increased to 122 active patches and now has a targeted Gradle test step for this test class.

Verification is pending. Run `50538408890` / job `155940437504` / source SHA `2b4a247936102817110fd2bc9d5608713863a7b7` applied all 122 patches successfully and is still compiling Android Kotlin. The DPoP unit-test step has not started yet.

## Prompt-test workflow correction

Run `50538187840` / job `155939754907` completed Kotlin compilation and subscription API tests successfully. Its prompt-test step failed because the workflow wrote literal backslash-n characters into the Dart test file during the second semantic-anchor edit, leaving the test loader with `Missing definition of main method`. This was a workflow text-rewrite bug, not a product-code failure.

Fixed the second write to use real newline characters in qwen workflow commit `d2df4384bf72559b4fb16331052a9c29639caff2`. New runtime-only run `50539157003` was queued. The secret-prompt expectation is now `findsNothing` for the unlocalized English helper, while the separate Russian helper test asserts localized text remains visible. The new run must confirm both.

The older full subscription UI diagnostic run `50440565171` reported 33 passed / 9 failed. Failures included legacy SIWC fixture/UI expectations and the stale English secret-helper assertion; do not treat this diagnostic suite as a clean pass.

## Still not implemented / not verified

- No native consumer store socket bridge or Node client yet.
- No encrypted per-account grant vault or durable pending-revocation queue yet.
- No native first-party auth provider, token/refresh DTO implementation, DPoP proof builder, Conduit lifecycle, consumer conversation/SSE adapter, model catalog or Free usage mapping yet.
- No APK packaging, APK installation, device/account/settings changes or live OpenAI requests.
- No evidence that OpenAI accepts DSH's own package/signing identity or Play Integrity configuration.

## Next steps

1. Verify qwen run `50538408890` and its DPoP unit tests; then verify the corrected prompt run `50539157003`.
2. Verify evidence run `50539035860`; inspect fallback source for `gax/py2/jan1/oy2/jy2`, native `gcp0/vn8/un8/mte1/td8/gg8/ug8`, and conversation `l9c/txq/whu/lnb` plus quota/model serializers.
3. Build the isolated consumer native store bridge and Node protocol only after the current DPoP primitive patch passes. Keep SIWC, Codex and Anonymous storage/routes separate.
4. Implement DPoP proof construction only after the exact claim-value rules and signer/key lifecycle are directly confirmed.
5. Continue native first-party auth only after its DTO serializers and account-state transitions are directly verified.


## Verification follow-up — 2026-12-19T21:08Z

Run `50538408890` applied all 122 patches and compiled Android main Kotlin successfully, then failed while compiling the new unit test: `ChatGptDpopKeyStoreTest.kt:51:6 Syntax error: Missing '}'`. The patch contained 52 added test lines but declared a 51-line hunk, omitting the final class brace. Corrected the hunk to `@@ -0,0 +1,52 @@` in commit `c3301a0bfcf0360e8cda3f787722fa2dfe004957`. A structural check now confirms both new-file hunk counts exactly match their added lines (147/147 and 52/52), and the repository contains exactly 122 ordered patches. Replacement CI run `50539381381` applied all 122 patches successfully; Android Kotlin compilation and the DPoP test are pending. The separate prompt workflow run `50539157003` predates the hunk fix and is superseded by `50539381381`.
