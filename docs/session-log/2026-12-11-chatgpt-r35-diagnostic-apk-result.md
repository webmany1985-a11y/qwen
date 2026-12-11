# ChatGPT SIWC R35 diagnostic APK — completed verification

UTC: 2026-12-11T08:20:00Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Built source SHA: `b2fc76f521323494ff1252e79e8dcf6139d5f616`
Documentation checkpoint parent: `f9faa0143173c914d22a1157c5bd3282bee8064c`

## Workflow

Workflow #844 / run `48737922472`, job `149822796011`: SUCCESS.
All primary steps completed, including all 113 patches, SIWC/OAuth tests on Node 22 and Node 24.22.1, provider diagnostics, localization, ARM64 Android runtime, Antigravity exclusion, real-runtime AuthBridge smoke, Android runtime engine-upgrade regression, ARM64 APK build, APK hash, SIWC payload guard, packaged retry-handler guard and artifact upload. Unrelated Qwen Account steps were skipped. Direct release publication was skipped intentionally.

Build log identifies DSH Go 1.4.1, build number `12111542`, side-by-side package `dsh_app.test`, ARM64 release. Persistent signing key was configured.

## Artifact and independent inspection

Artifact ID: `16499335919`
Artifact name: `dsh-go-1.4.1-russian-arm64-apk`
Artifact ZIP size: 228,063,723 bytes
Artifact ZIP SHA-256: `8e5672ebd713d181f7a546781cabab2abe93d71545d4560da4ce99c674a38fc7`

Downloaded artifact ZIP to the active runtime and extracted APK. APK size: 229,317,757 bytes.
APK SHA-256: `3dd0e923b01454dac8f7ec6baaf04d93167c5c0159e1722ed1ff74b47ad8b98b` (matches workflow output and included SHA256SUMS).

APK includes ARM64 native libraries only. OAuth asset:
`assets/flutter_assets/assets/engine/auth/siwc/oauth.mjs`
SHA-256 `b28bfad2ce5f1b0241787152950172fb189a674eba307d8ccc619e4aaaa3f77f`.

Bridge asset:
`assets/flutter_assets/assets/engine/auth/bridge.mjs`
SHA-256 `28abf328ff447cd6dcd1fb66b88112c89b7cbda13025ce07b4d57f1303ff588d`.

The packaged retry handler independently inspected from the extracted APK has SHA-256 `94699bb4943f42ab95720ecb6b18fd8e62507834f343f70cabd4ec73ecc5b64e`. It includes HTTP 200 HTML, meta refresh, `window.location.replace`, and visible Continue link. It does not include HTTP 303 or a Location header. Workflow SIWC payload guard passed for both OAuth and bridge assets.

APK v1 certificate was extracted. Subject/issuer: `C=NL, O=DSH Go, OU=Android, CN=DSH Go Release`. SHA-256 fingerprint: `9E:26:C3:C1:57:96:0F:E9:04:A0:36:63:61:4B:47:8A:F7:29:C4:19:CA:43:89:20:AE:1D:B8:62:79:BF:74:43`. Local `apksigner` unavailable; cryptographic signature verification not independently performed.

APK copied to `/mnt/data/DSH-1.4.1-R35-diagnostic-arm64.apk` and rehashed successfully.

## Remaining limits

This confirms the retry navigation fix and diagnostic markers are packaged. It does not prove a live token exchange or ChatGPT inference. The first HTTP 400 `invalid_grant` remains unclassified. Streaming, cancellation, sessions/history and quota attribution remain unverified.

No APK install, phone/account/settings change, login, or model request was performed.

## Next

Continue ChatGPT-only diagnosis. A fresh device attempt with the diagnostic build can validate callback retry and collect safe token-exchange metadata, but installation/device interaction requires the user's explicit consent. Continue independent source-side analysis meanwhile. Do not start another provider.


## Source-side invalid_grant diagnostic review — 2026-12-11

- Independently inspected the extracted APK's actual `oauth.mjs`, not only CI marker assertions. The packaged `reportTokenEndpointFailure()` records HTTP status, response shape, safe OAuth error code, a bounded reason category (`pkce`, `redirect_uri`, `client_id`, `code_reused`, `code_expired`, `authorization_code`, or `unclassified`), and a validated OpenAI/X request ID when present.
- The classifier reads the server's description only in memory to choose a category; it does not write the raw description to diagnostics. It does not record authorization code, PKCE verifier, token, or full body.
- For HTTP 5xx, the helper reports status with fallback shape `server_error`; if an error body cannot be parsed, category falls back to unknown/unclassified. Category matching is heuristic and only as good as the provider's returned text; an `unclassified` result is not a root cause.
- Existing effective-source differential audit documents the core request as materially aligned with the official OSS flow; code-preservation, duplicate callback, concurrent sign-in, PKCE scope, Node Fetch serialization and Node 24 parity have regression coverage. No source-side defect explaining the first 400 has been established.
- Next evidence needed is one controlled real-device exchange with this APK, correlating the safe diagnostic event and request ID locally. This requires explicit user approval to install/use the side-by-side APK; no such action has been taken.


## 2026-12-11 — R35 runtime manifest failure investigation

- User-provided diagnostic archive: `dsh-go-diagnostics-20261211-122204.zip` (generated 2026-12-11T09:22:04.310151Z); inspected `summary.json`, `providers.json`, and `engine.log`.
- Confirmed app version 1.4.1+12111542, bundled runtime r15, installed runtime r34, error `runtime_upgrade_blocked:manifest`; no reset was performed.
- Independently inspected the exact R35 APK and its compressed rootfs. Android patch 0111 adds `usr/local/bin/xdg-open` to `ENGINE_PATHS`, but runtime builder `runtime/lib/rtbuild.py` still omitted that path from its descriptor and archive. R35 `assets/runtime/manifest.json` and embedded `etc/dsh-app/runtime.json` both omit it. The Android validator compares path lists strictly, so its own bundled manifest is rejected before the existing runtime base compatibility check.
- Additional archive inspection: `/opt/dsh/node_modules/open/xdg-open` exists, but `/usr/local/bin/xdg-open` does not. Therefore the fix must both add the path to the runtime descriptor and create the intended relative symlink, not merely change the manifest list.
- Prepared focused patch 0114 to synchronize Python runtime ownership with Android and package `usr/local/bin/xdg-open -> ../../../opt/dsh/node_modules/open/xdg-open`. Added a CI contract test to compare Android and Python path lists, check every managed path exists in the rootfs, validate the xdg-open symlink target, and compare embedded/runtime manifest descriptors.
- Status: root cause confirmed from APK and source; patch prepared, awaiting CI verification. Device runtime and user data remain untouched.
