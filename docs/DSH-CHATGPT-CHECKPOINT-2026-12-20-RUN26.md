# DSH recovery checkpoint — 2026-12-20, after official APK Run #26

## Goal
Continue the owner-approved route: map the official Android ChatGPT consumer client from static source evidence, then implement a genuine ChatGPT consumer adapter in the normal DSH chat. Preserve the shared DSH Host tool registry and event contract. Do not relabel Codex/SIWC as ChatGPT. No live login, device mutation, package/signing changes, or attestation bypass has been performed.

## Repository state
- Repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Baseline comparison before this checkpoint: `e4c60ff910b182e6c8fb4fa1f4c91190a52b4f54` → branch ahead 25 / behind 0.
- Changed paths in that comparison were documentation only: active task, session ledger, 2026-12-20 checkpoint, provider progress. No application/provider source paths changed.
- This checkpoint is documentation-only. The commit SHA returned for this checkpoint is the exact branch HEAD at creation; verify branch compare against that SHA before future edits.
- Detailed audit: `docs/session-log/2026-12-20-chatgpt-run26-static-audit.md`.

## Latest DSH CI
- Run #1592: `50618756904`; job `156191358187`; source SHA `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`.
- Terminal SUCCESS. All 124 patches applied; Kotlin compile, DPoP tests, OAuth/API/runtime regressions, secret-prompt tests, diagnostics, localization/model-switch/capability tests, ARM64 runtime build, upgrade contract, host DSH install and real-runtime auth smoke passed.
- Dedicated retained-browser retry test PASS.
- Diagnostic subscription UI suite remains 35 passed / 7 failed (legacy/inactive provider/SIWC fixture failures). Do not call the whole UI suite green.
- Source/runtime artifact ID `17363194801`, SHA-256 `d8d5bb1f07e4abb49cb928a53e21f97679bb0844849c87f0529e0d46848eecf4`. Not an APK. APK packaging/signing/device steps skipped.
- Runtime smoke only covered `openai-codex` and `anthropic`, not the planned consumer adapter. A log line "OpenAI channel initialization failed" has no stack trace or failing assertion and is not established as the user's freeze cause.

## Latest official APK audit
- Evidence repo: `webmany1985-a11y/telefon-kanal`.
- Run #26: `50616690504`; job `156185034841`; source commit `fd6e6380745761dbbdf43f16e57fc6c47da47a0a`.
- Artifact ID `17363289874`, 8,026,575 bytes, SHA-256 `64e96bcdae06efb5d537ad51a9913ae10d90044473ad7deba6a881a5da8b26a3`.
- ZIP verified; original APK hash expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX.
- 52 classes emitted; 39 JADX auto exit 0, 13 auto exit 3 with fallback exit 0. 65 source-index entries all SHA-256 verified. Callgraph 306,823 nodes / 1,075,859 edges. Redaction self-test 6/6; 145 files redacted. Independent scan: 139 text files, zero JWT/Bearer/token-assignment pattern hits.
- Main findings: first-party auth next-step request uses a stage/method envelope; response wrapper contains polymorphic AuthStepData plus optional signed/expiring DEVICE_KEY challenge; Android Play Integrity token and Sentinel payload are separate request mechanisms. Serializer registry/body mapping remains open.

## Prepared next audit
- Evidence workflow update on `telefon-kanal/main`: commit `d47ee7741e25aacbea8dc183a6bff07b5747c911`; blob `e82d33736962be2565739de6803d74d84bad863f`.
- Target list: 42 classes covering missing request builder, polymorphic base, serializers and AuthStepData payload types.
- No workflow run appeared for the commit. The connector has no workflow_dispatch action. Run #27 has NOT started. This is the current blocker; manual GitHub Actions workflow dispatch or a dispatch-capable tool is needed.

## Immediate next action
Trigger the prepared workflow, then verify the artifact independently and inspect the 42 classes. Do not start a live login or build an adapter from guessed serializers. After that, update the provider gap matrix and create mock-only adapter tests. The user's reported hang is not yet verified on a physical device; do not claim a root cause from CI-only evidence.
