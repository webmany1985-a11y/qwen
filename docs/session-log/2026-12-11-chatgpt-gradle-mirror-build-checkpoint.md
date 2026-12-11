# DSH ChatGPT Gradle/Maven mirror build checkpoint — 2026-12-11

## Goal
Continue ChatGPT SIWC integration only, following the approved provider roadmap. Current subtask: build a corrected side-by-side ARM64 APK containing runtime patch 0114, verify its runtime-upgrade contract and packaged SIWC/retry diagnostics, then resume real-device diagnosis of the first token-exchange HTTP 400 `invalid_grant`. Do not install APK or change device/account/settings without explicit user approval.

## Repository state
- Repo: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Current branch HEAD at checkpoint: `4814584ce4e09816d8ce216680bdb791dec03547`
- Source/build workflow tested in run #853 is commit `21a01c68c33164ba88333c6096a7061ff71c9a5f`.
- Run #853's commit contains the mirror-order fix and POM/JAR probe. Later branch commits are documentation-only.
- Pinned upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Compare from previous baseline `d40f75abb154490259e0da17cdf1099ba6a23ef3` showed only expected workflow, append-only ledger, ChatGPT progress, and checkpoint documentation changes. No provider/runtime source patches changed in this mirror-debug interval.

## Confirmed diagnosis and correction
- Workflow #850 / run `48756059433`, job `149883682830`, failed resolving `com.android.tools.build:gradle:9.1.0` after Gradle searched configured repositories, including Aliyun Google Maven.
- Upstream Android settings normally prefer Aliyun Google Maven, Aliyun Central, and Aliyun Gradle Plugin. CI sets `DSH_MAVEN_MIRRORS=0`, disabling those upstream defaults.
- The previous CI init script injected a different plugin repository order: Aliyun Gradle Plugin, Google Cloud Maven Central, Plugin Portal, Aliyun Central, direct Google Maven, direct dl.google, then Aliyun Google Maven last.
- Workflow commit `acb98465ae6e66e784d56c88d4f4eab455362d7d` corrected pluginManagement, dependency-resolution, and buildscript ordering to prefer Aliyun Google Maven first. Its message omitted `[diagnostic-apk]`; run #852 / `48759809583` was skipped. This failure is documented, not counted as a pass.
- Workflow commit `21a01c68c33164ba88333c6096a7061ff71c9a5f` adds a diagnostic probe that downloads AGP 9.1.0 POM and JAR from Aliyun Google Maven first, then direct Google endpoints. POM is checked for expected Maven XML/artifact ID; JAR is checked with `unzip -tq`. Commit message includes `[diagnostic-apk]`.
- Exact probe body passed local `bash -n` (`BASH_SYNTAX_OK`). Local direct curl could not resolve the hosts (`curl: (6) Could not resolve host`, HTTP status 000, zero bytes), so local network cannot validate mirrors. GitHub CI is authoritative.
- The probe step in #853 completed successfully as a process, but per-mirror POM/JAR validity output is not available until the entire job finishes. Do not infer valid mirror artifacts from the step's success alone.

## Runtime patch 0114 status on run #853
Run #853 / ID `48759911200`, head `21a01c68c33164ba88333c6096a7061ff71c9a5f`, job `149896854438`.
Confirmed successful steps:
1. Build ARM64 Android runtime.
2. Verify Android and packaged runtime upgrade path contract (`usr/local/bin/xdg-open` ownership/symlink).
3. Ensure Antigravity model-provider runtime is excluded.
4. Install host-architecture DSH.
5. Smoke-test AuthBridge against the real DSH runtime.
6. Install pinned Android NDK.
7. Configure persistent Android release signing key.
8. Configure resilient Maven repositories.
9. Execute POM/JAR mirror probe.

## Active CI state
- #853 step 36, `Build release arm64 APK with transient-network retries`, is in progress.
- Pending after build: Android runtime engine-upgrade regression, APK SHA-256 verification, SIWC diagnostics payload verification, packaged ChatGPT retry-handler verification, APK artifact upload.
- Artifact currently available for #853: `dsh-go-russian-upstream-integrated`, ID `16509987075`, size 456,971,880 bytes. This is the integrated source-tree artifact, not an APK.
- Run #851 / ID `48758426642`, head `e6e51fa81db3b4b26d3ae5c94bac21e1df9c0b2c`, remained in progress at step 36 (APK build) at last inspection. Its job logs are not yet available through the connector. It predates the mirror-order correction and is not the authoritative build attempt for the fix.

## Existing R35 APK caution
- Older R35 diagnostic APK SHA-256: `3dd0e923b01454dac8f7ec6baaf04d93167c5c0159e1722ed1ff74b47ad8b98b`.
- It lacks the corrected runtime manifest path and must not be used to upgrade the installed r34 runtime.
- No APK has been confirmed from #851 or #853; no installation/reset/data deletion/device/account/settings/network changes have occurred.

## SIWC state still open
- First token-endpoint HTTP 400 `invalid_grant` remains unclassified.
- Old HTTP 303 retry navigation explains the missing second callback on the old installed build, not the first token exchange failure.
- R35 safe diagnostics classify possible PKCE, redirect URI, client ID, code reuse/expiry, or unclassified cases without recording secrets. A fresh real-device attempt is needed.
- Do not infer the first `invalid_grant` is caused by Free entitlement.
- ChatGPT closure still requires real SIWC token exchange, real generation, streaming/cancellation, sessions/history, entitlement and quota attribution.

## Next actions
1. Keep checking #853 / job `149896854438` until step 36 completes.
2. Once the job completes, retrieve its full logs and inspect exact `AGP_MIRROR_PROBE` POM/JAR validity lines and the first Gradle `--info` failure/success lines.
3. If Gradle fails, classify exact cause: invalid/missing AGP POM/JAR, transitive dependency failure, HTTP/TLS/proxy failure, repository metadata or cache. Do not downgrade versions or repeat unchanged retries.
4. If APK builds, verify all subsequent steps: engine-upgrade regression, SHA-256, SIWC payload, retry handler, artifact upload. Confirm the APK is side-by-side package `dsh_app.test`.
5. Append exact run/job/SHA/log/artifact/test outcomes to `DSH-SESSION-LEDGER.md` and `providers/chatgpt/PROGRESS.md`.
6. Provide the verified APK for optional user installation; do not install it yourself.
7. Resume original SIWC first-exchange diagnosis and then complete remaining ChatGPT closure criteria.

## Status
- **Confirmed:** CI repository ordering defect found and corrected.
- **Confirmed:** #853 runtime build and runtime upgrade path contract pass; AuthBridge smoke passes.
- **Confirmed:** mirror probe step executed, but individual artifact validity remains unobserved until logs are available.
- **In progress:** #853 APK packaging step 36.
- **Not confirmed:** corrected APK, device runtime upgrade, first SIWC exchange, live ChatGPT generation/streaming/history/quota attribution.
