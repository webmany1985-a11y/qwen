# DSH continuation checkpoint — 2026-12-21 — APK audit workflow recovery

## Mission
Continue the owner-approved DSH ChatGPT consumer-provider implementation and the read-only official Android ChatGPT APK static audit. Preserve the separation between the consumer ChatGPT route and Codex/SIWC/Anonymous research. Do not claim real login, generation, streaming, quota or device validation without direct evidence.

## Repository state
- Repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- HEAD at checkpoint creation: `112c6fae51889e34da0b2a0d9c52c4b7f8be9209`
- Workflow repair commit: `41329624784e384b9f220997769c862f9ad4a0f1`
- Workflow repair blob: `2fd85fbd38b198bf9d4e9e6a7014e3e4cc75ec8d`
- Latest ledger-only commit: `112c6fae51889e34da0b2a0d9c52c4b7f8be9209`
- Append-only journal: `DSH-SESSION-LEDGER.md`; latest two entries record workflow recovery/run #14 and independent APK artifact validation. Read it before further edits.

## What was repaired
Before repair, branch HEAD was `b68ea8298aa240d08d4ec4acbd4a5c8e910132ff`. Workflow run #13 `50684170666` failed with zero jobs/check-runs. Direct read of the complete workflow showed 1,372 lines, eight duplicated `audit` job declarations and repeated orphan fragments appended after the valid workflow. The DEX command in the first body was complete; the actual structural corruption was the repeated trailing workflow fragments.

Restored the last clean 274-line workflow from commit `fadffcbf476e6edd93fc831338c0ef5de181c1e6`, preserving the migrated APK chunks and audit logic. Simplified the DEX inventory regex to:
`unzip -Z1 audit/public/base.apk | grep -E '^classes([0-9]+)?[.]dex' | sort -V > audit/public/dex-files.txt`

Read-back from GitHub confirmed:
- exactly 274 lines;
- exactly one `audit` job declaration;
- exactly one DEX inventory command;
- clean EOF at the final artifact-upload step.

## Run #14 — current execution
- Run ID: `50684452287`
- Run number: 14
- Source SHA: `41329624784e384b9f220997769c862f9ad4a0f1`
- Acquire job: `156397202097` — terminal SUCCESS.
- Audit job: `156397435410` — IN_PROGRESS at last poll; step 7, “Target auth, quota, model and transport classes”, was IN_PROGRESS. Steps 2–6 passed: checkout, download APK artifact, Java 17 setup, APK re-verification/self-tests/manifest extraction, and JADX 1.5.7 download/hash/version verification. Remaining: targeted decompilation, redaction, evidence artifact upload, terminal result.
- The full-Dex decompile step is conditional on profile=full and is not expected to run for the default targeted profile.
- A premature log download attempt for audit job returned Azure BlobNotFound HTTP 404 (request ID `197b1a66-f01e-006d-34cc-900395000000`). Do not repeat the same log request until the job reaches terminal state; use job status polling meanwhile.

## Verified APK evidence
- Source repository/commit: `webmany1985-a11y/telefon-kanal` at pinned commit `256d341dbaf43b16b1418a28fd60f9b38afd9a3e`.
- All six migrated source parts were reconstructed and their Git blob SHA-1 values individually matched the manifest in acquire job logs.
- Assembled APK expected and actual SHA-256: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- CI passed package `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`, certificate SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`, certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`, and exactly 11 DEX files.
- Input artifact ID: `17390095282`, name `dsh-chatgpt-public-apk-50684452287`, size 106,038,806 bytes, GitHub digest `sha256:1077c069bfb0479899178c13ca60e21343d308b426b5dcd20c1b26899ccf5ffe`.
- Downloaded ZIP: `/mnt/data/dsh-chatgpt-public-apk-50684452287.zip`; independent local SHA-256 equals GitHub digest; `unzip -t` passed.
- Extracted APK: `/mnt/data/dsh-apk-artifact-check/base.apk`; independent local SHA-256 matches expected; APK ZIP integrity passed; independent DEX count=11.
- These checks confirm the official base APK bytes, not a DSH repackaged APK and not a device install.

## DSH implementation state / unresolved protocol
Use `docs/DSH-CHATGPT-CHECKPOINT-2026-12-20-RUN29-AUTH-AUDIT.md`, `DSH-CHATGPT-ACTIVE-TASK.md`, `providers/chatgpt/PROGRESS.md` and `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md` for the established source findings and gaps.
- Patch series in the active build was at least 126 patches as of the latest project notes; do not assume further source patches were added by the APK workflow repair.
- Existing AndroidKeyStore P-256 DPoP/device-key proof bridge primitives are not a completed ChatGPT consumer provider.
- Missing native request/interceptor/client-registration details include `ey`, `osb0`, `n10`; DEVICE_KEY serializer companions `ywk0/zwk0` may still need separate inspection.
- No successful real consumer login/token exchange, Free entitlement attribution, model catalog, generation, streaming, cancellation, quota/reset, server challenge acceptance or physical-device/AndroidKeyStore behavior has been proven.
- Anonymous/guest route remains historical-only and excluded from active build. Do not use Codex as a substitute. Do not spoof package/signature identity.
- No live OpenAI requests, device installation, account/settings/network/region/time/VPN changes or APK repackaging were performed.

## Immediate next actions
1. Re-read branch HEAD and poll run `50684452287`, audit job `156397435410`.
2. When terminal, fetch audit job logs once; if the Azure log blob is still unavailable, record the exact failure and use artifacts/job step status as available evidence.
3. Fetch run artifacts; download the evidence artifact. Verify artifact ZIP digest, ZIP integrity, APK/base hash, all source-index SHA-256 entries, redaction self-test and redaction counts. Inspect targeted JADX auto/fallback summaries for all 21 target classes.
4. Record run #14 terminal result and artifact evidence in append-only `DSH-SESSION-LEDGER.md`; update this checkpoint if further continuation is needed.
5. Only after inspecting Run #14 outputs decide whether a non-overlapping target set is needed, then close request/interceptor/serializer gaps before implementing the actual provider.
6. Re-run relevant DSH workflow checks after any source change. Do not reuse old CI as proof for a new HEAD.

## First message for a new continuation
Continue DSH from this checkpoint. First verify branch HEAD and run #14 status. Inspect the completed audit job/artifact when available; do not repeat APK reconstruction or earlier source artifact downloads. Preserve append-only logging and all route-scope decisions. Do not claim the consumer provider works until a permitted real consumer-account test succeeds.
