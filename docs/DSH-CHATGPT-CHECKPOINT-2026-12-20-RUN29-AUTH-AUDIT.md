# DSH checkpoint — 2026-12-20 — Run #29 native auth audit

Checkpoint created: 2026-12-20T20:11:57.695Z

## Mission and governing decisions

Continue the owner-approved DSH implementation of a real ChatGPT consumer-account provider in the ordinary DSH chat. The intended account is the user's ChatGPT consumer account (Free is the current target), not Codex, SIWC, an API key, or an Anonymous/guest endpoint.

The 2026-12-16 integration decision is controlling. ChatGPT Anonymous/guest endpoint/guest WebView is historical research only and must not be installed into the active DSH build. Do not spoof package/signature identity. Do not use Codex as a substitute for consumer ChatGPT. No live authentication or inference requests, device installation, app/data deletion, account change, region/time/VPN/network change or APK packaging/install has been performed or authorized by this checkpoint.

## Repositories and verified refs

### DSH application repository
- Repository: `webmany1985-a11y/qwen`
- Working branch: `dsh-go-russian-integration`
- Branch HEAD at checkpoint creation: `9b3aeae980830b9b1357b061f0a4bf7a9880ad28`
- Last application/source patch commit: `45da042b15d49109ce8cfbb1a322abd8d2e127ae` (patch 0125 source/test change). Since that source commit, the only non-documentation change is the active workflow correction; application source files have not changed.
- Current source includes patch 0125: AndroidKeyStore-backed ChatGPT consumer grant vault, DPoP key/proof support and Kotlin↔Node local store bridge. The bridge is dormant until a real ChatGPT consumer provider module is implemented. No completed provider/login/generation path exists yet.
- Active files: `.github/workflows/dsh-go-russian-apply.yml`, `DSH-CHATGPT-ACTIVE-TASK.md`, `DSH-SESSION-LEDGER.md`, `providers/chatgpt/PROGRESS.md`, `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md`, `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`.

### Official APK evidence repository
- Repository: `webmany1985-a11y/telefon-kanal`
- Branch: `main`
- HEAD at checkpoint creation: `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`
- Run #28 completed successfully: run `50667613971`, job `156344186624`, source commit `ad8adabf7121c543d51060b43ed9171e8e71e3b0`.
- Run #28 artifact: `17384379181`, SHA-256 `89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527`. Base APK SHA expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files; ZIP integrity passed.
- Run #29 target-list commit: `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; run `50673756148`, job `156363491176`. At last poll it was running target decompilation step 7.

## Active CI runs

### Corrected DSH workflow
- Run #1602: `50672694514`, job `156360159456`, source `bf006fee9c43af819ef7a8299bf301f926885fbb`.
- Steps 1–17 passed, including all 125 patches, the negative Anonymous-exclusion gate, SIWC guard, resource validation, Flutter/L10n and Gradle setup.
- Kotlin compilation step 18 was IN_PROGRESS at last poll. DPoP JVM tests, Node 22/24 regression tests, runtime build and host smoke remain pending.
- Commit is `[runtime-only]`; APK packaging is excluded.
- This corrected workflow no longer runs Anonymous integration/tests/probes.

### Superseded pre-correction runs
- Run #1601 `50671731285`, job `156357092556`, source `a576901c247d063faa34a83b1193931da19bf001`: terminal SUCCESS. Kotlin compile, DPoP JVM tests, metadata, Node22/24 OAuth/SIWC, API/UI diagnostics, localization, provider capability, runtime build, upgrade contract and host auth-bridge smoke passed. It still used the old workflow that injected Anonymous; live Anonymous probes were skipped. Useful compile/runtime evidence, not clean active-build proof. Runtime-only; no APK.
- Run #1600 `50671598249`, job `156356676315`, source `4e3e5bb7e4ad764b36b2674101655c5811e35b21`: terminal SUCCESS. Kotlin/DPoP, Node22/24 consumer-store tests, provider tests, runtime build and host smoke passed. It also used the old Anonymous-integrating workflow; live probes were skipped. Not clean active-build proof. Runtime-only; no APK.
- Do not use either old run as proof of the corrected active build.

## Anonymous route scope correction

The old active workflow had invoked `dsh-go-russian/scripts/apply-chatgpt-anon.py` twice, copied Anonymous Dart provider/runtime/UI/tests/probes into the pinned source tree, registered UI/startup hooks, modified bridge session handling and runtime compaction, and ran Anonymous tests/probes. This contradicted the 2026-12-16 decision.

Correction commit: `bf006fee9c43af819ef7a8299bf301f926885fbb`.
- Removed the Anonymous research path trigger, duplicate path, installer calls, old source gate, Anonymous tests/live probes and obsolete workflow marker conditions.
- Added a negative build-tree gate that fails if Anonymous provider/UI/test/probe files, bridge hooks or runtime compaction modifications enter the active build.
- Readback confirmed no installer/test/probe/trigger/old marker references remain.
- Corrected Run #1602 step 5 passed, which includes this negative gate.
- The research files remain preserved, not deleted. README archive commit: `12e7a6b70fb61a69b554afbe85e59a860e9915b5`.

## Official APK Run #28 — verified evidence

- 78 unique targets: 50 JADX auto runs exit 0; 28 exit 3, each recovered by fallback exit 0 with one Java file.
- Target source index: 106 rows; independently verified 106/106 SHA-256 hashes, no missing or mismatched files.
- DEX callgraph exit 0.
- Workflow log: redaction self-test 6/6; 227 text files redacted.
- Independent conservative scan of 106 Java files: zero JWT-shaped literals, bearer-token literals or access/refresh-token assignment literals.
- ZIP and base APK hash verified as above.

### Confirmed native first-party authentication facts

1. `gcp0` is the native first-party authorization next-step client. Its path is `api/first_party_authorize/next`. It builds request state through `ysq0`, executes through `ytp0`, parses `ro8` responses containing `ug8` step data and optional `qo8` challenge/error data, decodes `qo8.a` as `eaz`, and returns `tn8` with step/state/nonce/challenge data.
2. The `gcp0` allowlist includes LookupKeyAuthentication, CombinedStart, CreateAccountPassword, EmailVerification, PhoneNumberVerification, AboutYou, Workspace and PushAuthVerification. The `rg8` enum also describes login/password, contact/identity verification, MFA, passkey, external URL, social-token exchange, token exchange/response, reset and terminal/error states. Do not conflate email/OTP with social-token exchange.
3. `eaz.a()` accepts only challenge type `DEVICE_KEY`; challenge ID and signature must be non-empty, issuedAt must precede expiresAt, and challenge must match `[A-Za-z0-9_-]{43}`.
4. `gaz` validates the challenge and delegates to `oy2.c`. `oy2.c` requires a canonical unpadded Base64URL nonce decoding to exactly 32 bytes, creates a public EC JWK and delegates signing. JWK is EC/P-256 with kty/crv/x/y. `axk0` carries JWK, challenge metadata and signature/proof string.
5. The `baz` serializer shows `daz` fields: challengeId, challenge, purpose, issuedAt, expiresAt, signature. The `swk0` serializer shows `xwk0` carries type, payload and optional errors; `wwk0` is the payload.
6. DPoP is separate from the lookup-key nonce proof. `qby0` defaults typ=dpop+jwt, alg=ES256 and carries jwk; `tby0` carries htm, htu, iat, jti and optional ath. `jan1.n` converts ECDSA DER signatures to JOSE raw R||S. `p171` is a signing input wrapper.
7. Official lookup-key signing key: `gax.d` creates an EC secp256r1/SHA-256 key through AndroidKeyStore; `py2.b` creates if absent and self-checks, `py2.c` loads existing key. `ci8` stores alias with user/session metadata and pending-deletion state; `sh8` validates user/session association before loading; `bik0` manages the key lease and reauthentication/account-selection constraints. `gax.c` separately defines an AES/GCM key requiring user authentication and invalidation on biometric enrollment; its caller/purpose remains untraced.
8. `ysq0` builds an app-bound authorization request with audience, scope, public client ID, package-derived redirect URI, PKCE S256, state, nonce, app version, locale, Android device ID and workspace-selection flag. App-specific mode adds issuer, client capabilities, screen_hint=login_or_signup, hydra_flow=condense and package/signing-certificate-derived app_hash. `gcp0` invokes app-specific mode. DSH package/hash acceptance remains UNKNOWN; do not spoof package/signature identity.

## Run #29 — new 21-class target set

Added missing auth DTO/request/interceptor dependencies plus quota/model/transport classes:
`daz,xwk0,wwk0,uwk0,ey,osb0,n10,bpe1,nle1,jne1,noe1,y3u,e3u,d2o0,n3u,l9c,wt11,txq,whu,uhu,vdi1`.

Run #29 is `50673756148`, job `156363491176`, source commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`; last seen at target decompilation step 7. After completion: download artifact, verify ZIP/base APK hashes and all source-index hashes, review fallback outputs and callgraph, run redaction/secret scan, then update gap matrix. Do not start another overlapping run while this job is active.

## Known unknowns / not proven

- Backend acceptance of DSH package/signature-derived app_hash and callback.
- Successful real consumer login, token exchange, Free entitlement attribution, model catalog, generation, streaming, cancellation, quota/reset.
- Server acceptance of DEVICE_KEY proof.
- Physical-device AndroidKeyStore behavior and user-auth gating.
- Root cause of general DSH chat freeze remains UNKNOWN.
- No real ChatGPT login/generation or device test has been performed.

## Failed attempts / caution

- Run #1602 job-log retrieval returned Azure BlobNotFound HTTP 404. First request ID: `bbd036bd-001e-0090-33bc-90947a000000`. A second attempt after step advancement also returned 404 but no request ID was surfaced. Do not retry unchanged while step 18 is still active; use job-step polling and retry logs only after further progress/termination.
- Older Run #1600/#1601 outputs are pre-correction and contain Anonymous integration; do not treat as clean active build.
- No repeated download of Run #28/24/27 is needed; artifacts are locally verified in this conversation.

## Immediate next actions

1. Poll DSH Run #1602 step 18. When it advances, inspect subsequent DPoP tests, Node22/24 tests, runtime build, host smoke and terminal result. If it fails, inspect the exact new failure and fix only a demonstrated defect.
2. Poll official APK Run #29 step 7. When complete, download and verify its artifact; inspect the 7 auth dependencies and 14 quota/model/transport classes.
3. If Run #29 reveals additional missing classes, append a new non-overlapping target set only after Run #29 terminates.
4. Continue implementing the actual consumer provider only after the native login request/interceptor and DTO gaps are closed. Do not claim real account support until a permitted, real consumer-account test succeeds.
5. Append every substantial action, failed attempt, commit SHA and test result to `DSH-SESSION-LEDGER.md` and update progress/checkpoint.

## First message for a new continuation

Continue DSH from this checkpoint. First verify the current DSH branch HEAD, Run #1602 and official APK Run #29 statuses. Do not repeat Run #28/24/27 artifact downloads or already verified tests. Inspect newly completed artifacts, continue the native first-party auth and consumer provider work, keep the ledger append-only, and preserve the exclusion of Anonymous/guest routes. No live requests, package/signature spoofing, APK install, device/account/settings changes or APK packaging.


## 2026-12-20T20:12:59.393Z — Status update after checkpoint creation

- Corrected DSH Run #1602 `50672694514`: Kotlin compile, DPoP JVM tests, exact model metadata, route-scope check, Node22/24 OAuth/SIWC suites and subscription API contracts have passed. Full subscription UI diagnostic step27 remains IN_PROGRESS; later regression/runtime steps pending. The run is clean of Anonymous tests/probes and runtime-only (no APK).
- Official APK Run #29 `50673756148` / job `156363491176` remains at 21-class decompilation step7; no artifact yet.


## 2026-12-20T20:15:52.369Z — Native authorize endpoint caller trace

The call path is now directly confirmed: `com.openai.feature.onboarding.impl.next.repository.a.d(String)` first calls `i(rg8.SocialTokenExchange)`, then creates `un8` with that result. `un8` is POST `api/accounts/authorize/native`. The common `a.a` path acquires the login signing-key lease for `un8`; `kcp0` invokes `gcp0.a`, and `gcp0` constructs the URL from `wn8.i()`. The `gcp0` default path remains `api/first_party_authorize/next`. The actual request lambda `ey`, HTTP interceptor `osb0` and native-login client registration `n10` are included in Run #29. Do not conflate the separate `rj60` SocialTokenExchange → `oauth/token` flow with this `un8` native-authorize path.


## Addendum 2026-12-20T19:28:00Z — Run #1602 and patch #0126

Run #1602 (50672694514, source bf006fee...) is now terminal SUCCESS. It passed 125-patch application plus the negative Anonymous-exclusion gate, Kotlin compile, DPoP JVM tests, Node22/24 OAuth/SIWC, subscription API/UI diagnostic, localization, model-switching/provider-capability checks, ARM64 runtime build and offline host auth smoke. Runtime-only: no APK packaging or device install; no live OpenAI/Anthropic request.

Run28 artifact 17384379181 SHA-256 89220aaabd06406b7b5e6099a6425415adfee2afc81e573ebeb4c51b9a58e527: ZIP integrity passed; 106/106 source hashes verified; 78 target classes; 227 redacted files; 6/6 redaction tests; zero secret scan hits; callgraph 306,823 nodes, 1,075,859 edges, 6,414 target edges.

Patch0126 (current patch blob SHA 75376d0ce54f244728c8a26eb6d1cff7dc3f6477) adds DEVICE_KEY_PROOF=8, canonical 32-byte base64url challenge decode, P-256 JOSE signature encoding and Node dpop.signDeviceChallenge. It reuses AndroidKeyStore and returns JWK+signature only. Run #1606 (50674813706, source 4f7c8680...) has applied all 126 patches and passed the SIWC guard; Kotlin compile step18 is in progress. Runs #1603–1605 were skipped because the marker was absent; the corrected [runtime-only] marker now triggers #1606.

Run #29 official APK audit (50673756148 / job156363491176) remains at 21-class decompilation step7. Next: finish #1606; consume Run29 artifact; target axk0 serializer (ywk0/zwk0) if still absent; wire the provider only after exact request DTO mapping. No live login or physical-device action has occurred.


## 2026-12-20T20:32:21.668Z — Run #1602 final result and patch0126 gaps

- Corrected Run #1602 `50672694514` SUCCESS. ARM64 runtime `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f` built with 835 ELF objects, zero wrong-arch and zero warnings; upgrade contract and host auth-bridge smoke passed. APK packaging steps skipped by `[runtime-only]`. Transient Aliyun 502s were Gradle compile retries and recovered; final Kotlin compile passed.
- UI diagnostic step27: 36 pass / 6 fail, all official OpenAI UI cases. Likely fixture issue is unpinned `activeHostProvider` in `providerOverrides`; `ActiveHostController` can restore a saved remote host, making `readListLiveConnectionProvider` null. This remains a hypothesis until a test helper patch/rerun.
- Patch0126 operation8 compiles and Node22/24 tests pass in Run #1606. Workflow step19 still omits `ChatGptDeviceKeyProofTest`; add it. Official `axk0` contains JWK, `daz` challenge metadata and signature; missing `zwk0/ywk0` serializer means the future provider must compose the full challenge object and validate the metadata. Target those serializers in Run30 if absent after Run29.
- Run #1606 `50674813706` step39 upgrade contract IN_PROGRESS; Run #29 `50673756148` step7 decompilation IN_PROGRESS. Planned patch0127 after Run1606 terminates: pin active host in provider test fixtures and add DeviceKeyProofTest to CI.


## 2026-12-20T20:33:43.899Z — Run #1606 final result

Run #1606 `50674813706` / job `156366811018` terminal SUCCESS with 126 patches. Kotlin compile, DPoP test step19, Node22/24, metadata/API/provider checks, ARM64 runtime `r15-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-e9c64e99b09f` (835 ELF, zero wrong-arch, zero warnings), runtime upgrade contract and host auth-bridge smoke passed; APK steps skipped by `[runtime-only]`. Important: `ChatGptDeviceKeyProofTest.kt` is present but workflow step19 does not execute it; add it to the command. UI diagnostic remains 36 pass / 6 fail (official OpenAI cases). Run #29 decompilation/callgraph passed and redaction step9 is IN_PROGRESS. Host smoke OpenAI initialization warning is expected without consumer provider; it does not prove ChatGPT login/generation.
