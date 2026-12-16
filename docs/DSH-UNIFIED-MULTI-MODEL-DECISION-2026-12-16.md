# DSH — canonical product concept and owner decisions

Date: 2026-12-16
Status: ACTIVE / OWNER-APPROVED
Repository: `webmany1985-a11y/qwen`
Working branch: `dsh-go-russian-integration`

This is the short canonical entry point for future DSH work. Read this file before relying on older provider plans or ChatGPT integration notes. The detailed product goal is `docs/DSH-UNIFIED-MULTI-MODEL-GOAL-2026-12-15.md`; this file records the latest owner correction and the complete concept in one place.

## 1. Product decision: replace the ChatGPT app

The selected direction is **fast substitution/replacement of the official ChatGPT Android application by DSH**, not shipping DSH as an additional independent app with its own separate app identity as the chosen product approach.

This 2026-12-16 owner clarification supersedes all earlier text that says DSH must retain a separate package/app identity as the target solution. Do not silently revert to that older approach.

The exact technical substitution mechanism must be recovered from the later finalized project discussion and verified against the current DSH Android source and official app research. Do not guess package-name, signing-key, installer, migration, update, or data-preservation details. This decision records the product direction, not unverified implementation facts. No device installation, uninstall, data deletion, or settings change without explicit owner approval.

## 2. One conversation, many AI providers

One DSH conversation is the persistent canonical conversation. The user can switch providers/models within that same chat, for example ChatGPT → Gemini → Claude → Qwen Chat → DeepSeek → back to ChatGPT, without creating a new conversation.

The conversation and complete original history belong to DSH, not to an individual provider session. Every assistant execution records provider, model, account/plan context, timestamps, status, usage/quota attribution, tool calls and errors. Provider-specific session state may be linked where useful, but must not own or replace the canonical DSH history.

## 3. Shared history and context handoff

Before sending a prompt to a selected provider, DSH constructs a provider-compatible view of the shared conversation. Preserve roles, ordering, attachments and metadata; map tool calls/results and multimodal payloads explicitly. Respect each model's context window and capabilities. If context must be summarized or truncated, retain the original history and disclose material omissions. Never pretend a provider received an attachment or tool result it could not access.

## 4. Shared DSH tools

All providers that support native tool/function calling, or a tested DSH orchestration equivalent, should be able to use the common DSH tool registry. DSH validates schemas and permissions, dispatches tools, returns structured results to the model, continues the model/tool loop, and audits actions. Preserve confirmation gates for consequential actions. Do not label a provider tool-capable until the round-trip is tested.

## 5. Proposed logical architecture

- Conversation Manager and canonical conversation store.
- Model Selector at conversation/message execution level.
- Account Manager for independent provider accounts and plan/entitlement status; support multiple accounts for the same provider where the corresponding integration routes permit it. This is a product requirement, not a claim that it is already implemented.
- Context Manager / provider context adapters.
- Provider-specific adapters for ChatGPT, Gemini, Qwen Chat, Claude and DeepSeek.
- Common Account Runtime Gateway contract after provider-specific routes have been researched.
- DSH Tool Gateway and shared tool registry.
- Unified streaming/event, cancellation, diagnostics and usage layers.

Keep provider-specific authentication, credentials, entitlements, catalogs, quotas and protocols inside their adapters. Do not force a universal OAuth/token format. Avoid silent fallback to another provider; show the actual provider/model and source of quota.

## 6. Useful extensions within the same product vision

- Compare responses from several models to one prompt.
- Ask one model to review or challenge another model's answer.
- Hand off a task/result from one provider to another while preserving provenance.
- Per-conversation default model and remember the last selected model.
- Per-execution usage/quota history and diagnostics.
- Clear capability display for files, images, audio, tools, context limits and cancellation.

These are product requirements/proposals; inspect existing implementation before building anything.

## 7. Mandatory first engineering action

Audit the existing DSH implementation before writing new code. Build an evidence-based inventory for:
- conversation storage and persistence;
- model selector and provider/model routing;
- provider adapters and account state;
- streaming, cancellation and retry;
- context serialization and attachments;
- tool registry, dispatch and tool-result round-trip;
- Android application identity/substitution mechanism;
- tests, build workflows and runtime evidence.

For each item mark: implemented and verified / implemented but incomplete / absent / unknown. Reuse working components. Do not assume the previous audits are exhaustive or current: recheck the branch HEAD and inspect the source.

## 8. Acceptance scenario

Open the substituted DSH/ChatGPT app experience; start a chat with ChatGPT; receive a real streamed answer; switch within the same conversation to a second provider and receive a context-aware answer; switch to a third provider and back; preserve complete history and attachments; invoke a DSH tool through each provider that claims tool support; cancel a response; restart and resume the conversation. Verify each provider's real account/plan, entitlement, model list, quota source, streaming, cancellation and error handling independently.

## 9. Priority, sequencing and precedence

The one-conversation/many-provider architecture is mandatory from the beginning. It does not cancel or reorder the owner-approved provider sequence from 2026-12-10: (1) provider/plan matrix, (2) ChatGPT, (3) Gemini, (4) Qwen Chat, (5) Claude, (6) DeepSeek, and (7) common Account Runtime Gateway after individual provider routes have been researched. Design compatibility with the shared conversation, model switching and context handoff during each provider stage; do not move full Gateway consolidation ahead of the individual route research.

This file and the latest owner decisions supersede contradictory older notes about product identity and the one-chat/multi-provider concept. Historical logs remain immutable evidence and must not be rewritten. Update stale active plans and roadmaps so they point here and no longer instruct work on an obsolete ChatGPT integration method.

Do not change the agreed product direction based on technical assumptions. If the chosen substitution mechanism encounters a concrete platform or technical blocker, document the exact blocker and alternatives; continue independent work on the shared conversation, model switching, context and tools.

## 10. Scope distinction

The multi-provider concept defines the product architecture: one DSH-owned conversation, complete history, per-message provider/model/account/execution provenance, model switching without a new chat, multiple accounts where routes permit, provider-specific adapters, context handoff, common DSH tools, streaming/cancellation, diagnostics and usage. The fast replacement/substitution of the official ChatGPT Android app is a separate product-delivery decision. It must not be mistaken for or used as a replacement for the architecture above.

## 11. Current state

This is a product decision and audit entry, not proof that the full concept is implemented. No source code or device state is changed by this document. Current repository/branch/HEAD must be rechecked at the start of each engineering session.