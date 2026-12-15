# ChatGPT Anonymous — current-build closeout and fallback handoff

Date: 2026-12-15 UTC
Repository: webmany1985-a11y/qwen
Branch: dsh-go-russian-integration

## Decision

**ChatGPT Anonymous is CLOSED FOR THE CURRENT DSH BUILD as not ready / technical blocker.** This is not a claim that every possible Anonymous route is impossible. No real generation has been confirmed. Reopen only on new evidence or an approved, observable transport path; do not loop through the same rejected routes.

## Local model-switch issue — corrected and CI-verified

The reported GPT-6/Auto model-switch regression was a DSH-local completion-budget mismatch: declared contextWindow 34,834 versus a 65,536 completion reservation. The implementation now sets 8,192 per-model completion defaults for Anonymous gpt-6/auto and route/model-scoped compaction headroom and summary target of 4,096 each, preserving explicit policy overrides and leaving unrelated providers unchanged.

Runtime-only workflow 49526587120 passed on code SHA 4e775f409a93917c3f05fedb2b2d7b1ad0ca6860, job 152479606121. It passed 83 Anonymous tests, Dart analysis, Kotlin source compilation, ARM64 runtime build and runtime upgrade/auth bridge checks. Compaction smoke markers verified GPT-6 and Auto switching, completion cap, unrelated provider isolation, 4,096 summary target and explicit policy precedence. This proves local regression coverage, not live inference.

## Live transport evidence

- Legacy Android /backend-anon/conversation: real phone attempts returned upstream HTTP 403 Unusual activity, including after init/build ID/cookies. No response frames or model answer.
- Direct chatgpt.com/backend-anon/f requirements: phone response previously showed persona chatgpt-noauth, force_login=true and required PoW/Turnstile/so flags. Guarded probe stopped before prepare/prompt.
- MWeb requirements: force_login/challenge gate; no-prompt updates returned HTTP 409. No challenge or prompt.
- Android-host candidate is the one remaining distinct Anonymous transport family. Its built-in DSH diagnostic button was found and tapped once in phone task dsh-android-host-preflight-full-ui-flow-20261215t1444z; result text was not surfaced by the task, and no server status/flags were captured. A subsequent shell attempt could not read the persisted DSH device ID because the installed package is not debuggable (run-as: package not debuggable). The diagnostic UI route does not persist its result into the export/log, and the page state was not restored by later tasks. Therefore **do not claim Android-host returned 403 or any specific requirement flags**; result remains inconclusive.
- The in-app preflight attempt did not send a prompt, challenge response, conversation prepare, or generation. No settings, account, VPN, region, timezone, or APK installation changes were made.

## Deferred ChatGPT-specific fallback

The plan's deferred Android-client-identity / Play Integrity candidate was reviewed. It is **BLOCKED for the current sideload DSH build**: adding a Play Integrity SDK alone cannot create official ChatGPT Android package recognition; DSH has no confirmed OpenAI server-side allowlist/enrollment or supported provisioning contract. Do not spoof the official package identity, rotate device IDs after refusals, or fabricate attestation. A future route requires genuine authorized enrollment and a confirmed OpenAI acceptance contract.

## Provider fallback sequence — revalidated

1. Gemini: consumer Gemini CLI/Code Assist OAuth was discontinued for individual tiers on 2026-06-18. The 2026-12-09 Google AI Ultra pilot is restricted to personal Ultra subscribers/family managers and seven named partner apps; AI Plus/Pro and DSH are excluded. Antigravity ACP is not an ordinary DSH model-provider backend. Result: consumer-plan route blocked for the target DSH integration.
2. Qwen Chat: Free product/catalog exist, but no documented consumer-account inference contract was found. Current Qwen Usage Policy and Terms prohibit model scraping/automated extraction; Qwen Code OAuth and Open Platform billing are separate products. Result: consumer route blocked; no WebView DOM/SSE scraper.
3. Claude: Anthropic's current legal/compliance docs prohibit third-party developers from offering Claude.ai login in their own applications or routing Free/Pro/Max/Ultra subscription credentials as their model backend. Console API keys/linked billing are separate developer billing. Result: consumer-plan DSH provider route blocked.
4. DeepSeek: consumer account route remains unconfirmed; official Open Platform API terms explicitly support downstream app integration, but this is a separate developer-billing product, not consumer Chat entitlement. Result: consumer route unresolved/blocked; Open Platform API remains a separate option only if the owner chooses developer billing.

## Next stage: Account Runtime Gateway

The approved roadmap's final stage is a common DSH Account Runtime Gateway with provider-specific adapters. Standardize sign-in/status, models/capabilities, prompt/streaming/cancel, session/history handoff, usage/quota, refresh/revoke, structured errors and diagnostics. Do not invent consumer entitlements; each adapter must use a supported, genuinely provisioned route and preserve provider-specific billing and limits. Begin with a design/source audit of the existing DSH custom-provider/runtime seams, then implement the smallest testable gateway slice.

## Evidence files

- providers/gemini/PROGRESS.md
- providers/qwen-chat/PROGRESS.md
- providers/claude/PROGRESS.md
- providers/deepseek/PROGRESS.md
- dsh-go-russian/chatgpt-anon/PROGRESS.md
- DSH-SESSION-LEDGER.md
