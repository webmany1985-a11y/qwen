# DSH ChatGPT continuation — official APK Run 26 audit

Date: 2026-12-20 (UTC)
Purpose: continue the approved official-Android-client static audit and preserve the DSH runtime validation state. This entry is append-only; it does not replace prior findings.

## Scope and integrity

- DSH repository: `webmany1985-a11y/qwen`
- Working branch: `dsh-go-russian-integration`
- Baseline used for the branch comparison: `e4c60ff910b182e6c8fb4fa1f4c91190a52b4f54`
- Compare result: branch ahead 25, behind 0. Changed paths relative to that baseline were only `DSH-CHATGPT-ACTIVE-TASK.md`, `DSH-SESSION-LEDGER.md`, `docs/DSH-CHATGPT-CHECKPOINT-2026-12-20-CONTINUATION.md`, and `providers/chatgpt/PROGRESS.md`. No application/provider source path appeared in that comparison.
- The GitHub connector does not expose the exact current branch HEAD through its branch-search/compare result. Do not invent a SHA. The commit created for this checkpoint is the known resulting HEAD for this documentation update; verify the branch compare against it.
- No DSH provider source/runtime, APK package/signing, device, account, network, region, time, VPN or settings changes. No live OpenAI login, token exchange or generation request.

## DSH runtime workflow #1592 — terminal result

Repository: `webmany1985-a11y/qwen`
Workflow run: `50618756904`; job: `156191358187`
Source SHA: `f8eecd2eb3cf1c4f8e38d6c6aae171c7521cec18`
Result: job terminal SUCCESS.

Confirmed passing:
- All 124 ordered patches applied.
- Resource validation, Flutter stable/dependencies/fonts, Russian L10n, Gradle and Maven mirror setup.
- Android Kotlin compilation.
- ChatGPT DPoP keystore self-check/proof-builder unit tests.
- OAuth bridge/SIWC regression suites on Node 22 and Node 24, subscription API contract.
- Secret-prompt UI regression, unified provider diagnostics, anonymous bridge protocol/integration compile.
- Localization, same-session model switching, provider capability contract.
- ARM64 Android runtime build, upgrade-path contract, Antigravity exclusion, host DSH install and real-runtime auth bridge smoke.
- Dedicated gating regression: `retry after Host failure keeps the new attempt` PASS.

Artifact:
- ID `17363194801`, name `dsh-go-russian-upstream-integrated`
- Size 672,726,523 bytes
- SHA-256 `d8d5bb1f07e4abb49cb928a53e21f97679bb0844849c87f0529e0d46848eecf4`
- This is an integrated source/runtime artifact, NOT an APK. Release APK packaging, signing and publication steps 50–62 were skipped; no physical-device test occurred.

Full subscription UI diagnostic is not green: 35 passed / 7 failed. The seven failures are legacy/inactive route fixtures:
1. `rows signed in shows the account; signed out a 登录 capsule`
2. `official OpenAI local Android shows OpenAI under DeepSeek and starts SIWC in the shared sheet`
3. `official OpenAI previous official registration: 取消`
4. `official OpenAI previous official registration: 登录原账号`
5. `official OpenAI previous official registration: 使用其他账号`
6. `official OpenAI detail shows only its own catalog, with no pi-ai override controls`
7. `official OpenAI a disabled plan stays signed in and unconfirmed revocation refreshes to signed out`

The dedicated retry regression passed independently. The seven remaining UI failures are not evidence of a DPoP/runtime failure; the suite is diagnostic and configured continue-on-error. The runtime smoke listed only `openai-codex` and `anthropic` provider IDs, tested browser begin/open/cancel, fake-grant model listing and sign-out. It did not exercise the planned ChatGPT consumer adapter. The log line `[dsh-app auth] OpenAI channel initialization failed` appears before successful Codex/Anthropic smoke operations; no stack trace or failing assertion ties it to a freeze. Treat its cause as unknown, not as the root cause of the user's reported hang.

## Official Android APK evidence Run #26 — validated

Evidence repository: `webmany1985-a11y/telefon-kanal`
Workflow run: `50616690504`; job: `156185034841`
Evidence source commit: `fd6e6380745761dbbdf43f16e57fc6c47da47a0a`
Artifact: `17363289874`, 8,026,575 bytes
Artifact SHA-256: `64e96bcdae06efb5d537ad51a9913ae10d90044473ad7deba6a881a5da8b26a3`

Independent local verification:
- Downloaded ZIP SHA-256 matches the workflow artifact digest.
- `unzip -t` passed.
- Original APK SHA-256 expected=actual: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 11 DEX files confirmed.
- 52 requested classes: 39 JADX auto-mode exit 0; 13 auto-mode exit 3, each fallback-mode exit 0. All 52 produced source.
- Source index contains 65 entries (including fallback copies); all 65 SHA-256 values independently matched.
- DEX call graph exit 0: 306,823 nodes and 1,075,859 edges.
- Workflow redaction self-test PASS 6/6; 145 text files redacted.
- Independent local conservative scan across 139 text/log/Java/DOT files found zero JWT-shaped strings, bearer-token literals or quoted access/refresh/id-token assignments.
- This is a verified static source artifact; it does not prove a live account flow or working DSH adapter.

## New source findings from Run #26

1. The native onboarding repository dispatches `POST api/first_party_authorize/next` with a step/method envelope represented by `td8(rg8 stage, gg8 auth method)`; it obtains the DPoP signer/proof path before invoking the repository service. The exact request serializer/body mapping is not yet closed.
2. The response wrapper `tn8` contains a polymorphic `ug8` auth-step payload, two strings, and optional `eaz` challenge metadata. The complete `ug8` subtype registry and payload serializers remain unexported.
3. `eaz` recognizes `DEVICE_KEY` and validates its nested challenge metadata. `daz` fields are challengeId, challenge, purpose, issuedAt, expiresAt and signature. This is a signed/expiring challenge, not a reusable static key.
4. `gaz` is the client-side Device Key challenge handler and delegates to the existing P-256/DPoP signing component; `axk0` is an AuthStepData subtype carrying JWK/challenge-related data. No attempt was made to synthesize, spoof or bypass this flow.
5. The native default email/OTP path remains distinct from the Google social-token exchange path. The latter uses `POST /api/accounts/authorize/native` only after `rg8.SocialTokenExchange`; do not misclassify it as the default password/OTP route.
6. The conversation integrity generator `dgt` builds a four-field `kk11` parameter object, serializes and hashes it, then requests a Play Integrity token through the Android integrity provider and caches/revalidates the result. The exact JSON field names/semantics and server verification remain open.
7. Sentinel request setup is separate: the inspected `p8e` path attaches `X-Sentinel-Payload` on successful Sentinel data and an `oai-android-play-integrity-token-failed` marker on failure; `zxl` serializes the Sentinel payload header. Do not fabricate these proofs or assume the Android app's integrity identity can be reused by DSH.

## Follow-up evidence workflow prepared

Updated `webmany1985-a11y/telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` on `main` to target 42 missing auth-state/request/serializer classes, including `defpackage.jnb0`, `ug8`, `mg8`, the auth DTO serializer companions and the payload types referenced by the 17 exported AuthStepData subclasses.

- Workflow update commit: `d47ee7741e25aacbea8dc183a6bff07b5747c911`
- New workflow blob: `e82d33736962be2565739de6803d74d84bad863f`
- Re-read the file and verified the new target list is present.
- `fetch_commit_workflow_runs` returned no run for this commit. No Run #27 may be claimed as started or completed. The available GitHub connector exposes no workflow_dispatch action; manual dispatch through GitHub Actions or a dispatch-capable integration is currently required. This is a tooling/dispatch blocker, not a decompilation failure.

## Next steps

1. Trigger the prepared 42-class evidence workflow. After completion, verify APK base hash, DEX count, all source-index hashes, redaction and callgraph; inspect `jnb0`, `ug8`, `mg8`, serializers and payload classes.
2. Close the exact native auth request/response serializer envelope and challenge-state mapping without live login or attestation bypass.
3. Reconcile findings into the official ChatGPT gap matrix and provider progress.
4. Only after static protocol gaps are classified, implement mock-only tests for the separate ChatGPT consumer adapter against DSH's existing Host adapter/event contract. Do not wire Codex or SIWC as a substitute.
5. The user's reported hang remains unverified on a physical device. Existing CI validates the host runtime and ARM64 runtime build, not a packaged APK or the user's device. If a device log/screenshot becomes available, diagnose runtime/UI/network/auth separately; do not infer a root cause from the current CI diagnostic line.
