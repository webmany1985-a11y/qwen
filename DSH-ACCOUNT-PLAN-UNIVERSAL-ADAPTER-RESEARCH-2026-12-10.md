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

Qwen's official home page explicitly advertises Qwen Chat as free to use and separately lists an API Platform. So the Free consumer Chat plan **does exist**; the blocker is not plan availability. The API Platform is a separate developer product and its credentials/billing are not the user's Chat subscription. Qwen's Usage Policy also prohibits model scraping. No documented, permitted consumer-account OAuth/API surface for third-party inference has been established. Therefore Qwen Chat remains **blocked for DSH integration**, not because it lacks a Free tier, but because no supported account-based integration route is documented. Do not use private endpoints, browser cookies, web-session scraping, browser automation, WebView, Qwen Code subscription OAuth, or Qwen developer API billing as substitutes.

Official references:
- https://qwen.ai/home (Qwen Chat is free; API Platform is separate)
- https://chat.qwen.ai/legal-agreement/usage-policy (prohibits model scraping)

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

### Qwen Code (historical comparison only; not the target)

This subsection audits a different product. It is not the requested Qwen integration. **The requested product is Qwen Chat Free.**

**Account route:** Current Qwen Code documentation provides "Qwen Account with Subscription": browser OAuth using the same Qwen account that owns a Qwen Plus or Pro subscription. Usage is charged to that subscription; no API key is required. The former free Qwen OAuth allowance was discontinued on 2026-04-15, so ordinary free Qwen Chat accounts do not currently qualify for this Qwen Code route.

**Runtime integration:** Qwen Code has stable `qwen --acp` support. Its own `qwen serve` daemon launches `qwen --acp` as a child and exposes an HTTP/SSE control plane; subscription authorization can be completed through its browser flow. This gives DSH a first-party runtime boundary to integrate without reading or extracting Qwen tokens.

**Historical finding, rejected as a substitute:** Qwen Code has an official Plus/Pro account route, but it does not provide the requested Qwen Chat Free entitlement. Do not build or package a Qwen Code ACP/Serve adapter for this project.

**Status:** Out of implementation scope. Qwen Chat Free remains blocked until Qwen publishes an official, permitted third-party integration surface.

Official references:
- https://qwenlm.github.io/qwen-code-docs/en/users/configuration/auth/
- https://qwenlm.github.io/qwen-code-docs/en/developers/qwen-serve-protocol/
- https://qwenlm.github.io/qwen-code-docs/en/developers/daemon/03-acp-bridge/
- https://qwenlm.github.io/qwen-code-docs/en/users/qwen-serve/
- https://qwenlm.github.io/qwen-code-docs/en/blog/updates/weekly-update-2026-11-12/

### Claude

**Product/plan boundary:** Current Claude pricing explicitly excludes Claude Code from Free and includes it in paid individual plans (Pro, Max, Ultra). Team/Enterprise access depends on the applicable seat. Free Claude Chat is a separate consumer product; the Claude API has no free tier. Do not claim that a Free Claude Chat account can use Claude Code or third-party inference.

**Official runtime:** The unmodified Claude Code CLI has a supported non-interactive interface: `claude -p`, `--input-format stream-json`, `--output-format stream-json`, `claude auth login`, and `claude auth status`. This is the only candidate route: DSH would launch the official CLI as a subprocess and let it own login, credentials, refresh, model selection, usage limits, and stream framing. Do not implement DSH-owned Claude.ai OAuth, extract tokens, or proxy session credentials.

**Terms boundary:** Individual Free/Pro/Max/Ultra use is governed by Consumer Terms; Team/Enterprise and API use Commercial Terms. However, Anthropic's Claude Code Legal and Compliance page explicitly says preinstalling or running Claude Code inside another product/service requires the product to agree to Commercial Terms, keep the binary unmodified, preserve all built-in auth methods, and ensure each end user authenticates with their own credential. It also prohibits third-party developers from offering Claude.ai login inside their own app or routing plan credentials on users' behalf. DSH must not ship an integrated Claude Code provider until this product-level Commercial Terms prerequisite is resolved. If no agreement is in place, keep Claude Code as a separately user-installed/user-launched tool outside the DSH model-provider runtime.

**Status:** Paid Claude Code is technically viable through the official CLI, but DSH product hosting is gated on Commercial Terms. Claude Free Chat / Free-plan inference is blocked; there is no Free Claude Code entitlement. Direct DSH OAuth/token proxy is prohibited.

Official references:
- https://code.claude.com/docs/en/legal-and-compliance
- https://code.claude.com/docs/en/cli-reference
- https://claude.com/pricing
- https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan
- https://www.anthropic.com/legal

### ChatGPT / OpenAI

Two different account-plan routes exist and must not be conflated.

**A. Sign in with ChatGPT (SIWC) for open-source apps.**
- OpenAI documents an open-source flow that dynamically registers the local client, uses PKCE, requests `chatgpt.tokens.use.direct`, and returns an OAuth access token for eligible Responses API requests.
- It does not require an OpenAI API key or client secret; eligible requests use the user's plan-backed Responses allowance/credits.
- The inference transport is the public `https://api.openai.com/v1/responses` endpoint, not ChatGPT private `backend-api` routes.
- DSH already implements this route, including the scope gate. A valid identity token without `chatgpt.tokens.use.direct` must remain identity-only and must never proceed to inference.
- **Free eligibility correction (10 Dec 2026):** OpenAI's current open-source SIWC cookbook explicitly describes plan usage for eligible Plus and Pro users and says a Plus or Pro account is required to test the flow. The current Help Center says anyone can sign in, while plan sharing for commercial apps is Go/Plus/Pro; its separate statement that supported open-source tools remain available to all users does not establish that Free accounts receive plan-backed inference. Therefore Free identity sign-in may be possible, but Free `chatgpt.tokens.use.direct` inference is not documented or proven. Do not promise it or bypass the missing scope.
- For DSH's requested ChatGPT Free inference, mark the route **BLOCKED / NOT ESTABLISHED** until OpenAI explicitly documents Free plan usage for open-source clients or an authorized Free account actually receives the direct scope and completes a Responses request.

**B. Official Codex CLI / app-server — explicitly excluded.**
- Codex app-server is a separate product/runtime and is not an acceptable substitute for ChatGPT Free SIWC. The user explicitly instructed DSH not to touch Codex; previous Codex use consumed Codex allowance and did not prove general ChatGPT Free allowance.
- Keep the existing launcher as historical code only. Do not build, launch, test, or use Codex app-server; do not read its token store or route ChatGPT requests through it.

**Status:** SIWC remains a candidate for eligible paid accounts, with existing OAuth failures still unresolved. ChatGPT Free plan inference is not established by current public documentation; preserve identity-only state if a Free user signs in without the direct scope. Codex remains excluded.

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



### Qwen Code — deeper source audit (10 Dec 2026; out of scope)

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

**Disposition:** This managed `qwen serve` idea is retained only as a historical alternative for Qwen Code Plus/Pro. It is not approved for implementation because it substitutes a different product and paid plan for the requested Qwen Chat Free account. Qwen Chat stays blocked; do not build this prototype.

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
| ACP child runtime | Gemini Antigravity | Agent Client Protocol over stdio |
| JSON-RPC child runtime | Codex (explicitly excluded) | Codex app-server over stdio; do not use as ChatGPT substitute |
| CLI stream runtime | Claude Code | print-mode NDJSON/stream-json |
| OAuth plan transport | ChatGPT SIWC | official plan-authorized Responses endpoint |
| Native account route | DeepSeek Harness account | existing DeepSeek account credential resolver |

The gateway owns DSH conversation/session mapping, model catalog projection, stream normalization, cancellation, retries, safe error taxonomy, and provider health. Each native runtime owns its own login and credential lifecycle wherever possible. DSH stores only credentials required by the explicit SIWC or native account contracts, in the existing protected credential store.

The local gateway should not expose a network listener by default. First implement it as an internal DSH runtime/provider interface. An optional localhost OpenAI-compatible façade can be added later if another local client needs it; it must never introduce API-key billing as a fallback.

## Implementation order

1. **Freeze baseline and audit all existing provider paths.** Record exact package versions, current auth status, runtime entry points, and distinguish `openai-siwc`, `openai-codex` (excluded), `anthropic`, `deepseek-account`, and Antigravity ACP. No phone-side state changes.
2. **Gemini.** Complete official Antigravity ACP source/runtime checks, DSH MCP round-trip, cross-provider history, and then real generation/stream/cancel/quota attribution only when service eligibility and quota permit. Do not use a raw token proxy or bypass region gates.
3. **ChatGPT Free.** Current OpenAI OSS SIWC docs do not document Free plan-backed inference; keep it blocked unless the direct scope is actually granted and a real Responses request succeeds. Identity-only sign-in must not trigger inference. Do not switch to Codex or consume Codex allowance.
4. **Qwen Chat Free.** Keep blocked until Qwen publishes an official permitted third-party interface for its Free consumer account. Do not implement Qwen Code/Serve as a substitute; do not use consumer web cookies, private endpoints, browser automation, WebView, or API billing.
5. **Claude.** Free Claude Chat has no Claude Code entitlement. Paid Claude Code via the official CLI supports print/stream-json, but DSH must first resolve Anthropic Commercial Terms for hosting/running the CLI in its product; preserve unmodified binary and user-owned login.
6. **DeepSeek.** Separate consumer Free Chat from the existing Harness account route, which is tied to prepaid Open Platform balance. Do not treat it as consumer Free inference.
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

Complete the current Gemini implementation increment: run the packaged ARM64 runtime smoke for the full ACP→MCP→DSH tool round-trip and cross-provider history, then keep real generation/quota attribution separate from the synthetic result. After Gemini source/runtime checks are green, record ChatGPT Free as blocked unless OpenAI's direct scope proves otherwise; do not touch Codex. Then keep Claude Free blocked and evaluate paid Claude Code only after the Commercial Terms prerequisite. Qwen Chat remains blocked and DeepSeek consumer Free remains unproven.


## Cross-provider constraints confirmed from current official documentation

### Gemini: do not switch to Gemini CLI for consumer plans

Current Gemini CLI docs now state that free individual access and Google AI Pro/Ultra moved to Antigravity CLI on 18 June 2026; Gemini CLI is now for Enterprise Code Assist and does not support Google AI Plus. Its Google account auth and free quota therefore do not satisfy the user's consumer AI Plus target. Current Antigravity Terms explicitly prohibit using Antigravity OAuth credentials outside its runtime and repurposing the harness as a raw model proxy for an external inference loop, while explicitly permitting the unmodified harness through supported interfaces, including ACP UI wrapping and headless `agy -p` as a tool/subagent. The current DSH Antigravity LLM-provider plugin itself documents this ambiguity: it maps ACP into DSH's model provider and owns the outer loop. Do not silently call that route fully risk-free. Keep the existing route clearly experimental/terms-risk until its exact use is confirmed; safer alternative is a native Antigravity session/tool surface, not token extraction or raw proxying.

Current official sources:
- https://github.com/google-gemini/gemini-cli/blob/main/README.md
- https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/quota-and-pricing.md
- https://antigravity.google/terms
- https://antigravity.google/docs/faq/

### Claude: no DSH-owned subscription OAuth or token proxy

Anthropic's current official sources establish the following:
- Legal Center: Consumer Terms govern individual Free/Pro/Max/Ultra use; Commercial Terms govern Team/Enterprise and Claude API use.
- Claude Code is **not included in Free**. Current pricing explicitly marks Claude Code unavailable on Free and included in paid individual plans (Pro/Max/Ultra); Team/Enterprise eligibility depends on the applicable seat.
- The official CLI supports non-interactive `claude -p`, `--input-format stream-json`, `--output-format stream-json`, and `claude auth login/status`. This is a supported CLI interface for scripting; the CLI itself must own authentication, credential refresh, plan usage, and session lifecycle.
- The Claude Code Legal and Compliance page explicitly says preinstalling or running Claude Code inside another product/service requires that product to agree to Anthropic Commercial Terms. The binary must remain unmodified, all built-in auth methods must remain available, and every end user must authenticate with their own credential.
- The same page prohibits third-party developers from offering Claude.ai login inside their own app or routing Free/Pro/Max/Ultra plan credentials on behalf of users, and prohibits collecting/storing/intermediating Claude.ai credentials or session tokens.

Therefore: no DSH-owned Claude OAuth/token adapter, no token proxy, and no hidden private API. A future local CLI adapter is technically feasible only after the DSH product-level Commercial Terms prerequisite is resolved and it launches the unmodified official CLI with user-owned login. Until then, keep it out of the DSH model-provider runtime. The existing DSH launcher is only a terminal launcher and is not an integrated provider. Claude Free Chat/Free-plan inference remains blocked because Claude Code is not included in Free and automated Claude.ai chat access is not a permitted substitute.

Current official sources:
- https://www.anthropic.com/legal
- https://code.claude.com/docs/en/legal-and-compliance
- https://code.claude.com/docs/en/cli-reference
- https://claude.com/pricing
- https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan

### DeepSeek: account login exists, but it is not the consumer Free plan

The first-party DeepSeek Harness account provider uses the user's unified DeepSeek account sign-in and sends an account grant as `x-dsh-auth-token`, without falling back to an API key. However, the Harness Terms of Use explicitly require prepayment to the DeepSeek Open Platform account for its default model services. That is a prepaid Open Platform balance route, not a documented way to spend the free consumer DeepSeek Chat allowance. The current DeepSeek Harness source has separate account and API-key providers; the account route does not mean "free consumer account inference". Preserve it only as an optional separately labelled prepaid-account route if the user later approves that distinction. Do not reverse-engineer consumer web cookies or private endpoints.

Current official sources:
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek-account/README.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/account/deepseek-account/README.md
- https://www.deepseek.com/harness/terms-of-use/

### Claude / DeepSeek consequence

For strict "consumer account plan only, no developer API billing" the viable candidate set currently looks like:
- Qwen Chat Free: blocked; Qwen Code Plus/Pro is a separate product and out of scope.
- ChatGPT Free: SIWC identity sign-in may work, but current OSS plan-usage docs explicitly describe eligible Plus/Pro; Free plan inference not established. Codex is explicitly excluded.
- Gemini Free/AI Plus: Antigravity runtime only; no raw credential adapter. Existing DSH ACP provider has a terms-risk boundary; prefer native runtime/tool UX until validated.
- Claude: Free Claude Chat has no Claude Code entitlement; paid CLI supports print/stream-json, but DSH product hosting requires Commercial Terms and user-owned login.
- DeepSeek: account auth route is prepaid Open Platform, not consumer free-plan quota; no documented consumer Chat OAuth integration.

## Next implementation candidate

No Qwen Code/Serve proof of concept is planned. The requested Qwen Chat Free integration is blocked until an official permitted interface is published. The active implementation task is Gemini ACP/MCP runtime verification, followed by the supported ChatGPT Free and Claude Code paths under their separate entitlement and terms gates.
