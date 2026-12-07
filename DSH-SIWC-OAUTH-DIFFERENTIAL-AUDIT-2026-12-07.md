# DSH SIWC OAuth differential audit — 2026-12-07

## Scope

Compared the pinned DSH Go 1.4.1 SIWC implementation at `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` with OpenAI's official `openai/sign-in-with-chatgpt-devkit` implementation (`packages/local/src/oauth.ts`, main branch) and the current OpenID discovery document.

This audit focuses on the first authorization-code exchange that previously returned HTTP 400 `invalid_grant`. No live sign-in was attempted and no request was sent to OpenAI beyond retrieving the public discovery document.

## Protocol comparison

The core authorization-code exchange is aligned:

- Both use `https://auth.openai.com/api/accounts/authorize` and `https://auth.openai.com/api/accounts/oauth/token`.
- Both use `client_id=dynamic_agent_client` only for first registration and exchange the callback-issued client ID.
- Both request exactly `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`.
- Both use `resource=https://api.openai.com/v1` in authorization and token exchange.
- Both generate 32 random bytes for state, nonce, and PKCE verifier; derive the S256 challenge from the verifier; and use URL-safe base64 without padding.
- Both use an HTTP loopback callback on `127.0.0.1` with `/auth/callback`, and pass the same callback URI to the token exchange.
- Both send the authorization-code form as `application/x-www-form-urlencoded` with `grant_type`, callback-issued `client_id`, the callback code, `code_verifier`, `redirect_uri`, and `resource`.
- Both send the stable `ext_agent_host_id`. OpenAI's OSS guide explicitly requires it.
- Both validate callback state before consuming the callback and do not accept a mismatched client ID.

## Two implementation gaps found in the baseline are already addressed by the effective DSH transform

1. **Persist the issued client ID before code exchange.** OpenAI's DevKit calls `onRegistration(callback.clientId)` immediately after callback and before `tokenRequest()`. The pinned upstream DSH baseline did not durably save the issued client ID at that point. The current DSH transform now writes a minimal `{clientId, pendingRegistration:true}` record before the exchange, resumes it after process restart, and never treats it as a signed-in identity. Tests cover persistence-before-exchange, restart recovery, explicit sign-out, storage failure, and malformed records.
2. **Use the real app name as `agent_name_hint`.** The DSH baseline used `dsh-Go`; the current transform changes this to `DSH Go`, and the test checks the canonical label. OpenAI's OSS guide says to use the app's actual name consistently.

These changes are present in `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py` and were exercised by tests-only workflow #591.

## Confirmed non-causal implementation difference

The official DevKit obtains authorization, token, and JWKS endpoints from OpenID discovery and validates that they belong to the issuer. The DSH implementation currently uses constants for authorize, token, and JWKS (it already reads discovery for revocation). The live public discovery document currently declares exactly the same endpoints:

- authorization: `https://auth.openai.com/api/accounts/authorize`
- token: `https://auth.openai.com/api/accounts/oauth/token`
- JWKS: `https://auth.openai.com/.well-known/jwks.json`

So this is a maintainability/security-hardening difference, but not an explanation for the observed failure against today's discovery document. A later change may align DSH with discovery, but it should be independently tested and must not be presented as a fix for this `invalid_grant`.

## Reauthorization parity

The OSS guide recommends `id_token_hint` and optionally `login_hint` for returning users. The current DSH transform retains only the previously verified ID token as reconnect metadata, supplies the hints on reauthorization, and removes the retained hint on explicit sign-out. This does not affect a first-ever registration without a previously verified identity.

## CI evidence

Tests-only workflow #591: https://github.com/webmany1985-a11y/qwen/actions/runs/47840275495

- All 113 patches applied.
- Post-transform guard for the SIWC `invalid_grant` mapping passed.
- Node 22 OAuth/bridge suite: 85 passed, 0 failed, 1 skipped.
- Node 24.22.1 OAuth/bridge suite also passed.
- Unified provider diagnostics tests passed (23).
- Russian localization tests passed (131).
- Android runtime build, APK packaging, and publication steps were skipped.

## Conclusion

The current transformed DSH authorization-code request is materially aligned with the official OSS flow on the parameters that determine code redemption. The important baseline differences—durable client-ID journaling and canonical app-name hint—are already fixed in the transformation pipeline and covered by tests.

No client-side protocol mismatch has yet been found that explains the server's first-exchange `invalid_grant`. Do not change scopes, PKCE, callback URI, host ID, or retry semantics speculatively. The remaining high-value evidence is a safe, local capture of the exact serialized request shape and callback metadata for one controlled attempt, correlated with the private OpenAI Request ID. The server-side rejection reason itself cannot be inferred from the generic response.

No source code or OAuth permissions changed during this audit. No APK was built. No OpenAI support request was submitted.
