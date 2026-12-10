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

1. `dsh-go-russian/tests/smoke-antigravity-mcp-bridge.mjs` now tests the actual trust contract of pinned ACP package `dsh-antigravity-acp@0.3.8` / commit `62be14f86eef3f3805fdb1dee86072eec6faf5fa`: a tool is trusted only when its explicit `_meta.mcp.server='dsh-bridge'` and exact tool name match. Bare `name`, bare `title`, another server, and an unknown tool name must be rejected. This aligns the smoke test with the implementation and avoids unsafe native-tool ownership fallback.
   - Commit: `07c33078b673dcb4614d22b98c7c2f37d6567ce6`
   - Current file SHA: `c25d0b9ca89c750c473ce83e1721dedc06cae4d0`

2. Added `dsh-go-russian/tests/smoke-antigravity-acp-mcp-roundtrip.mjs`. It instantiates the actual packaged `AntigravityAcpAdapter`, uses a synthetic ACP peer, creates the adapter's real loopback authenticated MCP server, runs MCP initialize/list/call, exercises ACP `session/request_permission`, returns a DSH tool result, and checks that the final model response contains that result. The request history also includes a previous `openai-siwc` assistant answer; the fake ACP peer asserts that this cross-provider DSH history is present in the Gemini prompt. The harness uses no provider credentials and no live account.
   - Initial file commit: `fcae7f57b3cee69b08aeaff7af972055b9cbfb91`
   - Import-path correction: `6c19a689c0f1f9d260cb0208d10df6446f34e6cc`
   - Embedded ACP server template escaping correction: `71eb61562eefc381c7198b82c1f72d070fb60080`
   - Current file SHA: `a4c7f83096f7eb24caab7e5698ea7ca4710aa4a4`

3. Wired the new smoke into `dsh-go-russian/scripts/apply-antigravity-acp.py`: copy it into the runtime test area, run it against the exact packaged `dist/index.js` after installing the pinned ACP package, and include the smoke file in runtime input hashing.
   - Commit: `d8b5d06fd5266d5e4b1d3af5ba359ee4f93d6c1f`
   - Current patcher SHA: `dcbacbe069a35dbd723e62b3e80464bd6557cb64`

4. Added workflow `node --check` for the new smoke script.
   - Commit: `31458860e2c86d170a5dd0ed30835cb414ce1826`

## Verification status

**Not yet executed.** The source and workflow changes are committed, but the new Node syntax check and runtime smoke have not yet been observed in a GitHub Actions run. A subsequent `[runtime-only]` commit will trigger the workflow; it must be inspected through completion, including the packaged runtime smoke output. Do not call this implementation passed until that run succeeds.

The test is deliberately not an APK request. It does not modify the phone, launch a browser, authenticate a Google account, bypass BY eligibility, or spend model quota. It only validates the adapter's synthetic ACP/MCP lifecycle and history projection.

## Next actions

1. Verify the triggered runtime-only CI. If the new test fails, fix the actual source/test mismatch and rerun runtime-only CI; do not make an APK.
2. After Gemini ACP/MCP round-trip is green, continue the provider implementation sequence using the established account-plan constraints. Qwen Chat stays blocked; do not substitute Qwen Code. Do not touch Codex. Continue ChatGPT SIWC and Claude only through their already-reviewed supported surfaces, and keep DeepSeek consumer Chat separate from prepaid Open Platform.
3. Keep the provider × plan matrix explicit: identity auth, inference entitlement, quota/reset, supported runtime, refresh/revoke, real generation, stream/cancel, quota attribution. Never mark login or model listing as successful inference.

