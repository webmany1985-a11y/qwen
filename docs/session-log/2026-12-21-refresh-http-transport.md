# 2026-12-21 — Refresh HTTP method and DPoP request headers

Source: per-DEX artifact 17039468587, `/mnt/data/perdex_latest`.

## Request construction
- `p68.f` uses `https://auth.openai.com/oauth/token`.
- `k68.invokeSuspend` sets `rjc0Var.b = zic0.c`; `zic0.c` is constructed with method string `POST`.
- Body is `rjc0Var.d = ltq0Var`, and `nrt0.w(... ltq0.class ...)` attaches the kotlinx.serialization serializer. Refresh DTO is `zvz0`, serialized by `xvz0`: `clientId` (required), `refreshToken` (required), `grantType` (optional default `refresh_token`).
- Explicit request headers: optional `ChatGPT-Account-ID`, optional `DPoP` proof, and `oai-uit: True`. The builder also applies standard header presets `wrr.h`, `wrr.d`, `wrr.i` and `xwd1.b(...)`; exact names for all presets are not yet extracted.
- DPoP proof generation uses the exact URL and current epoch seconds; auth API includes bounded retry after server time correction.

## Response serializer extraction
- Added `mtq0` and `ntq0` to the exact-class allowlist in `telefon-kanal/.github/scripts/chatgpt_apk_source_export.py`.
- Workflow commit: `5fb65346c671ef6e648988aab5ec8571401b241b`.
- Auto-triggered per-DEX workflow run: `50887126250`; job `157073566210`; status queued at last poll.
- This is a read-only source export; it does not issue auth requests.

## Remaining
Response JSON names, exact refresh-token rotation/retention, remote revoke endpoint and full standard headers still require evidence.
