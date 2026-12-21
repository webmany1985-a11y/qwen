# telefon-kanal Actions migration inventory

Date: 2026-12-20

Source repository: webmany1985-a11y/telefon-kanal (private)
Target repository: webmany1985-a11y/qwen (public)
Target working branch: dsh-go-russian-integration; workflow_dispatch definition also installed on default branch main

## Preserved source inventory

36 ChatGPT/OAuth/APK workflow definitions and five helper scripts were copied byte-for-byte into docs/migrations/. Source blob SHAs are retained. The source repository and its historical runs remain unchanged.

## Runtime migration

The consolidated workflow is .github/workflows/dsh-chatgpt-public-apk-audit.yml. It runs only in qwen and supports identity, assets, targeted and full profiles.

The GitHub-hosted runners returned HTTP 403 for APKPure and APKCombo pages. APKFab returned an HTML page rather than an XAPK. Those acquisition attempts are recorded in the workflow history and are not used.

A successful public APK acquisition already exists in telefon-kanal run 49888299556 (artifact 17041219962). The official ChatGPT 1.2026.342 package was independently verified in targeted analysis run 50673756148. Its assembled base APK SHA-256 is:
`99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

To avoid mirror blocks and avoid copying private mailbox content into qwen, the qwen workflow checks out only six pinned base-APK part files from the private source repository at commit 256d341dbaf43b16b1418a28fd60f9b38afd9a3e. It does not check out any other fajly files, split APKs, screenshots, device logs, exports or personal data. It assembles the base APK, verifies the pinned SHA-256, package, version/versionCode and signing certificate, then uploads only that verified base APK and metadata as a same-run artifact for analysis.

## Required one-time GitHub secret

Because telefon-kanal is private and qwen is public, GitHub's qwen GITHUB_TOKEN cannot read it. Create a fine-grained GitHub token restricted to repository webmany1985-a11y/telefon-kanal with **Contents: Read-only**, then add it to qwen as repository Actions secret:
`TELEFON_KANAL_READ_TOKEN`.

Do not paste the token into chat or commit it. The workflow uses it only for the sparse checkout of the six pinned APK part files.

## Historical runs and shutdown

GitHub does not support transferring historical Actions run IDs, logs, artifacts or billing records between repositories. Existing runs remain in telefon-kanal. The latest source audit run 50673756148 completed successfully; there are no queued or in-progress runs in telefon-kanal at the time of this migration checkpoint.

The old repository's workflows have not been disabled because the available GitHub connection does not expose a workflow-disable action. They remain intact as a rollback archive; no runs are queued or in progress. Do not delete the source repository or its workflows. Keep them available until the first qwen run passes, then disable the old workflows from GitHub settings/API.

## Activation

The manual-only workflow and five helper scripts are already merged into qwen's default branch main and the DSH working branch. Once the secret is configured, open Actions in qwen, select “DSH ChatGPT APK audit (migrated from telefon-kanal)”, choose the targeted profile for the first validation, and run it. The first successful run is the remaining verification gate before the old private workflows can be retired.

## 2026-12-22 — First migrated audit run: private-source checkout denied

The first automatic targeted run after migration, run `50679454446`, failed in the `acquire` job at step “Checkout only the pinned official APK base parts”. The preceding secret-presence check passed and the log masks a non-empty `TELEFON_KANAL_READ_TOKEN`; this does **not** prove the token has repository access. GitHub rejected all three fetch attempts for private repository `webmany1985-a11y/telefon-kanal` at pinned commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e` with HTTP 403 and message “Write access to repository not granted.” The audit job was skipped; no APK was assembled or artifact produced.

This is an authorization/configuration failure at private-source checkout, not a JADX or APK validation failure. The secret value was not read or exposed. Required operator action: replace/update qwen Actions secret `TELEFON_KANAL_READ_TOKEN` with a valid fine-grained token explicitly scoped to `webmany1985-a11y/telefon-kanal` and Contents: Read, and ensure the token is active/not expired. Then rerun the targeted profile. Do not broaden it to write access; do not copy private mailbox/device artifacts into qwen. The old private repo remains intact as rollback source.
