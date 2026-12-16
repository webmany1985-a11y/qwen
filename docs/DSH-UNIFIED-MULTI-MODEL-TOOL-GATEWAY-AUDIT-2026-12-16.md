# DSH unified multi-model implementation — Tool Gateway and active-route audit

Audit timestamp: 2026-12-15T21:40:38.562Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Audited repository HEAD: `dd5f6f61ca4a7d711af2602192324c504605c6ac`
Pinned upstream source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Controlling product goal

The controlling specification is `docs/DSH-UNIFIED-MULTI-MODEL-GOAL-2026-12-15.md`. DSH is the user's primary Android AI client in place of the official ChatGPT app in the user workflow, with one canonical conversation, same-chat provider switching, retained history/attachments/tool results, a common tool registry, and independent provider adapters. DSH remains its own app identity. This supersedes the older linear one-provider-at-a-time plan as product direction.

## STOP-THE-LINE baseline

- GitHub branch API read immediately before this audit returned HEAD `dd5f6f61ca4a7d711af2602192324c504605c6ac`.
- Parent commit: `05ddd8fd83e9aba1095c1b95a67a59ccd021e783` (`fix(dsh): rebase ChatGPT OAuth patch 0118 on post-0117 sources`).
- HEAD commit: `dd5f6f61ca4a7d711af2602192324c504605c6ac` (`chore(ci): remove temporary post-0117 debug dump [runtime-only]`).
- The GitHub connector is the remote source of truth. It does not expose a local worktree, so no local `git status` is claimed.
- No repository source, workflow, device, account, network, APK, or user data was changed in this audit.

## Existing conversation and switching foundation

The earlier source audit remains valid and is now extended by this review:

- `app/lib/ui/chat/model_sheet.dart` presents the provider-grouped model catalog.
- `app/lib/ui/chat/chat_screen.dart` selects against the already-open session.
- `app/lib/state/chat_state.dart` calls `DshClient.setModelResult(sessionId, provider, model, ...)`.
- `packages/dsh_client/lib/src/session_api.dart` maps this to `session/selectModel`.
- `packages/dsh_client/lib/src/models.dart` retains provider/model message metadata and parses `tool-call`, `tool/result`, and streamed tool-call events.
- The ordinary chat prompt path is `ChatController.send` → `_deliver` → `session/prompt`; model selection is a separate session-scoped operation and does not create a new conversation.
- Existing patch 0116 adds a synthetic A→B→C→A same-session regression. It checks the session-scoped selection method and transcript identity only. It does not prove that multiple real providers are authenticated, that inference succeeds, or that the next provider receives the prior conversation context.

## Tool Gateway: substantial existing host implementation confirmed

The pinned runtime lock `runtime/locks/dsh-0.2.2-rc.1/package-lock.json` pins the host packages at 0.2.2-rc.1, including:

- `@deepseek-ai/dsh-agent-loop`
- `@deepseek-ai/dsh-tools`
- `@deepseek-ai/dsh-system-prompt`
- `@deepseek-ai/dsh-llm`
- `@deepseek-ai/dsh-llm-pi-ai`
- `@deepseek-ai/dsh-llm-deepseek`
- separate DeepSeek account and API-key adapters
- first-party `dsh-tool-*` packages for bash, filesystem, web, terminal, jobs, schedules, subagents, approvals, and other tool surfaces.

Pinned-source documentation `docs/plugins/from-zero.md` is explicit: a plugin imports `defineTool` from `@deepseek-ai/dsh-tools`, registers a model-callable definition with `ctx.tools.register(...)`, declares input/output schemas and an executor, and then lets the model call the tool. This is not merely an App UI action or a tool-result card.

The corresponding runtime contract is a registry/dispatch pipeline: visible schemas are assembled into the model prompt, calls are validated and routed through policy/guard/execution/result stages, and structured results are returned to the agent loop. The system-prompt package owns model-facing tool-schema assembly. The generic Pi AI adapter documents that the selected model receives system content, history, and tools, and maps provider tool-call events back into the harness stream. This establishes a real shared tool foundation for routes using that adapter; it does not prove every model/provider has native tool-call support.

On the Android/client side, the session event model records tool-call and tool-result events and the chat UI renders them. This is a presentation and persistence path, not by itself proof that every provider can execute every tool.

### Tool Gateway conclusion

A second, parallel DSH tool registry should **not** be built. The existing `dsh-tools` + `dsh-system-prompt` + `dsh-agent-loop` pipeline is the correct base. The engineering task is to expose and validate its capabilities consistently across provider adapters, preserve policy/approval/audit semantics, and add real same-session cross-provider round-trip tests.

## Provider capability contract: patch 0117 is only the client half

Current patch `0117-provider-neutral-model-capabilities-contract.patch` adds a Dart `ModelCapabilities` DTO and parser for tool calling, streaming, cancellation, image/file input, reasoning, and context window. Missing or malformed values deliberately remain `unknown`. Its tests validate JSON parsing only.

No matching Host/runtime emitter was found in the pinned source during this audit. Therefore no real model catalog currently has evidence that it emits these declarations. Do not mark capabilities as supported by provider/model name or by the presence of old tool-call events. The next implementation seam is the Host-side model catalog / provider adapter, using only explicit source metadata and preserving `unknown` when the selected adapter cannot establish support.

## ChatGPT route review — patch 0118 is not the active replacement route

Patch `0118-chatgpt-subscription-oauth-route.patch` adds a distinct Pi AI `openai` OAuth flow using the `chatgpt.tokens.use.direct` scope, a DSH-owned installation UUID, and a loopback callback. This is a consumer subscription OAuth/plan-use route. It is not the DSH-owned Android-client backend route that was the subject of the earlier Android-host investigation, and it does not itself deliver the unified replacement workflow.

The owner-approved unified goal and the prior ChatGPT Android-client reassessment explicitly say not to restart SIWC as a new attempt absent materially changed conditions. Patch 0118 is therefore **deferred pending an explicit route-priority change or new eligibility evidence**; it is not treated as the implementation of the Android-client replacement goal. Patch 0119 contains additional tests for that same OAuth route and is not included in the ordered 118-patch workflow. Neither patch is evidence of a successful live account login or inference.

## Current CI failure — exact cause confirmed

- Workflow run: `49652941437`
- Exact head SHA: `dd5f6f61ca4a7d711af2602192324c504605c6ac`
- Job: `152930403724`
- Failed step: `Verify and apply all 118 patches in order`
- Exact log error: `error: patch fragment without header at .../0118-chatgpt-subscription-oauth-route.patch:32: @@ -33,8 +35,13 @@`
- Consequently the workflow stopped during patch application. Flutter tests, analyzer, Android Kotlin compile, runtime tests, and build steps did not run on this HEAD.
- The immediately preceding patch application runs `49652301424` and `49652260759` also failed at the same ordered-patch step. The dedicated log read for run `49652941437` establishes the exact failure above.
- Runtime-only trigger files `dsh-go-russian/tests/chatgpt-oauth-context-dump.trigger` and `chatgpt-oauth-context-dump-2.trigger` remain in the branch, as does `chatgpt-oauth-0118-runtime-only.trigger`. They are not deleted in this audit; their ownership and continued need should be resolved when the deferred 0118 route is archived from the active patch sequence.

## Implementation status matrix

| Area | Confirmed source state | Missing evidence / work |
|---|---|---|
| One DSH chat UI and durable session | Existing | Current packaged Android UX acceptance |
| Same-session model switching | Session-scoped source path; synthetic regression in 0116 | Real A→B→A inference and context observation |
| Transcript and source metadata | Existing session/message/event model | Explicit cross-provider serialization contract tests |
| Attachments | Session upload/reference foundation | Cross-provider image/file consumption and honest fallback tests |
| Tool registry and dispatch | Existing `dsh-tools` pipeline and first-party tool packages | Per-adapter tool round-trip; verify provider/model capability |
| Streaming/cancellation | Session APIs and event types exist | Provider-by-provider live and contract tests |
| Model capabilities | Client DTO/parser in 0117 | Host-side explicit capability emitter; tests against real catalog |
| ChatGPT account route | Historical SIWC and Anonymous paths not ready/blocked; 0118 deferred | No confirmed current consumer route meeting owner goal |
| Live replacement workflow | Not established | Full Android end-to-end acceptance |

## Next concrete work

1. Preserve patches 0118/0119 and their history, but move them out of the active ordered patch series (do not delete them) because they are a different, owner-deferred OAuth route and 0118 currently prevents every downstream CI test from running.
2. Restore the ordered workflow to the last known valid active patch baseline (0117), update README/workflow patch-count guards consistently, and trigger a runtime-only validation on the new exact HEAD. This must run the 0116 same-session test and 0117 capability parser test.
3. Continue the Host-side capability audit: trace the exact 0.2.2-rc.1 catalog/adapter model metadata, identify explicit tool/stream/cancel/image/reasoning flags, and add an emitter only where metadata is authoritative.
4. Add contract tests for model→tool registry→execution→tool result→model continuation, and same-session A→B→A context/attachment/tool-history continuity. Use mocks/synthetic routes for deterministic tests; do not claim live provider support from those.
5. Keep Android-host and live-provider work separate from source tests. No APK installation or device/account setting change without explicit consent.

## External package documentation checked

The public package documentation for `@deepseek-ai/dsh-tools`, `@deepseek-ai/dsh-system-prompt`, and `@deepseek-ai/dsh-llm-pi-ai` describes the registry, schema assembly, and adapter contract. The exact runtime package versions in the pinned DSH lock are 0.2.2-rc.1. Public documentation is supporting context; the pinned source and lockfile remain the authority for this project audit.


## Superseding patch inventory check — 2026-12-16

The patch-0118/0119 statements above describe an earlier branch state and are historical only. A fresh recursive tree check at current branch HEAD a134a98cbe6e6dd2d8e001d269b568b5286000b3 confirms:

- The active patch directory contains 0118-openai-codex-label-regression-tests.patch.
- No 0118-chatgpt-subscription-oauth-route.patch or 0119 patch exists in the current branch tree.
- The current 0118 patch changes the provider label from “ChatGPT” to “Codex” for llm-pi-ai/openai-codex and adds corresponding regression coverage. It explicitly treats this as Codex, not ChatGPT.
- providers/chatgpt/ contains only the execution-plan, README and progress documentation. providers/chatgpt-anon/ still contains the historical anonymous adapter, but that route is excluded by the current owner-approved ChatGPT decision.

Therefore, do not follow the older recommendation in this audit to move patch 0118/0119 out of the active series: that recommendation refers to files no longer present under those names. The current active ChatGPT task remains official Android auth/session/network research followed by an independent consumer-account adapter; no such adapter is present yet.
