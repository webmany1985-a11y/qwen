# 2026-12-21 — APK Run #40 onboarding/auth repository audit

## Provenance
- Repository: `webmany1985-a11y/telefon-kanal`
- Workflow Run #40: `50821633606`, SUCCESS; job `156845412482`.
- Source commit: `b5493995210b87abdd425751256504c2ed82e317`.
- Artifact: `17447931537`, `chatgpt-targeted-analysis-b5493995210b87abdd425751256504c2ed82e317`.
- Artifact SHA-256: `124f56aa9560ca5a64af568b646efd6d7f3c8937e5d9197f8196416cc935fa59`.
- Base APK verification and all 11 DEX files completed; 27 targets were decompiled, with fallback used for six classes; call-graph generation, redaction and upload succeeded.

## Confirmed findings
- `com.openai.feature.onboarding.impl.next.repository.a` is the onboarding repository/coordinator. Its request helper dispatches first-party authorization-step requests through `api/first_party_authorize/next`.
- The step enum serializer exposes these wire values: `lookup_key_authentication`, `login_or_signup_start`, `login_start`, `create_account_start`, `create_account_password`, `email_otp_verification`, `contact_verification`, `identity_verification`, `about_you`, `login_password`, `workspace`, `reset_password_start`, `reset_password_new_password`, `reset_password_success`, `push_auth_verification`, `mfa_challenge`, `mfa_enroll`, `external_url`, `continue_to_social`, `social_token_exchange`, `token_exchange`, `token_response`, `start_web_flow`, `end`, `error`, `login_passkey`, `legacy_finish_onboarding`, `email_otp_send`, plus additional serialized values shown by the enum.
- The repository identifies a Cloudflare-mitigated challenge specifically when `/api/accounts/authorize` returns HTTP 403 with `cf-mitigated: challenge`, then surfaces an `AuthorizeChallengeException`. This is an explicit interactive challenge boundary, not a token response.
- The DEVICE_KEY proof helper validates the challenge through the first-party Base64URL validator, invokes the device-key signer, and constructs the serialized result with `publicKey`, `challenge`, and `deviceSignature`. The nested challenge DTO contains `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, and `signature`.
- The repository's social-token-exchange path consumes a `SocialTokenExchange` step and continues through the common auth-step runner.

## Not established
- Run #40 does not prove a complete server-accepted login transition graph, request/response bodies for every step, signed-message canonicalization, token exchange response schema, refresh-token rotation, DPoP requirements per endpoint, or entitlement acceptance.
- No live login, challenge solving, token exchange, API inference, device action or APK installation occurred. Do not invent missing request schemas or bypass first-party integrity checks.

## Implementation gate
- The separate direct LlmAdapter core is now present in qwen (patch 0131; mock CI Run #33: 50 passed, 0 failed), but provider registration and first-party auth remain unimplemented.
- Runtime-only qwen Run #1632 (`50825707620`) is validating the 131-patch chain and Android/runtime build. Treat it as in progress until GitHub reports a terminal conclusion.
- Next evidence target: follow the concrete onboarding repository call sites into the serializers/request executor for the authorize/next request DTOs and token-response DTO. Only after the accepted transitions and refresh semantics are proven should the dedicated auth coordinator be implemented.
