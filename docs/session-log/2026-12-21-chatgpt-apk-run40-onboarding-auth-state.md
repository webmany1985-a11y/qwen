# 2026-12-21 — APK Run #40 onboarding/AuthStep state-machine audit

## Artifact integrity

- Repository: `webmany1985-a11y/telefon-kanal`
- Workflow run: `50821633606` (Run #40), SUCCESS.
- Artifact: `17447931537`, `chatgpt-targeted-analysis-b5493995210b87abdd425751256504c2ed82e317`
- Artifact SHA-256: `124f56aa9560ca5a64af568b646efd6d7f3c8937e5d9197f8196416cc935fa59`
- Base APK expected and actual SHA-256 matched: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- All 11 DEX files enumerated; call graph completed with exit code 0.
- 27 classes targeted; 8 difficult classes required single-class fallback decompilation.

## Confirmed first-party onboarding contract

### Step enum and request object

- `rg8` serializes exact wire step strings: `lookup_key_authentication`, `login_or_signup_start`, `login_start`, `create_account_start`, `create_account_password`, `email_otp_verification`, `contact_verification`, `identity_verification`, `about_you`, `login_password`, `workspace`, `reset_password_start`, `reset_password_new_password`, `reset_password_success`, `push_auth_verification`, `mfa_challenge`, `mfa_enroll`, `external_url`, `continue_to_social`, `social_token_exchange`, `token_exchange`, `token_response`, `start_web_flow`, `end`, `error`, `login_passkey`, `legacy_finish_onboarding`, `add_email`, `apple_intelligence_start`, `create_account_later`, `create_account_later_queued`, `email_otp_send`, `phone_otp_send`, `sign_in_with_chatgpt_consent`, `sign_in_with_chatgpt_org`, `sso`, and `unknown`.
- `td8` is the step request DTO: required `rg8` step plus optional `gg8` AuthStepData payload.
- `ki8` enumerates authentication methods: Email, Google, Phone, Apple and Microsoft.

### Actual transition endpoint and response

- `rcp0`, called by `com.openai.feature.onboarding.impl.next.repository.a.k(step, data)`, invokes the network client with exact path `api/first_party_authorize/next`.
- The request path is therefore no longer speculative. The request's exact JSON field mapping, session headers/cookies and response serializer still need the network-client and serializer audit in Run #41.
- `tn8` is the resulting transition DTO: `ug8` flow state, two strings, and optional `eaz` challenge wrapper.
- `ug8` is a polymorphic flow-state base. Its helpers expose a nested `mg8` state/error object and current step; `mg8` contains nullable Boolean, Map and two List fields. Exact serialized field names and subtype registry remain open.
- The onboarding repository updates its UI state from the transition response and branches on the returned `ug8` state; it is not a single fixed email/password form.

### DEVICE_KEY continuation

- The returned `tn8.d` may contain `eaz`; the wrapper checks the type `DEVICE_KEY` and delegates challenge validation.
- `gaz.a(eaz, signer)` extracts the challenge, invokes the device-key signer, and builds `axk0` from the returned public JWK, original challenge and device signature.
- This matches the already recovered `publicKey`, `challenge`, `deviceSignature` proof DTO. DSH's AndroidKeyStore bridge can supply the signature operation; the remaining question is exact serializer and request-state placement.
- `fg8` remains the polymorphic `AuthStepData` serializer whose generic deserializer throws. Do not treat it as the server response parser.

## Remaining audit target

Run #41 will target the network client `dng`, its configuration `xep0`, and the serializers for `td8`, `ug8`, `tn8` and `gg8` (`rd8`, `wg8`, `uwk0`, `fg8`, etc.). This should recover the exact request JSON, base URL, session/PKCE state, response subtype registry and the initial authorize call preceding `/api/first_party_authorize/next`.

## Safety boundary

Static inspection only. No account credentials were entered, no live authorization request was sent, no challenge was solved, no APK built/installed, and no device/account/settings state changed.
