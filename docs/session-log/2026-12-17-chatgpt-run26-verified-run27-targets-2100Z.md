# DSH ChatGPT — Run #26 verified, Run #27 expanded audit — 2026-12-17

## Baseline and scope

- DSH patch workspace: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`.
- Verified branch HEAD before this documentation update: `1618ed9a9c39fcda425be9e2a5843f9cf61e33f3`.
- Compared with checkpoint `b8ce7d933bc1609e74fa387554a0422dfa275f8b`: 30 commits ahead, 0 behind. Changed paths are documentation/session logs/progress only; no DSH implementation, tests, build or runtime source changed.
- Pinned upstream source reviewed read-only: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`. Its `AGENTS.md` says not to commit/push upstream changes without an explicit request; no upstream writes were made.
- Only ChatGPT remains active. No live ChatGPT auth/inference, no device/account/network/region/time/VPN/settings actions, no APK install/build.

## Run #26 — completed and independently verified

- Evidence workflow: `.github/workflows/chatgpt-dpop-key-lifecycle-audit.yml`, evidence commit `7bb00a7e97fbf1377792103e5c2e4b8080098b9f`.
- Run `50148131423`, job `154638197361`: SUCCESS.
- Artifact `17161542784`, 7,975,878 bytes; SHA-256 `d7e9f80e7dbff5c9cb0141e2d795274d6126e07ef8c0426b641fcca8739f37d9`.
- Downloaded ZIP SHA-256 independently matches; `unzip -t` passed.
- Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files inventoried; all 31/31 targeted source-index hashes match.
- Redaction self-test 6/6 passed; 70 text files redacted; independent secret-pattern scan found 0 JWT/Bearer/OpenAI-key/private-key hits.
- Full DEX callgraph is valid: 306,823 nodes and 1,075,859 edges. The JADX progress log's `0 of 0` line was not a graph-validity result; it is superseded by direct DOT parsing and nonzero graph counts.
- Decompilation quality caveat: 15/31 target classes returned auto_exit=3 while still emitting one Java source each; 16/31 returned 0. The workflow only runs fallback when no Java file is emitted, so it did not fallback on nonzero exits with partial source. This is a pipeline gap to fix for later targeted exports; treat those 15 classes as partial, not cleanly decompiled.

## Run #26 source findings

- DPoP protected-header serializer `oby0`: fields `typ`, `alg`, `jwk`; defaults `dpop+jwt` and `ES256`.
- Public JWK model `g150`: EC/P-256 key material with public X/Y coordinates.
- DPoP payload serializer `rby0`: `htm`, `htu`, `iat`, `jti`, optional `ath`.
- `zbt` case 1 is the Conduit prepare HTTP request lambda. It serializes `fxu`, adds session/trace headers through `vav.a`, and adds `x-conduit-token` only when a prepared value is present. It conditionally adds `x-openai-beacon-google-auth: 2` for the Google-auth flow.
- `vav.a` sets `oai-session-id`, `x-oai-convo-session-id`, and `x-oai-turn-trace-id`. `vav.b` is the HTTP/SSE transport wrapper and sets optional `Priority` and `x-openai-web-sse-compression` headers.
- `vav.b` has direct coroutine callsites from `fav`, `jav`, and `qav`. The `fav`/`jav` request header callback is `txq(vav, whu)`; its source was not included. This is the next concrete header/Sentinel target. No `X-Sentinel-Payload` literal appears in the 31-class source export.
- `jnb0` is a multi-branch coroutine class: case 0 is HealthConnect sync, case 1 is an inline-answer path, and the default branch enters onboarding via `gcp0`, `dw`, and `np`. Do not misattribute the whole class to one flow.
- Usage model `jne1` has 11 fields; `bpe1` carries two `zme1` children and `nle1` carries an int/bool/string. The full nested serializer and Free-quota semantics remain open; Run #27 targets these missing classes.
- The revoke class `o68` emitted useful source but auto_exit=3; treat it as partial. Previously confirmed revoke route/DTO remains supported by the earlier full artifact, not by this partial class alone.

## Run #27 — unresolved auth/quota/model/integrity classes

The evidence workflow default target list was expanded to 33 classes:
`fxk0 axk0 np dw fg8 eg8 daz baz z9z qby0 tby0 pby0 sby0 p171 qoe1 soe1 bne1 lle1 ape1 zme1 ine1 aqf0 y3u e3u d2o0 n3u pf91 o7j1 lnk0 tyu0 cnf0 z5j1 un6`.

- First run `50155489297` / job `154664139655`, evidence commit `bdfcc5ccdade6ce1aa1ceeec6b0d061c0296f88a`: IN_PROGRESS at targeted decompilation when last polled.
- A subsequent correction run `50155547978` at commit `bf00cedcd420a0772966631daeb2b4a3091718aa` was cancelled by the workflow concurrency group before doing the audit.
- Corrected run `50155596550` at commit `897ca9a423183ca5a8582b8107ddf06a24b7b122`: PENDING at last poll. It carries the same target list and corrected callgraph validation heredoc.
- The first in-progress run's earlier workflow revision contains a malformed callgraph-validation heredoc; however, redaction runs with `if: always()` and artifact upload is gated on successful redaction, also with `if: always()`. If it uploads, the class sources remain usable with that validation-step failure recorded. The corrected pending run is the clean verification path.
- One active-job log retrieval returned Azure BlobNotFound; this is log transport availability, not workflow failure. Poll run/job/artifact instead; do not retry the same live log endpoint.

## DSH Host integration confirmation

Pinned upstream source confirms:
- `appAuth/index.mjs` registers SIWC, while `AuthBridge.PROVIDERS` covers Codex/Anthropic plus a separate SIWC special case. There is no `openai-chatgpt-consumer` route.
- Dart subscription mapping is `chatgpt -> openai-codex`, `chatgptOfficial -> openai-siwc`; neither is consumer ChatGPT.
- `AppAuthGuest` and `RuntimeController` mount/start only the SIWC-specific native bridge. Its AndroidKeyStore-backed encrypted store is a reusable storage pattern only, not the consumer route.
- Existing subscription API supports begin/poll/answer/cancel/signOut, but LoginStep has no secret flag and the current prompt TextField is unmasked. Do not collect a password there until secret-input handling is added and tested. SIWC `planEnabled` must not gate a Free consumer route.
- Consumer integration still requires a distinct route, native first-party auth and DPoP signer, encrypted provider-scoped credential storage, consumer usage/model mapping, and a separate LlmAdapter. No such implementation exists yet.

## Next steps

1. Poll Run #27 `50155489297` and corrected queued run `50155596550`; download and verify the first usable artifact (ZIP, pinned APK hash, 11 DEX, every source-index hash, redaction and secret scan).
2. Inspect first-party onboarding DTOs/serializers, `wham/usage` nested models, model-picker service/response and Play Integrity requestHash origin.
3. After Run #27 is terminal, add a small targeted export for `txq`, `whu`, and only the helper classes its source proves necessary; trace whether it supplies Sentinel/auth headers. Do not guess the Sentinel payload.
4. Fix the evidence workflow fallback condition so any nonzero auto decompilation exit triggers fallback even when a partial Java file exists; retain both auto and fallback outputs and source hashes.
5. Only after remaining static gaps are closed or explicitly classified, implement patch 0119+ in the qwen delivery chain. Then run `[runtime-only]` first, followed by full APK packaging/verification. Do not install without explicit user approval.

No DSH app/provider source, build, runtime, device, account or settings changed in this stage.
