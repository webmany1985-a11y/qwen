# DSH APK completion procedure

This procedure is the mandatory continuation loop for the active ChatGPT Android APK task. It prevents ending a work turn at an intermediate CI state.

## Target
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Workflow: `.github/workflows/dsh-go-russian-apply.yml`
Current goal: produce and verify the ARM64 side-by-side APK containing the SIWC callback-to-app return change. Do not claim ChatGPT integration is fully working merely because the APK is built.

## Completion loop
1. Read the current branch HEAD and the newest workflow run. Record exact run ID, job ID, and checked-out SHA. Never treat a run for an older SHA as proof for a newer code change.
2. If the run is queued or in progress, poll its job steps and continue this same work session. Do not send a terminal status while a useful next check is available.
3. If a step fails, fetch the complete job log and identify the first failing step and exact error. Classify it as source transform, unit/regression test, runtime build, Android packaging, APK integrity/signature, packaged-source guard, artifact upload, or release publication.
4. Fix only the demonstrated cause. Preserve unrelated work. Add/adjust a regression guard for the exact failure. Run the narrow local/static check available, append the failed attempt and correction to the progress journal and session ledger, then trigger a new APK workflow on the corrected HEAD.
5. Do not repeatedly rerun an unchanged failing workflow. Do not treat successful earlier steps as overall success.
6. Only after all required steps succeed, fetch the artifact metadata. Download the artifact and independently verify:
   - ZIP integrity and GitHub artifact SHA-256 digest;
   - exactly the expected ARM64 APK and checksum file are present;
   - APK SHA-256 matches the embedded checksum;
   - APK signature is valid and package/application identity is the intended side-by-side package;
   - packaged SIWC JS contains the one-attempt flow and fixed `dshauth://return` callback behavior;
   - compiled AndroidManifest is decoded with Android SDK tooling (for example `aapt dump xmltree`), not searched as raw UTF-8 bytes, and confirms the `MainActivity` VIEW intent-filter with scheme `dshauth` and host `return`.
7. If the workflow uploads an artifact or creates a release, verify its exact artifact/release ID and SHA-256 before sharing the download link. Never infer a sandbox path or reuse an earlier APK.
8. Update `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md` append-only with UTC time, run/job/SHA, exact failure/correction, artifact ID/digest, APK checksum, tests and remaining live-device/provider checks.
9. End only in one of these states:
   - **APK verified and delivered** — all package gates pass and exact download is available;
   - **Blocked** — a concrete external/tooling blocker remains, with evidence and next action;
   - **In progress** — only when the current response must end for a hard execution limit; state the precise active step and resume from that run, without asking the user to say “continue”.

## Scope and safety
- Do not install APK or change phone/account/network/region/time/VPN settings without explicit user instruction.
- Do not contact OpenAI.
- Do not use Codex as a substitute for ChatGPT.
- Keep provider consent/entitlement, token exchange, live inference, streaming, cancellation and session verification separate from APK packaging. An APK can be verified while live ChatGPT use remains blocked or unverified.
- A browser consent screen with disabled Continue and no callback is not a token-loss event. The fixed app-return deep link can only act after a valid callback is received.
