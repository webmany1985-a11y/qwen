# DSH ChatGPT stream/cancellation continuation — 2026-12-17T15:23:30Z

## DSH repository integrity

- Repository `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`; verified HEAD before this checkpoint: `26244dd2207c4333fa8ecbc8eade9e88e35b6a4c`.
- Compare from pinned source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9`: 364 commits ahead, 0 behind; changed paths are documentation/progress/session-log only. No DSH implementation, tests, build, packaging or runtime files changed.
- No local Git worktree was available; this is remote GitHub branch verification, not a local worktree status.

## Evidence Run #61 — stream reader/callback export (partial artifact, workflow failed)

- Evidence repo `webmany1985-a11y/telefon-kanal`; workflow commit `71ffdb645042b22e7d13892ba99293e17ba8d2f2`; run `50085819548`; job `154418455987`; conclusion FAILURE.
- Artifact `17130904299`, 11,743 bytes; GitHub digest and downloaded ZIP SHA-256 both `120cef8e23c602bb2563bf9cca7fc7e16d6aef6631fa477f22abe7e1b98f79cd`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files present.
- Three sources were emitted and independently SHA-256 checked: `pdd0.java` `4a1a17920c38c1dd334324e0b6ccd832be47b506db375877223e0e571ed83824`; `u9g0.java` `6bb3db664416fc41994c66625cb20b9c93fb62ee2f465977b0cdc470d451412b`; `h1t.java` `bbc1bbb46ed5daf830d1a49ac514edf36ff9210c3f702601d486864eab8a7d20`. No source-index file was produced because the script stopped early.
- Redaction self-test 6/6 passed; 10 text/log files redacted; independent strict scan across artifact found 0 JWT-like, 0 Bearer credential-value and 0 OpenAI API-key-like patterns.
- Exact failure cause: JADX reports `defpackage.f0t` as `DONT_GENERATE` ("Input class can't be saved by current jadx settings"); no `auto` output directory existed, and `find "$out/auto"` returned nonzero under `set -euo pipefail`. This terminated the export loop before `z7f` and `k1t`; redaction and artifact upload still succeeded. This is an evidence-workflow script defect, not an APK verification failure or DSH code failure.
- `pdd0.B(lic, b0x0, continuation)` calls `u9g0.e(lic, streamConsumer, continuation)`; the consumer is `com.openai.feature.conversations.impl.conversation.stream.a`.
- `u9g0.e` delegates to `f`, then `g`. The available bytecode-oriented decompilation for `u9g0.g` shows an SSE line loop: continue until `lic.h()`; read lines; `event:` updates the event name; `data:` is parsed by `d`; `data: [DONE]` marks terminal completion and invokes the completion callback; at EOF it checks `lic.c()` and propagates any terminal error. `d` handles `delta_encoding`, `delta` (including the v1 JSON-patch serializer) and ordinary JSON event payloads.
- Caveat: JADX auto decompilation of `u9g0.g` has a RegionMakerVisitor StackOverflowError and emits an UnsupportedOperationException stub after a bytecode-oriented pseudo-control-flow comment. Treat the SSE behavior above as partially recovered from that control-flow output, not a clean decompile.
- `h1t` is a coroutine callback that obtains an `fxu` DTO, applies DSH-independent request metadata and builds a `f5n0/dnd` callback pipeline; it is not itself a remote cancellation route.

## Run #49 Ktor cancellation boundary — source analysis

- Artifact `17127806606` (Run #49), downloaded ZIP SHA-256 `7c6c2ea680d614d1d89d647dc3c09fcaa014e87ea22ce052ac5438a4de26cd52`; ZIP integrity passed. Original APK hash matched. All 9 source-index entries were independently verified; strict scan found 0 JWT/Bearer/OpenAI-key patterns.
- `plc0.c` / `plc0.d` execute the request through `rgc0.c` in a coroutine and await the resulting `tgc0`/response path. `plc0.b` wraps callback execution in a coroutine scope and propagates `CancellationException`.
- Completion cleanup `plc0.a` cancels the coroutine Job on exceptional/cancellation completion, obtains the stream/control object from `ikc0.b()`, then calls `jcr.l(lic)`. Callgraph confirms `jcr.l` invokes `lic.b(Throwable)`. Exact `jcr.l` implementation is pending Run #62.
- This is strong evidence for local coroutine/request/stream lifecycle cancellation and cleanup. It is not evidence of a separate server-side cancel endpoint. Do not claim the server stops processing until an independent remote cancellation contract is found.
- Combined with `u4t.I0` job replacement and the SSE reader, cancellation appears to propagate through the same coroutine/request path rather than a separate cancel API. The exact Ktor call-abort behavior still needs `rgc0`/response wrapper source confirmation.

## Evidence workflows queued

- Run #62 `50087018628`, job `154423233413`, workflow commit `ceffae793906b02261b4dfe12a6d2f61e01938bb`: currently in progress at export of `jcr`, `ikc0`, `czb`, `tgc0`, `rgc0`. Artifact not yet available.
- Run #63 `50087457395`: queued for the corrected cancellation workflow commit `0565dc26e75ab7fa953976c4e8f48c3a8e86a307`. It targets only remaining `z7f` and `k1t`; the workflow now creates the auto output directory and guards missing-source counts, and removes `f0t` from the default target list because JADX marks it DONT_GENERATE.
- The active workflow log fetch for Run #61 returned HTTP 404 BlobNotFound while it was still running. After completion the job logs became available and exposed the exact failure above; no repeated log fetch was made while it was active.

## Changes / safety / next

- No DSH source/test/build/runtime changes; no APK install; no phone, account, credential, region, time, network or VPN settings changed; no live ChatGPT auth or inference.
- No DSH CI run: only research artifacts and evidence-repo workflow definitions changed.
- Next: inspect Run #62 artifact and Run #63 completion; independently verify APK identity, source hashes and redaction; inspect `jcr.l`, `ikc0`, `rgc0`, then the remaining `z7f/k1t` sources. Only after that close the local-vs-remote cancellation boundary and update the ChatGPT gap matrix. Keep remote cancellation marked unproven unless a separate endpoint is actually found.
