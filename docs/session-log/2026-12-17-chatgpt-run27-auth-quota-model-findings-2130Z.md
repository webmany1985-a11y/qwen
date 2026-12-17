# DSH ChatGPT — Run #27 source findings: auth, quota, model picker — 2026-12-17T21:30Z

## Run #27 artifact verification

- Evidence run `50155489297`, job `154664139655`: job concluded FAILURE only at the callgraph-validation helper. Artifact upload and redaction steps succeeded.
- Artifact `17165421824`, 7,946,391 bytes; local ZIP SHA-256 `7a4a2bd53b2d1cf120d55ee31a9aa7c14df33be95c6ec8be4f300e3ec63c622a`; `unzip -t` passed.
- Original APK SHA-256 expected/actual match the pinned `99dd40bb...`; 11 DEX inventoried; targeted source-index hashes 33/33 match.
- Callgraph generation itself succeeded; direct DOT parse: 306,823 nodes / 1,075,859 edges. The validation script failed on an over-escaped Python regex (`re.error: unterminated character set at position 6`), not on DEX parsing or graph generation.
- Redaction self-test 6/6 passed; 74 text files redacted; independent secret-pattern scan found 0 JWT/Bearer/OpenAI-key/private-key hits.
- JADX auto_exit=3 for 13/33 classes, with one Java file emitted each; 20/33 exit 0. Existing workflow fallback only triggers when no Java file exists, so the 13 are partial. Fix fallback to trigger on any nonzero auto exit.
- Corrected workflow run `50155596550` at commit `897ca9a423183ca5a8582b8107ddf06a24b7b122` was PENDING at last poll. It carries the same target list and corrected validation regex.
- Some Run #27 targets (`fxk0`, `soe1`, `aqf0`, `tyu0`, `cnf0`, `z5j1`) already exist in verified Run #15 source archive; no need to re-export those again.

## Native first-party login — endpoints and method distinction

Read-only sources: Run #15 `gcp0`, `zsq0`, `vn8`, `un8`, `w051`, `com.openai.feature.onboarding.impl.next.repository.a`; Run #27 `np`, `axk0`, `daz`, `baz`, `z9z`, `fg8`, `eg8`.

- The native login HTTP client `gcp0` accepts a generic `wn8` request, so there are two distinct authorize entry routes:
  - `vn8`: GET `api/accounts/authorize` (default email/OTP login path).
  - `un8`: POST `api/accounts/authorize/native` with `mte1` body; the repository source shows this is used for Google social-token exchange after `rg8.SocialTokenExchange`, with `ki8.Google`. It is not the default email login route.
- The default request object is `vn8(null)`; the onboarding repository creates `un8(subjectToken, mte1)` specifically for Google token exchange. `kg81` serializes `subjectToken` and `subjectTokenType`; its default token type is `http://auth0.com/oauth/token-type/google-id-token`.
- `zsq0` constructs the GET authorize query: 32 random bytes each for PKCE verifier/state/nonce, URL-safe Base64 without padding; code_challenge = SHA-256(verifier) encoded URL-safe Base64 without padding; method S256; response_type=code; audience `https://api.openai.com/v1`; client_id/redirect_uri/scopes from app config; requester app version; UI locale; android_device_id; optional workspace selection and reauth fields.
- Default scopes include `openid`, `email`, `profile`, `offline_access`, `model.request`, `model.read`, `organization.read`, `organization.write`. Audience/scope do not make this OpenAI API-key billing; this is the Android consumer auth-code flow.
- When the native flag is true and signer bytes are available, `zsq0` computes `app_hash`: SHA-256 of signing-certificate bytes → hex; concatenate package name + space + signer hash; SHA-256 UTF-8 bytes; standard Base64 encode; take first 11 characters. It also adds issuer `https://auth.openai.com`, `screen_hint=login_or_signup`, `hydra_flow=condense`, optional ccaps and app_hash. DSH must compute identity from its own package/signing cert; never spoof the OpenAI package or signer. Backend acceptance remains unknown.
- `gcp0` uses POST `api/first_party_authorize/next` for step transitions. `np` case 17 sends a `td8` envelope containing an `rg8` step and polymorphic `gg8` AuthStepData.
- `rg8` includes lookup_key_authentication, login_or_signup_start, login_start, create_account_start, create_account_password, email_otp_verification, contact_verification, identity_verification, about_you, login_password, workspace, reset_password_start/new_password/success, push_auth_verification, mfa_challenge/enroll, external_url, continue_to_social, social_token_exchange, token_exchange, token_response, start_web_flow, end, error, login_passkey, legacy_finish_onboarding, add_email, apple_intelligence_start, create_account_later/queued, email_otp_send, phone_otp_send, sign_in_with_chatgpt_consent/org, sso, unknown.
- The first-party response may carry `eaz(type,purpose,data)`; `daz` challenge fields are `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`.
- AuthStepData subtypes found in exported sources: `axk0` (JWK `g150`, `daz` challenge, extra string) and `kg81` (Google subject token/type). Exact `axk0` serializer names and `td8` envelope serializer remain to export.
- The onboarding repository raises `AuthorizeChallengeException` when `/api/accounts/authorize` responds with `cf-mitigated: challenge`. Treat this as an interactive gate; do not bypass it.
- `w051` allowlists `/api/accounts/authorize`, `/api/accounts/authorize/native`, and `/api/first_party_authorize/next`.

## Usage/quota response — high-level schema mapped

- `soe1` serializer `qoe1` fields: `rateLimit`, `codeReviewRateLimit`, `additionalRateLimits`, `credits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown`, `showUnifiedUsageInSettings`.
- `rateLimit` and `codeReviewRateLimit` are `bpe1` records; each contains two `zme1` windows. The `zme1` serializer field names are not yet exported.
- `additionalRateLimits` is a list of additional rate-limit records (nested serializer still to confirm).
- `credits` serializer `lle1`: `unlimited` boolean and optional `balance` string.
- `rateLimitUpsell` serializer `bne1` maps to `jne1`: `bannerType`, `title`, `description`, `ctas`, `descriptionMarkdown`, `newChatLabel`, `resetAt`, `presentation`, `modelSlug`, `dismissalPolicy`, `requestUrl`.
- No explicit plan-type field appears in this `soe1` usage response. Free entitlement attribution is not established by this DTO alone. Need `woe1`/usage fetch path and nested `zme1` serializer before implementing a quota display.

## Model picker — service shape found, catalog source still open

- `aqf0` is the model-picker ViewModel; `y3u` is its repository; `e3u` carries a `d3u` model configuration, `tbh` plan type, `k3u` selected model and additional booleans/strings.
- `n3u` is a two-string model identifier pair. `d2o0` instruments `ModelsRepository/fetchModelData` and accesses a `models` remote-config/data key.
- The actual model-data service interface (`i3o0`/`j1o0`), `d3u`, `tbh`, and nested model serializers were not exported. Do not invent a model endpoint or Free-tier model list.

## Next steps

1. Poll corrected run `50155596550`; its artifact should independently confirm the graph-validation script.
2. After that run is terminal, create one focused export for: fallback of the 13 nonzero classes; main-send wiring `l9c`, `wt11`, `dnd`, `txq`, `whu`, `uhu`, `qdh`, `wft`, `vft`; first-party serializers `mte1/kte1`, `td8/ud8`, `eaz`, `ywk0`, `lg8`; model/quota services `d3u`, `tbh`, `i3o0`, `j1o0`, `ss50`, `xme1`, `zoe1`, `woe1`, `zne1`, `kqe1`.
3. Fix the fallback gate to trigger on nonzero auto exit, preserving both auto and fallback outputs and hashes.
4. Only then implement patch 0119+ for `openai-chatgpt-consumer`; no DSH source/provider/build/runtime/device/account changes have been made yet.

No live ChatGPT requests or device/account/settings changes occurred.
