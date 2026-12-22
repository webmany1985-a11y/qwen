# ChatGPT Consumer — Run #1650 and OAuth serializer audit

Date: 2026-12-22T04:09:19.157Z

## DSH integration branch validation

Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`  
Run: [#1650](https://github.com/webmany1985-a11y/qwen/actions/runs/50917200248)  
Run ID: `50917200248`  
Job ID: `157176550916`  
Source commit: `16e6f52dbd941cd458f5b48422ebeb7e2ba2495d`

Run #1650 completed SUCCESS. All 133 ordered patches applied. Android Kotlin source compilation and ChatGPT DPoP keystore/proof-builder self-check passed. Node 22 OAuth/SIWC/Consumer regression output was 122 tests, 121 passed, 0 failed, 1 skipped. Node 24.22.1 regression step passed. DSH subscription API, browser-attempt retention, ChatGPT secret-prompt UI, provider diagnostics, Russian localization, same-session provider switching, provider-capability contract and real DSH runtime AuthBridge smoke steps passed.

### Important qualifications

- The full subscription UI diagnostic printed **36 passed / 6 failed**. The workflow step is diagnostic/continue-on-error and therefore concluded success; this is not a clean UI suite.
- The real DSH runtime smoke concluded success but emitted the generic `[dsh-app auth] OpenAI channel initialization failed` log line. The underlying exception remains unresolved. Do not attribute it to the new Consumer provider or treat it as proof of Consumer registration.
- The commit message contained `[siwc-tests]`. Workflow conditions explicitly skip ARM64 runtime build, release APK packaging, APK verification/hash, and upload/release. Run #1650 has no artifacts. No APK was built.

## Public ChatGPT token-response serializer — source-verified

Evidence artifact: `telefon-kanal` artifact ID `17038290516`; ZIP SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06`. The archive passed `unzip -t` independently.

Source: `auth-sources/classes4/defpackage/mb8.java`, serializer for `ob8`. Its generated descriptor contains these 12 serialized fields:

| Field | Requirement / note |
|---|---|
| `accessToken` | Required |
| `expires_at` | Optional |
| `idToken` | Optional |
| `refreshToken` | Optional |
| `scope` | Optional |
| `type` | Optional; JSON aliases `tokenType`, `token_type` |
| `cachedErrorCode` | Optional |
| `cachedErrorDescription` | Optional |
| `cachedRefreshFlowId` | Optional |
| `cachedRefreshAttemptId` | Optional |
| `lastSuccessfulRefreshTimestamp` | Optional |
| `earliestRefreshAtMs` | Optional |

The associated `ob8` constructor decodes the ID-token payload to require `user_id` and derives an expiry deadline from `exp`. This is claim extraction/validation evidence, not proof of JWT signature verification. Signature/JWKS validation remains a separate gate.

## Request DTOs and missing generated serializers

The same artifact contains:

- `sn8`: authorization-code request DTO; semantic constructor fields are client ID, authorization code, PKCE verifier, redirect URI, optional auth-session logging ID; default grant type is `authorization_code`.
- `zvz0`: refresh request DTO; client ID and refresh token; default grant type is `refresh_token`.
- `aic1`: revoke request DTO; client ID and token.

The generated serializers `qn8`, `xvz0`, and `yhc1` were absent from the source-export artifact. Therefore exact request JSON property names are still **not confirmed**. DTO field order/names must not be used as a substitute for serializer descriptors.

## Targeted evidence workflow attempt

Updated `webmany1985-a11y/telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` to add exact targets `defpackage.qn8`, `defpackage.rn8`, `defpackage.xvz0`, `defpackage.yvz0`, `defpackage.yhc1`, and `defpackage.zhc1` while retaining the existing token-response and auth classes. Commit: `7ad7d603db98c2fcb80892ba8200118ec9de0c8f`.

Workflow Run #56: `50969220447`. First attempt and rerun attempt 2 both failed before runner allocation. GitHub job metadata reports `runner_id=0`, no steps, and no artifacts; the log endpoint returned Azure BlobNotFound. This is a runner provisioning/observability failure, not a JADX/decompilation failure. Do not infer anything about the target classes from it.

## Current implementation boundary

The qwen branch has a 133-patch Consumer foundation and adapter-core regression tests, but no production Consumer provider registration/auth coordinator. The official app's package-derived redirect is not proven accepted for DSH's truthful package; DSH must not impersonate the official package or copy its callback. No live auth/token/inference request was made.

## Next actions

1. Retry exact-class static decompilation when the private evidence repo can allocate a runner; inspect serializer descriptors and callsites for `qn8`, `xvz0`, and `yhc1`.
2. Close JWT signature/JWKS validation and the supported DSH redirect/callback acceptance path with evidence.
3. Only then implement the independent `openai-chatgpt-consumer` auth coordinator/provider registration and account lifecycle. Preserve the existing account-scoped vault and adapter-core tests.
4. Do not build/install an APK or send live account requests until the static contract and explicit test gate are ready.


## Addendum — ID-token verification call-path review (2026-12-22T04:10:09.732Z)

The downloaded source artifact also contains `pc91.p(String)`, which requires a three-segment JWT and Base64URL-decodes/parses the header and payload into `jbg0`; it does not verify the JWT signature. The normal browser-login path in `k5j1` then calls `v6j1.a(...)` to check issuer, subject, audience, authorized party, expiry and issued-at, and separately compares the nonce. The account/session restoration path in `y22` checks expiry, subject, issuer, audience, the onboarding claim and `at_hash` when present. No JWKS retrieval or ID-token signature verification was found in these audited callsites or the exported source set. The `Signature.getInstance` code found in `b9m1` is Android APK signing-certificate verification; `jan1` is DPoP proof signing, neither is ID-token signature verification.

This is a bounded negative finding: it does not prove that no verifier exists in a non-exported class or a native/server layer. For DSH, do not treat decoded ID-token claims as cryptographically verified identity. The exact official-app trust model remains unresolved and requires a complete verifier/callgraph audit or authoritative protocol evidence before production credential acceptance.
