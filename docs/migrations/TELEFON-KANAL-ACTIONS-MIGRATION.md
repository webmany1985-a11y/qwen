# telefon-kanal Actions migration inventory

Date: 2026-12-20

Source repository: webmany1985-a11y/telefon-kanal
Source commit: 256d341dbaf43b16b1418a28fd60f9b38afd9a3e
Target repository: webmany1985-a11y/qwen
Target branch: dsh-migrate-telefon-kanal-actions

## Scope and safety

This directory preserves the 36 ChatGPT/OAuth/APK workflow definitions from the source repository and the five helper scripts in a non-executable archive. They are intentionally stored under docs/migrations, not .github/workflows, so adding this inventory cannot accidentally launch 36 jobs.

No unrelated files from telefon-kanal/fajly, device logs, screenshots, documents, personal exports, or private diagnostics were copied.

## Important: workflow runs versus workflow definitions

GitHub does not provide a supported operation to move historical Actions runs, their IDs, logs, artifacts, or billing records between repositories. Existing runs remain in telefon-kanal. Future runs must be started by workflow definitions in qwen.

## Runtime migration still required

The archived workflows are not yet runnable from qwen. Most depend on private source paths such as fajly/*base.part* and .github/scripts/*.py. Two DEX comparison workflows also refer to a fixed artifact run ID in the source repository. Copying these definitions unchanged into .github/workflows would cause failures and could accidentally expose private mailbox data.

Before activation, convert the audit input to a reproducible public APK acquisition step in qwen, validate the exact package/version/signature/hash, update cross-run artifact references to same-repository artifacts, and run a representative end-to-end audit. Then enable the migrated workflows in .github/workflows on dsh-go-russian-integration. Keep telefon-kanal intact as a read-only historical archive until qwen runs are verified.

## Inventory

36 workflow YAML files and five helper scripts were copied byte-for-byte. The archived paths are:
- docs/migrations/telefon-kanal-workflows/
- docs/migrations/telefon-kanal-scripts/

Source blob SHAs are preserved as Git blob SHAs, allowing exact content comparison.
