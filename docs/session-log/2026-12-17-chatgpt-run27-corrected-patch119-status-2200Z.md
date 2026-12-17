# DSH ChatGPT — Run #27 corrected evidence and patch 0119 status — 2026-12-17T22:00Z

## Run #27 corrected evidence

- Evidence workflow `webmany1985-a11y/telefon-kanal`, run `50155596550`, job `154681789397`: all steps completed successfully, including targeted decompilation, callgraph generation, graph validation, redaction and artifact upload.
- Artifact `17167051275`, name `chatgpt-targeted-analysis-897ca9a423183ca5a8582b8107ddf06a24b7b122`, size 7,946,727 bytes, SHA-256 `06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad`.
- Downloaded artifact locally to `/mnt/data/chatgpt-run27-corrected.zip`; local sha256sum matched GitHub digest; `unzip -t` passed.
- `callgraph-validation.txt`: 306,823 nodes, 1,075,859 edges, `graph_status=usable`; all 33 target reference counts emitted. The earlier regex-validation failure is resolved.
- Important distinction: workflow success does not mean every JADX class is complete. `targeted-summary.txt` still reports 13/33 classes with `auto_exit=3`, each emitting one Java file. These remain partial:
  `np,dw,qoe1,bne1,lle1,aqf0,y3u,d2o0,pf91,o7j1,tyu0,cnf0,z5j1`.
- For active consumer work, priority fallback candidates are `np,qoe1,bne1,lle1,aqf0,y3u,d2o0`. `pf91/o7j1` are the separate WebLogin branch; `dw` is not yet tied to an active consumer path. `tyu0/cnf0/z5j1` overlap prior Run #15 source evidence and should not be re-exported without a specific gap.

## Patch 0119 — secure LoginStep prompt

- Initial patch commit: `73573d9edf82c0284a1e462ac22387f391fc2318`; added `0119-secret-login-prompt.patch`, updated apply workflow to 119 patches and README inventory.
- First runtime-only run `50165450143` failed at patch application: `app/lib/ui/providers/subscription_sheet.dart:426`. Root cause confirmed from diff comparison: promptTitle context omitted the existing Russian `ссыл`/`адрес` terms, so the hunk did not match. No source/test/build step ran after that failure.
- The branch then received follow-up commit `d86498868a952021c5d9baaff442ddd0c528b775` titled `[runtime-only] fix patch 0119 against Russian prompt context`; it adds the missing Russian context. Current patch blob SHA `206616bc00fb3d14dad7d75369a956130207a44a`.
- Current run `50166007221`, job `154701296112`: all 119 patches applied successfully; resources validated; Flutter dependencies and L10n generation succeeded; Kotlin source compilation is currently in progress. Later tests and ARM64 runtime/host smoke remain pending.
- Commit marker is `[runtime-only]`: APK packaging/signing/hash/upload steps are expected to be skipped. This is not a DSH APK build.
- The anonymous live-probe steps require separate explicit markers such as `[chatgpt-anon-live-probe]` or `[chatgpt-anon-generation-probe]`; none are in the commit message, so those live probes are skipped. The legacy anonymous bridge tests may still run as regression tests only.
- No DSH source was committed to the upstream repo, no APK was packaged, and no device installation or ChatGPT consumer login/generation was performed.

## Failed attempts recorded

1. Patch-generation pass stopped before creating blobs because a workflow comment anchor was too long; actual comment ended at `deferred SIWC`. No repository changes.
2. Second pass stopped before creating blobs because a validation regex counted the intentional `0118` special-case as an obsolete patch-count reference. No repository changes.
3. One status-fetch call used the wrong GitHub argument key; read failed, no state change.
4. One attempt used a guessed patch filename for 0080 and returned not-found; corrected by reading the directory listing.
5. A broad scan of 118 patch files exceeded the connector call budget; no repository changes. Narrow inspection identified the actual prompt-context issue.
6. Initial patch apply failure above is the only CI failure affecting patch 0119; corrected follow-up is now in progress.

## Next steps

1. Poll run `50166007221` through tests, runtime build and host auth smoke. Do not start another qwen apply workflow while it is active.
2. After terminal result, inspect test output for the new secret prompt parser/widget tests; fix any issues in patch 0119 before advancing.
3. Fix the evidence workflow fallback so any nonzero JADX auto exit triggers fallback decompilation; then export only the relevant partial classes and missing main-send/model/quota serializers.
4. Continue implementing the distinct `openai-chatgpt-consumer` adapter only after the remaining native auth/send/model/quota gaps are closed or explicitly classified.

