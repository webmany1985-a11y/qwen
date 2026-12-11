# DSH Antigravity ACP terms and implementation audit — 2026-12-10

## Scope and method

Read-only review of `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`, current reviewed branch head `d38a654f31fbda6c47529fbd39d2c3a0ce5b5c79`. Reviewed:
- `.github/workflows/antigravity-acp-validate.yml`
- `dsh-go-russian/scripts/apply-antigravity-acp.py`
- `dsh-go-russian/scripts/smoke-agy-acp.mjs`
- `dsh-go-russian/tests/smoke-antigravity-mcp-bridge.mjs`
- `dsh-go-russian/tests/test-antigravity-model-metadata-contract.py`
- pinned third-party adapter source `dannndouglas/dsh-antigravity-acp@bfd18e3` (version 0.3.7)
- official Google Antigravity CLI release 1.5.27 and current Google Antigravity FAQ, Terms and ACP documentation.

This is a source/code-path compliance review, not legal advice, not a Google authorization, and not a live account or regional-access test.

## Current implementation found

1. DSH installs a pinned DSH-side ACP adapter package (`dsh-antigravity-acp@0.3.7`, commit `bfd18e3`) and patches that adapter at build time. It does **not** patch the Google Antigravity CLI executable itself.
2. The runtime config launches the first-party Google binary at `/opt/dsh/antigravity-cli/antigravity` with arguments `acp`. The build recipe downloads the official `google-antigravity/antigravity-cli` release 1.5.27 for ARM64/x64 and validates the archive against the SHA-256 digest published by GitHub.
3. DSH communicates with the Google process using ACP v1 JSON-RPC over the child's stdin/stdout. The adapter calls ACP `initialize`, `authenticate` with the server-advertised `oauth-personal` method, `session/new`, `session/set_config_option`, and `session/prompt`. It selects only model IDs announced by the official ACP server.
4. The OAuth URL handoff is an authorization URL for `accounts.google.com`, validated by scheme/host and passed through a short-lived private file to Android's browser. The reviewed DSH-side code does not extract, copy, persist, or send Google OAuth access/refresh tokens to model endpoints.
5. The reviewed adapter source has no private Google inference endpoint or direct model HTTP call. Its HTTP download is for the official server package only (the DSH build patch instead installs the official CLI). The Google model/network requests are made by the first-party CLI process.
6. DSH tools are exposed to the official agent as a loopback HTTP MCP server supplied in the ACP `session/new` request. The MCP bridge binds to `127.0.0.1`, uses a fresh ephemeral 256-bit bearer token, validates requests, and forwards authorized calls into DSH's existing tool execution/permission path. This bearer token is local MCP transport auth, not a Google OAuth credential.
7. The DSH patch writes supported Antigravity custom-agent profiles with native tools disabled (`tools: []`), MCP inheritance enabled where needed, and command execution disabled. DSH tools are supplied as MCP; unexpected native tool calls are rejected/cancelled. This is a supported customization/MCP pattern, not a modification of the Google CLI binary.
8. DSH remains the UI/history owner and submits prompts through ACP; the Antigravity CLI remains the agent/runtime that performs model work. On the reviewed path there is no DSH-made raw Gemini HTTP inference proxy and no direct use of subscription credentials outside the Google runtime.

## Google policy comparison

Current official Antigravity FAQ and Terms section 6 prohibit using Antigravity entitlements/OAuth credentials directly inside third-party software outside the official runtime, modifying/bypassing the runtime, repurposing the harness as a raw model proxy for an external agent loop/inference backend, or pooling/reselling entitlements.

The same FAQ explicitly permits running the **unmodified** Antigravity harness through supported interfaces, including a third-party UI via ACP, calling the CLI as a tool/subagent, headless CLI use, and supported customization such as custom agents and MCP servers. Google's ACP guide explicitly documents an editor launching `agy acp` as a subprocess and speaking JSON-RPC over stdin/stdout; authentication, tools and settings remain those of Antigravity CLI.

The reviewed DSH design appears to follow this permitted architecture: the first-party CLI is the model/agent runtime, ACP is the interface, OAuth remains inside that runtime, and DSH tools are provided through MCP. The reviewed patches modify the DSH-side ACP client/adapter and DSH integration—not the Google runtime binary. This is a strong technical match to Google's documented allowed pattern, but it is not a binding legal determination or an assurance that Google will approve every deployment/use case.

## CI and verification evidence

GitHub Actions workflow `Antigravity ACP syntax validation`, run #78, run ID `48342104530`, commit `ce8c652b8a29c8fca624d5caa4ffb31e9bf730e9`, completed **successfully**. All job steps passed, including:
- applying the exact DSH ACP adapter injection to the pinned adapter source;
- verifying Google login cannot be skipped based on an unauthenticated model catalogue;
- Python/Node syntax and OAuth URL parser checks;
- exercising Android's private OAuth browser handoff shim;
- launching official Antigravity CLI 1.5.27 ACP and exercising the OAuth browser-launch path **without a Google account**;
- validating the patched DSH Flutter source and running Dart format/analyze checks.

The validation workflow explicitly did not perform a real Google account sign-in, a live model generation, or a regional eligibility test. It did not build an APK. Earlier failed ACP validation runs #76/#77 were followed by successful run #78, which verifies the corrected source snapshot. The current branch contains later commits; the ACP implementation script itself was not among the files changed between the validated commit and current head.

## Relationship to the known regional failure

This audit does not remove or bypass regional restrictions. Historical device logs included Google's `LOCATION_NOT_ELIGIBLE` / detected-location evidence; the more recent trace also contained a separate quota 429. These are service-side eligibility/quota outcomes, not evidence that DSH is extracting credentials or calling private model endpoints. A policy-compliant ACP client cannot make an ineligible account/region eligible.

## Findings and recommendation

**Preliminary result: no evidence found in the reviewed source that DSH uses the prohibited OAuth-token-as-API-proxy pattern. The implementation is structurally aligned with Google's explicitly permitted ACP + unmodified CLI + supported MCP/custom-agent approach.**

Keep the official CLI binary untouched; keep OAuth exclusively inside the CLI; do not extract credentials or call private Google model endpoints; do not convert ACP into a raw model proxy; do not pool accounts or entitlements.

The remaining verification gap is runtime/live behavior: the successful CI smoke used no account and did not generate a model response. The phone's previous inventory showed Antigravity CLI 1.5.27 and ACP adapter 0.3.7 in the R33 runtime, but the live regional denial still needs to be treated separately. No account, OAuth, region, network, phone settings or APK was changed during this audit.

## Primary sources

- Google Antigravity FAQ: https://antigravity.google/docs/faq/
- Google Antigravity Terms: https://antigravity.google/terms/
- Google ACP guide: https://antigravity.google/docs/cli/acp/
- Google ACP client/editor guide: https://antigravity.google/docs/ide/extensions/acp/
- Official CLI release 1.5.27: https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.27
- DSH ACP validation workflow #78: https://github.com/webmany1985-a11y/qwen/actions/runs/48342104530
- Reviewed DSH patch: https://github.com/webmany1985-a11y/qwen/blob/dsh-go-russian-integration/dsh-go-russian/scripts/apply-antigravity-acp.py
- Pinned DSH-side ACP adapter: https://github.com/dannndouglas/dsh-antigravity-acp/tree/bfd18e3


## Addendum — direct OAuth adapter experiment and Google AI Plus partner pilot (2026-12-10)

The later direct-token experiment must be distinguished from the earlier ACP-only review above. Current branch code adds `AntigravityOAuthAdapter`, reads `~/.gemini/antigravity-cli/antigravity-oauth-token`, registers provider `antigravity-oauth`, calls `loadCodeAssist` with `ideType: ANTIGRAVITY`, and sends `streamGenerateContent` requests to `daily-cloudcode-pa.googleapis.com`. It is therefore a direct Antigravity credential/model proxy, not a Google AI Plus API. The prior source review's ACP-only compliance conclusion does not apply to this added adapter.

Google's current Antigravity FAQ says Antigravity OAuth credentials/entitlements may not be used directly in third-party software outside the official runtime, and the harness may not be repurposed as a raw model proxy. Google's Gemini CLI FAQ independently says third-party software may not harvest/piggyback Gemini CLI OAuth to access Google backend services. These are explicit product terms/policy restrictions, not merely an undocumented API-stability concern.

Google's Dec 9 2026 AI Ultra pilot is the first-party documented consumer-subscription exception for third-party coding agents. It grants inference-only access to eligible listed apps, but explicitly excludes Google AI Plus and Pro during the pilot. DSH is not on the eligible list. This does not provide a route for the current AI Plus plan.

Conclusion: do not ship the direct Antigravity token adapter as an AI Plus feature. Keep the official unmodified CLI through ACP as a separate supported integration baseline, with its entitlement/geo restrictions intact. The direct token adapter remains a negative research experiment and should be removed/disabled before any release APK unless a Google-supported AI Plus integration is documented. This addendum is a technical/policy comparison, not legal advice.

Primary sources: https://antigravity.google/docs/faq/ ; https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/faq.md ; https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/tos-privacy.md ; https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/ .


## CORRECTION — ACP UI permission is not permission to use Antigravity as a DSH model backend (2026-12-11)

The 2026-12-09 Google support clarification on the Antigravity forum explicitly distinguishes a permitted whole-task Antigravity agent/subagent from a prohibited raw model gateway driving an external agent loop. The DSH implementation described above keeps DSH as UI/history owner, replays cross-provider history and uses ACP as the DSH model backend. It therefore must not be treated as an approved Gemini model-provider architecture.

The older conclusion that the source looked structurally like an ACP UI wrapper was too broad. It only established that the Google binary remained unmodified and Google OAuth credentials were not copied into a DSH HTTP inference proxy. It did not establish that DSH's outer model loop and cross-provider history replay were permitted. The new primary-source clarification supersedes that interpretation:
https://discuss.ai.google.dev/t/does-the-updated-antigravity-tos-permit-magpie-s-acp-based-integration-with-external-coding-agents/208315

A future standalone DSH ACP screen could only be evaluated as an interactive ACP v1 client where the human directly authors prompts and Antigravity owns its agent history/tools. It must not be exposed as an OpenAI-compatible model provider or receive DSH's external conversation history/system prompt/tool loop. The observed BY eligibility denial remains a separate live blocker. The production workflow has been changed so the Antigravity provider and token-adapter files are not packaged; see docs/session-log/2026-12-11-gemini-account-route-final-audit.md.
