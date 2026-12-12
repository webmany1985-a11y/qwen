# Public GitHub research — SIWC authorization-code invalid_grant

Date: 2026-12-12  
Scope: public GitHub prior art and current OpenAI SIWC documentation. No OpenAI support message, email, issue, or form was sent.

## Findings

### 1. Current OpenAI guidance explicitly prescribes one bounded reauthorization after authorization-code invalid_grant

The current [OpenAI SIWC registration and sign-in guide](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) says: if code exchange returns `invalid_grant`, discard that code and start a fresh authorization with the issued client ID retained for that attempt. The new-registration callback's issued `oaiapp_…` client ID is the ID used for exchange; do not exchange with `dynamic_agent_client`.

This is a documented recovery path, not proof of the server-side reason for the first rejection. It does mean that a bounded second browser authorization using the issued ID is not an invented workaround or an unbounded retry loop.

### 2. Official DevKit and independent live clients distinguish code exchange from refresh failures

- [openai/sign-in-with-chatgpt-devkit#5](https://github.com/openai/sign-in-with-chatgpt-devkit/issues/5): the reporter ran the unmodified DevKit and separately captured a live Pi login. A fresh dynamic registration's `grant_type=authorization_code` exchange returned HTTP 200; the subsequent `grant_type=refresh_token` returned HTTP 400 `invalid_grant`. The issue is about refresh-token renewal, not first code exchange.
- [justrach/codegraff#1422](https://github.com/justrach/codegraff/issues/1422): the project's report states that registration, sign-in, authorization-code exchange and Responses requests work; refresh fails with `invalid_grant`. This is also a refresh-stage failure.
- [pingdotgg/t3code#14356](https://github.com/pingdotgg/t3code/issues/14356): reports the same refresh-token failure. Do not treat these refresh reports as evidence explaining DSH's initial code-exchange failure.

### 3. A public first-code-exchange failure closely resembles DSH's symptom

[my-insaeng/insaeng-platform#19](https://github.com/my-insaeng/insaeng-platform/issues/19) documents two separate first-time sign-ins where the browser callback returned an issued `oaiapp_…` client ID but the authorization-code exchange returned HTTP 400 `invalid_grant`. Their diagnostic fallback exchange using `dynamic_agent_client` returned `invalid_client`, as expected.

The follow-up [#24](https://github.com/my-insaeng/insaeng-platform/issues/24) noticed that their proposed retry mistakenly started another authorization with `dynamic_agent_client`. It proposed the documented recovery: start a fresh authorization using the retained issued `oaiapp_…` ID. No successful outcome is recorded on #24; the original effort was deferred. Therefore this is a close symptom match and a useful implementation correction, but not a proven working resolution for that account.

### 4. DSH Go's current source already implements the documented bounded recovery

Inspected pinned source `ccch1mneyyy/dsh-go@app/assets/engine/auth/siwc/oauth.mjs` at `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:

- First authorization uses `dynamic_agent_client`, `agent_name_hint`, stable `ext_agent_host_id`, resource and SIWC scopes.
- Callback validates and returns the issued client ID.
- Code exchange sends form-urlencoded `grant_type=authorization_code`, issued client ID, callback code, original PKCE verifier, exact redirect URI, and `resource=https://api.openai.com/v1`.
- On the first `siwc_invalid_grant` only, it discards the one-time code, retains the issued client ID in memory, and starts one new authorization with that ID. It does not loop; a second failure is returned.
- The second authorization uses the issued client ID and omits the first-registration `agent_name_hint`.

The request construction is materially aligned with the current official guide. The source audit does not prove that the actual device request values were correct or that OpenAI will accept this account's registration.

### 5. Device evidence for DSH

The fresh #862 archive, SHA-256 `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`, records two callbacks accepted through state and code validation, followed by two HTTP 400 `invalid_grant` token exchanges. Both carry opaque request IDs:

- `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`
- `d7864518-c2e9-4c52-94f4-ed92cd9e5123`

The archive does not retain raw codes, PKCE verifiers, exact per-request timestamps, or the full request form. The reason classifier is `unclassified`. It cannot establish whether the server rejected the code as expired/consumed, PKCE-mismatched, client/redirect-mismatched, or for another server-side condition.

The old #862 package did exercise the retry response but served the broken HTML retry navigation and recorded no second accepted callback. This is a separate, confirmed packaging/navigation defect. The current source/build path is intended to package the native HTTP 302 retry, but the #887 APK package guard and device callback are not yet confirmed.

## Conclusions

- **Confirmed:** OpenAI's current OSS guide documents one fresh authorization with the issued client ID after code-exchange `invalid_grant`.
- **Confirmed:** DSH Go source already implements that exact bounded recovery.
- **Confirmed:** DSH's old #862 retry navigation did not complete a second callback; this did not explain the first token endpoint rejection.
- **Confirmed:** multiple public projects report `invalid_grant` on refresh. Those are a different stage and are not the cause of DSH's initial exchange failure.
- **Confirmed:** OpenShell issue #19 is a close public report of repeated first code-exchange `invalid_grant`; its follow-up proposes the issued-client-ID retry, but records no successful resolution.
- **Unknown:** the server-side reason for DSH's first two code-exchange failures.
- **Not established:** that account eligibility, workspace policy, or plan tier caused the token-endpoint `invalid_grant`. Those can independently block plan-use consent later.

## Next technical action

Finish workflow #887 and inspect the packaged APK's actual OAuth code and retry handler. If package guards pass, the remaining real-device test is only whether the one documented fresh authorization using the retained issued ID returns a second callback and then a successful token exchange. Do not perform repeated cycles; one bounded retry only. If that still returns `invalid_grant`, stop changing client parameters speculatively and preserve the safe request/response evidence for diagnosis. No OpenAI support contact is authorized or planned.
