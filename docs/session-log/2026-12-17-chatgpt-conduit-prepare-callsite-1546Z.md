# ChatGPT Conduit prepare chain — call-site continuation

Timestamp: 2026-12-17T15:46Z (GitHub workflow timestamps, UTC)

## Scope and guardrails

Continued the primary ChatGPT request/token investigation in the approved order. Did not analyze the pending cancellation auxiliary run, did not start another provider, did not modify DSH implementation/build/runtime, and did not perform live login, inference, device, account, network, region, timezone, VPN, or settings actions.

Read the approved roadmap and ChatGPT execution plan, then re-read the current branch's active task, integration decision, gap matrix, continuation ledger, and provider progress. The roadmap keeps ChatGPT as the only active provider. The current source-audit gap is the exact trigger/caller chain for Conduit prepare and its relationship to the main conversation POST.

## Repository baseline

- DSH repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- HEAD verified from GitHub branch API: `0754f0f5eb0d453d43cf3570febf7564807de377`
- Baseline compare: `c5540fa4c9ed07911be6707217d38888d3383ec9` → HEAD; 374 commits ahead, 0 behind, 13 changed paths, all documentation/session logs/progress. No implementation source, tests, build, or runtime paths changed.
- Evidence mailbox: `webmany1985-a11y/telefon-kanal`, branch `main`.

## Source artifacts revalidated

All downloaded ZIPs passed `unzip -t`; APK identity in each relevant artifact matches the pinned original APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

- Run #38 `50037672159`, artifact `17108042541`, ZIP SHA-256 `d85e6b9a29359b0d9b383b9f5ec81f77b319031358182d779e564065f81ea383`. Selected `h1t.java` fallback source hash independently matches source index: `79bf9b35878e9677ea28b4b226a405cf7b1499dbb34fe6917d474f8b7f4e49b7`.
- Run #41 `50040021133`, artifact `17109975565`, ZIP SHA-256 `4625360bb0ac82035455b80574a05295694d18f7a43d2c97c6056f791fcf8909`. Selected `lau.java` fallback source hash independently matches source index: `182e53c019faae56e46a6db4b04a3d2be526eb8921b14055d37a19b1a5c650d8`.
- Run #45 `50067663497`, artifact `17124087417`, ZIP SHA-256 `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f`. Selected `f5n0.java` fallback source hash independently matches source index: `69241feeeb68a67042831f1245ad74f0d50ff4de3b99e85d81d2dfeb9cf36f79`.
- Run #46 `50069310758`, artifact `17123303631`, ZIP SHA-256 `7f2364ee31f4278ee8519ffdf8e82c9a0a84b99115df8c65b440540760a56b06`. Selected `mnw0.java` and `zbt.java` fallback hashes independently match source index: `81d3a01ad15dc6c0be87066e6a13720823baa4b7337a6bea88448d9132a0080d` and `f7ba681931eb88c9596b5de866c3bb1c07a1bdb4789517d2603b5f582705f2bf`.
- Run #47 `50073002686`, artifact `17127080620`, ZIP SHA-256 `0736467c2888f50005b081a70785667ff1c5769d118ee5263b2304c6cede72a2`; `kow0.java` fallback source was reviewed to identify its prepare method chain.
- Run #55 `50079177664`, artifact `17129335757`, ZIP SHA-256 `ca918f4685e43139a5d6d787610106044ccacddd1f52d39615feb77f7cd58aea`; callback factories reviewed to keep `fav/gav` distinct from the main `qav` submit path.

## Confirmed Conduit prepare and handoff chain

1. `kow0.Q(vow0, continuation)` is a coordinator method. Its body obtains the request/context values, calls `lau.p(fxu, ...)`, and if that returns a `fau` reservation, invokes `kow0.M(..., fau, ...)`.
2. `lau.p` is local state preparation, not network I/O. It checks a supplied eligibility predicate; on success it increments the prepare-attempt sequence and creates `fau` containing a `w9u` attempt/context record and a `q9u` telemetry record.
3. `kow0.M` constructs `mnw0` and executes it in the coroutine scope.
4. `mnw0` creates `zbt`; `zbt` configures `vav.b` with relative route `/f/conversation/prepare`, method `POST`, and the `fxu` request DTO. It attaches optional `x-conduit-token` from any existing prepared state. This is the Conduit prepare request, not the main message-generation request.
5. The successful result unwraps `rau`; serializer `pau` maps its String to JSON property `conduitToken`. `mnw0` extracts `rau.a` and calls `lau.a(fau.w9u, success, returnedString)` to complete the prepare attempt.
6. `lau.a` parses the returned token's `iat` and `exp` claims to calculate a bounded client-side validity window and associates the token with the exact `fxu` request context and attempt ID. The configured maximum window is 60 seconds with a 5-second safety margin. This method's inspection does not prove JWT signature verification.
7. During the main conversation submission, `h1t` registers pending `eau/p9u` state in `lau`, keyed by the coordinator's request key, and constructs the main request worker.
8. `f5n0` consumes that pending state and calls `lau.l(eau, fxu, ...)`. The latter checks reservation availability, exact `fxu` context equality, completion status, and single-use consumption. `lau.m` extracts the JWT payload claim `conduit_uuid`; repeated use is classified `already_consumed`.
9. The resulting `cau.a` value is the extracted `conduit_uuid`, not the complete JWT string. `f5n0` passes that value to the main request callback; if no tracked prepare result is available, the callsite uses its explicit fallback string.
10. The normal conversation send is a separate `POST /backend-api/f/conversation` path. Its `x-conduit-token` header receives the prepared `conduit_uuid` value. The Conduit prepare response/store/reuse mechanism is separate from ChatGPT account OAuth access/refresh tokens and DPoP.

## Remaining gap and next exact step

The source now proves the internal `kow0.Q → lau.p → kow0.M → mnw0 → zbt → vav.b` prepare sequence and the downstream handoff into the main conversation send. The unresolved point is the DEX-level caller/trigger for `kow0.Q` and `kow0.M`: which coordinator/UI event initiates prewarm/prepare, whether it is conditional on the same send path, and the precise order relative to the main submit.

A new read-only DEX call-site workflow was added in the evidence mailbox:
- Workflow file: `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml`
- Initial workflow commit: `4b5e8b11135b3d185cc82d3ca5b12f52bf223d6b`
- Expanded target-list commit: `e24a52ba56f9a1e1c9005ca14d079993012462bb`
- Run `50092613515`, job `154442562345`: APK assembly/hash check, 11-DEX inventory, Python and pinned Androguard setup passed; DEX xref analysis is still in progress at the last poll.
- Duplicate follow-up run `50092689063` is pending on the same concurrency group. Do not duplicate the analysis; use the first completed artifact and retain the second run's outcome as workflow history.

Targets include `kow0.M/Q/O/S`, `lau.p/e/j/l/m/k/q`, and `vav.b`. After the DEX call-site result is validated, continue with the OAuth/DPoP account-auth chain as a separate layer. Do not switch to cancellation/SSE or other auxiliary work until the token/auth sequence reaches its next planned boundary.

No DSH implementation source or runtime was changed. No live ChatGPT account request or generation was performed.
