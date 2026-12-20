# telefon-kanal Actions migration inventory

Date: 2026-12-20

Source repository: webmany1985-a11y/telefon-kanal
Source commit: 256d341dbaf43b16b1418a28fd60f9b38afd9a3e
Target repository: webmany1985-a11y/qwen
Target working branch: dsh-migrate-telefon-kanal-actions-v2

## Preserved source inventory

36 workflow YAML files and five helper scripts were copied byte-for-byte into docs/migrations/. Source blob SHAs are retained. The source repository remains unchanged.

## Runtime migration

A consolidated, manual-only workflow is added at .github/workflows/dsh-chatgpt-public-apk-audit.yml. It downloads the pinned public ChatGPT XAPK, verifies its SHA-256, package/version/versionCode and signing certificate on every split, publishes only the verified base APK as a same-run artifact, and runs identity/assets/targeted/full audit profiles in qwen.

No files from the private fajly mailbox, private APK dumps, device screenshots, logs or personal exports are copied to the public repository. Historical internal-vs-public comparison jobs are retained only as archived definitions; they cannot be run against private internal inputs in public qwen.

## Historical runs

GitHub does not support transferring historical Actions run IDs, logs, artifacts or billing records between repositories. Existing runs remain in telefon-kanal. Future migrated runs must execute in qwen.

## Activation and remaining work

The new workflow has a narrow push trigger for changes to its own workflow or the five helper scripts on dsh-go-russian-integration, plus workflow_dispatch. GitHub workflow_dispatch requires the workflow to be present on the default branch before it can be dispatched; the narrow push trigger allows an initial validation run when merged into the working branch. The working branch remains separate until review.

Before first full profile run, verify the pinned external XAPK is still downloadable and matches the expected SHA-256 and signing certificate. A mismatch must fail closed; do not silently accept a changed package.
