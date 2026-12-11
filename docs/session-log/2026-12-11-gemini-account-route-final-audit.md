# Gemini consumer account integration — corrected route audit

Date: 2026-12-11
Repository: webmany1985-a11y/qwen
Branch at audit start: dsh-go-russian-integration
HEAD at audit start: f31876c2235c045c2f0fcdf848aabe6187919768

## Decision

**No supported direct Gemini consumer-plan model-provider route for DSH is currently verified.** The previous DSH Antigravity ACP implementation must not be shipped as a normal DSH model backend. It can only be considered for a separate, human-driven interactive ACP surface in an eligible region; it cannot be used as the model backend for DSH's ordinary conversation loop.

This correction supersedes the earlier positive ACP terms audit wherever that audit was interpreted as approval to use Antigravity as DSH's model provider.

## New primary-source clarification

Google's current Antigravity FAQ permits wrapping the unmodified runtime with a third-party UI via ACP, but expressly prohibits repurposing the runtime as a raw model proxy for an external agent loop or inference backend:
- https://antigravity.google/docs/faq/
- https://antigravity.google/terms/
- ACP client documentation: https://antigravity.google/docs/ide/extensions/acp/

The Google Antigravity CLI collaborator response on issue #1493 (2026-11-12) distinguishes an interactive ACP v1 client, where a human directly drives the session, from using ACP as a backend worker inside a third-party agent/harness:
- https://github.com/google-antigravity/antigravity-cli/issues/1493

More importantly, Google's Antigravity forum response on 2026-12-09 explicitly draws the architecture line:
- Prohibited: exposing Antigravity through a gateway/model provider to drive an external agent loop (example: OMP model turns routed through Magpie).
- Permitted: delegate a complete task to the unmodified Antigravity agent as a tool/subagent and let Antigravity execute its own agentic workflow.
- Source: https://discuss.ai.google.dev/t/does-the-updated-antigravity-tos-permit-magpie-s-acp-based-integration-with-external-coding-agents/208315

## Why the current DSH ACP provider is not suitable

The inspected DSH implementation is not merely a thin interactive ACP chat surface:
- DSH owns the conversation UI and history.
- DSH sends its own conversation turns to ACP.
- The synthetic smoke-antigravity-acp-mcp-roundtrip.mjs explicitly verifies that prior cross-provider history (including an openai-siwc answer) is replayed into the Antigravity ACP prompt.
- DSH exposes its own tool catalog through MCP and uses ACP as the backend for DSH's model turn.

That is a model-provider/backend architecture. The fact that the Google executable itself is unmodified and OAuth stays inside it does not change the external-agent-loop boundary clarified by Google on 2026-12-09.

The previous audit's narrower statement that the code did not extract Google OAuth tokens or call a private inference endpoint remains factually true, but it is insufficient to establish that the overall DSH model-provider architecture is an allowed ACP use.

## Region and quota evidence

The user's existing phone-channel evidence is unchanged:
- Google's Antigravity eligibility/config path returned HTTP 403 PERMISSION_DENIED, detected location BY.
- Separate prompt attempts reached the Antigravity runtime and returned HTTP 429 Individual quota reached.
- These are distinct conditions; the 429 is not proof of a successful generation.
- The current official Antigravity country list does not include Belarus: https://antigravity.google/docs/faq/ (geographical availability section).
- No region, timezone, VPN, network, account or phone setting was changed in this audit.

Antigravity plans documentation describes baseline weekly quota for users outside Pro/Ultra and higher quotas for Pro/Ultra. That is Antigravity entitlement, not an independent Gemini Apps quota that DSH may call through another backend:
- https://antigravity.google/docs/plans/

## Google AI Ultra third-party pilot

Google's FAQ now describes a separate Google AI Ultra pilot for participating third-party apps, using their own official sign-in. It is not reuse of Antigravity OAuth. Google One footnote 3 limits the pilot to Google AI Ultra plan managers and says to use official sign-ins in eligible third-party apps only:
- https://one.google.com/about/google-ai-plans/
OpenCode's participant documentation says the pilot allowance is monthly, shared across Gemini models, and separate from limits in other Google apps; it also describes the applicable unpaid-services data terms:
- https://opencode.ai/docs/providers/

DSH is not an eligible participant in the published pilot. The pilot therefore is not a DSH integration route. Do not copy another partner's OAuth client, client secret, token, or implementation credentials; do not call partner-only endpoints or present an unapproved DSH client as a pilot participant.

## Release pipeline correction

At HEAD f31876c2235c045c2f0fcdf848aabe6187919768, .github/workflows/dsh-go-russian-apply.yml still integrated the Antigravity ACP Android provider by default in normal runtime/APK builds. That step also copied antigravity-oauth-adapter.mjs and token-store support files into the runtime tree. The workflow then asserted the Antigravity provider, CLI binary, and browser handoff were present in the packaged runtime/APK.

This contradicted the controlling Gemini AI Plus handoff and the new architecture clarification. The release workflow has now been corrected:
- Removed the default ACP provider integration step from the production packaging workflow.
- Removed the runtime and APK checks that required the Antigravity CLI/provider/browser handoff.
- Added a post-runtime guard that fails if the Antigravity ACP package, CLI binary, direct OAuth adapter/token-store scripts, or DSH Antigravity agent profile appears in the release rootfs.
- Kept synthetic ACP protocol tests in the separate validation workflow as historical/research tests only. They are not evidence of a shipped provider or live generation.

The workflow change is source-level only. A new CI run must pass before treating the release exclusion as verified.

## Plan-by-plan status

| Plan | Official account path found | DSH model-provider status |
|---|---|---|
| Google account Free | Antigravity interactive ACP can use the free baseline in eligible regions; not a direct Gemini Apps inference API | Not a DSH model backend. Current server-side BY eligibility denial blocks the observed account/location |
| Google AI Plus | Antigravity docs describe baseline weekly quota in eligible regions; quota belongs to Antigravity | Not a DSH model backend. No independent AI Plus plan inference route for DSH found |
| Google AI Pro | Higher Antigravity quota through the official runtime; Ultra-only third-party pilot does not include Pro | Not a DSH model backend. Interactive ACP surface only, subject to location |
| Google AI Ultra | Higher Antigravity quota; separate Ultra third-party pilot for named eligible partner apps | DSH is not an eligible pilot app; no direct Ultra pilot adapter for DSH |

## Next action

The Gemini phase has a documented technical/product blocker for the user's target: no DSH-approved direct consumer-plan model backend, plus the observed BY region denial on Antigravity. Do not restore the ACP model provider or direct-token proxy. Continue to the next provider in the approved order: Qwen Chat. Before implementing the previously researched Qwen WebView gateway, re-evaluate it against Qwen's own Usage Policy; the gateway automates the chat UI and reads generated model output, which may constitute prohibited model scraping. Do not ship that route unless a compliant, non-scraping design is established.
