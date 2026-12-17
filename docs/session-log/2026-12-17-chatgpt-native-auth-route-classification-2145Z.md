# DSH ChatGPT — Native auth route classification and separate WebLogin path — 2026-12-17T21:45Z

## Default native email/OTP route

- The onboarding repository `com.openai.feature.onboarding.impl.next.repository.a` initializes its active request as `new vn8(null)`; `vn8` is GET `api/accounts/authorize`. This is the default login route.
- The same repository constructs `new un8(subjectToken, mte1)` only after the `rg8.SocialTokenExchange` step and passes `ki8.Google`; `un8` is POST `api/accounts/authorize/native`. This is the Google social-token exchange path, not the default email/OTP path.
- Both request types implement `wn8` and are accepted by the same `gcp0` native login HTTP client.
- Step transitions use POST `api/first_party_authorize/next` with `td8(rg8 step, gg8 AuthStepData)`.
- The default GET query builder `zsq0` produces PKCE verifier/state/nonce and S256 challenge, client_id, redirect_uri, scopes, audience, app version/locale, android_device_id and conditional app_hash.
- `w051` allows all three paths: `/api/accounts/authorize`, `/api/accounts/authorize/native`, `/api/first_party_authorize/next`.
- The repository throws `AuthorizeChallengeException` if the authorize response carries `cf-mitigated: challenge`; treat it as an interactive gate.

## Native flow response still open

- `tn8` carries a polymorphic `ug8` flow state, code-verifier-like string, nonce-like string and optional `eaz` challenge. `ug8` is polymorphic via `wg8`; the concrete state subtype registry and final token/code response mapping are not yet exported. Do not assume the native route returns a bearer token directly.
- The first-party `AuthStepData` serializer envelope `td8` and `axk0` serializer remain to export.

## Separate WebLogin token exchange — not the approved primary route

- Callgraph shows `vdp0.a/b/c` and `p68.a/b` are used by `cmp0`, `udp0`, `pf91`, and `o7j1`; `z5j1` is also in this WebLogin branch. This is distinct from the `gcp0` native login repository.
- The `vdp0/p68` branch has an `oauth/token` authorization-code exchange using a DPoP key and an `sn8` DTO (clientId, code, codeVerifier, redirectUri, optional authSessionLoggingId, grantType=authorization_code). However, no direct callsite proves this is the token exchange for the `gcp0` native flow.
- The active task excludes browser/WebLogin OAuth fallback. Do not reuse `vdp0/p68/o7j1/pf91/z5j1` as the consumer route unless later source evidence links it to the native `gcp0` flow. Keep this branch classified as separate/out-of-scope for now.
- The onboarding repository's `vdp0` field is cleared/reset on native flow failures; this alone does not prove that the `vdp0` token exchange is used by that flow.

No DSH source/build/runtime/device/account/live requests changed.
