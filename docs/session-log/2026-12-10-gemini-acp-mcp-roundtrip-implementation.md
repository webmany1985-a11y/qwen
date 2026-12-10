# DSH implementation log — Gemini ACP ↔ DSH MCP round-trip

Date: 2026-12-10
Branch: `dsh-go-russian-integration`
Scope: source/test implementation only; no APK build/install, no phone interaction, no live OAuth, no quota use.

## Scope correction carried into implementation

The Qwen target is ordinary **Qwen Chat Free**, not Qwen Code. The Qwen Code 0.29.8 / `qwen serve` audit is retained as a historical comparison of a different product and is explicitly out of implementation scope. Qwen Chat remains blocked pending an official permitted Free-account third-party interface. No Qwen Code adapter is being built.

Commits:
- `9afb293b29f6069692c616885ec34d3f40342f6f` — added authoritative Qwen Chat vs Qwen Code correction to the research document.
- `55e0ef7d8fe7fa83c14f4d4126144f14214dd2c8` — corrected the provider-direction recovery journal.
- `1f4097ff2d08cb2f3fe9a246df14ecc5f1321c9d` — corrected the master project context.

## Gemini implementation increment

The existing official Antigravity ACP integration already has a DSH-owned MCP bridge and provider-history projection. The R34 phone logs did not contain `tools/list` or `tools/call`, so the full DSH → ACP → MCP → DSH tool round-trip had not yet been demonstrated on the phone. The existing CI smoke only exercised the local MCP HTTP bridge in isolation, not the complete ACP adapter/session/tool-result cycle.

Changes made:

1. `dsh-go-russian/tests/smoke-antigravity-mcp-bridge.mjs` now verifies the pinned ACP package's actual ownership contract. Its deliberate fallback accepts an exact DSH-generated hashed MCP name/title when optional ACP `_meta` is omitted; explicit metadata is accepted only for server `dsh-bridge` and an exact catalogued tool. Unrelated native tool names, wrong server metadata, and unknown tool names are rejected. The first attempted change incorrectly rejected the exact-name/title fallback and CI caught the mismatch; the test was corrected to preserve the existing intended contract.
   - Initial incorrect test commit: `07c33078b673dcb4614d22b98c7c2f37d6567ce6`
   - Corrected test commit: `222fec6bb5b69891ea9609cfafec0fa365b7061f`
   - Current file SHA after correction: `1b7eefebb8a61e37ac0dbce52c5ccf0afbb1a125`

2. Added `dsh-go-russian/tests/smoke-antigravity-acp-mcp-roundtrip.mjs`. It instantiates the actual packaged `AntigravityAcpAdapter`, uses a synthetic ACP peer, creates the adapter's real loopback authenticated MCP server, runs MCP initialize/list/call, exercises ACP `session/request_permission`, returns a DSH tool result, and checks that the final model response contains that result. The request history also includes a previous `openai-siwc` assistant answer; the fake ACP peer asserts that this cross-provider DSH history is present in the Gemini prompt. The harness uses no provider credentials and no live account.
   - Initial file commit: `fcae7f57b3cee69b08aeaff7af972055b9cbfb91`
   - Import-path correction: `6c19a689c0f1f9d260cb0208d10df6446f34e6cc`
   - Embedded ACP server template escaping correction: `71eb61562eefc381c7198b82c1f72d070fb60080`
   - Temporary-file child launch fix: `bd1016bdb9eb72f36ed8e156f453bd2aa432a38a`
   - Final regex assertion fix: `63971c34d2776bfd34ccddaeb1387bc9bc101240`
   - Current file SHA: `af4c38992f9d2ec4d9d8f3380beba750001399fc`

3. Wired the new smoke into `dsh-go-russian/scripts/apply-antigravity-acp.py`: copy it into the runtime test area, run it against the exact packaged `dist/index.js` after installing the pinned ACP package, and include the smoke file in runtime input hashing.
   - Commit: `d8b5d06fd5266d5e4b1d3af5ba359ee4f93d6c1f`
   - Current patcher SHA: `dcbacbe069a35dbd723e62b3e80464bd6557cb64`

4. Added workflow `node --check` for the new smoke script.
   - Commit: `31458860e2c86d170a5dd0ed30835cb414ce1826`

## Verification status

**ACP validation green; packaged ARM64 runtime validation pending.**
- ACP validation #119 / `48613138721` failed because the first smoke assertion incorrectly rejected the adapter's intentional exact hashed-name/title fallback.
- ACP validation #120 / `48613605935` passed the MCP bridge smoke after that correction. The full ACP/MCP round-trip then started but the synthetic ACP child disconnected while launched with Node `-e`; the harness was changed to launch a private temporary script file.
- ACP validation #121 / `48613804096` passed the standalone MCP bridge and reached the complete adapter session. The actual result text was `MCP_TOOL_RESULT=DSH_TOOL_RESULT: report.txt contents`, proving the synthetic DSH tool call/result and cross-provider history path. It failed only because the final test regex was over-escaped, not because the round-trip failed. The regex is corrected in commit `63971c34d2776bfd34ccddaeb1387bc9bc101240`.
- ACP validation #122 / run `48613942008` completed **SUCCESS** on commit `63971c34d2776bfd34ccddaeb1387bc9bc101240`. The log contains `ANTIGRAVITY_DSH_MCP_BRIDGE_OK transport=http auth=loopback tool_roundtrip=true` and `ANTIGRAVITY_ACP_DSH_MCP_ROUNDTRIP_OK tool_roundtrip=true cross_provider_history=true`. The remaining Flutter source validation and Dart analysis also passed. Run URL: https://github.com/webmany1985-a11y/qwen/actions/runs/48613942008.

The test is deliberately not an APK request. It does not modify the phone, launch a browser, authenticate a Google account, bypass BY eligibility, or spend model quota. It only validates the adapter's synthetic ACP/MCP lifecycle and history projection.

## Packaged runtime gate

- Added an explicit mandatory-gate comment to the ACP patcher; commit `2871feae7c2bbd8b24a893c79b79b7612613307d`.
- Triggered DSH runtime-only workflow #762 / run `48614688926` on that commit. It is queued at the time of this update. The commit marker is `[runtime-only]`, so APK packaging/publication is skipped. This run must prove that the exact ARM64 runtime build includes and executes the new round-trip smoke.
- The same commit also queued ACP validation #123 / run `48614688918` and pinned package inspection #127 / run `48614689026`.

## Runtime packaging failure and test-harness correction

- DSH runtime-only workflow #762 / run `48614688926` failed at `Build arm64 Android runtime`, after all earlier patch, localization, provider diagnostics, and source integration steps passed. APK, signing, upload and release steps were all skipped as required.
- Exact failure from the build log: the copied smoke script imported `@deepseek-ai/cordis`, but that optional dev/peer package is not installed in the packaged DSH runtime. This is a test-harness dependency error, not an Antigravity provider runtime failure.
- Corrected the harness to implement the small `SubprocessRuntime` contract with Node built-ins (`child_process.spawn`) and removed imports of `@deepseek-ai/cordis`, `@deepseek-ai/dsh-subprocess-local`, and the DSH message helper package. It now uses plain DSH message records for the follow-up tool result. Commits: `3fc2ef9f873dd4980d658f340a5af886f5ee42b2`, `ee934428d2a40baeda64a2d68e78fd64b3303696`, and runtime-only trigger `8c36ce5e6b8b6f0fc3b696bab946c6536e77a4c4`.
- Current smoke file SHA: `de9bf8d5672c7cf00a79457767f71cc98527960e`.
- ACP validation #126 / run `48615643164` completed SUCCESS after removing optional peers. Its log contains `ANTIGRAVITY_DSH_MCP_BRIDGE_OK transport=http auth=loopback tool_roundtrip=true` and `ANTIGRAVITY_ACP_DSH_MCP_ROUNDTRIP_OK tool_roundtrip=true cross_provider_history=true`. The test now runs without `@deepseek-ai/cordis` or `@deepseek-ai/dsh-subprocess-local`. Runtime-only #765 / run `48615643193` is still building the packaged ARM64 runtime; package inspections #128–#130 are also running. The packaged smoke must still pass before the increment is complete.

## Packaged ARM64 runtime gate — PASS

DSH runtime-only workflow #765 / run `48615643193` completed **SUCCESS** on commit `8c36ce5e6b8b6f0fc3b696bab946c6536e77a4c4`.

Successful steps:
- all 113 source patches and SIWC guard;
- ARB/XML validation, Flutter localization, provider diagnostics, OAuth/SIWC regressions on Node 22 and Node 24.22.1;
- official Antigravity ACP integration;
- **Build arm64 Android runtime** (includes the new self-contained ACP→MCP→DSH round-trip smoke);
- verify Antigravity ACP provider in Android runtime;
- Android browser shim smoke without launching a browser;
- official Antigravity CLI ACP initialize smoke;
- host-architecture DSH install and auth-bridge smoke against real DSH runtime.

All APK-related steps were **SKIPPED**: NDK install, signing, APK build, runtime-upgrade APK tests, APK SHA verification, upload and release publication. No APK was produced or installed. No phone state, region, timezone, VPN, network, or account was changed. No live Google login or model quota was used.

Run URL: https://github.com/webmany1985-a11y/qwen/actions/runs/48615643193

**Result boundary:** synthetic ACP/MCP round-trip and ARM64 packaging are now verified. Live Google generation, 429 quota recovery, BY FetchConfig 403 eligibility, and quota attribution remain unresolved and must not be marked green.

## Next actions

1. Verify the triggered runtime-only CI. If the new test fails, fix the actual source/test mismatch and rerun runtime-only CI; do not make an APK.
2. After Gemini ACP/MCP round-trip is green, continue the provider implementation sequence using the established account-plan constraints. Qwen Chat stays blocked; do not substitute Qwen Code. Do not touch Codex. Continue ChatGPT SIWC and Claude only through their already-reviewed supported surfaces, and keep DeepSeek consumer Chat separate from prepaid Open Platform.
3. Keep the provider × plan matrix explicit: identity auth, inference entitlement, quota/reset, supported runtime, refresh/revoke, real generation, stream/cancel, quota attribution. Never mark login or model listing as successful inference.

