# ChatGPT Consumer host registration seam — static DSH source audit

Date: 2026-12-22  
Pinned DSH source: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Existing host wiring

- `app/assets/engine/auth/index.mjs` is the DSH `appAuth` Remote plugin entry.
- It declares `static inject = ['credentials', 'authorization']` and uses `ctx.inject(['llm'], async (owner) => ...)` to register provider-side auth integration against the live LLM owner.
- Existing SIWC is loaded separately from `./siwc/store.mjs`, `./siwc/oauth.mjs`, and `./siwc/provider.mjs`; `registerSiwcProvider({ llm: owner.llm, oauth, getAttachments })` owns its adapter registration and returns `dispose()` / `invalidate()`.
- `registerSiwcProvider` registers exactly `llm.registerAdapter(['openai-siwc'], new SiwcAdapter())`. Its invalidation aborts the catalog/account controllers and replaces the adapter route.
- Existing appAuth `PROVIDERS` map exposes `openai-codex` and `anthropic`; Codex is ChatGPT's separate pi-ai/Codex OAuth route. The existing SIWC route is `openai-siwc`. Neither is the new Consumer route.

## Consumer integration boundary

The new Consumer route must remain a distinct provider ID, `openai-chatgpt-consumer`, and must register through the same LLM owner seam, conceptually:

1. A host-specific `providers/chatgpt-consumer/provider.mjs` imports host `LlmAdapter` / `LlmError`, creates the Android-backed account-scoped Consumer store, and calls `createChatGptConsumerAdapter(...)`.
2. It registers the returned adapter with `llm.registerAdapter(['openai-chatgpt-consumer'], adapter)` and returns deterministic `dispose()` / `invalidate()` handling.
3. The `appAuth` plugin gains a separate Consumer login lifecycle (begin/poll/cancel/signOut/list status) and must not reuse SIWC's grant, scopes, endpoint, token model, or Codex pi-ai credential record.
4. Account selection must be explicit and account-scoped. Consumer store bridge writes/clears only the selected account's grant.
5. Model listing, model resolution and stream use the Consumer transport routes established by the Valdi asset audit. Unsupported DSH tools/content/options remain explicit errors until implemented.

## Critical separation from SIWC

The existing SIWC implementation is a separate opt-in plan-sharing flow:
- Provider ID: `openai-siwc`.
- Authorization endpoint: `https://auth.openai.com/api/accounts/authorize`.
- Token endpoint: `https://auth.openai.com/api/accounts/oauth/token`.
- Dynamic client registration and scope includes `chatgpt.tokens.use.direct` and `resource.invoke`.
- It calls the OpenAI Responses API at `https://api.openai.com/v1/responses`.

Do not copy this SIWC flow into Consumer. The Consumer public Android app uses a different OAuth client, `https://auth.openai.com/oauth/token`, an authorization-code PKCE exchange, and the separate provider ID `openai-chatgpt-consumer`. The consumer foundation's adapter-core is not yet host-registered.

No source implementation, live login, live HTTP request, account/device mutation, or APK packaging was performed for this audit.
