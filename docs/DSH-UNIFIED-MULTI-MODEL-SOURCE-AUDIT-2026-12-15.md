# DSH unified multi-model implementation — source architecture audit

Date: 2026-12-15
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Project patch workflow upstream pin: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Scope

Read-only source audit of the actual pinned DSH Go source and the repository's patch workflow, following owner approval of the unified multi-model goal. This is not a live-provider test and does not establish consumer-account entitlement or successful inference.

## Confirmed existing foundation

### Model switching inside one existing conversation — source-confirmed

- `app/lib/ui/chat/model_sheet.dart` presents a model catalog grouped by provider (`ProviderGroup`); the model key is the pair provider + model, not just a model name.
- `app/lib/ui/chat/chat_screen.dart` captures the currently open session when the model sheet opens. For an existing session, selection calls `chatProvider(sessionId).notifier.setModel(selection)`; it does not create another session.
- `app/lib/state/chat_state.dart` implements `ChatController.setModel` by calling `DshClient.setModelResult(sessionId, provider, model, reasoningEffort)`. The method updates the selected model for the same session and does not replace the transcript/items. It also guards against stale replies after host/mux changes and restores the previous model on a current selection failure.
- `packages/dsh_client/lib/src/session_api.dart` exposes `setModel(sessionId, provider, model, ...)` as a session-scoped RPC (`session/selectModel`).
- `packages/dsh_client/lib/src/models.dart` defines `ModelSelection(provider, model)`, provider-grouped `ModelCatalog`, routable providers, per-session `lastUsedModel/nextModel`, and message source metadata with provider/model.
- Existing regression coverage includes `app/test/chat/model_selection_scope_test.dart`, `model_invalidation_scope_test.dart`, `model_sheet_test.dart`, and `conversation_continuation_state_test.dart` (present in the pinned tree). These cover selection lifecycle, provider catalog grouping, and stale request handling. They do not yet constitute a live cross-provider round-trip test with real ChatGPT→Claude/Gemini inference.

**Conclusion:** DSH already has a substantial same-session model-switching foundation. We should extend and validate this path, not build a parallel chat UI or create a new chat for every provider.

### Shared conversation and context — partially confirmed

- The DSH session is the durable owner of transcript events and messages; the app's `ChatController` follows the same session and keeps its transcript projection while the selected provider changes.
- Message records preserve provider/model source metadata. The client model includes assistant tool-call parts and tool-role messages with call IDs.
- Attachments are staged/uploaded through the session API or sent inline for supported images; the DSH session retains attachment references.
- Source code confirms that model selection is session-scoped and does not clear transcript state. It does **not** by itself prove every provider can consume every previous attachment, multimodal part, reasoning block, or tool-call representation. Cross-provider context serialization, token budgeting, unsupported attachment behavior and replay compatibility still need explicit contract tests and provider-specific validation.

### DSH tools — partial foundation, not yet universal

- The main chat client understands tool-call parts, tool messages, approval/question events, streaming events and renders tool rows/cards (`packages/dsh_client/lib/src/models.dart`, `app/lib/ui/chat/tool_view.dart`, `app/lib/ui/chat/widgets/tool_row.dart`, `app/lib/state/chat_state.dart`).
- The pinned runtime includes DSH tool-related patches such as `runtime/patches/zzzzzzz-piai-developer-tools.diff`, `zzzzzzz-prompt-tool-order.diff`, `piai-tool-call-id.diff`, and tool schema patches. These are evidence of an existing model/tool integration seam.
- The provider/model catalog type currently exposes provider, model, description and reasoning efforts, but no normalized tool-call capability field. The model/tool path has provider- and mode-specific gates; it cannot be assumed that every model supports native tool calls.
- `packages/dsh_tavern` has its own tool loop and tool policy. It is a separate Tavern/story subsystem and must not be mistaken for proof that every ordinary DSH chat model can call every DSH application tool.
- Need trace the exact ordinary-chat runtime registry and model prompt injection path, then verify which DSH tool namespaces are exposed to ordinary chats, which are scoped to agents/subagents or specific surfaces, and which providers/models can actually invoke them. Tool invocation must be tested end-to-end, not inferred from UI rendering.

### Provider/account integration — incomplete and provider-specific

- `app/assets/engine/auth/bridge.mjs` currently declares built-in subscription login providers `openai-codex` (displayed as ChatGPT) and `anthropic` (Claude); SIWC is a separate route.
- The bridge declares the provider route after successful grant persistence; pi-ai owns token refresh. This is not evidence that Gemini, Qwen Chat or every consumer subscription has an equivalent built-in login or entitlement.
- Custom provider profiles and key storage exist (`app/lib/state/providers_state.dart`, `provider_backend.dart`), but API-key/developer-billing routes must remain distinguishable from consumer-account subscriptions.
- Existing provider documentation contains explicit unresolved/blocked findings for ChatGPT, Gemini, Qwen Chat, Claude and DeepSeek. Preserve those findings; do not silently relabel API keys, Codex or a web/anonymous probe as the consumer service requested.

## Implementation gap matrix

| Requirement | Source-level status | Remaining proof/work |
|---|---|---|
| One DSH Android chat UI | Existing | Verify the actual packaged DSH build and UX |
| Switch model/provider in same chat | Foundation confirmed | Add explicit cross-provider regression; live A→B→A provider inference |
| Preserve transcript across switch | Same session and state retention confirmed | Test context observed by second provider, including history window |
| Preserve attachments | Session upload/reference foundation exists | Cross-provider image/file compatibility and honest unsupported cases |
| Streaming and cancellation | Session stream/cancel APIs exist | Verify independently for each provider route |
| DSH tool display/event pipeline | Existing | Trace and test model→registry→tool→result→model in ordinary chat |
| DSH tools for every provider | Not established | Normalize tool capability; provider/model compatibility and dispatch tests |
| Provider/account access | Partial/provider-specific | Real account auth, entitlement, catalog, inference, quota per provider |
| Shared history after app restart | Session durability foundation exists | Android runtime/restart acceptance |
| Replace official ChatGPT user workflow | Product goal recorded | Full Android end-to-end acceptance; no evidence yet of a finished replacement |

## Stop-the-line result and next implementation steps

1. Keep the existing session-scoped model picker and transcript; do not replace them with a parallel implementation.
2. Trace the ordinary DSH chat runtime's actual tool registry, tool definitions injected into each model request, provider capability checks, and tool result replay. Keep the Tavern subsystem separate.
3. Define a provider-neutral capability contract that at minimum reports tool calling, streaming, cancellation, image/file input, reasoning, and context limits, with unknown distinct from unsupported.
4. Add cross-provider A→B→A tests on the same session, asserting stable session ID, transcript, attachment references, message source provider/model metadata, and tool-call/result history.
5. Add per-provider contract tests for context handoff and DSH tool round-trip; do not claim support where the route does not expose a compatible capability.
6. Only after the seam and tests are established, implement the smallest compatible source/patch changes and run the pinned patch workflow on the new exact HEAD.

## Verification limits

- Upstream source inspected at exact pin `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Repository workflow inspected: `.github/workflows/dsh-go-russian-apply.yml`; it checks out the same pinned upstream source and applies the repository's ordered patch series.
- No local Git working tree is exposed by the GitHub connector, so a local `git status`/working-tree diff cannot be claimed.
- This stage made no application source changes, no APK build/install, no device changes, no live provider calls, and no quota use.
- CI was not run for this read-only audit.


## Important qualification discovered during implementation review

The auth bridge's user-facing label `ChatGPT` is attached to route ID `openai-codex`. That label is not sufficient evidence that the route uses the ordinary ChatGPT consumer-app entitlement/quota. Per the owner's standing requirement, this route must not be accepted as the ChatGPT replacement until its actual account scope, available models, usage attribution and quota source are independently demonstrated to be the requested ChatGPT subscription—not a Codex-specific route or quota. SIWC remains a previously attempted, owner-rejected path and must not be retried absent materially changed conditions. This distinction is a release blocker, not a cosmetic naming issue.
