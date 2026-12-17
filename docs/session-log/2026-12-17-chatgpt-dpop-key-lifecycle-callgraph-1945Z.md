# DSH ChatGPT DPoP key lifecycle and revoke-path callgraph — 2026-12-17

## Source and verification basis

Continued from the verified run #25 artifact documented in `2026-12-17-chatgpt-oauth-dpop-followup-1940Z.md`. Re-parsed the complete 46 MB JADX DOT callgraph locally and mapped incoming/outgoing method edges for `py2`, `gax`, `oy2`, `jan1`, `ci8`, `p68`, `zp`, and `yhc1`. No new APK decompilation run was executed; these are callgraph-derived relationships, not direct source reconstruction.

## Confirmed key-provider callgraph

- `py2.b(String)` is the primary key-provider path. Its callgraph includes `gax.d(String): KeyPair` (load), `gax.f(String): KeyPair` (generate/load fallback), `gax.e(String): void` (delete alias), `jan1.u(KeyPair)` (key self-check), and construction of `oy2(alias, KeyPair, jy2)`.
- `py2.c(String)` calls `gax.f(String)` and constructs `oy2`; direct callers include `ci8.E(String)` and `dik0.b(String,...)`.
- `py2.a(String)` calls `gax.e(String)` and returns a result wrapper. `ci8.g(Set)` calls `py2.a(String)` while iterating account-related identifiers. Its own callers include `ci8.J`, `ci8.d`, `ci8.q`, `ci8.s`, `ci8.v` and coroutine helpers. This is strong evidence that the auth/account repository has a path to delete per-identifier DPoP key aliases; the exact user-visible trigger and whether this always runs on logout/account removal still require direct source inspection.
- `gax.e(String)` is also called by `py2.b` and several lifecycle helpers. `gax.d/f/e` strongly map to key load/generate/delete operations by their signatures and call relationships, but exact AndroidKeyStore alias format, key parameters, invalid-key handling and persistence semantics need the exported source.
- `jan1.u(KeyPair)` calls `jan1.m(byte[], KeyPair)`; this is the self-check invoked during `py2.b` key acquisition. `jan1.n(byte[], KeyPair)` is called by `iy2` and performs the DPoP signing operation.
- `oy2.a(URL, Function0, continuation)` calls `jy2.a(...)`, then `l171.b(signature)`, and returns the signed `tnw` result. `oy2.c(String,...)` decodes a JWK-like value, invokes `jan1.r(ECPublicKey)`, and constructs `fxk0(g150, String)`. This maps the key/proof orchestration more completely, but exact header/payload serializers remain pending.

## Revoke/logout candidate — deliberately not overclaimed

- `p68.c(zp, String, String, continuation)` is called by `com.openai.feature.auth.impl.b.a(zp, e5k1, continuation)`.
- `zp` is constructed by `com.openai.feature.auth.impl.a.G(ob8)` and other auth callsites. Its constructor carries `String, wgf0, String, nve1`.
- This ties an auth-implementation operation to a request object passed into the auth API transport. It is a strong candidate for token/session revocation, but the callgraph alone does not establish the URL, HTTP method, request JSON names or logout semantics. Do not mark revoke/logout as closed until `zp`, `com.openai.feature.auth.impl.a/b`, `p68.c`, and the request builder are directly inspected.
- Correction: `yhc1` is not yet established as the `zp` request serializer. The callgraph shows `yhc1.deserialize` constructing `aic1`, and `yhc1.serialize` serializing `aic1`; therefore `yhc1` belongs to the `aic1` model, likely a response/result DTO, not proven revoke request data.

## Follow-up workflow

Evidence workflow `.github/workflows/chatgpt-dpop-key-lifecycle-audit.yml` now targets 22 classes: `jan1`, `jy2`, `oy2`, `py2`, `gax`, `ci8`, `di8`, `oby0`, `rby0`, `qby0`, `tby0`, `yhc1`, `aic1`, `zp`, `sn8`, `hg81`, `ob8`, `p68`, `vnw`, `k68`, and auth implementation classes `com.openai.feature.auth.impl.a/b`. It is scoped to run only on changes to itself. No workflow run has been observed; connected GitHub tools expose no workflow-dispatch action and commit-to-run lookup returned no runs. Treat the workflow as prepared, not executed.

## Next steps

1. Obtain the 22 targeted sources through a workflow dispatch or another available evidence-export path.
2. Read `py2/gax/ci8/di8` to prove alias naming, account binding, key deletion triggers and regeneration behavior.
3. Read `zp`, `com.openai.feature.auth.impl.a/b`, `p68.c` and request builder to identify revoke/logout route, method, serializer and server response.
4. Read `oby0/rby0` for exact DPoP header and payload property names; trace `oy2/jy2` proof claims.
5. Only after these close, finalize the consumer auth/session middleware and secure-store design for DSH.

No DSH source implementation, build, runtime, device, app, account, network or settings changes; no live ChatGPT requests.