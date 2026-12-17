# ChatGPT refresh/DPoP deep audit — 2026-12-17 20:05Z

## Evidence integrity
- Downloaded workflow artifact 17154789520 from run 50137938608 in `webmany1985-a11y/telefon-kanal`.
- Local ZIP SHA-256: `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1`; matches GitHub artifact digest.
- `unzip -t` passed. Original APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Inventory contains classes.dex through classes11.dex (11 DEX).
- Targeted source index contains 16 source entries; the previous independently checked 16/16 hashes remain the accepted source-integrity result. Redaction/secret-scan results are recorded in the 19:40Z run record.

## Direct source review performed
- Re-read the complete targeted outputs for `iy2`, `p68`, `md8`, `vdp0`, `zvz0`, `xvz0`, `l171`, `tnw`, `qby0`, `gy2`, and the JADX logs. No credential values are present in this record.
- `iy2.invokeSuspend` obtains a `p171` value from a callback, then calls `jan1.n(p171.b, p171.a)` to produce the signature bytes used to construct `c171(p171.c, signature)`. On `InvalidKeyException`, retry is enabled; on `SignatureException`, retry depends on the `bs60.A(...hc8.l...)` feature/config predicate. When retry is enabled it stores the exception/flag, cancels the coroutine context, invokes the optional callback, and retries signing once. Cancellation is rethrown; timeout, serialization and other exceptions map to distinct result wrappers. This confirms a bounded local signing retry, not a network retry.
- `l171` stores the signing input string and timestamp; its `a()` returns UTF-8 bytes and `b(signature)` joins the original input, a dot and Base64URL(signature) into the compact signed value with the timestamp retained in `tnw`.
- `qby0` defaults the protected-header fields to `typ=dpop+jwt` and `alg=ES256`, plus a public-JWK object. This source alone does not establish all header/payload property names.
- `zvz0` is the refresh request model; `xvz0` serializer writes `clientId`, `refreshToken`, and optional `grantType`, defaulting to `refresh_token`. `p68.g` constructs this model, routes through the shared request wrapper and maps the result; `p68.f` shows `https://auth.openai.com/oauth/token`.
- `p68.d` wraps request execution and owns response cleanup. On the refresh error path it calls `p68.i` and, when that returns a server timestamp, updates the DPoP clock offset and retries the request once. Response resources are closed on success and exception/cancellation cleanup.
- `p68.i` is restricted to refresh requests (`zvz0`) and HTTP 400/401/403 response wrappers. It reads the HTTP `Date` header and local request timestamp. A correction is considered only when server time is more than 30 seconds ahead or local time is more than 300 seconds ahead. For HTTP 400, `invalid_grant` is explicitly one accepted error condition; the set `invalid_dpop_proof`, `refresh_token_reused`, `token_expired` is also checked against service error code/body. For 401/403, that set is the accepted condition. Therefore 400 `invalid_grant` can enter the one-time Date correction retry, but that is not proof that any particular invalid_grant was caused by clock skew.
- `md8` case 2 bridges token exchange into `p68.a`; other cases are unrelated coroutine adapters and must not be conflated.
- `vdp0.a` is a PKCE/token-exchange flow: it obtains a cached or newly created nonce, performs `oauth/token` through the auth network client, validates returned ID-token nonce when configured, checks account identity, then persists account state. It is not the refresh-token grant path.

## Decompilation limitations
- Targeted JADX produced Java files for all 16 requested classes, but classes `iy2`, `gy2`, `md8`, `tp`, `vdp0`, `p68`, and `z5j1` had nonzero auto-decompile exit status. In particular `p68.f` remains partly reconstructed from JADX's raw instruction comments and ends in a generated UnsupportedOperationException placeholder; do not treat that method body as a complete compilable Java implementation.
- Callgraph generation reported exit 0 and produced a DOT graph, but its log says `progress: 0 of 0`; treat it as a graph artifact requiring semantic validation, not proof of complete call coverage.
- The artifact's targeted class list is OAuth/DPoP-focused. It does not by itself close the first-party auth serializers, revoke/logout queue, conversation sentinel/SSE or usage/quota models. Earlier full-source artifact #15 records the revoke endpoint and durable logout queue; see `docs/session-log/2026-12-17-chatgpt-auth-storage-first-party-2010Z.md`.

## Independent follow-up currently running
- Evidence workflow run `50148131423`, job `154638197361`, helper workflow commit `7bb00a7e97fbf1377792103e5c2e4b8080098b9f`, remains `in_progress` at step 6 (single-class decompilation). Steps 1–5 passed; callgraph, redaction and artifact upload are pending; no artifact exists yet. Do not start a duplicate.
- Workflow log retrieval is not needed for this status; earlier Azure BlobNotFound was only the log-fetch endpoint, not a job failure.

## Project integrity and next actions
- No DSH source/patch, build, runtime, APK, device, account, settings, network or live ChatGPT request was changed/performed.
- Continue polling run `50148131423`; verify its artifact and inspect missing native-auth, quota, conversation/SSE and serializer targets.
- In parallel, continue static audit of the pinned DSH patch pipeline and Host seams. Implementation remains blocked on exact protocol/identity requirements; do not substitute Codex/SIWC or invent server acceptance.
