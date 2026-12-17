# DSH ChatGPT — Run #44 validation and Run #45 focused fallback checkpoint

**Date:** 2026-12-17  
**Repository/branch:** `webmany1985-a11y/qwen` / `dsh-go-russian-integration`  
**DSH HEAD before this documentation checkpoint:** `16efed3144dae2160bcefc9a42f2d7e5bfce406d`  
**Source checkpoint:** `c5540fa4c9ed07911be6707217d38888d3383ec9`

## Scope and integrity

Read the owner-approved roadmap, execution plan, active-task pointer, session ledger, gap matrix and latest DEX notes before continuing. Verified the DSH branch HEAD with GitHub and compared it to the source checkpoint. The compare reports seven changed paths, all documentation/progress files; no DSH implementation source, test, build or runtime file changed. No device, APK installation, account, app data, network, region, timezone, VPN or settings action was performed.

The DSH branch had no new workflow runs/status checks associated with HEAD `16efed3144dae2160bcefc9a42f2d7e5bfce406d`; the latest commits in this interval are documentation-only. Do not treat this as an app/build test.

## Run #44 — completed and independently inspected

- Workflow: `webmany1985-a11y/telefon-kanal`, run `50058962564`, job `154324434103`; conclusion SUCCESS.
- Artifact: `17120396721`, `chatgpt-targeted-analysis-340029bb685068ab1455e239d72c85831744b870.zip`.
- Downloaded ZIP SHA-256: `b4a8710ad66cc58724772d12c9ad6b78b269645f57f8b656da6f8a51de383a0a`; matches the digest printed by GitHub Actions. ZIP integrity test passed.
- Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files present.
- Artifact contains 44 files. All 18 entries in `targeted-source-index.txt` independently matched the corresponding Java source hashes (18/18).
- Workflow redaction self-test passed (6 cases), 44 text files were redacted. Independent post-download scan found zero JWT-like, Bearer-value, OpenAI-key-like or access/refresh-token assignment matches.
- JADX auto mode exited 3 for `u4t`, `cpm0` and `qft`, but emitted one Java file for each. The `u4t.Y0` method is still a stub ending in `UnsupportedOperationException`; its debug output records a JADX type-inference overflow. Since the workflow only ran fallback when no Java file existed, no fallback attempt was made for these nonzero-exit partial outputs.

## Confirmed source findings from Run #44 and previously verified artifacts

- DEX call graph shows `u4t.Y0` callers `e3t.invokeSuspend`, `u4t.b` and `v2t.invokeSuspend`. `u4t.b` is the interface/delegating entry; `v2t` is the generated suspend continuation. The body and argument mapping still require fallback/bytecode analysis.
- `u4t.Z0` calls `H0`; `H0` builds the `ConversationCoordinator/createRequest` lazy request via `m1t` and then enters `I0` / `ConversationCoordinator/streamConversation` through `h1t`.
- Correction to the previous Conduit hypothesis: `ldc1` is not a network client. Its methods return `unp`; `lau` uses `unp.i()` with duration conversion for monotonic timing. The previous matrix note that called `ldc1` a possible network boundary is superseded.
- `lau.a(w9u,int,String)` processes a returned token string: it decodes the JWT payload and reads `iat` and `exp`, computes validity windows, and constructs `bau` state with the associated `fxu`. `lau.e` creates an `eau` reservation; `lau.l` checks reservation/context consistency and reports prepare outcomes. `s9u` records client telemetry. These classes track and consume prepare state; they do not establish the network endpoint that minted the token.
- DEX call graph shows `vav.e` called by `kav.invokeSuspend` and its generated continuation `z9v.invokeSuspend`. `mnw0.invokeSuspend` calls `lau.a`, `lau.h` and `s9u.a`. This makes `vav.e` the leading candidate for the Conduit prepare HTTP operation, but its URL, method, request DTO, response DTO and exact caller arguments are **not yet confirmed**.
- Existing Run #37 source for `kav` confirms it calls `vav.e` with request/context arguments and reports failure/cancellation through its callback. It does not expose the implementation of `vav.e`.

## Run #45 — focused fallback export in progress

- Added read-only workflow `.github/workflows/chatgpt-apk-focused-fallback.yml` to `webmany1985-a11y/telefon-kanal`; evidence-repository commit `2c6fdb31148ed1558ef5529c16370b787e40ba23`.
- Workflow run `50067663497`, job `154354549809`. At this checkpoint, checkout, original APK hash/ZIP validation, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 checksum/setup have passed. The focused fallback-decompilation step is still `in_progress`; no artifact is available yet.
- Targets: `u4t`, `v2t`, `e3t`, `f5n0`, `j5n0`, `ay0`, `qq0`, `ik11`. Note: `j5n0`, `ay0` and `qq0` were already exported in Run #36; these three targets are redundant and must not trigger repeated analysis. Focus on the new `u4t/v2t/e3t/f5n0/ik11` output.
- One active-job log retrieval returned HTTP 404 Azure `BlobNotFound` at `2026-12-17T13:48:29.2798081Z`. This is a log retrieval failure, not a workflow failure. Do not repeat the same log retrieval while the job remains active; poll job/artifact status instead.

## Next actions

1. Poll Run #45 until completion; then verify artifact digest, ZIP integrity, APK hash, every source-index entry and redaction before using any output.
2. Inspect fallback `u4t`, `e3t`, `v2t`, `f5n0` and `ik11`. Use existing Run #36 evidence for `j5n0/ay0/qq0`; do not repeat it.
3. After Run #45 completes, run one focused export for `vav`, `mnw0`, `m1t`, `dxu`, `zom0` and relevant request/response types (initial candidates `pdd0`, `txu`, `b0x0`). This is to confirm whether `vav.e` is the Conduit prepare request and map its URL/method/body/response; do not assume the candidate is confirmed.
4. Update the gap matrix only when each field is source-confirmed. Keep account authorization, entitlement, inference, stream, cancellation, quota and integrity-enforcement gaps separate.
5. Do not begin live login/generation or change DSH runtime until the source gaps and approved secure grant-storage design are closed.

**Status:** Run #44 evidence is validated. Run #45 is in progress. No DSH provider code has been implemented or changed; no live ChatGPT account request or inference was performed.


## Run #45 completed — 2026-12-17T13:52:51Z; Run #46 started

### Run #45 artifact validation

- Workflow run `50067663497`, job `154354549809`, conclusion SUCCESS. Artifact `17124087417`, name `chatgpt-focused-fallback-2c6fdb31148ed1558ef5529c16370b787e40ba23`.
- Downloaded ZIP SHA-256 `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f`, exactly matches GitHub artifact digest. ZIP integrity test passed.
- Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files present.
- All 8/8 source-index hashes independently matched. All 8 targeted fallback decompilations exited 0. Independent scan across Java/text/log output found zero JWT-like, Bearer-value, OpenAI-key-like or access/refresh-token assignment matches.

### New source findings

- Fallback decompilation restored `u4t.Y0` as source rather than the auto-mode stub. The method processes the submitted message/history and calls `Z0`; `Z0` constructs the request/stream path via `H0` and `I0`.
- `e3t` variant 0 is a real coroutine entrypoint: it receives a `cpm0` message and `u4t` coordinator, obtains the context from `gw91`, and calls `u4t.Y0`. It passes `gw91.e` message/context list, `dn11.e`, and the selected `hc90/ygl0/l641` values. `u4t.b` delegates to `Y0`; `v2t` is the generated continuation and simply resumes `Y0`, not a separate network route.
- `ik11` is the serializer for `kk11`. Its exact JSON properties are `accountId`, `conversationId`, `deviceId`, `parentMessageId`.
- Reopened Run #41 `dgt` source: `dgt.a` serializes `kk11`, base64-encodes the JSON and passes that value to the Play Integrity Standard API provider `tyu0.a`; the result is wrapped as the integrity token. `dgt.c` handles cache validation/refresh. This confirms the client-side Play Integrity request-hash inputs; it does not prove backend enforcement or enrollment acceptance.
- Fallback `f5n0` confirms it consumes the pending Conduit state from `lau.l`, validates/consumes the reservation, extracts the Conduit token, updates the `fxu` request object, and constructs `rav` for the existing conversation send path `vav.b`. It does not mint the Conduit token. Keep `X-Sentinel-Payload` (Play Integrity token) distinct from `x-conduit-token`.
- `ldc1` remains a monotonic time provider, not a network service. The actual Conduit prepare endpoint is still unconfirmed. DEX still points to `vav.e` / `kav` / `z9v`, with response processing in `mnw0` calling `lau.a`; inspect implementation before asserting URL/method/body/response.

### Run #46 — focused Conduit boundary export

- Updated the read-only evidence workflow in `webmany1985-a11y/telefon-kanal`; commit `a96803419b01811fef907dde24e44c894acca30b`.
- Run `50069310758`, job `154360303154`, workflow name `ChatGPT APK Conduit prepare boundary (read-only)`. At checkpoint, checkout is in progress; APK verification/JADX setup/export/artifact upload are pending. No artifact yet.
- Targets are only new classes: `vav`, `mnw0`, `zbt`, `m1t`, `dxu`, `zom0`, `pdd0`, `txu`, `b0x0`, `w9u`. Existing `kav/z9v` evidence comes from Run #37; do not re-export it.

### DSH repository state

- DSH branch HEAD before this checkpoint: `f8e6eb83bfee2a08b3720799cf3992a7f39b2817`. This interval changes documentation/progress only. No DSH provider source, tests, build, runtime, device, app, account or settings were changed.
- No live ChatGPT account request or inference was performed.

### Next exact step

Poll Run #46 to completion. Validate its artifact digest, ZIP, APK hash, 10/10 source-index hashes and redaction. Inspect `vav.e` implementation, `mnw0` response handling, `zbt`, `m1t`, and `dxu/zom0` serializer schemas. Only then decide whether the Conduit prepare endpoint and consumer request body are fully mapped or require one additional targeted DEX/source pass.
