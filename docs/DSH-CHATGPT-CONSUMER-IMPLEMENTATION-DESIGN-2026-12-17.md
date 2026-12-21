# DSH ChatGPT consumer provider — implementation design checkpoint

Date: 2026-12-17  
Status: architecture checkpoint, **not implemented**  
Pinned DSH source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`  
Working documentation repo: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`

## 1. Product and provider boundary

Implement a distinct consumer ChatGPT provider for a real ChatGPT account and its actual plan/quota. It must not be relabeled as:
- `openai-codex` (Codex subscription credentials/usage);
- `openai-siwc` (SIWC OAuth/Responses API and its entitlement path);
- a custom OpenAI API-key provider.

The SIWC adapter is useful only as a reference for the generic Host `LlmAdapter` interface and DSH event stream. Its `https://api.openai.com/v1/responses` endpoint, OAuth grant, provider ID and SIWC vault are not the consumer ChatGPT solution.

## 2. Host integration seam

Pinned DSH's existing SIWC provider demonstrates:
- adapter registration with `llm.registerAdapter([providerId], adapter)`;
- `providerInfo()`, `listModels()`, `resolveModel()`, `prepareCall()`, and `stream()`;
- `AssistantMessageEventStream` events including text delta, reasoning delta, tool-call delta/end, block end and finish;
- cancellation through AbortSignal and response-stream cleanup.

The consumer adapter should register under a new provider ID, use the standard DSH message/tool structures, and translate the official Android conversation SSE protocol into DSH events. Do not reuse SIWC OAuth or Responses API request construction.

## 3. Official Android protocol facts

### Authentication and account lifecycle
- Native authorization request: `POST /api/accounts/authorize/native` with an `mte1` body.
- First-party onboarding step endpoint: `POST /api/first_party_authorize/next`; step enum `rg8` includes login, OTP, password, MFA, workspace, social and token-exchange states.
- The app also has a separate `GET /api/accounts/authorize` PKCE flow. Its redirect URI is package-derived; browser OAuth is not the selected DSH route under the current project decision.
- The app computes an optional `app_hash` from its actual package/signing identity for a specific onboarding state. DSH must send only its own actual identity. Never spoof the official package, signing certificate, app hash, User-Agent or Play Integrity verdict.
- Token endpoint: `https://auth.openai.com/oauth/token`. Refresh request uses `clientId`, `refreshToken`, optional/default `grantType=refresh_token`.
- Revoke endpoint: `POST https://auth.openai.com/oauth/revoke`, JSON `{clientId, token}`. The app has a durable refresh-token-revocation queue and logout persistence/fallback path.
- Clock correction: retry DPoP proof after an HTTP Date skew above 30 seconds server-ahead or 300 seconds client-ahead on the recognized error path. A 400 `invalid_grant` may enter that retry; it is not proof of root cause.

### DPoP
- AndroidKeyStore EC P-256 keypair, SHA-256, ES256; private key remains in AndroidKeyStore.
- `py2/gax` load/create/delete; `jan1.u` self-check; `jan1.n` converts DER ECDSA signature to 64-byte raw R||S; `jan1.r` creates public JWK.
- `nve1/jy2/oy2` wrap and cache signer/proof creation.
- Protected header defaults: `typ=dpop+jwt`, `alg=ES256`, JWK. Exact `oby0/rby0` property names and complete payload claims still need export.

### Conversation
- Main route: `POST /backend-api/f/conversation`.
- Headers include `X-Sentinel-Payload` and `x-conduit-token`; the latter is the extracted single-use `conduit_uuid`, not the whole Conduit JWT.
- `lnb` attaches the sentinel and Conduit headers; `vav.b` constructs the request. The exact source of the sentinel string and all caller behavior remain open.
- The public app has Play Integrity Standard API code, but the exact mapping to the main conversation request is not yet established.
- Do not use the internal-only `/backend-api/sentinel/chat-requirements` route or fabricate a failure marker.

### Usage/quota
- `GET /backend-api/wham/usage`, header `OAI-App-Brand: chatgpt`.
- Response `soe1` and nested quota models need serializer/source export before field semantics or Free-plan windows can be implemented.
- `POST /backend-api/wham/rate-limit-reset-credits/consume` exists; its semantics are not closed.
- No model-catalog endpoint was confirmed in the full-source export. Do not invent `/backend-api/models`.

## 4. Credential and DPoP storage design

Do not copy the official app's Auth0 SharedPreferences storage: the inspected `bg8/zf8` path uses app-private `com.auth0.authentication.storage` with mode 0 and no encryption wrapper at that layer.

DSH has Android `AppSecureStorage`/FlutterSecureStorage and a generic `SecretStore` interface, but the Dart store is not currently exposed to the JS Host. `SecureSecretStore` is namespaced `remote.*`; `provider_key_*` is a custom API-key backup; SIWC's bridge is provider-specific. None is already the ChatGPT consumer grant store.

Create a new, isolated consumer store boundary:
- Separate namespace and versioned record per stable account identifier.
- Store the complete token grant as one encrypted JSON value per account so refresh-token rotation is one atomic per-key replacement.
- Keep access token, refresh token, expiry, token type, scope, user/account identity, client ID and DPoP key alias together; never log values.
- Generate one AndroidKeyStore P-256 DPoP key per account. Return only public JWK and opaque alias; sign inside native code. Never export private key bytes to JavaScript.
- Expose only narrow authenticated operations to the engine: read/save/delete grant, create/load public key, sign proof, delete key, and persist/read pending revoke work.
- Use a separate HMAC-authenticated same-UID local-socket bridge or an equivalent reviewed native boundary. Do not reuse SIWC alias/file/namespace.
- Use a per-account single-flight refresh lock; persist the rotated refresh token atomically before reporting refresh success.
- Logout must be idempotent: enqueue revocation durably, attempt remote revoke, clear local grant and key according to the confirmed cleanup semantics, and retain retry state without retaining active credentials.

## 5. Required tests before runtime claims

- DPoP: P-256 key creation/load/delete, self-check, public JWK coordinates, raw ES256 signature format, header/payload serialization, iat/htu/htm/jti/ath rules, key invalidation and account isolation.
- OAuth: native authorize request serialization, first-party step transitions, token exchange, refresh rotation, server-Date skew correction, invalid_grant classification, revoke payload and retry queue.
- Storage: encrypted-at-rest check, atomic per-account replacement, concurrent refresh single-flight, process restart, account switch, logout/revoke retry, backup exclusion.
- Conversation: Conduit reservation/complete/cancel, single-use conduit_uuid, auth/account headers, sentinel source, request JSON, SSE parsing, cancellation, tool calls, errors and retry boundaries.
- Usage: exact `soe1` serializers and Free-plan entitlement/quota mapping.
- Adapter: list/resolve model behavior, message/tool conversion, DSH stream event mapping and abort cleanup.
- Build/runtime/device verification is a separate stage; do not claim APK behavior from source inspection alone.

## 6. Open blockers

1. Exact source for first-party native request/response serializers and the missing `thk0` state.
2. Exact DPoP header/payload serializers `oby0/rby0`.
3. Direct source for main conversation callers `vav/fav/jav/qav/zbt`, sentinel generation binding and SSE parser.
4. Usage/quota nested serializers and model catalog discovery.
5. Whether the public backend accepts DSH's actual package/signing identity and Play Integrity result. Server-side validation is unknown; no impersonation or live probe has been performed.
6. The owner-approved product substitution mechanism referenced by project context has not been located in the accessible repository notes; do not invent it.
7. Connected GitHub tools expose no workflow-dispatch action, so the 31-class follow-up workflow is prepared but not executed.

No source implementation is claimed by this document. It is the technical boundary for the next implementation stage once the missing protocol and identity conditions are verified.


## 7. Delivery through the qwen patch pipeline

The implementation target is the ordered patch series in `webmany1985-a11y/qwen/dsh-go-russian/patches`, not a direct write to the pinned upstream repository. The series currently contains 118 patches and the apply workflow hardcodes the range 0001–0118. A new consumer implementation should be delivered as patch 0119 (or a small ordered set), update the hardcoded range and README count, and run the main workflow with `[runtime-only]` first. That marker runs tests, ARM64 runtime build and auth smoke while skipping NDK/APK packaging.

The workflow always applies the legacy `chatgpt-anon` overlay; it is not the consumer route and must not be used to satisfy the Free-account requirement. Keep Codex, SIWC and the new consumer provider IDs distinct.

## 8. Host integration seams

- `auth/index.mjs` currently registers the `appAuth` service and SIWC adapter. The consumer provider should register a new `LlmAdapter` under `openai-chatgpt-consumer`.
- `bridge.mjs` currently supports Codex/Claude generic OAuth and SIWC separately. The consumer auth state machine should use native first-party prompts through the subscription begin/poll/answer/cancel/signOut contract, not the generic browser OAuth path.
- Existing `Subscription` values are `openai-codex`, `openai-siwc` and Claude. Add a distinct consumer wire ID; do not relabel existing routes.
- Codex usage calls `chatgpt.com/backend-api/wham/usage`; the consumer must use the official Android host `android.chat.openai.com/backend-api/wham/usage` and `OAI-App-Brand: chatgpt`.
- `AppAuthGuest.kt` copies the engine auth overlay into `/opt/dsh-app/auth`; `RuntimeController.kt` starts a provider-specific local bridge and passes its endpoint to the engine. A consumer store must have its own asset subtree, environment variable, socket secret, AES-GCM key alias and credential file. Never reuse SIWC storage.
- The current pubspec asset manifest explicitly lists the auth root and SIWC subdirectory; add the consumer asset directory when implementation starts.

## 9. Native consumer storage boundary

The native bridge should expose only narrow operations: load/save/delete one encrypted account grant, create/load public DPoP JWK, sign a DPoP input, delete an account key, and persist/read/complete pending revocations. It must keep private EC key material inside AndroidKeyStore, use a per-account alias, authenticate the local socket with same-UID plus HMAC, and atomically replace the complete grant record on refresh rotation. No token or proof secret may be logged or sent back to JS except the signed proof and public JWK.


## 10. Subscription UI and login prompt safety

The existing Subscription enum maps ChatGPT to Codex (openai-codex) and “ChatGPT Official” to SIWC (openai-siwc). Add a separate openai-chatgpt-consumer route; do not relabel either existing provider. SubscriptionStatus.planEnabled is SIWC entitlement metadata and must not block a consumer Free account. The existing SubscriptionBackend begin/poll/answer/cancel/signOut contract can carry native first-party prompt states.

Current LoginStep has no secret-input flag, and SubscriptionSheet._PromptBody uses an ordinary unmasked TextField. Do not collect a password through this UI. Prefer email OTP for the first native login path. If password support is required, add a secret flag end-to-end, obscure the TextField, disable clipboard/paste for secret prompts, and add API/widget tests. Passkey, Google, SSO and external identity steps remain separate work.

The current Codex usage bridge calls the web chatgpt.com/backend-api/wham/usage endpoint. Consumer usage must call the Android android.chat.openai.com/backend-api/wham/usage endpoint and map the verified soe1 response into SubscriptionUsageWindow only after nested serializers are exported.

The existing siwc-provider.test.mjs is a useful test-harness pattern (mock llm registration, fake fetch, SSE, abort, tools, images and catalog failures), but its Responses API protocol must not be copied.


## 11. Play Integrity prerequisite and package binding

The official Android login path also has a Play Integrity cookie manager:
- Standard Integrity provider preparation uses cloudProjectNumber 4906872596 (source call see0 -> asa0.a).
- asa0 prepares the Standard Integrity provider; csa0 requests a token with requestHash.
- cnf0 sends the token through b70/llq0 to the confirmed path segments playintegrity or preauth_playintegrity, stores the returned cookie, and z5j1 Auth0WebLogin attaches preauth_cookie / preauth_cookie_failed to the authorization flow.
- The full base URL is not yet confirmed because the un6 client configuration is missing. This flow is distinct from main conversation X-Sentinel-Payload and internal sentinel/chat-requirements.

Google's official Play Integrity documentation states that Standard API preparation uses a Cloud project number, request tokens are bound to requestHash, and verdicts include requestPackageName; Play Integrity collects app package/version/signing-certificate and Play-license metadata. DSH's package is io.github.ccch1mneyyy.dsh_app, so its token will identify DSH, not com.openai.chatgpt. Do not reuse OpenAI's project number, spoof the official package/signature, or fabricate a token. Whether OpenAI accepts DSH's own linked Play Integrity project is unknown and requires a separately approved verification path.

## 12. Model picker source gap

Android ModelPickerViewModel aqf0 consumes y3u/e3u model-picker data and updates gof0 state. Those service/response classes are absent from the current source export; x2u is a conversation/model coordinator, not the catalog endpoint. The exact model-list route/schema remains open. Add y3u, e3u, d2o0, n3u and related classes to a later targeted export; do not assume /backend-api/models.


## 13. Play Integrity requestHash origin is still unresolved

The public Standard Integrity provider does not compute the requestHash itself: tyu0 passes its String argument unchanged to the StandardIntegrityTokenRequest builder via csa0. cnf0 receives that value from the Auth0WebLogin path; callgraph traces z5j1.i -> z5j1.c -> cnf0 and skg.r -> z5j1.i. The string's upstream source passes through missing pf91/o7j1/lnk0 classes. Do not substitute an email, password, account ID or constant. Export those caller classes and reproduce the exact transformation before implementing the cookie flow.

The current model picker uses aqf0 and missing y3u/e3u service/response classes. No /backend-api/models string was found in the 6,247-class export. Catalog route/schema remain unknown.


## 14. Sentinel request header chain — source evidence update (2026-12-17T21:08Z)

The previously existing Run #15 source artifact was reopened and verified (artifact 17039468587; ZIP SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf; 6,247/6,247 indexed Java source hashes).

- The main `vav.b` request header callback `lnb` case 3 sets `X-Sentinel-Payload` from its first string argument and `x-conduit-token` from its second, plus no-cache, keep-alive, session/conversation/trace and OAI-Echo-Logs headers.
- `vav.b` callsites are `fav`, `jav`, and `qav`. `fav` and `jav` pass `txq(vav, whu)` as an additional callback. `l9c` constructs `fav`; `wt11` constructs `jav`. Their argument provenance is still open; target these classes next. Run #26's “no Sentinel literal” applied only to its 31-class subset, not the broader Run #15 export.
- The public Standard Integrity generator `com.openai.integrity.impl.g` returns `hhc1` containing app package name, caller-provided requestHash, Google Play Integrity token and metadata. Provider preparation uses hardcoded OpenAI cloud project number 4906872596. `tyu0.a` passes its caller's requestHash unchanged; `cnf0` sends the `qyu0` payload through the `playintegrity` / `preauth_playintegrity` route segments and obtains the cookie.
- `p8e` and `zxl` attach `X-Sentinel-Payload` from `hhc1.c`; the failure sentinel is `oai-android-play-integrity-token-failed`. This confirms a token-to-header path but does not yet prove the main conversation caller always supplies that exact value.
- Separate Valdi `DeviceIntegrityService` uses `DeviceIntegrityRequest(accountId, accessToken, baseUrl, conversationId?, parentMessageId)`, calls `/backend-api/playintegrity` and `/backend-api/sentinel/chat-requirements`, and returns Chat-Requirements/Sentinel headers. Its implementation rejects every package except `com.openai.chatgpt.internal` and uses the same OpenAI project number. It is an internal-debug-specific module, not the public consumer route and not a DSH implementation template.
- DSH's own Play Integrity project/package acceptance by the ChatGPT backend remains unknown. Do not reuse OpenAI's project number, package name or signing identity. This is a platform dependency to validate only through an approved DSH-owned configuration and live test.

Next static export after Run #27: `l9c`, `wt11`, `txq`, `whu`, `uhu`, plus `vdi1` and only proven dependencies. Do not claim the main request's Sentinel value is fully mapped until the caller arguments are traced.


## 15. Conversation Integrity requestHash and header value mapping (2026-12-17T21:15Z)

The conversation-specific `dgt` generator is now source-mapped:

- `dgt` is `ConversationIntegrityTokenGenerator`. It constructs `kk11(accountId, conversationId, deviceId, parentMessageId)`; `ik11` descriptor confirms field names and order.
- It serializes kk11 to JSON, then `pnb1.Q` computes SHA-256 over UTF-8 JSON bytes and formats the digest as hex. The resulting requestHash is passed unchanged to `tyu0.a` with source=4. This is not base64-encoded JSON.
- `fof0` stages are ConversationOpen, ComposerActivity, AfterSubmission and Submission. `u4t.U0` calls `dgt.f(conversationId,parentMessageId,AfterSubmission)`.
- `fgt`/`xft` implement `uft`: `a()` returns `hhc1.c` (Play Integrity token); `xft.b()` returns optional cached `qdh.a` while `qdh.b` expiry remains valid. `dgt.e` refreshes qdh through the wft/p5k1 service.
- `lnb` case 3 injects its first string as X-Sentinel-Payload and second as x-conduit-token. The uft pair matches those headers, although the exact send-site forwarding through `l9c`/`wt11` still needs direct source confirmation.
- The separate Auth0WebLogin/first-party requestHash path via `z5j1/pf91/o7j1/lnk0` remains open; do not conflate it with conversation requestHash.
- OpenAI's Play Integrity project number 4906872596 is hardcoded in the official provider. DSH-owned package/project acceptance remains unknown; do not spoof OpenAI identity.

Detailed evidence: `docs/session-log/2026-12-17-chatgpt-conversation-integrity-requesthash-2115Z.md`.


## 16. DSH Host adapter contract (2026-12-17T21:21Z)

The pinned Host source `app/assets/engine/auth/siwc/provider.mjs` confirms the actual adapter contract: extend `LlmAdapter`, register with `llm.registerAdapter([PROVIDER], adapter)`, and implement `providerInfo`, `providerRetryPolicy`, `listModels`, `resolveModel`, `prepareCall`, and `stream`. The adapter lifecycle already supports model catalog, normalized attachment reads, reasoning/tool events, usage, replay metadata and AbortSignal cancellation.

For the consumer adapter, reuse only this interface/lifecycle and the tested event-contract patterns. SIWC's `api.openai.com/v1/responses`, Responses conversion/decoder, SIWC OAuth and `planEnabled` entitlement are out of scope. The consumer route is `openai-chatgpt-consumer` and must have its own native auth/DPoP bridge, encrypted provider-scoped grants, Android consumer transport, Conduit/Sentinel/SSE, model catalog and Free usage mapping. No implementation exists yet.

Source audit: `docs/session-log/2026-12-17-chatgpt-llm-adapter-seam-2121Z.md`.


## 17. First-party login, usage DTO and model-picker findings (2026-12-17T21:30Z)

### First-party login

- Default email/OTP authorize request is GET `/api/accounts/authorize` (`vn8`). Google social-token exchange is a distinct POST `/api/accounts/authorize/native` (`un8`, `mte1` body), used after the `SocialTokenExchange` step. Step transitions use POST `/api/first_party_authorize/next` with `td8(rg8 step, gg8 AuthStepData)`.
- GET authorize query contains PKCE verifier/state/nonce, S256 challenge, response_type=code, audience, client_id, redirect_uri, scopes, app version, locale, android_device_id, workspace selection, and app_hash. app_hash binds the actual package name and signing-certificate hash; DSH must use its own identity, and server acceptance is unknown.
- First-party response may contain `eaz(type,purpose,data)`; nested `daz` fields: challengeId, challenge, purpose, issuedAt, expiresAt, signature. AuthStepData types found: `axk0` (JWK + challenge + string) and `kg81` (Google subject token/type). Exact td8/axk0 serializer names remain open.
- `cf-mitigated: challenge` triggers AuthorizeChallengeException; expose as an interactive gate, do not bypass.

### Usage and model picker

- Usage DTO `soe1`: rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell, premiumExhaustedAt, premiumExhaustionStateKnown, showUnifiedUsageInSettings. Credits has unlimited/balance; rateLimitUpsell is UI metadata. No plan-type field in this DTO; Free attribution is not confirmed.
- Model picker `aqf0/y3u/e3u`: e3u includes model configuration, plan enum tbh, selected model and flags. `d2o0` instruments ModelsRepository/fetchModelData and a models data key; exact service endpoint and nested model serializers remain open.
- Run #27 artifact 17165421824 is valid despite a validation-helper failure; full verification and detailed findings are in `docs/session-log/2026-12-17-chatgpt-run27-auth-quota-model-findings-2130Z.md`.



## 18. Existing Host login lifecycle and secret prompt requirement (2026-12-17T21:38Z)

The existing Host already provides a reusable sign-in state machine through `SubscriptionBackend` and `LoginSession`: list/begin/poll/answer/cancel/signOut, 1-second polling, open/device/prompt/done/failed/cancelled phases, retry after three transient misses, answer-and-repoll and cancellation.

Current provider IDs are `chatgpt -> openai-codex`, `chatgptOfficial -> openai-siwc`; consumer must be a distinct `openai-chatgpt-consumer` route. `planEnabled` is SIWC subscription inference and must not gate consumer Free. `SubscriptionUsage` expects status/windows/plan/reason.

Security gap: `LoginStep` has no secret property, and `_PromptBody` uses a normal unmasked TextField with paste. Add optional secret metadata and mask/disable copy/selection/hide paste before accepting password prompts; preserve paste for OTP. No password has been collected.

Exact sources and evidence: `docs/session-log/2026-12-17-chatgpt-login-state-machine-secret-input-2138Z.md`.


## 19. Native login callsite correction and separate WebLogin branch (2026-12-17T21:45Z)

The onboarding repository defaults to `vn8` = GET `/api/accounts/authorize` for email/OTP. It constructs `un8(subjectToken,mte1)` = POST `/api/accounts/authorize/native` only after `rg8.SocialTokenExchange` for Google login. Both use the `gcp0` native login client. Step transitions are POST `/api/first_party_authorize/next`.

`tn8` carries a polymorphic `ug8` flow state, PKCE-verifier/nonce-like strings and optional `eaz` challenge. The `ug8` subtype registry and final token/code response mapping remain open.

The `vdp0/p68/o7j1/pf91/z5j1` authorization-code token exchange is a separate WebLogin branch; no direct callsite proves it is the token exchange for `gcp0`. Keep it out of the active consumer route unless later evidence links it. The active task excludes browser/WebLogin fallback.

Evidence: `docs/session-log/2026-12-17-chatgpt-native-auth-route-classification-2145Z.md`.

## 20. Run #27 corrected and secure-prompt patch CI status (2026-12-17T22:00Z)

Run #27 corrected evidence completed successfully: artifact 17167051275, SHA-256 06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad, local checksum/unzip verified; callgraph 306,823 nodes / 1,075,859 edges, usable. 13/33 JADX classes remain auto_exit=3; fallback priorities are np,qoe1,bne1,lle1,aqf0,y3u,d2o0.

Patch 0119 first failed due missing Russian ссыл/адрес promptTitle context; follow-up commit d86498868a952021c5d9baaff442ddd0c528b775 corrected it. Runtime-only run 50166007221 applied all 119 patches and passed resource validation, Flutter dependency resolution and L10n generation; Kotlin compilation is in progress. APK packaging is skipped, so this is not a DSH APK build.

Detailed evidence: docs/session-log/2026-12-17-chatgpt-run27-corrected-patch119-status-2200Z.md.

## 21. Runtime-only dependency failure and retry correction (2026-12-18)

Run #1538 (`50166007221`, job `154701296112`, commit `d86498868a952021c5d9baaff442ddd0c528b775`) applied all 119 patches and passed resource validation, Flutter dependency resolution and L10n generation. It failed before Kotlin source compilation at `:app:mergeArm64DebugAssets`: Aliyun Google Maven returned HTTP 502 for `com.google.code.gson:gson:2.13.2`, with 38 similar dependency failures. No source compile or later tests/runtime smoke completed.

Workflow commit `c65f8c7cde43d422b4d210a84b946f7d283dab76` puts Central mirrors before Google mirrors, gives each mirror a unique repository name, adds direct Central/Google fallbacks, and retries up to three times only for 5xx/network failures. Run #1539 (`50167389838`, job `154706129329`) is the verification run. `[runtime-only]` still skips APK packaging.

Patch 0119 is applied but only adds the secret prompt wire/UI prerequisite; its tests have not yet executed. It is not the `openai-chatgpt-consumer` implementation.

Evidence run #9 (`50165568686`, job `154699728422`) is exporting 38 targeted classes with fallback on nonzero JADX exits. Add `vdi1` to the next export if it remains unresolved.

DSH package ID is `io.github.ccch1mneyyy.dsh_app`; official ChatGPT is `com.openai.chatgpt`. Android's in-place update rules require matching application ID and signing certificate/proof-of-rotation; the owner-approved substitution mechanism remains unrecovered. No identity/device changes.

Detailed record: `docs/session-log/2026-12-18-chatgpt-continuation.md`.


## 22. Evidence refresh and first implementation milestone — 2026-12-19

Read-only APK artifacts from runs #25, #26 and #27 were downloaded and verified against their GitHub SHA-256 digests; each contains the same pinned base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Source indexes verified 16/16, 31/31 and 29/29 respectively. Full evidence and artifact digests are recorded in [the 2026-12-19 session report](../session-log/2026-12-19-chatgpt-dpop-artifacts-and-first-implementation.md).

Confirmed DTOs: DPoP protected header is `typ=dpop+jwt`, `alg=ES256`, required `jwk`; JWK is `kty=EC`, `crv=P-256`, `x`, `y`. Payload fields are required `htm`, `htu`, `iat` (long), `jti`, with optional `ath`. Signing input is UTF-8; the compact JWS appends Base64URL(signature). `iy2` retries once after `InvalidKeyException`; `SignatureException` retry is feature-flag gated. Exact claim-value and `ath` inclusion rules remain unconfirmed.

Account evidence: `ob8` derives `user_id` and expiry from the access-token JWT; its `n` field carries a DPoP alias. `ci8` stores a per-account `key_pair_alias`, resolves it through the signer repository, and raises `SigningKeyUnavailable` for absent aliases. `ci8` was only partially decompiled (auto exit 3), so cleanup and rotation semantics still need the fallback artifact. `ib8` confirms the native authorize URLs and declared scopes. `vav.j` is an origin guard for HTTPS `android.chat.openai.com:443` and `/backend-api` or `/backend-anon`; it does not prove a specific send route. `vav.b` invokes a header callback and `zbt` has an `x-conduit-token` header path; callback provenance is still open.

First implementation milestone: active patch 0122 adds DSH-owned per-account AndroidKeyStore P-256 DPoP keys, public JWK export, ES256 signing, DER-to-JOSE conversion and JVM tests. This is not yet a complete consumer store or provider. qwen CI run `50538408890` is still compiling at last poll; its targeted DPoP test is pending. A separate workflow correction for the prompt test's literal-newline bug is in commit `d2df4384bf72559b4fb16331052a9c29639caff2`, with run `50539157003` queued.

The evidence workflow in `telefon-kanal` was corrected in commit `a5bef5bca3848451a100fadd987aea06abd87619` so JADX fallback runs after any nonzero auto-decompile exit, even when partial Java exists. Its 57-class Run-31 audit is queued as `50539035860`. It targets missing DPoP signer/proof helpers, native auth serializers and conversation header callsites. Do not rely on partial auto output where fallback is pending.

No native store socket bridge, encrypted grant vault, Node client, DPoP proof builder, native login provider, token/refresh DTOs, conversation/SSE transport, quota mapping or model catalog is complete. No APK was packaged or installed; no device/account/settings changes or live OpenAI requests occurred.


## 23. 2026-12-20 correction — DPoP proof builder and isolated consumer vault

The earlier section 22 statement that no DPoP proof builder or native store bridge existed is historical and is superseded by patches 0122–0125:

- Patches 0122–0124 provide DSH-owned per-account AndroidKeyStore P-256 DPoP key creation, public JWK export, ES256 proof generation and key-pair self-check. Run #1592 passed the targeted DPoP key/proof tests. Production request integration is still open: official method/URL normalization, iat/jti generation, optional ath rules and the first-party request serializer/callsite must be grounded before use.
- Patch 0125 adds a separate ChatGPT consumer vault. It uses its own AndroidKeyStore AES-GCM key alias and encrypted grant file, a stable host ID, a same-UID abstract local socket with HMAC server proof, and narrow operations for grant load/save/clear plus per-account public JWK, DPoP proof and key deletion. It does not reuse SIWC socket, key alias, file or environment variable. The Node client removes the launch secret from `process.env`, validates the endpoint/HMAC, zeroizes buffers where possible and confirms an ambiguous refresh-token SAVE with a single read-back rather than replaying a potentially rotating token.
- The bridge is wired into `AppAuthGuest` and `RuntimeController`, but startup is intentionally gated on `app/assets/engine/auth/chatgpt-consumer/provider.mjs`. That provider module does not yet exist, so the bridge is dormant and no consumer login is available from this patch alone.
- Local Node 22 protocol tests pass 6/6; Kotlin syntax compiles with Android API stubs; patch hunks apply against minimal exact-context fixtures. These checks do not prove Android Gradle compilation, AndroidKeyStore operation on a device, APK packaging, or live authentication.
- DSH runtime-only Run #1598 (`50670026885`, source SHA `28f3fe65c5b98319e392ec4301059f6bda5fbd13`) applied all 125 patches and passed resources/Flutter/L10n/Gradle setup; Kotlin compilation is in progress. Node 22/24 tests and runtime checks are pending.
- Official APK Run #27 (`50662254071`) produced a verified static artifact: 42 requested classes, 46/46 source-index hashes, 11 DEX, original APK SHA match, redaction self-test 6/6 and independent secret scan 0. Run #28 (`50667613971`) is extracting 78 auth/quota classes; exact first-party request/response serializers remain open until that artifact is verified.

Do not treat the SIWC Free consent screen as proof that the independent native consumer route is denied. Conversely, do not claim Free entitlement, a successful login, or a working DSH ChatGPT provider until the native route and consumer behavior are actually verified. The reported general chat freeze remains a separate unresolved issue; run #1592 did not exercise this consumer adapter.

Detailed records: `DSH-SESSION-LEDGER.md`, `docs/session-log/2026-12-20-chatgpt-consumer-store-bridge-validation.md`, and the 2026-12-20 active-task checkpoint.


## 24. DSH Host integration seam for a separate consumer provider

This section records the DSH integration contract discovered from the pinned upstream source `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`. It is an architectural finding, not an implementation claim.

- **Custom authorization flow:** DSH exposes `ctx.authorization.registerFlow({ key, label, methods, run(session) })`. The real Host/RPC fixture `runtime/tests/app-auth-live.py` registers a synthetic flow under `llm-pi-ai/<provider>`, emits `session.notify`, awaits `session.prompt`, and commits a synthetic grant with `session.commit`. It performs no external OAuth. The existing `AuthBridge` calls `authorization.describe(recordKeyFor(provider))` and `authorization.begin({ key, method: 'oauth', signal, interaction })`; the interaction maps notices/prompts to the existing polled `appAuth` UI.
- **Direct LLM adapter:** DSH supports a plugin-owned adapter via `ctx.llm.registerAdapter([providerId], adapter)`, where the adapter extends `LlmAdapter` and implements `stream(options)`. The generic stream contract uses events such as `block-start`, `text-delta`, `reasoning-delta`, `tool-call-delta`, `block-end`, `usage` and `finish`. The existing `app/assets/engine/auth/siwc/provider.mjs` demonstrates the DSH adapter interface and event mapping only; its SIWC OAuth, endpoint, credential and token flow must not be copied as the ChatGPT consumer implementation.
- **AuthBridge limitation:** current `AuthBridge.PROVIDERS`, `#ensureRoute` and `#removeRoute` assume a `llm-pi-ai` settings route and a `credentials` grant record. A direct `LlmAdapter` registered at plugin load does not need that dynamic `llm-pi-ai` route. Before adding a consumer provider, extend the bridge with an explicit direct-adapter spec that skips `#ensureRoute/#removeRoute`, and make `list/usage/signOut` consult the consumer secure store. If a credential record is needed for existing UI state, keep it as non-secret metadata only; never put access/refresh tokens in the default YAML credentials file. Commit the secure grant and metadata atomically or clean up on partial failure.
- **Client enum/UI:** `packages/dsh_client/lib/src/subscriptions_api.dart` currently recognizes `openai-codex`, `anthropic` and `openai-siwc`. `app/lib/state/subscriptions_state.dart`, `app/lib/ui/providers/providers_page.dart`, `subscription_page.dart` and `subscription_sheet.dart` have exhaustive switches and SIWC-specific profile logic. A new consumer route needs a distinct wire ID (candidate `openai-chatgpt-consumer`), a separate label such as “ChatGPT Free”, enum/status tests, and UI handling that does not assume a `llm-pi-ai` profile. The actual provider ID and UI copy are not committed yet.
- **Store/flow boundary:** patch 0125 already provides the native vault bridge but is dormant until `chatgpt-consumer/provider.mjs` exists. The future provider module can own both the custom authorization flow and the direct `LlmAdapter`; it should use the bridge for grant persistence and DPoP operations, with no SIWC/Codex credential fallback.
- **Open protocol dependency:** the custom flow's actual steps, browser/callback/prompt behavior, device-key challenge, integrity/Sentinel requirements and request serializers remain dependent on the verified Run #28 APK artifact. Do not implement the real flow from the synthetic fixture; the fixture proves only the Host extension seam.

Sources inspected: `app/assets/engine/auth/bridge.mjs`, `app/assets/engine/auth/index.mjs`, `app/assets/engine/auth/siwc/provider.mjs`, `packages/dsh_client/lib/src/subscriptions_api.dart`, `app/lib/state/subscriptions_state.dart`, `app/lib/ui/providers/providers_page.dart`, `subscription_page.dart`, `subscription_sheet.dart`, and `runtime/tests/app-auth-live.py`.


## 25. 2026-12-20 — patch 0125 CI failure and correction

Run #1598 confirmed the new Android Kotlin source compiles and the existing DPoP key/proof tests pass. Its Node 22 test step then failed only because the new test file's relative import pointed to `./store.mjs` beside the test, while the implementation is deliberately under `app/assets/engine/auth/chatgpt-consumer/store.mjs`. The six consumer-store tests all failed with module-not-found; 88 other tests passed. This is a test harness path defect, not evidence of a bridge logic or Kotlin failure.

Patch 0125 now imports `../../assets/engine/auth/chatgpt-consumer/store.mjs`. The six tests pass locally under Node 22 in a mirrored app directory tree. Corrected patch blob SHA is `4d54f9284aa6431962d3260a5b3763daf5dd0770`. Run #1599 (`50671184652`, source commit `45da042b15d49109ce8cfbb1a322abd8d2e127ae`) is validating the correction; patch application passed, but downstream Node 22/24, runtime and smoke results are still pending.


## 26. Public consumer conversation transport — verified static contract

The public-app Valdi audit in `docs/session-log/2026-12-16-chatgpt-public-apk-valdi-stream-integrity-audit.md` provides the current transport baseline. These are client-observed request shapes, not a guarantee of server acceptance from DSH:

- Native API origin is `https://android.chat.openai.com`; OAuth/token endpoints remain on `https://auth.openai.com`. Do not use the Codex/web `chatgpt.com` route.
- Model discovery: `GET /backend-api/models?iim=false&supports_model_picker_upgrade_presets=true`; validate the returned default model and selected slug against the active account's catalog.
- Existing conversation parent resolution: `GET /backend-api/conversation/{id}`, reading `current_node`. A new conversation uses a generated message UUID.
- Requirements: `POST /backend-api/sentinel/chat-requirements` with an empty JSON object. The response can include a sentinel token and optional `turnstile`, `proofofwork`, or `so` challenges.
- Generation: `POST /backend-api/f/conversation`; the observed body includes `action:"next"`, optional `conversation_id`, `conversation_mode.kind:"primary_assistant"`, one latest user message with ID/text or multimodal parts, `model`, `parent_message_id`, `stream:true`, timezone offset and optional DIL settings. The public client sends the latest turn plus server conversation/parent IDs, not the full transcript on every turn.
- Observed headers include Bearer access token, `ChatGPT-Account-Id`, JSON content type and integrity/sentinel headers from the selected provider. DSH must send truthful DSH package/User-Agent identity and validate any header names/values. Never fabricate `X-Sentinel-Payload`, Play Integrity markers or internal app identity.
- SSE is POST-based with automatic reconnect disabled. `stream_handoff` closes the current transport and resumes at the supplied path plus `/resume` using conversation ID, model, offset, stream flag and `x-conduit-token`; the client permits at most three handoffs. The decoder recognizes `delta_encoding`, `delta`, `message`, `stream_handoff` and `message_stream_complete`, applying guarded JSON-patch-like operations Add/Append/Patch/Remove/Replace/Truncate.
- The decoder extracts conversation/parent IDs, assistant text, reasoning, DIL and entity references, but filters tool-role messages and internal recipient-directed assistant messages. It does not expose generic external tool-call events. If the owner-approved DSH tool orchestration is implemented, it must be bounded and DSH-controlled through the shared Host tool registry: strict allowlist, schema/permission validation, canonical history and tool-result provenance. Do not label it native model function calling.
- Local request cancellation/close is confirmed; remote cancellation and the relationship between `subscribe_ws_topic`/authenticated WebSocket and the main SSE response remain open. Attachments use `/backend-api/files`, a signed upload URL restricted to approved host suffixes, then `/backend-api/files/process_upload_stream`; validate destination hosts strictly. Optional history/library endpoints can be deferred while DSH canonical sessions are preserved.
- Safe integrity baseline: obtain sentinel requirements and proceed only if no first-party challenge is required. If `turnstile`, proof-of-work or device-integrity is required and DSH has no supported first-party provider, fail explicitly and record the response. The bundled native DeviceIntegrity service is internal-only (`com.openai.chatgpt.internal`, official debug signature); it is not a DSH implementation target. Do not forge attestation or impersonate the official package.

This closes the request/stream shape at a static client level, but not live Free entitlement, challenge success, server acceptance, remote cancellation, WebSocket handoff, quota attribution or native tool calling. Those remain explicit test/gap items.


## 27. 2026-12-21 — Run #30 protocol evidence and runtime CI scope

This section supersedes the earlier Run #28-only dependency wording in section 24/26. Runs #23, #29 and #30 are terminal; Run #30 has been independently verified.

### New static evidence from public APK
- DEVICE_KEY response subtype `axk0` is serialized with required `publicKey`, `challenge`, `deviceSignature`; `eaz` validates the nested DEVICE_KEY challenge before exposing the lookup-key string. `fg8` is a polymorphic/write-only AuthStepData serializer. The referenced nested challenge serializer `baz` and subtype serializer `z9z` remain to be exported.
- DPoP JWS protected-header serializer: optional `typ` (default `dpop+jwt`), optional `alg` (default `ES256`), required `jwk`. Claims serializer: required `htm`, `htu`, `iat`, `jti`, optional `ath`. This grounds the JSON field shape, not per-endpoint attachment or server acceptance.
- Usage credits serializer: required `unlimited` boolean, optional `balance` string. The upsell object is separate from the rate-limit object; it carries banner type/title/description/CTAs and optional presentation/reset/model/dismissal/request-url fields. The rate-limit nested model has nullable Double plus two integers, but its serializer is not yet exported; Free remaining/reset semantics remain unknown.
- Conversation stream handoff metadata recognizes `resume_sse_endpoint` and `subscribe_ws_topic`. It records resume/WS handoff state and throws a handoff exception under the observed conditions. This does not close remote cancellation, exact WebSocket transport, terminal semantics or the relationship to the main SSE response.
- Run #30 artifact: `17430828988`, 8,390,610 bytes, SHA-256 `4009f65ed76610178ca43f8da5f592b28fcd53a43a6013eeadf475910095071d`; APK base hash matched, 11 DEX, 43 source hashes matched, callgraph exit0, redaction self-test 6/6, 101 text files redacted. Independent conservative source scan found zero JWT/Bearer/token-assignment pattern hits.

### Runtime CI evidence is not consumer-provider evidence
- DSH CI #1607 completed SUCCESS: all 126 patches applied, Kotlin compilation, DPoP keystore/proof JVM tests including DEVICE_KEY test, Node22/24 regressions, API contract, ARM64 runtime build and runtime upgrade contract passed. APK/release steps were skipped.
- The 48 Node tests belong to the existing OpenAI subscription/SIWC Responses adapter, not the Android consumer adapter. The host smoke used a seeded fake grant and exercised Codex/Anthropic. The log `OpenAI channel initialization failed` is emitted by the legacy SIWC initializer (`openSiwcStore` → `createSiwcOAuth` → `registerSiwcProvider`), not by the consumer provider.
- The six failing subscription UI diagnostics are legacy `chatgptOfficial`/`openai-siwc` fixtures (36/42 overall); their test fixture explicitly uses route `openai-siwc`. This is not a failure of a current consumer UI. The older active-host fixture hypothesis is superseded.

### Remaining static targets and implementation boundary
Run #31 `50787922911` / job `156730572385` is active against the missing serializers `baz/caz/z9z`, `xme1/yme1`, `zoe1`, `gne1/hne1`, and conversation request/event classes `j5n0`, `kvu`, `pdd0`, `b0x0`, `mwu`, `jwu`, `ciu`. Do not launch an overlapping audit.

Patch 0125's native AndroidKeyStore-backed consumer grant/DPoP bridge and patch 0126's DEVICE_KEY proof primitive compile and their selected tests pass. They remain dormant until `chatgpt-consumer/provider.mjs` exists; that file is still absent. The next implementation step, after Run #31 is verified, is a separate direct `LlmAdapter` plus consumer auth flow using the native secure store bridge, initially tested with injected fetch/store mocks. Do not reuse SIWC/Codex credentials, endpoints or entitlements.

No real consumer login, real grant, live OpenAI inference, device operation, APK package/signing/install or account/settings change has occurred.
