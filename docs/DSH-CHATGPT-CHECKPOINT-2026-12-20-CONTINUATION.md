# DSH ChatGPT continuation checkpoint — 2026-12-20

## Repository baseline
- Main repository: `webmany1985-a11y/qwen`
- Working branch: `dsh-go-russian-integration`
- Confirmed branch HEAD: `f3e2e6ba521a22ae45759ddc58e28ee05ee0dc4f`
- HEAD chain: `f3e2e6b` (docs-only continuation instructions) → `1e274df` (docs-only DPoP follow-up) → `c3301a0` (patch 0122 test-hunk correction).
- Active patch series: 122 patches, 0001–0122. No DSH application source change was made during this continuation.
- Current code change for 0122: `c3301a0bfcf0360e8cda3f787722fa2dfe004957`.

## Confirmed DSH CI
- Workflow run: `50539381381`
- Job: `155943498683`
- Source SHA: `c3301a0bfcf0360e8cda3f787722fa2dfe004957`
- Terminal conclusion: SUCCESS.
- Confirmed steps: all 122 patches apply; ARB/XML validation; Flutter dependencies and L10n; Android Kotlin source compilation; `ChatGptDpopKeyStoreTest`; OAuth bridge/SIWC regression; Node 24 runtime parity; subscription API tests; secret-prompt UI regression; unified provider diagnostics; anonymous bridge compile/test steps; Russian localization; same-session model switching; DSH provider capability contract; arm64 Android runtime build; runtime upgrade contract; host auth smoke.
- APK packaging/signing/upload and device tests were skipped by runtime-only configuration. Do not claim APK or phone verification.
- Older run `50539157003` failed at DPoP tests against the pre-correction patch; it is superseded by the successful corrected run above.

## Confirmed official APK evidence
- Evidence repository: `webmany1985-a11y/telefon-kanal`
- Run: `50539035860`, job `155942446892`, workflow commit `a5bef5bca3848451a100fadd987aea06abd87619`.
- Terminal conclusion: SUCCESS.
- Artifact ID: `17332245574`; name `chatgpt-targeted-analysis-a5bef5bca3848451a100fadd987aea06abd87619`.
- Artifact digest: `sha256:67048994676c3600ff1c64ad16446a9c9557eb61d6c4057e3ddf8bce9199b633`.
- Downloaded ZIP SHA-256 independently matches that digest; `unzip -t` passed.
- Original base APK SHA-256 expected and actual: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 57 target classes processed; fallback decompilation ran for classes where auto mode returned nonzero; call graph completed with exit 0.
- Source index contains 86 generated source entries (auto and fallback copies); all 86 SHA-256 hashes independently match the index.
- Redaction self-test passed 6/6; 180 text files were redacted before upload.

## New evidence findings
- Official native first-party authorization client `gcp0` constructs `api/first_party_authorize/next` and uses a separate request pipeline from the default authorize GET.
- Default email/OTP authorize request is `GET api/accounts/authorize` (`vn8`); the `POST api/accounts/authorize/native` request (`un8` + `mte1`) is a distinct request shape, associated with social token exchange and not interchangeable with default login.
- Native flow transitions use `POST api/first_party_authorize/next` with `td8(step=rg8,data=gg8)`. `tn8` carries polymorphic `ug8` flow state, code-verifier-like and nonce-like values, plus optional `eaz` challenge. `wg8` is the polymorphic serializer registry. Its step family includes lookup-key auth, password, email OTP, contact verification, MFA, passkey, token exchange and token response.
- Default email/OTP starts with `GET api/accounts/authorize` (`vn8`). The `POST api/accounts/authorize/native` (`un8` + `mte1`) request is used only after `rg8.SocialTokenExchange` for Google subject-token exchange; it is not the default email/OTP request.
- `gcp0` uses the `ysq0` authorize-parameter builder, implemented by `zsq0`. Known query fields include PKCE verifier/state/nonce, S256 challenge, client_id, redirect_uri, scopes, audience, app version/locale, android_device_id and conditional `app_hash`. `app_hash` is derived from actual package/signing identity; the enabling state is associated with unresolved `thk0`. DSH must use its own identity, and server acceptance is unknown.
- Official DPoP uses AndroidKeyStore EC P-256 keys. `qby0` defaults protected header to `typ=dpop+jwt`, `alg=ES256`, plus JWK; `rby0` payload fields are `htm`, `htu`, `iat`, `jti`, optional `ath`. Exact JSON serializer property names and `ath` inclusion remain open.
- `iy2` is the DPoP signing coroutine; `jan1.n` signs and converts DER to raw 64-byte ES256 R||S; `l171` creates compact signed value as UTF-8 signing input plus Base64URL signature, retaining timestamp in `tnw`. These classes were already inspected in earlier verified artifacts and do not need re-export.
- Lookup-key nonce handler `oy2.c` validates canonical Base64URL decoding to exactly 32 bytes, creates public JWK, signs the nonce through the DPoP signer, and returns JWK plus signature. Remaining callsite wrappers include `fxk0`, `ly2`, `u81`, `c171`, `o171`, `j6w0`, `vjn0`.
- OAuth refresh endpoint observed in `p68`: `https://auth.openai.com/oauth/token`; refresh request uses `clientId`, `refreshToken`, optional/default `grantType=refresh_token`. The bounded server-Date correction is already mapped (30s server-ahead / 300s client-ahead for recognized error paths). This refresh branch is separate from the native first-party onboarding flow.
- Existing evidence does not yet reveal all native first-party DTO serializers/state transitions, the full `ug8` subtype map, DPoP JWT builder/callsite claim values, or every conversation transport/stream/cancellation DTO. Do not invent these.

## Additional evidence workflow change
- Updated `.github/workflows/chatgpt-apk-targeted-analysis.yml` in `webmany1985-a11y/telefon-kanal`.
- Initial target expansion commit `6c3e16c42619c7a291aefbf0478857cad27bcd6b` was refined in `dcbc33ff807f12bde040c8d6d95fd3596fb19b04` and expanded from callgraph/registry inspection in `8859e6e62266626990f51a048c894b5f1ae42a8a`.
- Current Run-32 target list includes unresolved native first-party serializers/orchestration, all `wg8` polymorphic onboarding payload classes, response envelopes/callers and lookup-key DPoP callsites: `lte1`, `xwk0`, `tn8`, `eaz`, `daz`, `ysq0`, `ro8`, `qo8`, `yq81`, `xhc1`, `nhc1`, `thc1`, `mhc1`, `rcp0`, `thk0`, `fxk0`, `ly2`, `u81`, `c171`, `o171`, `j6w0`, `vjn0`, `xsq0`, `ey`, `fcp0`, `wn8`, `wwk0`, `s6k1`, `c5`, `tj50`, `neu0`, `c570`, `wms`, `unv`, `eqk0`, `b5k1`, `xoy0`, `ohn0`, `cin0`, `vpk0`, `da60`, `jdx`, onboarding repository/action. It excludes `sn8/hg81` WebLogin token-exchange DTOs and `tp/ltq0/zvz0` refresh branch classes already classified separately.
- Branch main read-back confirms the refined workflow commit. Push triggered read-only workflow run `50613279497` (run #24) on source SHA `8859e6e62266626990f51a048c894b5f1ae42a8a`; status PENDING at last poll, no job assigned yet. This corrects the earlier assumption that manual dispatch is required; continue polling the push-triggered run.

## Current implementation state
- Patch 0122 supplies AndroidKeyStore P-256 per-account key primitives, public JWK, ES256 signing and DER-to-JOSE conversion, with JVM tests. It is not a complete native authentication implementation.
- No ChatGPT consumer login/session provider, first-party authorize state machine, secure refresh-token vault bridge, DPoP JWT request builder, consumer model catalog, Sentinel/Conduit pipeline, consumer inference/SSE/cancellation, or verified usage/quota mapping is complete.
- Do not use SIWC, Anonymous, Codex, API-key billing or generic browser/session-cookie transfer as substitutes.
- No live OpenAI requests, credentials, device/account/settings changes, APK install, or APK packaging occurred.

## Next actions
1. Trigger the updated read-only JADX workflow manually (workflow_dispatch) when a dispatch-capable GitHub action is available; verify the new artifact digest and all source-index hashes.
2. Trigger the refined Run-32 evidence workflow and inspect only the missing native first-party serializer/state and DPoP lookup-key callsite classes. `l171`, `iy2`, `jan1`, and the refresh token DTO path were already inspected; do not repeat them.
3. Map `ug8` concrete serializer subtype registry and `tn8/td8/axk0` exact field names, including the unresolved `thk0` state and DSH app_hash behavior. Keep the WebLogin token exchange branch separate.
4. Only after DTO/callsite evidence, implement DSH-owned native auth and provider-scoped encrypted credential storage. Keep app identity distinct from official ChatGPT; do not forge package/app-hash/Play Integrity identity or bypass challenges.
5. Add contract/unit/integration tests; run runtime-only CI. Then test real user-authorized login and generation only through a supported legitimate route. Do not claim success until plan/account, models, generation, streaming, cancellation, continuity, refresh/logout and quota are verified.
