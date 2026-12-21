# 2026-12-21 — Logout and refresh-token revocation lifecycle

Source: per-DEX APK evidence artifact 17039468587, extracted to `/mnt/data/perdex_latest`.

## Confirmed
- `nf8` is an auth repository logout/revocation coordinator.
- `ci8` owns a pending logout/revocation map keyed by session ID. `ci8.r()` returns records not yet marked complete.
- `lh8` records carry user ID, revocation context/reason, completion flags and optional credential snapshot.
- `nf8.c(te8,...)` coordinates persisted logout state and fallback cleanup when persistence fails/cancels.
- `nf8.l(osk0)` iterates pending records, asks `ci8.e(sessionId)` for revocation payloads, invokes an injected Function3 callback per payload, logs failures as `Failed to persist refresh token revocation`, and clears/completes session work through `ci8.f(sessionId)`.
- `ci8.z(sessionId,map)` extracts refresh-token values from session and workspace credential records.
- `xh8` verifies session/user ownership and pending-deletion state before removing credentials and arranging cleanup.
- This is a durable/deferred refresh-token revocation workflow, not merely local token deletion.

## Still unknown
The callback is injected into `nf8.l`; the exported source does not expose its implementation. Remote revoke URL, HTTP method/body/headers, response semantics, retry/backoff policy and precise token-retention conditions are still unknown. No guessed endpoint should be implemented.

## Repository updates
Appended to `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md` on `dsh-go-russian-integration`.
