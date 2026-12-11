# ChatGPT — identity-only Free sign-in design review

UTC: 2026-12-11T16:31:00Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Reviewed effective artifact: #862 / run `48796970695`, job `150024580664`, source SHA `68fd6da65847b23deaa2ec924e0031fe716e9181`.
Type: read-only design review; no source changes, tests, build, install or device changes.

## Effective implementation findings

Re-read the packaged `assets/flutter_assets/assets/engine/auth/siwc/oauth.mjs` and `auth/bridge.mjs` from the exact #862 APK (SHA-256 `fcfec5c0602460149599e154b2009fea0ea5c101c0212cfa644999211f2d9da6`).

1. The OAuth flow has one fixed `SCOPE` containing `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`. It does not expose a distinct identity-only authorize mode.
2. `parseTokenSet()` requires a non-empty bearer `access_token`, positive `expires_in`, a scope list, and an `id_token` for first sign-in. It therefore rejects an ID-token-only response.
3. `accountStatus()` returns `signedIn: true` only when a token `grant` object exists. A stored registration without tokens is reported as `signedIn: false`, with reconnect available.
4. `access()` checks `hasPlanPermission()` and throws `plan_permission_missing` before returning an inference access token. This is a useful fail-closed guard and must be preserved.
5. The bridge status path already exposes `signedIn` and `planEnabled`, so the data contract has a partial basis for showing identity-only status, but the OAuth record/parser/UI path does not currently implement that state.

## Consequence

- Free account identity-only sign-in is allowed by current SIWC docs, but DSH's effective flow does not currently model an ID-token-only sign-in.
- Free ChatGPT-plan inference remains ineligible/not documented for this open-source plan-use route. Identity-only sign-in would not produce model inference or a Free plan allowance.
- This design gap is separate from the historical token endpoint HTTP 400 `invalid_grant`; implementing identity-only mode does not explain or repair that error.

## Safe design if identity-only sign-in is desired

Implement it as an explicit user-selected mode, never as an automatic fallback after `invalid_grant`:
- Request exactly `openid profile email` for identity-only; keep the existing full plan-use scope set unchanged for eligible plan usage.
- Add a distinct identity-only persisted record with issued client ID, verified subject/email, and validated ID token metadata; do not fabricate access/refresh tokens.
- Verify ID-token signature, issuer, audience/client ID, expiry and nonce. Handle `at_hash` only when an access token is actually present and required by the token.
- Return `signedIn: true`, `planEnabled: false`; keep `access()` fail-closed with `plan_permission_missing`.
- Ensure the model picker/provider route is disabled for identity-only state, with a clear status rather than a false connected/inference-ready state.
- Sign-out must clear the identity-only local record; no token revocation call should be fabricated when no refresh token exists.
- Add regression tests for identity-only parsing/persistence/status, no inference token exposure, model route disabled, sign-out, and unchanged Plus/Pro full-plan flow.

## Decision / next step

No implementation was made because identity-only sign-in does not satisfy the user's desired ChatGPT model inference from a Free plan. It is an optional identity UX improvement, not a fix for the current model-access blocker. Keep ChatGPT as the only active provider. Continue with the fresh post-update callback evidence; do not build another diagnostic APK. The old invalid_grant Request IDs remain for private OpenAI Support correlation; no root cause can be inferred locally.
