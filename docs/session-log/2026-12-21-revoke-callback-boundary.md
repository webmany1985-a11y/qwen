# 2026-12-21 — Revoke lifecycle: coordinator/callback boundary rechecked

## New source-level confirmation

- Re-opened the original APK's exported JADX sources rather than relying only on the earlier summary.
- `nf8` is the auth lifecycle coordinator. Its constructor explicitly receives both `ci8` (credential/session state) and `p68` (auth API implementation): `nf8(ci8, p68, ib8, gi6, pwv)`.
- `p68.h(token, clientId)` is the concrete OAuth revoke request method; its Ktor builder sends POST to `https://auth.openai.com/oauth/revoke` with serialized `{clientId, token}`.
- The deferred queue method `nf8.l(osk0)` obtains the pending session map from `ci8.r()`, asks `ci8.e(sessionId)` for each session's revocation payloads, then invokes a supplied `Function3` callback for each payload. On a successful callback result it advances/clears the pending session state with `ci8.f(sessionId)`; on failure it records `Failed to persist refresh token revocation`.
- Crucial boundary: `nf8.l`'s callback is passed as its `osk0` parameter; the decompiled method body does not itself show a direct `this.b.h(...)` call. Although `nf8` also has the concrete `p68` dependency, the exact callback/method-reference wiring from queue to `p68.h` is not yet proven. Keep this as a narrow DI/callback trace gap, not a claim that the direct call edge was found.
- This confirms the architecture is a durable deferred-revocation queue plus a separately identified concrete revoke transport. It still does not establish retry policy details for every response or exact DI binding.

## Worktree / implementation impact

- No production files changed in this investigation; no live auth calls were made.
- Do not implement a guessed direct callback. The DSH adapter should keep revocation behind an explicit injected callback and account-scoped persistence until the original callback contract is fully established.
- Remaining protocol gap: generated serializer `mtq0` is still unavailable, so exact OAuth refresh response JSON descriptor names remain unknown.