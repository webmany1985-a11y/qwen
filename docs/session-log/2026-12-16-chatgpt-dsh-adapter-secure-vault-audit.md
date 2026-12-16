# ChatGPT DSH adapter and secure-vault audit

State snapshot: 2026-12-16T20:22:41Z  
Project repository: `webmany1985-a11y/qwen`  
Working branch: `dsh-go-russian-integration`  
Branch HEAD at snapshot: `1b5d73ed2a76d2b7d0f800629a963df02db14d3d`  
Pinned DSH source baseline: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Scope and source boundary

The qwen repository stores the DSH implementation as an ordered patch stack (118 patches), not as a checked-out `app/` source tree. Findings below about Flutter, Kotlin and Host files are from the pinned upstream baseline. The fully assembled patched tree has not been rebuilt and re-audited in this step; do not assume every patch leaves those files unchanged.

No DSH source/runtime code, device state, app installation, account, network settings or live ChatGPT account request was changed.

## Host adapter integration seam

The ordinary DSH chat path uses the Host LLM service and DSH-owned canonical sessions. The generic custom-provider profile layer covers OpenAI Chat Completions, OpenAI Responses and Anthropic Messages; it is not a consumer ChatGPT account/session/DPoP adapter.

The Host has a separate `LlmAdapter` extension point registered through `ctx.llm.registerAdapter`. The pinned baseline's historical adapter source confirms the contract shape: `providerInfo`, `listModels`, `resolveModel`, `prepareCall` and `stream`. The public `dsh-llm-direct` plugin demonstrates an independent direct adapter using this seam. This is the intended integration point; do not map consumer ChatGPT onto `openai-codex` or generic custom-provider settings.

The Host adapter contract requires `attributionHeaders()` on provider HTTP requests. The DSH identity/User-Agent must remain truthful. Whether the Android consumer backend accepts a genuine DSH identity is unverified and is a required later validation; do not spoof the official ChatGPT User-Agent, package identity or attestation.

The owner-approved product direction is a DSH-owned Android client with DSH identity, intended to replace ChatGPT in the user experience while using the official Android consumer backend route and authorized credentials. The package/installer/signing/data-migration mechanism remains unresolved; do not infer it or change device state.

## Existing Android secure-store pattern (reference only)

The pinned upstream baseline contains a working SIWC-specific storage bridge in:

- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/SiwcStoreBridge.kt`
- `app/assets/engine/auth/siwc/store.mjs`
- Integration through `AppAuthGuest`, `RuntimeController` and `DshProcess`.

The bridge demonstrates these concrete mechanisms:

- AndroidKeyStore-backed AES-GCM encryption for a bounded grant payload, stored using an atomic file under the app's no-backup directory; clearing the grant also clears its encryption key.
- A local abstract Unix-domain socket, same-UID peer check, random per-launch secret, HMAC-SHA256 challenge authentication and bounded request/response sizes. There is no TCP fallback.
- The Node-side client removes the socket secret from `process.env` after reading it; `DshProcess` redacts secret-like environment values from command logging.
- Save operations verify persisted state after an uncertain acknowledgement; buffers are cleared where practical.

This is **not** an instruction to re-enable or reuse the SIWC provider, SIWC grant namespace, OAuth flow or key alias. It is only a proven storage-transport design pattern. A ChatGPT implementation must use a separate bridge, socket prefix, environment variable, file name and AndroidKeyStore aliases.

Proposed ChatGPT vault design (not implemented):

1. Store access/refresh token material in an AndroidKeyStore AES-GCM-protected ChatGPT-specific vault. Keep only non-secret marker metadata in Host `credentials-local`; do not persist ChatGPT refresh tokens in its plaintext YAML.
2. Generate a separate non-exportable EC P-256 DPoP key in AndroidKeyStore and expose only public JWK/thumbprint and a narrowly scoped sign-proof operation to the Host adapter.
3. Use a ChatGPT-specific local abstract socket with same-UID checks and per-launch HMAC authentication. Keep the Host plugin trust boundary explicit: same-UID code in the same Host process is not isolated by this bridge.
4. The bridge should support narrowly defined operations (load/save/clear grant, public JWK, sign DPoP proof, key status), strict input bounds, timeouts, redacted errors and zeroization. No token or private-key logging.

The existing SIWC bridge protects stored grant bytes at rest and against other UIDs; it does not itself implement non-exportable DPoP signing and does not sandbox malicious plugins sharing the same UID. Those remain explicit ChatGPT implementation requirements.

## Targeted APK audit execution

- Run #23: `webmany1985-a11y/telefon-kanal`, workflow run `49892544896`, job `153757087883`. At the snapshot it remained in progress at targeted decompilation (step 6); no artifact was available. Job-log retrieval returned Azure `BlobNotFound` while the job was still running; this is not a job failure.
- Run #23's static target list repeats the 31 earlier classes and adds 15 new conversation/request/usage targets. Do not repeat those 31 in subsequent runs.
- Run #24 was configured to target only 19 previously missing first-party/auth/DPoP/quota serializer classes: `eaz`, `fxk0`, `axk0`, `dw`, `p171`, `pby0`, `oby0`, `sby0`, `rby0`, `bne1`, `lle1`, `ape1`, `zme1`, `ine1`, `kte1`, `lte1`, `jte1`, `fg8`, `eg8`. Workflow commit: `1ffe408e641a8545e421f87008aafd0af056be41`; run `49896080851` was pending behind run #23 due the workflow concurrency group. This set does not overlap run #23's targets.
- Remaining integrity payload classes are reserved for a later non-overlapping run: `ame1`, `zle1`, `kk11`, `ik11`, `b5e`, `a5e`, `xft`, `fgt`, `hhc1`, `n4e`, `j2e`, `n8e`, `e7v`, `pfq`, `p3b`, `r3b`.

## Next steps

1. Poll run #23; on completion, verify artifact SHA, ZIP integrity, source index hashes, decompilation exits, callgraph and redaction results.
2. Let run #24 execute only its 19 non-overlapping targets; inspect its artifact and update the auth/DPoP/usage field map.
3. Run the remaining integrity payload classes separately, without repeating verified targets.
4. Close the conversation request/event/cancellation map and classify every remaining unknown as confirmed, hypothesis or blocked.
5. Then build mock-only Host adapter, controlled-tool orchestration and secure-vault tests. No live account login/generation until static protocol and user-interaction requirements are established.


## Independent source verification — 2026-12-16T20:26:00.963Z

Re-fetched the secure-store bridge files at the exact pinned baseline `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` and verified these blob SHAs:
- `SiwcStoreBridge.kt`: `f08ef37ae536e481248d8c3b302acd6a4afccf28`
- `store.mjs`: `c7275b74b5dd146395a90052a9cb24f0483c24bb`
- `RuntimeController.kt`: `1df1a0e50f1bf790111946ab5aaaea51893f98a5`
- `DshProcess.kt`: `7980c7d45ae75d2d99866f09c6b240daef5609ea`
- `AppAuthGuest.kt`: `9fc751c2068f87368b491e066847eaf99a43df8c`

Code inspection confirms: one request per abstract local socket connection; peer UID must equal the app UID; 32-byte random challenge authenticated with HMAC-SHA256; 2-second native read timeout and 5-second Node request timeout; 64 KiB maximum grant; AES-256-GCM/AndroidKeyStore key alias dedicated to SIWC; encrypted grant in AtomicFile under no-backup storage; key and ciphertext both deleted on clear; save is read back and verified; Node removes the launch secret from `process.env`, uses constant-time HMAC comparison, and zeroes grant/result buffers where practical. The native endpoint uses a random SIWC-specific abstract socket name and random 32-byte per-launch secret. `RuntimeController` only publishes this endpoint when the SIWC assets are installed for the auth overlay; it clears any stale endpoint first. `DshProcess` redacts command-line `KEY/TOKEN/SECRET/PASSWORD` assignments before logging. This bridge stores grants; it does not provide non-exportable DPoP signing and it does not isolate malicious same-UID code in the Host process.

Design constraint remains: use this only as a storage/transport reference. ChatGPT requires separate socket/env/file/key aliases, its own AES-GCM vault and an independent non-exportable P-256 DPoP key/sign operation; Host plaintext YAML may contain marker metadata only. No SIWC route or credentials are reused.

At 2026-12-16T20:26:00.963Z, evidence run #23 `49892544896` remained in targeted class decompilation (step 6), no artifact; run #24 `49896080851` remained queued behind it. No DSH source/runtime/device/account/settings changes.


## Pinned Host LlmAdapter extension-point verification — 2026-12-16T20:29:33.964Z

Found the actual pinned-baseline adapter example at `app/assets/engine/auth/siwc/provider.mjs`, blob SHA `4bfc70c5177e73ac5b9246bb12463404b5d6f712`. It imports `LlmAdapter`, `LlmError`, `attributionHeaders` and `resolveRetryPolicy` from the Host `@deepseek-ai/dsh-llm` package; defines `class SiwcAdapter extends LlmAdapter`; implements `providerInfo()`, `providerRetryPolicy()`, `listModels(provider, signal)`, `resolveModel(provider, id, signal)`, `prepareCall(provider, id, signal)` and `stream(options)`; and registers with `llm.registerAdapter([PROVIDER], new SiwcAdapter())`. HTTP requests use `attributionHeaders()`. The model projection includes `provider`, `id`, `name`, `inputModalities`, optional reasoning and context metadata. Stream cancellation is locally tied to `options.signal` and account/catalog abort controllers.

This confirms the Host adapter extension-point method shape, but it is a SIWC implementation. Do not copy its provider ID, OAuth/token route, endpoint, request schema, capability claims or identity. Reuse only the generic adapter seam and implement the consumer ChatGPT route independently. The package's actual `LlmAdapter` class source/interface was not present as a standalone source file in the pinned repository; this is a concrete subclass example, not the class definition itself.

Search attempts against guessed paths `runtime/patches/companion/dsh-llm.diff`, `runtime/patches/dsh-llm-pi-ai.diff`, `runtime/patches/dsh-llm.diff`, `runtime/package.json`, `app/assets/engine/package.json`, `app/assets/engine/package-lock.json` and `app/assets/engine/auth/siwc/index.mjs` returned GitHub 404 at the pinned commit. The correct provider file was then located and fetched; no source files were changed.

Run #23 `49892544896` still at step 6 with no artifact; run #24 `49896080851` remains pending behind it. No DSH source/runtime/device/account changes.


### Adapter lifecycle details from the same pinned example — 2026-12-16T20:29:58.111Z

Further review of `SiwcAdapter` confirms lifecycle requirements useful to the independent ChatGPT implementation:
- `prepareCall` resolves the selected model, snapshots its `inputModalities`, and returns a stream closure bound to the current account abort signal.
- Both direct `stream(options)` and the prepared closure combine account cancellation, transport cancellation and `options.signal` with `AbortSignal.any`.
- `invalidate({stopRequests=true})` aborts and replaces the catalog controller, optionally aborts/replaces the account controller to stop in-flight requests, clears the cached catalog and replaces the registered provider entry. `dispose()` aborts catalog/account work and unregisters.
- Catalog retrieval has an explicit timeout, filters rows by visibility, projects only supported model fields and preserves model input modalities/reasoning/context. The SIWC example's fallback and endpoint-specific behavior must not be copied blindly.

For ChatGPT, account switch/logout/token refresh must invalidate cached model/account state and cancel in-flight streams; catalog cancellation and account cancellation must remain distinct. This is a Host lifecycle pattern only, not a consumer protocol.


### Host stream-event contract reference — 2026-12-16T20:37:38.310Z

The same pinned `SiwcAdapter` source (blob `4bfc70c5177e73ac5b9246bb12463404b5d6f712`) also demonstrates the Host stream output vocabulary: `block-start`, `text-delta`, `block-end`, `reasoning-delta`, `tool-call-delta`, `usage` and `finish` (including `tool-calls` vs `stop`). It buffers complete tool-call blocks and emits them only after the decoder has finished, validates call ID/name/arguments before dispatch, and checks cancellation before emitting usage/finish. This is a Host event contract reference; do not copy the SIWC Responses API decoder or assume ChatGPT consumer SSE has the same event schema. The consumer protocol must be mapped from its own exported DTO/event classes.
