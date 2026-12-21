# 2026-12-21 — OAuth revoke endpoint and request DTO

Source: per-DEX APK source export under `/mnt/data/perdex_latest`.

## Exact request
- Auth API method: `p68.h(String token, String clientId)`.
- Request builder: `o68.invokeSuspend`.
- HTTP method: `POST`.
- URL: `https://auth.openai.com/oauth/revoke`.
- Body model: `aic1`.
- Serializer: `yhc1`.
- Exact required JSON descriptor fields in order: `clientId` (String), `token` (String).
- The method constructs `aic1(clientId, token)` from the two p68.h arguments (second argument then first argument).
- Builder applies standard presets `wrr.h`, `wrr.a`, `wrr.i`, `wrr.d`. It does not explicitly add a DPoP header in this code path.

## Logout linkage boundary
`nf8.l` iterates persisted pending-revocation records and invokes an injected callback for each payload. `ci8.e` provides the per-session revocation payload list. `p68.h` is the concrete revoke HTTP method; direct dependency-injection callback binding from `nf8.l` to `p68.h` has not yet been fully reconstructed, so the relationship is strongly contextual but not marked as a proven direct call edge.

## Still unknown
- Response JSON descriptor names for OAuth token refresh `otq0` because `mtq0` source remains unavailable.
- Exact DI callback edge from deferred logout queue to `p68.h`.
- Full names/values of standard header presets.
