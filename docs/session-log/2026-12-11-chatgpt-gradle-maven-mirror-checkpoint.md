# DSH ChatGPT / Gradle Maven mirror checkpoint — 2026-12-11

## Goal and priority
Continue the approved provider roadmap in order. Active provider remains ChatGPT through SIWC. Do not start Gemini, Qwen Chat, Claude, DeepSeek, or shared Gateway until ChatGPT closure criteria are met or a concrete blocker is documented.

Immediate technical objective: produce a diagnostic side-by-side ARM64 APK containing runtime patch 0114, verify its runtime-upgrade manifest contract, and then return to real-device SIWC diagnosis of the first token endpoint HTTP 400 `invalid_grant`. Do not install the APK or change device/account/settings without explicit user approval.

## Repository state
- Repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Latest branch HEAD at checkpoint creation: `2509e0c8647d2d057fd5cb8de6e118eb56ee01d1`
- Prior baseline: `d40f75abb154490259e0da17cdf1099ba6a23ef3`
- Four commits after baseline, only these files changed: `.github/workflows/dsh-go-russian-apply.yml`, `DSH-SESSION-LEDGER.md`, `providers/chatgpt/PROGRESS.md`.
- Runtime/provider source patches were not modified in this interval.
- Pinned upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.

## Confirmed runtime issue and patch
- User diagnostic archive showed `runtime_upgrade_blocked:manifest`, bundled runtime r15, installed runtime r34.
- R35 manifest omitted `usr/local/bin/xdg-open`, which Android's strict managed-path validator expected.
- Patch 0114 aligns Python runtime ownership with Android, packages `usr/local/bin/xdg-open -> ../../../opt/dsh/node_modules/open/xdg-open`, and adds a contract test.
- CI run #850 previously confirmed `RUNTIME_UPGRADE_PATH_CONTRACT_OK paths=16 xdg-open=present`; this was before APK packaging failed.
- Run #851 also passed runtime path contract and real-runtime AuthBridge smoke. Its APK packaging step was still marked in progress at last inspection.
- No corrected APK has yet been confirmed.

## Maven / Gradle diagnosis
- AGP 9.1.0, Kotlin Gradle Plugin 2.4.0, Gradle wrapper 9.3.1 are within published compatibility ranges; do not change versions without evidence.
- Full logs for workflow #850 (run `48756059433`, job `149883682830`) show Gradle could not resolve `com.android.tools.build:gradle:9.1.0` after searching the configured repositories, including Aliyun Google Maven.
- The old mirror probe only checked HTTP 200 and discarded response bodies; that did not prove a valid Maven POM or JAR.
- Pinned upstream `app/android/settings.gradle.kts` prefers Aliyun Google Maven, Aliyun Central, and Aliyun Gradle Plugin. CI sets `DSH_MAVEN_MIRRORS=0`, disabling those upstream mirror defaults.
- CI's old init script injected a different order with Aliyun Google Maven last for plugin resolution. This was a concrete configuration defect, though not yet proven to be the only cause.
- Workflow commit `acb98465ae6e66e784d56c88d4f4eab455362d7d` reordered pluginManagement, dependency-resolution, and buildscript repositories to try Aliyun Google Maven first, then Aliyun Central, Aliyun Gradle Plugin, Google Cloud Maven Central, direct Google endpoints, and Plugin Portal last. This commit lacked the required `[diagnostic-apk]` marker; run #852 / `48759809583` was therefore skipped.
- Workflow commit `21a01c68c33164ba88333c6096a7061ff71c9a5f` adds POM and JAR probes. POM must be valid Maven XML with expected artifactId; JAR must be a valid ZIP. Commit message includes `[diagnostic-apk]`.
- Read-back confirmed workflow blob `02af18252aba2cccf7d69f5803db13598d97eb59`.

## Active CI runs at checkpoint
- Run #851 / ID `48758426642`, head `e6e51fa81db3b4b26d3ae5c94bac21e1df9c0b2c`, job `149891776152`: still marked in progress at APK build step 36. Runtime contract and AuthBridge smoke passed. Logs are unavailable through the GitHub connector until the job completes.
- Run #853 / ID `48759911200`, head `21a01c68c33164ba88333c6096a7061ff71c9a5f`, job `149896854438`: in progress; at last inspection it was in early setup (Flutter setup step 9). This is the first run that contains the mirror-first order and POM+JAR probe.
- Run #852 was skipped due to missing workflow trigger marker; do not count it as a pass or build attempt.

## Existing R35 diagnostic APK (not suitable for runtime upgrade)
- File previously verified locally: `/mnt/data/DSH-1.4.1-R35-diagnostic-arm64.apk`
- APK SHA-256: `3dd0e923b01454dac8f7ec6baaf04d93167c5c0159e1722ed1ff74b47ad8b98b`
- It is the older R35 build and must not be used to upgrade the r34 runtime because of the manifest mismatch.
- No APK install, device reset, data deletion, or device/account/settings/network changes have been performed.

## SIWC diagnosis still open
- Installed R34 token exchange failures included HTTP 400 `invalid_grant`; initial cause remains unclassified.
- Old installed retry handler's HTTP 303 behavior explains a missing second callback, not the first token-endpoint failure.
- R35 contains safe diagnostics for categorizing PKCE, redirect URI, client ID, code reuse/expiry, and unclassified cases without recording secrets. A fresh real-device exchange is needed.
- Do not infer the first invalid_grant is caused by Free entitlement.
- ChatGPT closure criteria remain real SIWC token exchange, real generation, streaming/cancellation, sessions/history, entitlement and quota attribution.

## Next steps
1. Check run #853 and job `149896854438` until the mirror probe completes. Read exact `AGP_MIRROR_PROBE` lines for POM/JAR validity.
2. After #853 completes, retrieve full logs. Inspect the first Gradle `--info` failure line and all repositories actually searched. Distinguish invalid/missing AGP POM/JAR from transitive dependency failure, HTTP/TLS/proxy failure, or repository metadata issue.
3. Do not repeat unchanged retries. If Aliyun POM/JAR are valid but Gradle still fails, instrument or fix the exact failed dependency/repository rather than changing AGP/Gradle versions blindly.
4. Verify APK build, SHA-256, runtime engine-upgrade regression, SIWC diagnostics payload, retry handler packaging, and artifact upload on the exact new HEAD.
5. Update append-only ledger and this checkpoint with exact workflow run, job, SHA, logs, artifacts and test outcomes.
6. Only after a corrected APK is verified, provide it for optional user installation. Never install it yourself without explicit approval.
7. Return to the original first-exchange `invalid_grant` diagnosis and then complete the remaining ChatGPT closure criteria.

## Status at checkpoint
- **Confirmed:** patch 0114 runtime path contract passes in prior CI; AuthBridge smoke passes in #851.
- **Confirmed:** #850 Gradle failure was plugin artifact resolution for AGP 9.1.0 after all configured repositories were searched.
- **Confirmed:** CI had mirror order inconsistent with pinned upstream mirror-first policy; corrected in commit `acb9846...`.
- **In progress:** #851 APK packaging; #853 full validation with corrected mirror order and POM/JAR probe.
- **Not confirmed:** corrected APK build, runtime upgrade on device, initial SIWC token exchange, live ChatGPT generation/streaming/history/quota attribution.


## Addendum — 2026-12-11 run #853 result and next diagnostic

- #853 / `48759911200`, job `149896854438`, source SHA `21a01c68c33164ba88333c6096a7061ff71c9a5f`: completed failure at APK build step 36.
- The AGP POM+JAR probe passed on Aliyun Google Maven, Google Maven, and dl.google.com. Each returned a valid POM and a valid 12,671,948-byte JAR.
- Gradle then failed on Maven Central artifacts (Kotlin Stdlib, ONNX Runtime Android, XZ, Shizuku API and 31 more) because requests to `repo.maven.apache.org` returned HTTP 429 Too Many Requests on each retry.
- Aliyun Central and Google Cloud Storage Maven Central were present ahead of direct Maven Central in the injected Gradle repository configuration, but exact artifact availability there has not yet been checked and Gradle's final failure URL shows the direct central host. Do not yet conclude the mirrors themselves are broken or that Gradle is skipping them.
- #851 also ended in failure at its Android debug/native-assets compile step; that older run is separate from #853's explicit Maven 429.
- New CI diagnostic step committed as `82ce321907fb12a1dc1612c39fad1c1e09030a96`: probe POM plus JAR/AAR for Kotlin Stdlib 2.4.0, ONNX Runtime Android 1.27.0, XZ 1.10, and Shizuku API 13.1.5 against Aliyun Central and Google Cloud Storage Maven Central.
- Latest branch HEAD at this addendum: `82ce321907fb12a1dc1612c39fad1c1e09030a96`.
- Next: wait for the triggered diagnostic run; read exact `MAVEN_CENTRAL_MIRROR_PROBE` output. If mirrors serve artifacts, correct Gradle resolution/metadata ownership. If not, choose a mirror that passes POM and binary checks. Rebuild only after evidence-based change.
- No APK produced; no device install or user-data/settings changes.


## Addendum — confirmed Gradle repository precedence issue

- Pinned upstream `app/android/build.gradle.kts` puts normal dependency repositories in `allprojects.repositories`; the Aliyun entries are conditional on `DSH_MAVEN_MIRRORS != 0`. CI explicitly sets this variable to `0`.
- The CI init script added mirrors only to `settings.dependencyResolutionManagement.repositories`. Because upstream does not set `repositoriesMode`, Gradle's default is `PREFER_PROJECT`: the project-level list (Google, Maven Central, JitPack) overrides the settings-level mirror list. This matches the direct `repo.maven.apache.org` 429 failures from #853.
- Fixed the init script in commit `3775b0bc68453666d788c4eb0a2941eba906c334`: set `RepositoriesMode.PREFER_SETTINGS`; retain Aliyun Google/Central and Google Cloud Central mirrors; include JitPack (needed by upstream libadb-android); put direct Maven Central last as fallback.
- Official Gradle docs used to verify precedence: `https://docs.gradle.org/current/userguide/securing_repositories.html` and `https://docs.gradle.org/current/userguide/centralizing_repositories.html`.
- Run #854 / `48765609740` on prior commit `82ce321907fb12a1dc1612c39fad1c1e09030a96` is running the new four-artifact mirror probe. Run #855 / `48765874893` on fix commit `3775b0bc68453666d788c4eb0a2941eba906c334` is in progress.
- The repository-mode fix is committed but not yet validated by a successful APK build. No APK artifact confirmed; no device changes.


## Addendum — #854 success, #855 regression, and correction

- #854 / run `48765609740`, job `149916421222`, source SHA `82ce321907fb12a1dc1612c39fad1c1e09030a96`: SUCCESS. Step 37 APK build, step 38 Android runtime engine-upgrade regression, step 39 APK SHA-256, step 40 SIWC payload, step 41 packaged retry handler, and step 42 artifact upload all passed. Step 43 direct release publication was skipped because this is a diagnostic build.
- The four representative Maven Central artifacts were available and validated on Aliyun Central and Google Cloud Storage Maven Central. AGP POM/JAR were valid on Aliyun Google Maven, Google Maven, and dl.google.com.
- Artifact `16516595300`, ZIP digest `sha256:9e4934499e114eff6444f50a65ad4377cc5c3c5d9ae706650bcc7d06fa22a98e`; APK SHA-256 `f92e0141dcb6cbeb62af3ac77fa946ce0f4f7294f2b54305d18a402328c5db18`. Independently extracted and checked. Runtime manifest and embedded runtime.json upgrade descriptors are identical (16 paths); both contain `usr/local/bin/xdg-open`; the packaged rootfs contains the expected symlink to `/opt/dsh/node_modules/open/xdg-open`. The retry handler is HTTP 200 HTML with meta refresh, JS same-tab navigation and a visible Continue link; no 303 or Location header.
- #855 / run `48765874893`, job `149917325334`, source SHA `3775b0bc68453666d788c4eb0a2941eba906c334`: FAILURE at step 37. Three attempts fail resolving Flutter engine coordinates `io.flutter:arm64_v8a_release` and `io.flutter:flutter_embedding_release`. Root cause: `RepositoriesMode.PREFER_SETTINGS` suppresses the project-level local Maven repository registered by Flutter's Gradle plugin. This is a regression caused by the mirror precedence fix; it is not the earlier Maven Central 429.
- Corrected in commit `22e0b90cfc137db988d07fb687debb3b60023108`: set `DSH_MAVEN_MIRRORS=1` to enable Aliyun in upstream project-level repositories, and remove the settings-level dependency repository mode override. This retains Flutter's local project repository while putting the validated Aliyun mirrors before Google/Maven Central in the upstream project repository list.
- Branch HEAD at this addendum: `22e0b90cfc137db988d07fb687debb3b60023108`. A new diagnostic build is still required; no APK exists from #855. The #854 APK is a verified candidate from the prior SHA, not a build of #855 or the current correction.
- No APK install, phone/account/network/region/timezone changes or live ChatGPT login were performed.


## Addendum — corrected run #857 reached APK packaging

- Run #857 / `48772834116`, job `149941103567`, workflow/source SHA `e7cc47f8c4c619074e302608fd9ded8aa89f9081`.
- Passed: patch and SIWC regression checks, localization, integrated source artifact upload, ARM64 runtime build, runtime upgrade contract (including `xdg-open`), Antigravity runtime exclusion, host DSH/AuthBridge smoke, NDK and signing setup, resilient Gradle configuration, AGP mirror probe, and Maven dependency mirror probe.
- APK build step 37 is active at latest poll; steps 38–42 (Android regression, SHA, SIWC payload, retry handler and artifact upload) are pending. No failures reported yet.
- Upstream source artifact ID `16516163598` (456,971,878 bytes) uploaded successfully.
- Branch HEAD advanced through documentation-only commits after run trigger; #857 remains pinned to SHA `e7cc47f8c4c619074e302608fd9ded8aa89f9081`.
- No APK from #857 is confirmed yet. #854 remains a separately verified candidate from the prior SHA; no device installation or account login occurred.


## Final result — corrected run #857 succeeded and produced ARM64 APK

- Run #857 / `48772834116`, job `149941103567`, source SHA `e7cc47f8c4c619074e302608fd9ded8aa89f9081`; overall job conclusion SUCCESS, completed 2026-12-11T11:49:14Z.
- Confirmed root cause of #855: `RepositoriesMode.PREFER_SETTINGS` suppressed Flutter Gradle plugin's project-level SDK Maven repository, so `io.flutter:arm64_v8a_release` and `io.flutter:flutter_embedding_release` were unresolved. Corrective commit `22e0b90cfc137db988d07fb687debb3b60023108` enabled upstream project-level Aliyun mirrors and removed the repository mode override. #857 logs explicitly show successful downloads from `https://storage.googleapis.com/download.flutter.io` and `BUILD SUCCESSFUL`.
- Runtime build and contract passed: 16 managed paths; `usr/local/bin/xdg-open` present. Host DSH/AuthBridge smoke passed. Android runtime engine-upgrade regression passed.
- Release APK built (229.3 MB), SHA-256 `0c052e646b0e52b8b9e6f0e9b874a2aa219d73405615955b3ac878a2b964381c`. SIWC source payload and retry handler verified inside APK with hashes recorded in the session ledger. APK artifact upload passed.
- Artifact ID `16518866818`, ZIP digest `sha256:c8e5d4c7db19098177f1eec661273a820b57eb6d745e409ae6b8fc97bd42ac0f`, direct artifact URL `https://github.com/webmany1985-a11y/qwen/actions/runs/48772834116/artifacts/16518866818`.
- Diagnostic-only build correctly skipped direct release publication. No device installation, ChatGPT sign-in or model request. Thus CI packaging is confirmed; live SIWC token exchange, account entitlement, model generation and streaming are still open.
