# 2026-12-21 — OAuth response credential semantics

Source: per-DEX evidence artifact 17039468587, extracted under `/mnt/data/perdex_latest`.

## Response DTO
`otq0` has seven members:
- `a`: required String
- `b`, `c`: optional String
- `d`: optional Integer
- `e`: optional Long
- `f`, `g`: optional String

The generated serializer `mtq0` and companion `ntq0` were not present in the current exported source, so exact JSON property names and descriptor order are not yet claimed.

## Semantic mapping proven by `nml1.D` and `nml1.z`
- `otq0.a` → access token
- `otq0.c` → refresh token
- `otq0.b` → ID token
- `otq0.f` → token type
- `otq0.d`, `otq0.e` → two expiry/time metadata values (Integer and Long)
- `otq0.g` → scopes

Optional null response values are filled from the existing credential record. The refresh flow in `ji8` normalizes response values before persisting the resulting credential model. Therefore, when a new refresh token is supplied it replaces the prior value; when absent, the prior value is retained. Exact server field names and server-side rotation conditions remain unknown.

## Fallback serializer extraction
Updated `telefon-kanal/.github/workflows/chatgpt-apk-conduit-token-response-dto-isolation.yml` to run JADX single-class fallback for `defpackage.mtq0`, `defpackage.ntq0`, and `defpackage.otq0`.
Commit: `04731a2ecd26ff00b0164e212e696f4693540f7e`.
No workflow run result was available at the time of this log entry.

## Request contract already established
POST `https://auth.openai.com/oauth/token`; JSON DTO fields `clientId`, `refreshToken`, optional default `grantType=refresh_token`; explicit DPoP, optional `ChatGPT-Account-ID`, and `oai-uit: True` headers.
