# DSH account-plan integration research — 2026-12-10

Status: research baseline; no provider code changed by this document.

## User requirements

- Support Gemini, Qwen, Claude, ChatGPT, and DeepSeek where technically possible.
- Prefer the user's own account authorization and the quota/entitlement of that account's plan, including Free tiers where a provider actually exposes one.
- Do not require provider developer API keys, separate API billing, or Cloud billing as a substitute for account-plan usage.
- Build a DSH-owned, provider-neutral interface so the Android app does not depend on one provider's OAuth or runtime.
- Keep provider-specific credentials isolated. Never log token values or copy one provider's credentials into another provider's client.
- A successful account login is not acceptance: verify model entitlement and complete a real prompt/streaming round-trip.
- No APK installation or phone setting changes without separate user approval.

### Important terminology

"API key / developer API billing" and "HTTP inference endpoint" are not the same thing. Several official account-plan integrations still send requests to a provider endpoint, but authenticate with a user-authorized OAuth/account credential and charge the user's plan quota rather than a developer API key. OpenAI Sign in with ChatGPT is an explicit example: it uses the public Responses API endpoint with a plan-authorized OAuth token, not an API key. If the requirement means literally no inference endpoint of any kind, then only an unmodified official CLI/agent runtime can be considered; a model cannot generate a response from identity authentication alone.

## Scope correction — Qwen means Qwen Chat, not Qwen Code

**Authoritative product target:** ordinary Qwen Chat and its Free consumer account. Qwen Code is a separate coding product and its Plus/Pro subscription route is not an acceptable substitute. The Qwen Code 0.29.8 / `qwen serve` research below is preserved only as a historical comparison of a different product; it is **out of scope for implementation**. Do not build, package, or prototype a Qwen Code ACP/Serve adapter for this task.

The current project context's Qwen Chat decision remains authoritative: no documented, permitted free third-party model-provider OAuth/API was established for Qwen Chat, and automated interaction with the consumer chat is prohibited by the reviewed terms. Therefore Qwen Chat remains **blocked** until Qwen publishes an official, permitted integration surface. Do not use private endpoints, browser cookies, web-session scraping, browser automation, WebView, Qwen Code subscription OAuth, or Qwen developer API billing as substitutes. Free Qwen Chat availability in its own first-party UI does not establish third-party inference entitlement.

## Existing DSH implementation baseline

Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`  
Audited branch HEAD: `b444954b51824730385dc504f36df2da9a2c4c04`  
Pinned DSH Go upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

Existing foundations found:

1. The upstream DSH Go source already contains `openai-siwc`:
   - `app/assets/engine/auth/siwc/oauth.mjs`
   - `app/assets/engine/auth/siwc/provider.mjs`
   - `app/tool/engine_auth/siwc-oauth.test.mjs`
   - The implementation requests `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`, uses PKCE and a stable `ext_agent_host_id`, performs the OAuth code exchange, verifies identity and the granted plan scope, refreshes/revokes tokens, and streams Responses API events.
   - This is the account-plan sharing flow, not an API-key flow. It is close to the current OpenAI open-source SIWC specification and should be audited against that spec rather than rewritten from scratch.
2. DSH also has a separate `openai-codex` subscription provider path and a terminal launcher for Codex CLI. Keep this distinct from `openai-siwc`; do not assume the two use identical OAuth or billing.
3. A terminal launcher for unmodified Claude Code already exists in patch `0080-add-codex-claude-code-launcher.patch`. It installs/runs `@anthropic-ai/claude-code` and lets the user complete the CLI's own login. It is not yet a normal DSH chat model adapter.
4. Gemini is already connected through the official Antigravity CLI + ACP runtime. The production runtime no longer packages the experimental direct Antigravity token proxy. The existing route must remain clearly labelled Antigravity, not a generic Google API.
5. DeepSeek Harness already has a first-party account-auth model route (`llm-deepseek-account`) and account service. It sends an account credential as `x-dsh-auth-token`; it is not the same as the DeepSeek API-key route.
6. Existing phone diagnostics did not prove successful ChatGPT SIWC inference or Claude subscription inference. ChatGPT SIWC had callback and token-exchange failures, including region/network/timeouts; Claude browser/auth attempts failed. DeepSeek account/profile calls returned HTTP 403 while the public model catalog still listed two models. No successful DeepSeek generation was established by that catalog result.
7. Runtime-only workflow #751 (run `48575413702`) passed all runtime smoke tests. Diagnostic APK workflow #752 (run `48577268658`, commit `bb569bc40beee85db9452316ff01cd89fc115f17`) completed successfully and uploaded an ARM64 APK artifact; it was not installed on the user's phone and is not proof of account-plan inference.

## Provider-by-provider findings

### Gemini / Google

**Account route:** Existing DSH Antigravity ACP uses the user's Google-account browser OAuth and the official Antigravity runtime. Current Antigravity plans document a weekly baseline quota for Free and Google AI Plus; the user's earlier logs show both `Individual quota reached` (HTTP 429) and a separate Google `PERMISSION_DENIED` location response detecting BY. These are independent service/quota gates. No successful live Gemini response in the current location has been verified.

**Candidate:** Keep the unmodified official Antigravity CLI/ACP as the native account-plan runtime. Do not convert its OAuth token into a generic bearer token for another backend. A different Google consumer route would need its own account-entitlement contract; generic Google Sign-In alone is only identity.

**Status:** Account-based plan route exists; current service eligibility/location and quota prevent acceptance. Continue diagnostics of the official runtime, not token extraction.

Official references:
- https://antigravity.google/docs/plans/
- https://antigravity.google/docs/faq/
- https://antigravity.google/docs/ide/extensions/acp/
- https://blog.google/innovation-and-ai/technology/developers-tools/google-ai-ultra-eligible-coding-agents/

### Qwen

**Account route:** Current Qwen Code documentation provides "Qwen Account with Subscription": browser OAuth using the same Qwen account that owns a Qwen Plus or Pro subscription. Usage is charged to that subscription; no API key is required. The former free Qwen OAuth allowance was discontinued on 2026-04-15, so ordinary free Qwen Chat accounts do not currently qualify for this Qwen Code route.

**Runtime integration:** Qwen Code has stable `qwen --acp` support. Its own `qwen serve` daemon launches `qwen --acp` as a child and exposes an HTTP/SSE control plane; subscription authorization can be completed through its browser flow. This gives DSH a first-party runtime boundary to integrate without reading or extracting Qwen tokens.

**Candidate:** Build a Qwen ACP adapter that launches the official, unmodified Qwen Code runtime and lets it own browser login, token storage, refresh, model catalog, and quota handling. DSH should consume ACP events and project them into its existing conversation UI. Do not reuse the discontinued legacy free OAuth flow.

**Status:** Strong candidate for Qwen Plus/Pro. Free consumer account path not available through current official Qwen Code subscription auth.

Official references:
- https://qwenlm.github.io/qwen-code-docs/en/users/configuration/auth/
- https://qwenlm.github.io/qwen-code-docs/en/developers/qwen-serve-protocol/
- https://qwenlm.github.io/qwen-code-docs/en/developers/daemon/03-acp-bridge/
- https://qwenlm.github.io/qwen-code-docs/en/users/qwen-serve/
- https://qwenlm.github.io/qwen-code-docs/en/blog/updates/weekly-update-2026-11-12/

### Claude

**Account route:** Anthropic's Claude Code documentation states that its native OAuth login is intended for Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription users. The official, unmodified Claude Code CLI can therefore use a user's account-plan quota without a Claude Console API key.

**Runtime integration:** The most promising no-token-extraction route is to run the unmodified `claude` CLI and bridge its documented print/stream-json input/output protocol into DSH. The existing DSH terminal launcher is a starting point. DSH must not collect or proxy Claude.ai session tokens or implement a custom Claude.ai OAuth login. Anthropic's current product terms also say that embedding/running Claude Code in a third-party product requires agreement to its Commercial Terms and that the binary must remain unmodified; this is a deployment prerequisite to resolve before shipping such a bundled integration.

**Candidate:** Prototype a local subprocess adapter around the official CLI's stream-json protocol, keeping login and credential lifecycle inside Claude Code. Test Free and paid plan behavior separately. If product-hosting approval is not available, retain the CLI as a user-launched terminal tool rather than silently making it a hidden model backend.

**Status:** Technically promising for Free and paid accounts via the official CLI; direct DSH OAuth/token adapter is not the route to build.

Official references:
- https://code.claude.com/docs/en/legal-and-compliance
- https://code.claude.com/docs/en/cli-reference
- https://support.claude.com/en/articles/8325606-what-is-the-pro-plan

### ChatGPT / OpenAI

Two different account-plan routes exist and must not be conflated.

**A. Sign in with ChatGPT (SIWC) for open-source apps.**
- OpenAI documents an open-source flow that dynamically registers the local client, uses PKCE, requests `chatgpt.tokens.use.direct`, and returns an OAuth access token for eligible Responses API requests.
- It does not require an OpenAI API key or client secret; eligible requests consume the user's ChatGPT plan allowance/credits.
- The inference transport is still the public `https://api.openai.com/v1/responses` endpoint. This is plan-backed usage, not separate API-key billing.
- The DSH source already implements this route. First task is a differential audit against the current OpenAI SIWC docs and diagnosis of the existing phone failures.
- The published SIWC open-source plan-usage docs name eligible paid tiers (including Plus/Pro; commercial plan-sharing docs also list Go/Business). Do not assume the Free tier receives the `chatgpt.tokens.use.direct` permission.

**B. Official Codex CLI / app-server.**
- OpenAI currently documents Codex as included in ChatGPT Free and Go as well as paid plans, with plan-dependent usage limits.
- DSH already has a Codex terminal launcher using the user's own ChatGPT sign-in.
- A provider adapter can be built around the official `codex app-server` JSON-RPC protocol, letting the unmodified Codex runtime own login, refresh, plan quota, model access, and session lifecycle. For Free accounts this is the preferred candidate to test; do not extract the Codex token store and do not conflate this with the direct SIWC plan-sharing route.

**Status:** Strong candidate. Prioritize SIWC repair for eligible paid accounts and official Codex app-server for the Free-tier route.

Official references:
- https://developers.openai.com/siwc/token-sharing-open-source
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server
- https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations
- https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan
- https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites

### DeepSeek

**Account route:** The official DeepSeek Harness includes browser account sign-in and an account-auth model provider. The provider sends the account grant as `x-dsh-auth-token` to the DeepSeek model endpoint; it does not need the API-key route. The account service also exposes profile and balance operations.

**Critical distinction:** DeepSeek Harness Terms of Use say its default model services require prepayment to the DeepSeek Open Platform. This is an account-authenticated Open Platform balance route, not proof that a free DeepSeek consumer Chat account's web-app quota can be used by DSH. The DeepSeek consumer app is advertised as free, but no documented third-party OAuth/model-provider contract for its consumer chat quota has been identified.

**Candidate:** Keep the existing account provider isolated as "DeepSeek account / Open Platform balance" and verify whether it can be used without API keys when the account has the required balance. Do not describe it as free consumer-plan access. A separate consumer-app integration remains unproven and should not be built by copying web cookies or reverse-engineering private endpoints.

**Status:** Existing account adapter exists; previous profile endpoint 403 and lack of a successful generation remain to be diagnosed. Consumer Free quota route is not established.

Official references:
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek-account/README.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/account/deepseek-account/README.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/account/deepseek-auth/README.md
- https://www.deepseek.com/harness/terms-of-use/
- https://www.deepseek.com/news/deepseek-app/



### Qwen — deeper source audit (10 Dec 2026)

The current Qwen Code repository is more useful than a bare `qwen --acp` child:

- Official docs `docs/design/qwen-subscription.md` specify the subscription contract end to end. Login is device authorization at `https://auth.qwen.ai/api/oauth/device/code`, token exchange/refresh at `/api/oauth/token`, identity and `member_type` lookup, revocation, secure credential storage, and a fixed official subscription inference gateway at `https://api.qwen.ai/compatible-mode/v1`. The user-facing auth UI accepts only Plus/Pro as eligible; Free/Lite and other tiers do not activate this route.
- The documented inference gateway is used with a user OAuth bearer token issued by Qwen's own subscription login. It is not a QwenCloud/ModelStudio developer API key and does not switch to pay-as-you-go API billing. This is a provider-native account-plan route, even though its internal transport is HTTP.
- The `qwen serve` daemon already exposes local control routes:
  - `GET /auth/subscription` (enabled/signedIn),
  - `POST /auth/subscription/flows` (starts Qwen's own device login),
  - `GET /auth/subscription/flows/:id` (polls a safe authorization URL and ready/error state; device secret is not returned),
  - `POST /auth/subscription/userinfo` (returns safe identity and membership fields),
  - `POST /auth/subscription/revoke`.
  It also exposes session/prompt/SSE endpoints and uses an ACP child internally. Credentials remain inside Qwen Code's `QWEN_HOME` storage; DSH need not read or proxy Qwen OAuth tokens.
- `qwen serve` is explicitly documented as experimental. Its default loopback listener is tokenless and grants local callers full daemon authority, including code execution. A DSH integration must bind only to loopback, use a generated in-memory bearer with strict auth, disable the Web Shell, keep the port private, and terminate the daemon with DSH lifecycle. Do not use the tokenless default.
- Current upstream package is `@qwen-code/qwen-code@0.29.8`, Node requirement `>=22`; the DSH runtime Node 24.22.1 satisfies the declared engine requirement. Qwen's ACP auth-method advertisement only exposes OpenAI API-key auth for protocol-driven ACP authentication; therefore a raw ACP child is not sufficient for first-run Qwen subscription login. The Qwen Serve subscription routes are the better integration boundary.
- Current official Qwen docs state the legacy Free Qwen OAuth tier was discontinued on 2026-04-15. The current subscription route requires Plus or Pro; Qwen free consumer account generation is not currently established for third-party DSH use.

**Updated Qwen recommendation:** prototype a managed local `qwen serve` runtime, not a direct OAuth token adapter and not a raw `qwen --acp` login flow. DSH launches the official Qwen Code daemon with private loopback + strict bearer auth, opens the returned browser authorization URL through Android, polls its safe flow state, reads only the public account membership state, then uses the daemon's session/prompt/SSE interface. This is the strongest way to reuse Qwen's own login, refresh, plan gate, quota and generation behavior without handling Qwen tokens in DSH.

Official source paths reviewed:
- `QwenLM/qwen-code/docs/design/qwen-subscription.md`
- `QwenLM/qwen-code/docs/users/configuration/auth.md`
- `QwenLM/qwen-code/docs/users/qwen-serve.md`
- `QwenLM/qwen-code/packages/cli/src/serve/routes/subscription-auth.ts`
- `QwenLM/qwen-code/packages/core/src/qwen/subscription-oauth-client.ts`
- `QwenLM/qwen-code/packages/cli/src/acp-integration/authMethods.ts`


### ChatGPT SIWC — user clarification

The user clarified that the prior ChatGPT authorization attempt did **not** establish working SIWC account-plan inference. A previous shared Codex path did work but consumed Codex allowance; the user has since separated ChatGPT login from Codex. The dedicated ChatGPT/SIWC authorization and inference mechanism is still not working. Do not mark SIWC as working or assume its tokens/quota are isolated until a real request is confirmed to debit ChatGPT plan allowance rather than Codex. When the ChatGPT stage is reached, audit SIWC callback/token exchange and route identity separately from Codex app-server and test quota attribution explicitly.

## Proposed universal DSH architecture

Do not build a universal token converter. OAuth tokens are bound to issuer, audience, scopes, client registration, and provider-specific entitlement; a Google token cannot be converted into a Claude/Qwen/OpenAI token or made to grant model access it does not already have.

Build a **local Account Runtime Gateway** with one DSH-facing contract and provider-specific adapters:

| Adapter family | Provider candidate | Native protocol |
|---|---|---|
| ACP child runtime | Gemini Antigravity, Qwen Code | Agent Client Protocol over stdio |
| JSON-RPC child runtime | ChatGPT Codex | Codex app-server over stdio |
| CLI stream runtime | Claude Code | print-mode NDJSON/stream-json |
| OAuth plan transport | ChatGPT SIWC | official plan-authorized Responses endpoint |
| Native account route | DeepSeek Harness account | existing DeepSeek account credential resolver |

The gateway owns DSH conversation/session mapping, model catalog projection, stream normalization, cancellation, retries, safe error taxonomy, and provider health. Each native runtime owns its own login and credential lifecycle wherever possible. DSH stores only credentials required by the explicit SIWC or native account contracts, in the existing protected credential store.

The local gateway should not expose a network listener by default. First implement it as an internal DSH runtime/provider interface. An optional localhost OpenAI-compatible façade can be added later if another local client needs it; it must never introduce API-key billing as a fallback.

## Implementation order

1. **Freeze baseline and audit all existing provider paths.** Record exact package versions, current auth status, runtime entry points, and the difference between `openai-codex`, `openai-siwc`, `anthropic`, `deepseek-account`, and Antigravity ACP. No phone-side state changes.
2. **ChatGPT.** Differential-audit the existing SIWC implementation against current OpenAI docs; isolate region/network failures from callback, PKCE, client registration, and refresh bugs. Separately prototype Codex app-server as the account-native Free/paid runtime.
3. **Qwen.** Add a test-only ACP child adapter for the current Qwen Code CLI; validate browser login, subscription model catalog, streaming, cancel/resume, and Android ARM64 runtime. Free account should report unsupported, not fall back to API keys.
4. **Claude.** Prototype the unmodified CLI stream-json adapter behind an opt-in experimental provider. Keep native login inside Claude Code. Resolve the product-hosting prerequisite before distribution.
5. **Gemini.** Retain official Antigravity ACP; improve status diagnostics and model/quota handling. Do not repackage its OAuth as a generic token proxy.
6. **DeepSeek.** Diagnose the existing account profile 403 and test a real account-auth generation only if the account's Open Platform balance route is acceptable. Keep it separate from consumer Free Chat.
7. **Consolidate.** Once at least two native account runtimes pass end-to-end tests, extract the common Account Runtime Gateway contract and add the optional local API façade only if needed.

## Acceptance criteria per provider

A provider is not "working" merely because browser OAuth succeeds or models appear in a catalog. Require all of:
- user can complete the provider's own account login;
- DSH can show the signed-in account and a truthful plan/eligibility state where the provider exposes it;
- model catalog corresponds to that account and plan;
- a real short prompt returns a non-empty answer;
- streaming deltas and final completion are handled correctly;
- cancellation, session resume, refresh/re-auth, sign-out, quota exhaustion, and network/region failures are typed and safe;
- no API key, developer API billing, or Cloud billing is silently substituted;
- no token/cookie values appear in logs, diagnostics, Git, or user-facing errors.

## Immediate next engineering task

Start with a source-level differential audit of `openai-siwc` and the existing Codex/Claude launchers, then build a test harness for a generic ACP child runtime using Qwen Code as the first new provider. This reuses the already-tested Android ACP infrastructure while keeping the provider's own OAuth and subscription handling inside its official runtime.


## Cross-provider constraints confirmed from current official documentation

### Gemini: do not switch to Gemini CLI for consumer plans

Current Gemini CLI docs now state that free individual access and Google AI Pro/Ultra moved to Antigravity CLI on 18 June 2026; Gemini CLI is now for Enterprise Code Assist and does not support Google AI Plus. Its Google account auth and free quota therefore do not satisfy the user's consumer AI Plus target. Current Antigravity Terms explicitly prohibit using Antigravity OAuth credentials outside its runtime and repurposing the harness as a raw model proxy for an external inference loop, while explicitly permitting the unmodified harness through supported interfaces, including ACP UI wrapping and headless `agy -p` as a tool/subagent. The current DSH Antigravity LLM-provider plugin itself documents this ambiguity: it maps ACP into DSH's model provider and owns the outer loop. Do not silently call that route fully risk-free. Keep the existing route clearly experimental/terms-risk until its exact use is confirmed; safer alternative is a native Antigravity session/tool surface, not token extraction or raw proxying.

Current official sources:
- https://github.com/google-gemini/gemini-cli/blob/main/README.md
- https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/quota-and-pricing.md
- https://antigravity.google/terms
- https://antigravity.google/docs/faq/

### Claude: no DSH-owned subscription OAuth or token proxy

Anthropic's current Claude Code legal page says:
- The unmodified Claude Code binary may be preinstalled/run in a third-party product only if the product agrees to Anthropic Commercial Terms and meets the stated conditions.
- The binary must remain unmodified; built-in auth methods cannot be removed/restricted.
- Each end user must authenticate with their own credential.
- Developers may not offer Claude.ai login inside their own applications, route Free/Pro/Max/Ultra plan credentials through their own service, or collect/store/intermediate Claude.ai credentials/session tokens.
- Claude Code subscription usage is officially documented for Pro/Max/Ultra and Team/Enterprise. Current consumer help docs do not establish Claude Code access on the Free plan.
Thus a DSH-owned Claude OAuth adapter is out. A separately launched, unmodified Claude Code CLI with user-owned login could be explored only after resolving the commercial-terms prerequisite for running it inside DSH. The existing DSH launcher is a terminal launcher only; it is not an integrated model provider. A stream-json adapter must not be built as a way to evade these restrictions.

Current official sources:
- https://code.claude.com/docs/en/legal-and-compliance
- https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan
- https://support.claude.com/en/articles/14552382-your-first-day-in-claude-code

### DeepSeek: account login exists, but it is not the consumer Free plan

The first-party DeepSeek Harness account provider uses the user's unified DeepSeek account sign-in and sends an account grant as `x-dsh-auth-token`, without falling back to an API key. However, the Harness Terms of Use explicitly require prepayment to the DeepSeek Open Platform account for its default model services. That is a prepaid Open Platform balance route, not a documented way to spend the free consumer DeepSeek Chat allowance. The current DeepSeek Harness source has separate account and API-key providers; the account route does not mean "free consumer account inference". Preserve it only as an optional separately labelled prepaid-account route if the user later approves that distinction. Do not reverse-engineer consumer web cookies or private endpoints.

Current official sources:
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek-account/README.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/account/deepseek-account/README.md
- https://www.deepseek.com/harness/terms-of-use/

### Claude / DeepSeek consequence

For strict "consumer account plan only, no developer API billing" the viable candidate set currently looks like:
- Qwen Plus/Pro: strong official Qwen Serve subscription route; Free not supported.
- ChatGPT: SIWC direct plan route exists in DSH source but is not yet working; Codex path must remain separately identified and quota attribution verified.
- Gemini Free/AI Plus: Antigravity runtime only; no raw credential adapter. Existing DSH ACP provider has a terms-risk boundary; prefer native runtime/tool UX until validated.
- Claude: no custom plan-token adapter; unmodified Claude Code only with Commercial Terms prerequisite, and Free-plan eligibility unconfirmed.
- DeepSeek: account auth route is prepaid Open Platform, not consumer free-plan quota; no documented consumer Chat OAuth integration.

## Next implementation candidate

Start a **Qwen Serve managed-runtime proof of concept** behind a feature flag, using Qwen Code's own daemon and account routes. It is the clearest provider where the official subscription auth, plan gate, model catalog, inference transport, and session/SSE interface are all visible in public source and can be tested without exposing raw tokens to DSH. The first prototype should be mock-only: spawn/lifecycle, private loopback binding, strict random bearer, auth-flow polling, public membership projection, session creation, SSE parsing, cancellation, and shutdown. It must not attempt a live account login or spend quota in CI.
