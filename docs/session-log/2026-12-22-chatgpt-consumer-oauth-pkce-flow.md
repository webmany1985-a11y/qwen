# ChatGPT Consumer OAuth PKCE flow — static APK audit

Date: 2026-12-22  
Repository/branch: `webmany1985-a11y/qwen` / `dsh-go-russian-integration`  
Source: verified public ChatGPT APK 1.2026.342, package `com.openai.chatgpt`, SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

## Evidence used

Downloaded the already completed `telefon-kanal` Run #50 evidence artifact (ID `17467043951`) and the per-DEX source-export artifact (ID `17038290516`) through the connected GitHub repository. Both ZIP archives passed `unzip -t`. SHA-256:
- Run #50 targeted/callgraph ZIP: `85d6e280d8f5a9e81e014dbebfa0fe8c7a0ba52d0c568229497ac8a33035a31c`.
- Per-DEX source ZIP: `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`.

Read-only source classes: `zsq0`, `ib8`, `xsq0`, `o5j1`, `m5j1`, `j5j1`, `r6j1`, `WebAuthenticationActivity`, `k5j1`, `i5j1`, `v6j1`, `p68`, and `sn8`.

## Confirmed authorization request construction

- `zsq0.c()` generates 32 cryptographically random bytes and encodes them Base64URL without padding. `zsq0.b(...)` creates three such values: PKCE verifier, OAuth state, and nonce.
- The PKCE challenge is SHA-256(verifier), Base64URL without padding, with `code_challenge_method=S256`.
- The request parameter map includes `scope`, `audience=https://api.openai.com/v1`, `response_type=code`, `client_id`, `redirect_uri`, `code_challenge`, `code_challenge_method`, `state`, `nonce`, `requester_metadata_app_version`, `ui_locales`, and `android_device_id`. `supports_workspace_selection=true` is added when its feature flag is enabled.
- The configured default scope set in `ib8` is `openid email profile offline_access model.request model.read organization.read organization.write`. The generator ensures `openid` is present when its boolean argument is false.
- The normal login orchestration in `k5j1` invokes the generator with that boolean false. The alternate true branch adds `issuer=https://auth.openai.com`, optional `ccaps`, `screen_hint=login_or_signup`, `hydra_flow=condense`, and a package/signature-derived `app_hash`. Do not copy that alternate branch's app-hash behavior into DSH without a separate product/identity decision.
- The authorization base URI is read from `ib8.d.h`; the redirect URI from `ib8.c`. Their concrete runtime values and the configured OAuth client ID were not resolved in this export slice. Do not invent them.

## Browser handoff and callback validation

- `m5j1.b(...)` constructs the authorization URI by appending the parameter map to the configured base URI. It uses the selected browser/Custom Tabs service where available and falls back to launching a Custom Tab intent. It starts `WebAuthenticationActivity` to own the callback.
- `WebAuthenticationActivity.onResume()` accepts a callback only when scheme, host, and path match the configured redirect URI, then compares the returned `state` with the saved state. It handles OAuth `error` and `error_description`; a missing/blank `code` is rejected. A mismatch returns an explicit auth failure.
- The verifier/state/nonce live in the in-memory `xsq0` object attached to the pending auth session; this audit does not establish a durable process-death recovery format for the pending authorization transaction.

## Authorization-code exchange and ID-token checks

- After the callback, `k5j1` calls `p68.a(clientId, code, verifier, ...)`. `p68.a` constructs `sn8(clientId, code, verifier, redirectUri, optionalContext)` and sends it through the shared auth request pipeline to `https://auth.openai.com/oauth/token`.
- `sn8` is the authorization-code request DTO. Its constructor proves the semantic values and default grant type `authorization_code`; the generated serializer `qn8` was not present in this artifact, so exact JSON property names are still unverified. Do not assume or hardcode a guessed JSON schema.
- The returned credential model is passed into the login flow. The ID-token value is decoded and checked by `v6j1.a`: issuer must equal `https://auth.openai.com`, subject must be present, audience must contain the OAuth client ID, multi-audience tokens must have matching `azp`, `exp` and `iat` must exist, and expiration has a 60-second clock-skew allowance. `k5j1` separately compares the ID-token `nonce` claim with the generated nonce.
- The inspected methods establish these claim checks; this slice does **not** prove JWT signature verification or the full token-response JSON serializer. Those remain separate evidence gates.

## Implementation implications for DSH

The previous statement that no first-party initial-login flow had been recovered is now outdated. A concrete public-app PKCE/browser/callback/code-exchange sequence is established. However, production DSH auth still must not be wired yet:
1. Recover the exact OAuth client ID and redirect URI configuration, including Android manifest intent filter/verified callback ownership.
2. Export `qn8`/its companion and any supporting serializer to confirm authorization-code JSON keys; recover the token response serializer's exact JSON keys as well.
3. Confirm ID-token signature/JWKS validation and nonce handling from the complete call chain; don't treat claim parsing alone as cryptographic verification.
4. Test PKCE/state/nonce, callback mismatch, cancellation, duplicate callback, browser unavailable, process death, code exchange, DPoP, token persistence/rotation and account isolation with mocks/instrumented Android tests.
5. Keep refresh and revoke separate: refresh is POST `/oauth/token` with DTO `zvz0` and default `refresh_token`; revoke is POST `/oauth/revoke` with DTO `aic1` (`clientId`, `token`). Their generated serializers and lifecycle wiring are separate contracts.

No source implementation, live login, live HTTP request, challenge interaction, account/device mutation, or APK packaging was performed during this audit.

## Addendum — OAuth client ID and redirect URI configuration resolved

A second pass followed the `ib8` dependency to its generated provider `z68.invoke()` and configuration object `t9h`:

- OAuth client ID (`t9h.e` → `ib8.a`): `app_xwBKzt04752TTSfXnki17hmB`.
- Authorization endpoint (`ib8.d.h`, where `ib8.d = ib8.i)): `https://auth.openai.com/api/accounts/authorize`.
- Redirect URI construction is exact: `{application.packageName}://auth.openai.com/android/{application.packageName}/callback`. For the audited public package `com.openai.chatgpt`, that is `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`.
- This is a package-derived redirect. DSH must not impersonate `com.openai.chatgpt` or copy its package-specific callback. Its own package-derived URI would be different, and acceptance of that URI by this OAuth client/server has not been verified. Treat redirect registration/acceptance as a hard blocker until independently confirmed.
- The static source also has a separate Google OAuth client ID in `t9h.f`; it is not the OpenAI OAuth client ID and must not be substituted.
- The official app's configured User-Agent is version/package-specific. DSH must use truthful DSH identity and must not copy the official package/version User-Agent.

This resolves the previously unknown official client ID and callback construction, but it does not prove that the official OAuth client accepts a third-party DSH redirect URI.

## Addendum — DSH package identity and callback manifest check

Inspected the exact upstream DSH Go source commit pinned by the integration workflow, `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
- Release `applicationId`: `io.github.ccch1mneyyy.dsh_app`.
- Side-by-side test build suffix: `.test`, therefore test `applicationId`: `io.github.ccch1mneyyy.dsh_app.test`.
- The official ChatGPT callback template, if independently accepted for a third-party package, would produce candidate DSH URIs:
  - release: `io.github.ccch1mneyyy.dsh_app://auth.openai.com/android/io.github.ccch1mneyyy.dsh_app/callback`
  - side-by-side test: `io.github.ccch1mneyyy.dsh_app.test://auth.openai.com/android/io.github.ccch1mneyyy.dsh_app.test/callback`
- These are calculated candidates only. No evidence establishes that the official OAuth client accepts either URI.
- The pinned DSH AndroidManifest currently has no ChatGPT/OpenAI OAuth callback intent filter. Its existing exported VIEW/BROWSABLE custom-scheme filter is only `dshgo` on `LinkTrampolineActivity`; it is not an OAuth callback handler. No manifest or application source was changed.

Therefore, before a DSH auth implementation can be enabled, the product must have a supported callback registration/acceptance path for the truthful DSH package. Do not use the official `com.openai.chatgpt` package URI, spoof package identity, or assume that adding an Android intent filter makes an unregistered redirect valid.
