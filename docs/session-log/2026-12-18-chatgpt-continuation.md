# DSH ChatGPT continuation — 2026-12-18

## Scope and baseline

- Active product target remains a real ChatGPT consumer account with actual Free-plan entitlement/quota, under a distinct `openai-chatgpt-consumer` provider. Codex, SIWC, Anonymous/guest, browser OAuth/WebLogin, API-key billing and other provider fallbacks remain excluded from satisfying this target.
- Pinned upstream source: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Working delivery repository: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`.
- Evidence repository: `webmany1985-a11y/telefon-kanal`, branch `main`.
- At the time of this log, qwen branch HEAD is `c65f8c7cde43d422b4d210a84b946f7d283dab76`; evidence branch HEAD is `2ff6adb1e0bf97c37440fb6908b5112e47f71d7b`.

## Patch 0119 — secure prompt UI prerequisite

- Commit `73573d9edf82c0284a1e462ac22387f391fc2318` added patch `0119-secret-login-prompt.patch`, the 119-patch apply range and matching README inventory.
- Run `50165450143` failed during patch application at `app/lib/ui/providers/subscription_sheet.dart:426`. Confirmed cause: patch 0119 expected pre-existing promptTitle/helperText context, but patch 0081 had already added Russian `ссыл`/`адрес` URL wording and changed helperText behavior.
- Commit `d86498868a952021c5d9baaff442ddd0c528b775` corrected patch 0119: preserve Russian promptTitle context and remove the obsolete helperText replacement because patch 0081 already displays helper text. Compare 73573→d864 shows only `dsh-go-russian/patches/0119-secret-login-prompt.patch` changed (3 additions, 6 deletions).
- Run #1538 (`50166007221`, job `154701296112`, tested commit `d86498868a952021c5d9baaff442ddd0c528b775`) confirmed all 119 patches apply successfully; ARB/XML validation, Flutter dependency resolution and L10n generation passed.
- Run #1538 then failed at step 18, `Compile Android Kotlin sources (no APK packaging)`, before Kotlin source compilation. Exact failure: `:app:mergeArm64DebugAssets` could not resolve `org.jetbrains.kotlinx:kotlinx-coroutines-core:1.11.0` because `com.google.code.gson:gson:2.13.2` returned HTTP 502 from `https://maven.aliyun.com/repository/google/.../gson-2.13.2.pom`; 38 additional dependency failures had the same cause. This is a Maven mirror/network failure, not a confirmed source-code error. All later tests/runtime/host smoke were skipped.
- Patch 0119 adds a boolean `LoginStep.secret` wire field, obscures secret prompt text, disables interactive selection and hides paste affordance, with parser/widget tests. It is only a login-UI security prerequisite; it does not implement the consumer provider, native login, DPoP, storage or conversation transport. The 0119 tests have not yet run because step 18 failed first.

## Gradle mirror correction and current run

- Commit `c65f8c7cde43d422b4d210a84b946f7d283dab76` updates `.github/workflows/dsh-go-russian-apply.yml`: Maven Central mirrors are ordered before Google mirrors, repositories have unique names, direct Central/Google endpoints are included as fallbacks, and the Kotlin compile step retries up to three times only for transient 5xx/network failures. The same mirror ordering was corrected in the full APK build configuration.
- Runtime-only run #1539 (`50167389838`, job `154706129329`) is in progress on commit `c65f8c7cde43d422b4d210a84b946f7d283dab76`. At last check it had applied all 119 patches and passed resource validation; Flutter setup was in progress. It has not yet reached the Gradle compile step.
- The `[runtime-only]` marker deliberately skips APK packaging/signing/hash/upload. Even a successful run #1539 will not produce a DSH APK.

## Official ChatGPT APK evidence and targeted export

- Corrected Run #27 artifact: `17167051275`, ZIP SHA-256 `06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad`; local checksum matched, `unzip -t` passed. Callgraph validation: 306,823 nodes, 1,075,859 edges, `graph_status=usable`.
- Run #27 exported 33 target classes. Thirteen JADX auto runs exited 3 while still emitting one Java source file: `np,dw,qoe1,bne1,lle1,aqf0,y3u,d2o0,pf91,o7j1,tyu0,cnf0,z5j1`. The earlier workflow did not invoke fallback when partial source existed.
- Evidence workflow commit `2ff6adb1e0bf97c37440fb6908b5112e47f71d7b` fixes the fallback condition so any nonzero auto-decompile exit triggers fallback, and changes the default target list to 38 remaining classes: the 13 partial classes plus main-send, model/quota and first-party serializer candidates.
- Evidence run #9 (`50165568686`, job `154699728422`) is in progress at the targeted single-class decompilation step. No artifact has been uploaded yet. The `vdi1` class called out by the design checkpoint was not included in this 38-class run; add it to the next targeted export if still needed after Run #9.

## Android package identity / product substitution

- Pinned DSH source currently sets application ID `io.github.ccch1mneyyy.dsh_app`; its side-build adds `.test`. Official ChatGPT package is `com.openai.chatgpt`. The current DSH source does not contain a package-substitution mechanism.
- Android's official update rules require the same application ID and signing certificate (or valid proof-of-rotation) for an in-place update. If those conditions are not met, the installed app must be uninstalled before the other package is installed, and uninstall erases that app's data. See Android Developers, “How app updates work” and “Sign your app”.
- The owner-approved product substitution mechanism referenced by the project decision remains unrecovered in accessible project notes. Do not invent package/signing/installer/data-migration behavior or spoof OpenAI identity. No application ID, signing configuration, device state or installed app was changed.

## Current verified state

- Confirmed: patch 0119 now applies in the runtime-only CI pipeline.
- Confirmed: run #1538's failure is a dependency-resolution HTTP 502 from an Aliyun Google Maven mirror; source compilation and later tests did not run.
- In progress: run #1539 with Central-first repositories and bounded network retry.
- In progress: evidence run #9 with corrected JADX fallback and 38 targets.
- Not implemented: `openai-chatgpt-consumer` adapter, native first-party login state machine, AndroidKeyStore DPoP signer, encrypted consumer grant/revoke store, Conduit/Sentinel/SSE transport, model catalog and verified Free usage mapping.
- Not built: no DSH APK containing the consumer provider. No APK from run #1538/#1539; no device installation, no account login, no live consumer API request.

## Next actions

1. Poll run #1539. If Gradle fails again, read the exact job log and distinguish 429/5xx/network from compiler errors; do not retry an unchanged failing configuration.
2. Poll evidence run #9. On completion, download and hash the artifact, verify ZIP integrity and graph/redaction results, then inspect the newly exported classes. If it times out, preserve the exact step/log state and use a narrower follow-up rather than repeating the same 38-class run.
3. Add `vdi1` to the next export if Run #9 does not close that gap; trace `l9c/wt11/txq/whu/uhu` through the main send callsites and finish the model/quota/first-party serializer gaps.
4. Once static protocol gaps are closed or individually classified, implement the dedicated consumer provider and its separate encrypted AndroidKeyStore bridge through patch 0120+; update patch count/workflow/README and add mock tests for auth, DPoP, Conduit, Sentinel, SSE, cancellation, usage and model catalog.
5. Only after the consumer implementation and tests pass, trigger a full APK build without `[runtime-only]`. Do not install it on the phone without explicit user approval.

## Integrity / non-actions

- No upstream source repository files were modified directly; DSH changes are delivered through the qwen patch series.
- No secrets, tokens, cookies or passwords were read or written to the journal.
- No device/app/account/network/region/time/VPN settings were changed. No user account credentials were collected. No ChatGPT consumer request was sent.

