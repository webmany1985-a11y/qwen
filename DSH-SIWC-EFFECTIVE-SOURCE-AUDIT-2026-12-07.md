# DSH SIWC effective-source audit — 2026-12-07

## Why this audit exists

The pinned upstream repository `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` is not the exact source packaged by the Russian integration workflow. The workflow checks out that commit, applies the numbered patches, then runs additional Python source transforms before tests and APK packaging. SIWC conclusions must be based on the post-transform source, not upstream alone.

Workflow: `.github/workflows/dsh-go-russian-apply.yml` on `webmany1985-a11y/qwen:dsh-go-russian-integration`.

## Verified effective build sequence

After the numbered patch series, the workflow runs:
1. `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py`
2. `dsh-go-russian/scripts/apply-siwc-callback-trace.py`
3. Provider-auth diagnostics and remaining build transforms.
4. Node OAuth tests, Android/runtime tests, APK packaging, and a packaged-APK marker check for SIWC diagnostics.

The workflow explicitly checks the final APK's `oauth.mjs` and `bridge.mjs` for the expected diagnostic markers. This means the packaged implementation is upstream plus all patches and transforms, not the clean pinned upstream file.

## Correction: id_token_hint is already implemented in the effective build

The upstream `oauth.mjs` alone does not retain an ID token in `registrationOf()` and does not send `id_token_hint` or `login_hint` on reauthorization. However, the executed `apply-siwc-token-diagnostics.py` transform adds all of the following:
- Retains the last verified ID token in registration metadata.
- Preserves the previous verified ID token while a refresh-rotation ID token is being verified.
- Sends `id_token_hint` and `login_hint` for a selected returning registration.
- Removes the retained ID-token hint on explicit sign-out.
- Adjusts regression fixtures/assertions for the retained hint.

Therefore the earlier observation that the effective DSH build lacked `id_token_hint` was incorrect. The feature is added during the integration build. This is a correction to the upstream-only audit, not a new defect.

## Confirmed remaining metadata mismatch

The upstream source sets `agent_name_hint=dsh-Go` for first registration. The workflow's SIWC transforms do not replace that literal. Android production app label is `DSH Go`; side build label is `DSH Go 测试`. OpenAI's current OSS registration guide says this hint should be the actual app name consistently and describes it as display metadata, not identity:
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in

This remains a low-risk conformance mismatch to correct in a justified source patch. It is not a proven cause of the initial token-endpoint `invalid_grant`, because registration has already returned a code and issued client ID by the time the exchange fails.

## Primary invalid_grant assessment unchanged

The effective build still uses the documented core first-registration contract: dynamic registration entrypoint, stable host ID, callback-issued client ID, exact loopback redirect URI, PKCE S256, same verifier and redirect URI in the token exchange, and the required resource. The integration workflow applies one bounded fresh-authorization retry after `invalid_grant`, retaining the issued client ID. No new source-level defect explaining the first HTTP 400 has been established.

The token-endpoint failure remains `HTTP 400 invalid_grant`, response body without useful description, reason unclassified. Free plan eligibility remains a leading but unconfirmed server-side hypothesis; the official documented missing-plan-permission path is after a successful exchange, so Free eligibility alone is not proof of this particular 400. The exact reason requires private OpenAI Support correlation using the already captured request IDs.

## Actions

- No source code changed.
- No OAuth attempt made.
- No APK built or installed.
- No Codex configuration changed.
- Continue auditing the effective post-transform source and tests; do not treat upstream-only differences as packaged defects.
