# 2026-12-21 — OAuth refresh request protocol trace

## Evidence source
Previously downloaded per-DEX read-only APK artifact:
- Artifact 17039468587 / run 49880064056
- ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`
- Extracted source directory `/mnt/data/perdex_latest`

## Proven request path
- Primary OAuth refresh URL appears in `p68.f`: `https://auth.openai.com/oauth/token`.
- `p68.g(clientId, refreshToken, ...)` constructs `zvz0(clientId, refreshToken)` and passes it into `p68.d(...)`.
- `zvz0` is the refresh request DTO; `xvz0` is its kotlinx.serialization serializer.
- Exact descriptor:
  - `clientId`: required String
  - `refreshToken`: required String
  - `grantType`: optional String, default `refresh_token`
- Serializer omits default grantType unless the encoder requests defaults. No snake_case request keys are evidenced by this DTO.
- `ji8.a` orchestrates refresh from stored `ob8`, takes the stored refresh token, obtains DPoP signing key, calls `p68.g`, and normalizes/persists successful response credentials.
- DPoP proof generation is called via `oy2.a(url, nowEpochSeconds)`. Auth API has a clock-offset correction retry for certain DPoP errors.
- Error-handling references include `invalid_grant`, `invalid_dpop_proof`, `refresh_token_reused`, and `token_expired`.

## Not yet proven
- HTTP method and complete request headers.
- Exact response JSON field names. `otq0` has 7 model members; generated serializer `mtq0` was not exported.
- Exact refresh token rotation/retention semantics.
- Remote revoke/logout endpoint and lifecycle.

## Project state
No production provider/auth coordinator changes. Only `providers/chatgpt/PROGRESS.md`, `DSH-SESSION-LEDGER.md`, and this audit log were updated.
