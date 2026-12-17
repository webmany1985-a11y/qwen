# 2026-12-17 — Conduit DEX call-site closure and OAuth/DPoP follow-up

## Provenance and integrity

- DSH repository: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`.
- DSH HEAD at start/end of this research stage: `75fe0d28e37e2d9c4d416d2404bf86f55a60dc75`. No DSH application/provider source was changed.
- Evidence repository: `webmany1985-a11y/telefon-kanal`, branch `main`.
- Corrected read-only xref workflow commit: `6ffed14881da87ac58893bf26c4bf735a39e8c5f`.
- Workflow run `50136739789`, job `154598204371`: SUCCESS. Artifact `17155492612`, name `chatgpt-conduit-prepare-callsite-6ffed14881da87ac58893bf26c4bf735a39e8c5f`, ZIP SHA-256 `c5d517ea4a0fd90145a934a19a9b1e2c7d0404cfb2df82f0b8d4f41771e854f1`.
- Artifact verification: ZIP integrity passed; expected and actual original base APK SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files inventoried.
- The previous zero-match result was a scanner bug: DEX class descriptors were root descriptors such as `Lkow0;`, not slash-prefixed package descriptors. The corrected predicate matches `L<class>;`. This is now confirmed by successful nonzero callsite extraction.

## Conduit call-site evidence

Artifact `callers.txt` reports these direct invoke call counts:

| Target | Direct callsites |
|---|---:|
| `kow0.M` | 2 |
| `kow0.Q` | 2 |
| `kow0.O` | 6 |
| `kow0.S` | 2 |
| `lau.p` | 2 |
| `lau.e` | 1 |
| `lau.j` | 2 |
| `lau.l` | 1 |
| `lau.m` | 2 |
| `lau.k` | 16 |
| `lau.q` | 2 |
| `vav.b` | 3 |

Some callsites are Kotlin coroutine continuation classes for the target method itself, not independent external callers. The key externally meaningful links are:

- `e7v.invokeSuspend` invokes `kow0.Q`; `nnw0.invokeSuspend` is Q's generated continuation.
- `kow0.Q` invokes `lau.p` to reserve a local prepare attempt, then invokes `kow0.M`; `lnw0.invokeSuspend` is M's generated continuation.
- `kow0.M` constructs/awaits `mnw0`. The previously verified source chain is `mnw0 -> zbt -> HTTPS POST /f/conversation/prepare`, request DTO `fxu`, optional existing `x-conduit-token` header.
- Successful response DTO `rau` supplies `conduitToken`; `mnw0` passes it to `lau.a` to complete the reservation.
- The main submission path registers pending state through `h1t` (`eau/p9u)); `f5n0` consumes it through `lau.l`, validates the context/reservation and calls `lau.m` to extract `conduit_uuid` from the returned JWT. Duplicate use is rejected. The request header receives the extracted UUID, not the full JWT.
- `f5n0` constructs `rav` for `vav.b`; the latter has three direct coroutine callsites (`fav`, `jav`, `qav`). This is the main conversation submission family, distinct from the prepare endpoint.
- `lau.j` is reached from `u4t.P`; `lau.l` is reached from `f5n0`. `lau.m` is called from `lau.n` and `lau.l`; `lau.q` from `lau.i` and `lau.m`. `lau.k` has 16 cleanup/reset callsites across conversation state flows.

### State and cancellation

- `kow0.M` runs the prepare coroutine as a tracked job. On `CancellationException`, it enters the `lau` reservation registry under a lock and either defers or invokes the cleanup callback associated with the relevant `w9u` key. This is local prepare-job/reservation cleanup, not proof of a server-side connection close.
- `kow0.O(w4t)` is a conversation-state eligibility predicate: it inspects state/status and several conversation flags before returning true.
- `kow0.S(String)` checks current conversation identity and consults local `lau` pending state/expiry before returning true. It is a local state/expiry guard, not a network socket API.
- Therefore the Conduit path is a short HTTP prepare/reservation lifecycle followed by a separate main conversation POST. The evidence does not establish a persistent Conduit socket or a distinct transport connection lifecycle. Streaming/remote cancellation belong to the separate conversation-stream subsystem and remain independently audited.

## OAuth and DPoP source follow-up

Source artifacts re-read from the already identity-verified public-release DEX set: run #15 targeted source bundle and run #24 targeted serializer/callgraph bundle. Local archive hashes: run #15 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`; run #24 `5a41b21503c99d039b1cb63cc099376c83623c677f2bef530b4e8c7468d6dbc3`. Run #15 source index confirms hashes for `ci8`, `di8`, `jy2`, `ob8`, `p68`, `py2`, `t9h`, `gax`, `g150`, `jan1`, `oy2`, `k68`, and `vdp0`.

### Authorization-code exchange and account binding

- Existing verified builder `zsq0` constructs OAuth authorization-code + PKCE S256 request with random state/nonce/verifier, audience `https://api.openai.com/v1`, scopes and app/device metadata. Public Android client ID and callback pattern remain as recorded in the active task.
- `vdp0.a` obtains the login/session context, requests a signer from the auth-key manager, and calls the auth network client at `oauth/token` with `rg8.TokenExchange` and the token-exchange request serializer.
- `vdp0.c` validates ID-token nonce against the initiating authorization request; `vdp0.b` checks the resulting account ID against the expected/current account before storing the login.
- The complete serializer/network transport and all token-exchange error branches are not fully reconstructed from the currently exported source subset.

### Per-account credential and signing-key lifecycle

- `ci8` is the credential coordinator; `di8` maps per-account credential records. Stored fields include access token, ID token, refresh token, token type, scope, expiry/cache timestamps, user ID, client ID, auth-session logging ID, DPoP key-pair alias, refresh-flow metadata and workspace tokens.
- `py2` manages DPoP signing-key aliases. It loads an existing key from AndroidKeyStore; if absent, it generates a keypair, verifies it, and returns a signer wrapper. A separate method returns null when an alias has no stored key; deletion removes the alias.
- `gax` generates an EC `secp256r1` keypair in AndroidKeyStore with SHA-256 signing/verification purposes. `jan1.u` signs and verifies the literal challenge `OpenAI Android auth key verification` using the generated key before it is accepted. This proves a local key-pair possession/self-check, not server-side enrollment or attestation.
- `oy2` binds alias + KeyPair + `jy2` signing coordinator. `jan1.r` exports the public EC coordinates as an EC/P-256 JWK; `jan1.n` signs with `SHA256withECDSA` and converts DER ECDSA output to JOSE raw R||S.
- `ci8.E(alias)` requires the stored key to exist and throws `SigningKeyUnavailable` otherwise. This is an explicit auth failure path, not a silent bearer fallback.

### DPoP proof, transport, refresh

- Serializer `oby0` confirms protected-header fields `typ`, `alg`, `jwk`, with defaults `dpop+jwt` and `ES256`. JWK serializer `e150`/model `g150` carries EC/P-256 public key data.
- Serializer `rby0` confirms payload fields `htm`, `htu`, `iat`, `jti`, and optional `ath`. These names are confirmed; exact claim-value construction and every signing caller are not fully recovered because the coroutine source `iy2` is absent from the exported source subset.
- `jy2` orchestrates signing and records bounded result/error/timing state; `iy2` is its signing coroutine in the callgraph. `k68` adds a `DPoP` request header from the proof object when available, alongside account/client request headers.
- `p68` refresh logic sends to `https://auth.openai.com/oauth/token`; refresh request model `zvz0` is serialized through the refresh serializer (`xvz0`), whose confirmed fields are `clientId` and `refreshToken`. Refresh proof generation uses the same DPoP signer.
- The refresh handler reads the HTTP `Date` response header. For classified DPoP/refresh failures and sufficiently large clock skew (>30 seconds server-ahead or >300 seconds client-ahead), it adjusts the local DPoP clock offset and retries the refresh request. The error family includes `invalid_dpop_proof`, `refresh_token_reused`, `token_expired`; HTTP 400 `invalid_grant` is also considered in the timestamp-correction path. This is client-side retry logic, not proof that any particular past `invalid_grant` was caused by clock skew.
- A separate lookup-key operation accepts a canonical 32-byte Base64URL nonce, builds a public JWK and signs a lookup-key request. Do not conflate this with the standard HTTP DPoP nonce claim or a `DPoP-Nonce` challenge.

## DSH impact and unresolved items

- These findings define the official client architecture to map into a provider-specific DSH adapter: OAuth PKCE, account-scoped credential record, AndroidKeyStore-backed EC key, DPoP JWT signer, token refresh with server-Date clock correction, and account-bound request metadata.
- DSH must not store ChatGPT refresh tokens in the existing generic plaintext OAuth grant path. The current task already records the need for a provider-specific secure backend/native Keystore-backed service. No credential persistence code was changed.
- Still open: exact DPoP claim-generation implementation in `iy2`; full auth network client and token-exchange serializer; refresh/expiry/revoke/logout state machine and concurrent refresh handling; server-side binding/enrollment semantics; exact ChatGPT conversation-stream reconnect/cancel lifecycle; real account login, consumer generation, streaming, cancellation, continuity and quota attribution.
- No live login, token exchange, API request, integrity request, account/device/settings/network change, DSH app source edit, APK build or install was performed.

## Exact next step

Close the remaining OAuth/DPoP source gaps by exporting `iy2`, the DPoP request builder and the `xep0`/refresh network request serializer callsites, then trace refresh/revoke/logout ownership and account-bound conversation request middleware. After that, update the DSH provider gap matrix and implement only the secure provider adapter seam with source tests before any live account validation.


## Follow-up targeted OAuth/DPoP export started

- Evidence workflow .github/workflows/chatgpt-apk-targeted-analysis.yml updated in webmany1985-a11y/telefon-kanal, commit e034cc0064b35b6e405bafdfe9fd3502c8793c07.
- Default targets focus on remaining proof/refresh gaps: iy2, gy2, tnw, l171, p171, qby0, tby0, zvz0, xvz0, xep0, md8, tp, qje1, vdp0, p68, z5j1. The workflow concurrency group was isolated for this OAuth/DPoP run.
- Run 50137938608 (#8), job 154602405863: IN_PROGRESS at checkout; no DEX decompilation or callgraph result yet.
- Read-only public APK analysis. No DSH source/provider code, live account, phone, app installation, settings, network, or tokens were changed.
