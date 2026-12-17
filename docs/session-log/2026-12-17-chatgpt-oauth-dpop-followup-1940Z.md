# DSH ChatGPT OAuth/DPoP follow-up — 2026-12-17

## Scope and repository state

Continued the owner-approved, read-only official ChatGPT Android APK audit. Evidence repository: `webmany1985-a11y/telefon-kanal`. Main DSH documentation repository: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`. No DSH implementation source, tests, build, runtime, device, app, account, network, region, timezone, VPN or settings were changed. No live ChatGPT login or inference was performed.

## Evidence run #25 — completed and independently verified

- Workflow run `50137938608`, job `154602405863`, conclusion SUCCESS.
- Workflow helper commit: `e034cc0064b35b6e405bafdfe9fd3502c8793c07`.
- Artifact ID `17154789520`, 7,891,270 bytes; GitHub digest and independently computed ZIP SHA-256 both `89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1`.
- `unzip -t` passed. Original APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files verified.
- 16/16 targeted source-index SHA-256 values independently matched the extracted Java files.
- JADX emitted all 16 Java files. Nine classes exited 0; seven (`iy2`, `gy2`, `md8`, `tp`, `vdp0`, `p68`, `z5j1`) exited 3 while still emitting a source file. Treat those seven reconstructions as partial; do not infer missing control flow from them.
- Full callgraph generation exited 0. Artifact includes a 46,262,012-byte DOT graph and a 1,009,638-byte target-edge report.
- Job log confirms redaction self-test PASS (6/6) and 40 text files redacted. Independent scan of the downloaded artifact found zero JWT-like strings, Bearer tokens, OpenAI API-key patterns or PEM private-key headers.

## Source-confirmed OAuth/DPoP findings

1. `iy2` is the coroutine that completes a DPoP signing operation. It obtains a `p171` value from a callback; `p171` contains a `KeyPair`, a byte-array signing input and a third result/context object. `iy2` calls `jan1.n(byte[], KeyPair)` and wraps the returned signature with that context. It distinguishes `InvalidKeyException` from `SignatureException`, records the failure and may cancel/retry the signing operation; timeout, cancellation, serialization and general exceptions are mapped separately. Because JADX exited 3, the exact retry policy and surrounding key-regeneration callback still require bytecode/callsite confirmation.
2. `l171` builds a compact signed value by joining its stored string with a dot and the Base64URL-encoded signature produced by `jan1.h`; it returns a `tnw` carrying that value and a long timestamp. `jan1.n` is the signing helper. Callgraph also identifies `jan1.r(ECPublicKey)` as the public-JWK conversion helper and `jan1.u(KeyPair)` as a key self-check helper.
3. `qby0` is the DPoP protected-header model: defaults are `typ=dpop+jwt` and `alg=ES256`, with a `g150` JWK object. Its serializer companion `oby0` was not exported in this run, so exact JSON property spelling is still pending direct serializer inspection.
4. `tby0` is a five-field payload model (four required values and one optional value). Its serializer companion `rby0` was not exported in this run; do not yet assign exact JSON names from field order alone.
5. Refresh request model `zvz0` contains `clientId`, `refreshToken` and `grantType`; the default grant type is `refresh_token`. Serializer `xvz0` explicitly writes those JSON property names and omits the default grant type in compact mode. `p68.g` constructs this model and submits it to `https://auth.openai.com/oauth/token`.
6. The auth-code exchange path in `vdp0` also invokes the `oauth/token` instrumentation/transport flow and delegates into `p68`; its concrete request serializer is not part of this artifact.
7. `p68.i` inspects the refresh error and HTTP Date. When server/client time differs by more than 30 seconds (server ahead) or 300 seconds (client ahead), it can adjust the DPoP clock offset and retry. The accepted HTTP statuses are 400/401/403. Important correction to earlier wording: on HTTP 400, `invalid_grant` is explicitly allowed through the timestamp-correction retry branch when the Date-skew threshold is exceeded. This does **not** prove that any particular `invalid_grant` was caused by clock skew; it means the code does not categorically exclude that error from a skew-correction retry. Other recognized error code/message strings are `invalid_dpop_proof`, `refresh_token_reused` and `token_expired`.
8. `z5j1` includes a DPoP signing-key acquisition path. If key loading fails, it logs “Failed to load DPoP signing key” and maps non-`NoCredentialsAvailable` failures to `AuthError.SigningKeyUnavailable`. It also checks that the authentication proof belongs to the initiating user. This confirms a key-provider dependency and error boundary, but not the complete persistence, rotation, deletion or logout lifecycle.

## What remains unproven

- Exact DPoP header and payload JSON serializer fields (`oby0`, `rby0`) and full payload claim-construction callsites.
- Key-store implementation and lifecycle (`py2`, `gax`, `oy2`), including alias/account binding, key creation, self-check, regeneration, deletion and logout cleanup.
- Concrete revoke request/serializer (`yhc1` is a serializer candidate by callgraph; `p68.c` accepts a `zp` request object, but this run does not prove that it is token revocation).
- Full access/refresh response schema, atomic refresh-token rotation, concurrent refresh behavior and account credential persistence.
- Account-bound middleware for normal conversation requests, consumer entitlement/quota attribution, live login/inference and runtime validation.
- DSH remains without a dedicated, verified ChatGPT consumer grant store/adapter. The previously audited Codex route and SIWC vault remain separate and must not be relabeled as consumer ChatGPT.

## Next targeted source set prepared

Callgraph identifies relevant helpers and request classes: `py2`, `gax`, `oy2`, `jan1`, `jy2`, `k68`, `oby0`, `rby0`, `yhc1`, `sn8`, `hg81`, `zp`, `ob8`, `vnw`. A follow-up read-only workflow was added in the evidence repository, but no workflow run is claimed: the available GitHub integration has no workflow-dispatch action, and commit-to-run lookup returned no run for the workflow-file commits. This is an execution/tooling blocker, not an APK or DSH failure. Continue with the already exported callgraph and source evidence; do not report the follow-up as executed.

## Result

OAuth refresh request serialization and the DPoP signing path are materially better mapped, but the complete auth/key/revoke/logout lifecycle is not closed. No DSH source implementation was started because the protocol and credential lifecycle are not yet sufficiently specified.