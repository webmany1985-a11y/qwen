# DSH SIWC — Free eligibility and primary invalid_grant checkpoint
Date: 2026-12-07

## Confirmed official eligibility boundary
The current OpenAI SIWC Quickstart explicitly distinguishes identity sign-in from optional ChatGPT plan usage:
- Any existing ChatGPT account can sign in for identity; identity-only clients request `openid profile email`.
- Open-source app plan usage is documented for eligible ChatGPT Plus and Pro users.
- ChatGPT plan usage requires separate Responses API scopes; only when the user grants those scopes does the token response include an access token for eligible inference.
Sources:
- https://developers.openai.com/siwc/quickstart (lines 959–982)
- https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus (lines 55–58; eligible Plus subscribers)
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery (lines 959–967)

## Important distinction
The user's DSH SIWC account is confirmed to be ChatGPT Free. Free is not documented as eligible for ChatGPT plan usage in the open-source SIWC Quickstart. This means DSH must not promise model inference billed to the Free ChatGPT plan.

However, OpenAI's current specification says that after a successful OAuth exchange, if a valid ID token is returned without `chatgpt.tokens.use.direct`, the app should retain identity-only sign-in and disable ChatGPT-plan inference. Therefore Free eligibility explains why plan-usage permission may be absent, but it does NOT, by itself, prove why the first authorization-code token exchange returned HTTP 400 `invalid_grant`.

## Community correlation
OpenCode issue #55211 has the same observed post-browser-callback HTTP 400 during the SIWC code exchange. The original reporter explicitly confirmed Free; another commenter reported the failure stopped after resubscribing to a paid plan, while acknowledging uncertainty about causality. OpenCode issue #61503 independently records the same callback-complete/token-exchange-400 symptom on Free and confirms legacy Codex browser works. These reports strongly correlate Free with this failure pattern but do not expose OpenAI server-side proof of the cause.
Sources:
- https://github.com/anomalyco/opencode/issues/55211
- https://github.com/anomalyco/opencode/issues/61503

## DSH implementation evidence
The audited DSH SIWC implementation uses the documented authorization/token endpoints, dynamic first-registration client ID followed by the issued `oaiapp_...` client ID, exact loopback redirect URI, S256 PKCE verifier/challenge pairing, form-encoded authorization-code exchange, and expected resource. Existing regression tests cover these values. No proven client-side protocol mismatch has been found.
The live device trace shows callback/state/code accepted, then the first token exchange returns HTTP 400 `invalid_grant`. The response has no usable description; safe diagnostics report string-shaped error, code `invalid_grant`, reason `unclassified`. No token is saved.
The two server request IDs remain private support-correlation data and must not be posted to public issue trackers.

## Current conclusion
- Strongest product limitation: ChatGPT Free is not documented as eligible for SIWC ChatGPT-plan inference in open-source apps.
- Strongest observed failure correlation: public Free-account reports match the DSH first-exchange HTTP 400 pattern.
- Still unproven: that Free eligibility is the precise server-side reason for the token endpoint's `invalid_grant`. Official docs describe identity-only success after a successful exchange, not an expected `invalid_grant` for Free.
- Do not change PKCE, client ID, redirect URI, state, resource, or request encoding without new evidence.
- Do not ask the user to buy a paid plan, repeat OAuth, switch VPN, use API keys, or substitute Codex.
- Do not build/install an APK for this hypothesis.
- A supported identity-only implementation could authenticate the Free account but must explicitly keep plan inference disabled; that would not provide DSH model inference from the Free ChatGPT allowance.

## Next engineering action
Inspect whether the DSH sign-in UX and OAuth request should explicitly separate identity-only login from optional plan-usage consent. First perform a no-change source/test design review. Any implementation must:
1. Preserve the existing Plus/Pro plan-usage flow.
2. Allow identity-only sign-in without falsely marking the account as inference-capable.
3. Expose a clear disabled-plan status in the UI/provider diagnostics.
4. Never retry the same rejected token exchange blindly or bypass OpenAI eligibility.
5. Add regression tests for identity-only token response and plan-enabled token response before any source edit.


## Additional current Help Center clarification (checked 2026-12-07)
The Help Center article "Using your ChatGPT plan in other apps and sites" (updated six days ago) explicitly says:
- Anyone can sign in to participating apps with ChatGPT.
- Plan usage for participating commercial apps requires Go, Plus, Pro, or Business, subject to app/workspace controls.
- Supported open-source tools remain available to all ChatGPT users.
- If an app says the account is not eligible, signing in again or buying credits does not make it eligible.
Source: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites (especially lines 14–20, 112–118).

For this DSH open-source SIWC path, the more specific developer Quickstart still says eligible Plus and Pro users can use their ChatGPT plan in open-source apps (lines 959–982). Thus Free can authenticate identity, but Free plan-backed inference is not documented as eligible. The Help Center's "open-source tools remain available to all users" must not be interpreted as a grant of plan usage.

This makes the correct product behavior clearer: DSH may offer identity-only sign-in for Free, but must mark plan usage disabled and must not expose an inference-capable OpenAI provider. The observed HTTP 400 invalid_grant remains an unexpected failure mode, not the documented eligibility response. No scope downgrade or retry-on-invalid_grant should be implemented without a separate supported-flow review and regression tests.

## DSH scope behavior and next decision
Pinned DSH oauth.mjs defines a single scope string containing openid, profile, email, offline_access, resource.invoke, and chatgpt.tokens.use.direct. The code already computes planEnabled from the granted scopes and has a plan-permission-missing state; a successful response without direct plan permission is not supposed to enable inference. However, the initial sign-in always requests plan usage rather than offering an identity-only mode first.

This creates a possible product-flow improvement, not a proven fix for the current 400: separate the identity-only sign-in choice from the optional plan-usage consent/re-consent. A Free account can then finish identity authentication without DSH claiming model access. Do not silently downgrade scopes after invalid_grant: that code can represent other invalid authorization-code conditions, and the published recovery rule is to discard the code and restart authorization with the issued client ID.

The immediate blocker for the user's desired Free-plan inference is policy eligibility, not a proven DSH code defect. The immediate blocker for identity sign-in is still the unexpected token endpoint invalid_grant. Resolving the latter requires OpenAI support/server-side correlation with the request IDs already captured locally. Keep those IDs private; never publish them in this public repository.
