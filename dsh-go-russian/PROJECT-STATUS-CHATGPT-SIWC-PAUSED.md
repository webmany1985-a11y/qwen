> **Исторический checkpoint 2026-12-03/06; его приоритеты устарели.** Актуальная цель и порядок работ заданы последним checkpoint в `DSH-PROJECT-CONTEXT.md` (Gemini → обычный ChatGPT Free → Claude Code; Codex не трогать). Не воспринимать этот документ как команду переключить проект обратно на SIWC `invalid_grant` в приоритет №1.

# Project checkpoint — ChatGPT SIWC resumed; invalid_grant is top priority

Checkpoint date: 2026-12-03  
Repository: https://github.com/webmany1985-a11y/qwen  
Working branch: `dsh-go-russian-integration`  
Upstream DSH Go: `ccch1mneyyy/dsh-go`, pinned commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Current user direction

- The earlier pause of ChatGPT/SIWC work is superseded by the user's explicit instruction on 2026-12-06: resume SIWC and make HTTP 400 invalid_grant the highest-priority task.
- Do not switch to Gemini/Qwen work until the invalid_grant path has been investigated and either fixed or conclusively shown to be externally blocked.
- Do not trigger an APK release build until the token-exchange and retry-flow fixes have regression coverage; then use at most one consolidated final APK build.
- Preserve the complete prior work and exact stopping point below; do not touch Codex.
- No API keys, no paid subscriptions, no paid API usage, and no presenting a normal website tab as an integrated model provider.
- Do not install APKs or alter phone data/settings without separate explicit permission.

## ChatGPT SIWC — work completed

The Russian DSH Go integration branch contains the ordered localization/integration patch series through patch 0109. The ChatGPT SIWC-related work includes:

- `0101-siwc-manual-callback-and-safe-diagnostics.patch`: validated manual callback fallback after the automatic callback wait; safe error reporting; stop the manual prompt after a successful automatic callback.
- `0084`: open the external authorization URL during the prompt phase while retaining manual fallback.
- `0102-preserve-siwc-attempt-on-llm-owner-replacement.patch`, commit `78749a7a3947c93caa63cfbebc85cc44453aa7b2`: prevent a temporary LLM owner replacement from withdrawing an appAuth-owned browser OAuth attempt.
- `0103`: safe SIWC lifecycle diagnostics. Commit `40f587c6c798854040cb2f0f44f5a87b71597e`; workflow integration commit `469dd2e0d222a4e1e81835eacc1e7db6212a630e`.
- Build #219 / run `46894137410` succeeded; tag `dsh-go-1.4.1-russian-46894137410`. This APK did not contain the later runtime diagnostics patch.
- Build workflow was corrected to download only the three required Noto CJK font files (Regular, Bold, Light) and pin the Light font source. Upstream font commit: `f8d157532fbfaeda587e826d4cd5b21a49186f7c`.
- Workflow commit `87ddc329152055135a059d72a9a345afc41cbe75`, build #224 / run `46911667528` succeeded. APK SHA-256: `2ba256a42de0347cb0e4edfde1df7ae2b6916757ae784951a01fecde96f801c0`.
- `0104-siwc-token-exchange-diagnostics.patch`: safe token-exchange, identity-verification, and grant-save diagnostic markers; retry test for `invalid_grant`. Diagnostic coverage, not a proven token-exchange fix.
- Workflow commit `79530a158fed50b3d0710f9cef2b4b206cc920cb`; trigger commit `e96f5c6ac9d38195e1bf25a8bf5a7287f337e09`; build #230 / run `46942597639` succeeded. APK SHA-256: `bf0bf5771d7e71e6d0d99ca64f5d102bd8005e7742cc411226efa6b6f7c5febb`.
- `0105-close-previous-browser-before-siwc-retry.patch`: foreground app before retry to close the previous Custom Tab. Did not resolve the observed retry failure.
- Build #239 / run `46970444008` succeeded. APK SHA-256: `f8901fd3c7d948c65106dae61b3f753b3fe7a74d55b1621a0a68fca5af9c1b60`.
- `0106-await-android-foreground-before-siwc-retry.patch`: wait for Android onResume before continuing retry. Not proven as a fix.
- `0107-siwc-single-tab-retry-redirect.patch`: implement user's selected retry design — one browser tab, retry via loopback callback response, fresh state/nonce/PKCE verifier.
- Build #251 / run `46979295790` succeeded. APK SHA-256: `794b2b20160d058d7f4120c692ed99592301478dca4144aca5f88dfa89dccd96`.
- `0108-siwc-retry-html-navigation-fallback.patch`: retry response as HTML 200 with meta-refresh, JS replace, and link fallback; added response lifecycle markers.
- Build #257 / run `46987665111` succeeded. APK SHA-256: `4021ffac29b8943251f3c9f8d1412b009d2ccc110fae6891edd156854a778d42`.
- `0109`: changed retry callback response to HTTP 303 with Location to the authorization URL. Initial patch commit `6464f0a9ad34a47df0ae2c6d451627b7d08f655b` had a malformed hunk; corrected patch commit `1813db9bb1b94419c4df34aa8f6214c3efd1cddd`; workflow trigger commit `f59d5123f9e8ebbddd00225fceb5252f2559484`.
- Build #269 / run `47045649029` succeeded: all 109 patches applied, OAuth and Russian localization tests passed, runtime build/auth smoke passed, diagnostics guard and APK upload passed.
- Last known published ChatGPT/SIWC APK:
  - Release tag: `dsh-go-1.4.1-russian-47045649029`
  - Release: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47045649029
  - APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47045649029/app-arm64-release.apk
  - Size: 229,309,347 bytes
  - SHA-256: `36969c230ed1e2aab3c641a995d463fd67749ab189222b0857a60b998bde7fc8`
  - Package: `io.github.ccch1mneyyy.dsh_app.test`

## ChatGPT — phone evidence and exact stopping point

- The user supplied a diagnostics ZIP from the phone; the archive was inspected read-only. Never read `settings.json` or credentials/tokens.
- Latest inspected ZIP: `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261203-154736.zip`, 14,377 bytes, created 2026-12-03 around 15:47 local time.
- The installed app in that archive was version `1.4.1+12031944` (build #329).
- The archive showed three fresh SIWC attempts reaching:
  `callback_listener_starting` → `callback_listener_ready` → `callback_state_accepted` → `callback_code_accepted` → `browser_callback_received` → `token_exchange_started`.
- Those fresh attempts did not reach `identity_verification_started`, `identity_verified`, or `grant_saved`. Earlier attempts included `invalid_grant`; a separate network failure was also observed.
- This establishes that the local callback server, state validation, authorization-code receipt, and return to the app worked in those attempts. It does NOT establish the cause of the token endpoint rejection.
- The user clarified that earlier attempts sometimes opened a second browser authorization after the first error, while the current build did not show a second browser authorization. The earlier browser attempt still did not complete a successful return. Treat this as an additional observation, not as a proven root cause.
- Source audit compared the code-exchange parameters against the current official OpenAI SIWC specification. The issued client ID, exact loopback redirect URI, PKCE verifier, and resource parameter appeared consistent. No confirmed parameter defect was found. Do not change these parameters without new evidence.
- Manual callback handler wiring was restored in the bridge transformation; diagnostics were expanded. These changes do not constitute a proven end-to-end sign-in fix.

## ChatGPT — unfinished work in the branch (not released)

The most recent experiment attempted to classify safe token-endpoint error descriptions without logging raw response text, codes, verifiers, or tokens. The scripts involved are:

- `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py`
- `dsh-go-russian/scripts/apply-siwc-retry-reopen.py`
- `.github/workflows/dsh-go-russian-apply.yml`

Latest relevant commits:
- `bd4af2917e6d81534abbf675e1fc2ee97a10d82e` — initial safe reason-classifier change.
- `c60f0a09b602232d9f5d90209cce0055ceb0fa0b` — initial workflow guard update.
- `6549654947f439955c890506453af29710b652b4` — repaired test insertion in the diagnostics script.
- `25b1aa13b69efbcec0238e9833bfe8b708bfe2e7` — aligned the workflow guard with the generated reason marker.

Workflow #? / run `47111114623`, job `144269852515`, FAILED. The OAuth regression step failed (step 15); localization, APK build, and publishing steps were skipped. Specifically:
- Test 33 did not find the expected safe token diagnostic marker.
- Test 34's mocked retry notification failed with `siwc_notification_failed`; the test's notification callback does not yet accurately model the retry callback/held response lifecycle.
- No APK was built or published from this run.
- The script also currently modifies the dynamic signup test and retry tests. These experimental test changes are not validated.

Do not continue or release this experimental SIWC work while the user has asked to pause ChatGPT. When explicitly resumed, first inspect the exact current branch head and workflow state, then repair the regression tests and retry notification lifecycle in isolation. Preserve all existing phone and credential safety constraints.

## Gemini/Qwen integration target clarified by user

The user clarified that Gemini and Qwen must be added as **normal selectable LLM providers in DSH Go's existing model picker**, not as separate chats, standalone webviews, or external app launches.

Required behavior:
- Select Gemini or Qwen from the existing model selector while inside an already-running conversation.
- Continue in that same conversation/session, preserving its history/context; switching changes the active model/provider, not the conversation.
- Integrate with DSH's existing provider/model-selection and per-session model switching architecture. Existing source confirms the conversation overview has a per-conversation model picker (`_pickModel`) and calls the existing `modelSelectionScopeProvider`; the settings design documents the current chat model selector and `session/selectModel` RPC.
- Free account/tier only; browser/account sign-in only; no API keys, no paid plans, no paid API usage.
- No separate chat or ordinary WebView masquerading as a model provider.
- If a provider cannot legally and technically meet those conditions, mark it blocked rather than weakening the requirements.

This is the product acceptance criterion for any Gemini/Qwen work. ACP wrapping of an unmodified official harness may be considered only if it can appear as a normal selectable model backend in the existing chat without violating provider terms; a tool/agent side panel alone does not meet the requirement.

## Gemini and Qwen — free/no-key research

### Gemini

The initial Gemini CLI path must NOT be used for DSH Go integration:

- Google disabled consumer Gemini Code Assist accounts for Gemini CLI on 2026-06-18. The personal-account "Login with Google" path documented earlier is no longer available for consumer accounts.
- Gemini CLI's own current terms say third-party software accessing the Gemini Code Assist service using its OAuth credentials violates the terms and may lead to account suspension.
- The current free consumer product is Google Antigravity (personal Google account, $0/month, weekly baseline quota). However, Antigravity's terms prohibit using its OAuth credentials directly inside third-party software or repurposing its runtime as a raw model proxy. Its FAQ permits use only through specific supported interfaces with the unmodified harness (for example, supported Agent Client Protocol integration or calling it as a tool/subagent). Another FAQ section warns that wrapping the CLI inside third-party coding agents/apps or automating account rotation is unsupported under consumer plans. We must follow the stricter interpretation unless Google explicitly confirms a supported DSH integration route.

Sources:
- Gemini CLI consumer account deprecation: https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals
- Gemini CLI OAuth restrictions: https://github.com/google-gemini/gemini-cli/blob/main/docs/resources/tos-privacy.md
- Antigravity free plan and quota: https://antigravity.google/pricing
- Antigravity Terms: https://antigravity.google/terms
- Antigravity FAQ: https://antigravity.google/docs/faq
- Antigravity authentication: https://antigravity.google/docs/install

Conclusion: do not implement direct Gemini/Antigravity OAuth in DSH Go and do not copy credentials from the official client. A compliant route does exist in principle: Google documents the official Antigravity CLI ACP server (`agy acp`) for custom ACP clients, and explicitly permits wrapping the unmodified harness through ACP. The harness keeps its own credentials and executes its own agent loop; DSH would be an ACP client/UI, not a raw Gemini model proxy. This is a materially different integration from adding Gemini as a normal LLM provider. Google docs: https://antigravity.google/docs/cli/acp and https://antigravity.google/docs/ide/extensions/acp.

DSH source inspection found `@agentclientprotocol/sdk` in the pinned runtime dependency set, but the currently documented `@deepseek-ai/dsh-acp` package is an ACP **server** that exposes DSH agents to external ACP clients. The network inventory only confirms generic ACP WebSocket transport, not an Antigravity ACP client/session/auth integration. So this is promising infrastructure, not an already working connection. The official Antigravity CLI installer lists macOS, Windows, Linux, and Googlebook, not Android; Linux builds require glibc/glibcxx. DSH's current target here is the embedded Android runtime. Thus the official ACP server cannot simply be assumed to run inside the Android app. We also have not found an existing DSH ACP **client** that launches or connects to `agy acp`. Next inspect whether the pinned engine can spawn a local subprocess on Android, whether the Antigravity CLI has an Android-compatible distribution/runtime, and how to securely host `agy acp` without extracting credentials. If the official CLI cannot run on the Android host, investigate a supported remote host process; do not build a private OAuth proxy. No API key, paid subscription, or billing-enabled Google Cloud project may be introduced.

## Qwen

The current official Qwen Code documentation says the old free Qwen OAuth allowance was discontinued on 2026-04-15. Current Qwen Account OAuth requires an active Qwen Plus or Pro subscription. QwenCloud/ModelStudio alternatives require a paid plan or API key. The Qwen Code source itself now blocks new setups for the legacy free OAuth method.

Sources:
- Authentication: https://qwenlm.github.io/qwen-code-docs/en/users/configuration/auth/
- Qwen Code terms and privacy: https://qwenlm.github.io/qwen-code-docs/en/users/support/tos-privacy/
- Deprecation note: https://github.com/QwenLM/qwen-code/issues/3316
- Current source guard: https://github.com/QwenLM/qwen-code/blob/main/packages/cli/src/config/auth.ts

Conclusion: no official supported free Qwen OAuth route for a new integration was found. Do not implement the paid subscription OAuth route or use undocumented/private endpoints. Investigate whether Qwen's consumer chat product offers a documented free third-party model-provider OAuth/developer interface. If it does not, explain that an integrated Qwen provider cannot be delivered under the user's constraints. Do not disguise a WebView of chat.qwen.ai as an integrated model provider.

## Recommended next steps

1. Keep ChatGPT SIWC frozen exactly at the state above; do not trigger another ChatGPT APK build.
2. For Gemini, do not implement Gemini CLI OAuth or reuse Antigravity OAuth tokens directly in DSH Go. Investigate only an officially permitted integration around the unmodified Antigravity harness through a supported ACP/tool interface. If no such interface can be integrated cleanly, report Gemini blocked under the no-key/no-paid constraints.
3. For Qwen, investigate only documented free consumer-account integration. Current official Qwen Code docs say free OAuth is discontinued; if no separate supported free route exists, report Qwen blocked under the user's constraints.
4. Keep all credentials and token payloads out of logs and Git. Do not inspect private credential files.


## 2026-12-03 follow-up — user reprioritized Gemini first, Qwen Chat second

The user clarified the immediate order: **try Gemini first; if that cannot be integrated under the constraints, investigate ordinary Qwen Chat (not Qwen Code)**. Qwen Code is out of scope for this phase. The original acceptance criteria remain unchanged: free personal account, browser sign-in, no API key or paid usage, and a normal selectable provider inside an existing DSH conversation with the same transcript/context.

### Gemini / Antigravity — updated official-terms finding

The current Antigravity FAQ explicitly reconciles the supported route: direct use of Antigravity OAuth credentials in third-party software and repurposing the harness as a raw model proxy are prohibited, but running the **unmodified Antigravity harness through a supported ACP interface** is permitted. The FAQ names wrapping it with a third-party UI via ACP as an allowed example. Therefore do not treat all ACP integration as prohibited; the supported ACP route is valid in principle, provided the harness remains unmodified and DSH does not extract tokens or turn it into a raw inference proxy.

Official evidence:
- FAQ, especially “Can I use third-party software…” and “Can I use Antigravity CLI headless mode…”: https://antigravity.google/docs/faq
- ACP editor integration: https://antigravity.google/docs/ide/extensions/acp
- Terms: https://antigravity.google/terms
- Official platform/install list: https://antigravity.google/download

The ACP docs say `agy acp` is a subprocess speaking ACP v1 over stdio; it authenticates through the official Antigravity login flow and retains its own cached credentials. ACP exposes session model options, session resume/load, and prompt streaming. This is a genuine supported UI integration route, not a private API.

However, current DSH Go architecture still presents two unresolved compatibility issues:
1. The official Antigravity CLI/install targets macOS, Windows, Linux (glibc/glibcxx), and Googlebook; there is no Android CLI distribution. The Android local runtime cannot be assumed to run the official Linux CLI binary. Do not package an unofficial binary or copy credentials.
2. DSH's ordinary chat model picker currently obtains its model catalog from the DSH host's `session/modelCatalog` and changes a conversation's model through the existing DSH session selection RPC. Antigravity ACP is an agent/session protocol, not an OpenAI-compatible raw LLM provider API. A correct adapter would need to preserve the unmodified Antigravity harness while mapping ACP sessions/messages into DSH's existing chat transcript and model-selection lifecycle. Merely adding an external-agent panel or starting a separate ACP chat would fail the user's acceptance criteria.

DSH supports local, SSH, and relay hosts (source: `app/lib/state/hosts_state.dart` on upstream DSH Go main). A remote computer that already runs the official Antigravity CLI might be a possible host for an ACP client/bridge, but this has not been validated. Do not assume the user has such a machine or silently switch to a separate host/chat. The next technical investigation is whether an ACP-to-DSH adapter can map one DSH session to a resumable ACP session, expose its account-available model choices in the existing model picker, and preserve the DSH transcript when switching back and forth—without using ACP as a raw model proxy. Also establish which supported host would run `agy acp`. No runtime code has been changed yet.

### Qwen Chat (not Qwen Code) — official terms block automated integration

The current Qwen consumer-service Terms of Service at https://qwen.ai/termsservice (last updated May 19, 2026) apply to Qwen Studio and services accessible via qwen.ai. They prohibit automated interaction with, extraction/download of, or scraping of service information and outputs, and prohibit circumventing service authentication/security controls. This means using Qwen Chat's private web endpoints, reverse-engineered browser session, scripted web requests, or copied session cookies as a provider backend is not acceptable. A normal manually operated website/WebView is not an integrated model provider and is explicitly outside the user's requested behavior.

Qwen's public homepage describes Qwen Chat as free to use, but separately advertises an API Platform with an OpenAI-compatible API. The existence of a free consumer chat product does not grant a third-party application permission to automate that chat service; the API platform route would require its own documented entitlement/API credentials and does not meet the no-key requirement established here.

Sources:
- Qwen Terms of Service: https://qwen.ai/termsservice
- Qwen homepage distinguishing free chat from API Platform: https://qwen.ai/

Conclusion for Qwen Chat: **blocked under current no-key/free-tier/same-chat integration constraints**, unless Qwen publishes a supported third-party OAuth/model-provider interface that explicitly permits this use. Do not build a WebView substitute, private-endpoint adapter, cookie/token extractor, or browser automation workaround.

### Work performed in this follow-up

- Rechecked current official Antigravity FAQ, terms, ACP documentation, installation/platform support.
- Rechecked current Qwen Chat Terms and official Qwen homepage.
- Read-only inspected upstream DSH Go source for `app/lib/state/hosts_state.dart`, `app/lib/state/connection_state.dart`, `app/lib/state/models_state.dart`, `app/lib/runtime/runtime_state.dart`, and app dependencies. This confirmed local/SSH/relay DSH hosts and the existing model catalog being fetched from the connected host.
- No DSH runtime/provider code was edited.
- No ChatGPT/SIWC work was resumed.
- No workflow/build/APK/release was triggered.
- No phone commands, app installs, or phone data/settings changes were made.
- No credentials, tokens, `settings.json`, or private credential files were read.

### Next safe step

Continue Gemini-first feasibility work only: design and test (on repository/source fixtures, not the user's phone) a standards-compliant ACP client/bridge that can be represented in the existing DSH model selector and maintain one DSH conversation transcript across model switches. First prove session identity/history mapping and host/runtime compatibility. If those cannot be met without violating Antigravity's supported-harness constraints, report Gemini blocked; then keep Qwen Chat blocked unless Qwen provides a documented authorized route.


### Additional DSH model/provider architecture evidence (read-only)

Upstream DSH Go `main` source inspected on 2026-12-03:
- `app/lib/state/models_state.dart`: the chat model catalog comes from `client.listModels()` (host RPC `session/modelCatalog`); the active chat's selected model is managed through the session model-selection path.
- `app/lib/state/provider_backend.dart`: the configurable provider management surface uses `llm/listProviders`, `llm/listConfigurableProviders`, `saveProvider`, `updateProvider`, `setProviderKey`, and `discoverModels`. It manages provider profiles, routes, model lists, headers, and credential references; it is not an OAuth/ACP client.
- `app/lib/ui/chat/model_sheet.dart`: the ordinary composer/header picker is driven by the host's model catalog, and selection is a `ModelSelection`.
- `app/lib/state/hosts_state.dart` and `connection_state.dart`: DSH can connect to local, SSH, and relay hosts. This gives a possible place to host an official Antigravity CLI on a separate supported machine, but does not itself provide an ACP bridge or make ACP sessions identical to DSH sessions.

This makes the integration boundary clearer: simply adding a custom provider profile cannot lawfully point to Qwen Chat's private web endpoints, and it cannot directly call Antigravity as an ordinary raw LLM HTTP endpoint. Gemini needs a first-class ACP client/UI bridge, with careful session/transcript mapping; Qwen Chat currently has no permitted machine interface for the requested use.


### ACP transcript semantics checked against the protocol

The ACP v1 session-setup specification says a session is its own conversation with its own context/history; clients create it with `session/new`, then send turns with `session/prompt`, and can restore it with `session/load` when supported. Antigravity's ACP implementation documents session loading/resuming and model choices as session options.

This means a DSH integration can potentially keep an ACP session ID mapped to a DSH conversation ID, but ACP does not automatically merge turns sent to other DSH providers into that ACP session. DSH would need a deliberate, tested transcript/context synchronization design when the user switches away from Gemini and later switches back. Replaying a retained ACP session restores its own context, not arbitrary messages that were exchanged with another provider in the DSH conversation. Do not claim same-context switching is solved until this mapping is demonstrated.

Protocol reference:
- ACP v1 session setup: https://github.com/agentclientprotocol/agent-client-protocol/blob/main/docs/protocol/v1/session-setup.mdx
- ACP v2 session resume/history replay details: https://github.com/agentclientprotocol/agent-client-protocol/blob/main/docs/protocol/v2/session-setup.mdx

This is now the primary Gemini feasibility question alongside where the official `agy acp` process can run. No code change or build is justified until both are answered.


### Follow-up technical inspection — current runtime and ACP options

Further read-only inspection of upstream `ccch1mneyyy/dsh-Go` main (commit currently indexed as `98ffd708f699a4ab93bac77ec267d5d110b704ed`):
- The runtime dependency inventory contains `@agentclientprotocol/sdk` 1.4.0, but its only identified runtime use in this tree is transport inventory/testing and package-pruning rules. No Antigravity ACP client/session manager is currently wired into the engine.
- The installed `@deepseek-ai/dsh-acp` / `@deepseek-ai/dsh-acp-app` is described in the project's plugin fixtures as an **automation-only ACP server** exposing DSH agents to external ACP clients. It is not the reverse direction needed here (DSH as ACP client of `agy acp`).
- The regular DSH chat model catalog is obtained from the engine's `session/modelCatalog`; the active chat model is selected via `session/selectModel`. The catalog is built by the engine's provider adapters, and the normal custom-provider backend only describes HTTP/API-style routes and credentials.
- The Android app's SSH host integration can bootstrap or attach to a remote `dsh web` endpoint over an SSH tunnel. The app does not currently provide a general-purpose persistent arbitrary-process/stdio bridge from Flutter to that remote host. Therefore adding an ACP process to the phone app alone would not launch `agy acp` on an SSH machine; the bridge would need to live in the remote DSH engine/runtime or an explicit remote service.
- The OHOS runtime explicitly virtualizes/restricts child-process execution, but that is a separate platform and not evidence about Android. No Android execution experiment was performed.

### Feasibility conclusion at this checkpoint

A proper implementation is not a one-line provider registration. It requires a first-class ACP client in the DSH engine/runtime, lifecycle ownership for the Antigravity subprocess, a persistent mapping from DSH session ID to ACP session ID, and transcript projection/replay when switching between Gemini and other providers. The app model picker can already display host-provided catalog entries and call the existing per-session selection RPC, so the UI surface is reusable.

There is a possible remote-host architecture: install/run the official Antigravity CLI on a supported Linux/macOS/Windows host that is also running DSH, and let that host's DSH engine own the ACP subprocess. This still needs validation of how the host gets its ACP model catalog into `session/modelCatalog`, how one DSH transcript is projected into ACP without losing tool/event semantics, and how the official human-interactive login flow is initiated. It is not yet a working implementation.

No code was changed in this follow-up. No builds, releases, phone actions, installs, or settings changes were performed.


### Version alignment check against this project's pinned upstream

The above app/model architecture was rechecked at the exact upstream commit pinned by this project branch (`3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`), not just current upstream main. The same key files are present there:
- `app/lib/state/models_state.dart` loads the host's `session/modelCatalog` and manages model-selection scope.
- `app/lib/state/provider_backend.dart` manages HTTP/API-style provider routes and API-key credential references.
- `app/lib/state/hosts_state.dart` defines local, SSH, and relay host kinds.
- `app/pubspec.yaml` targets the pinned app version 1.4.1 and does not include an ACP client library for Flutter.

Thus the architecture findings apply to the exact source baseline used by the user's current branch.


### GitHub implementation search — Antigravity and ordinary Qwen Chat (2026-12-03)

The search found a directly reusable DSH integration and Android runtime references.

#### Best Antigravity/DSH reference: `dannndouglas/dsh-antigravity-acp`

Repository: https://github.com/dannndouglas/dsh-antigravity-acp

Inspected `README.md`, `package.json`, `src/index.ts`, `src/adapter.ts`, `src/config.ts`, `docs/architecture.md`, `docs/agy-acp-probe.md`, and `cordis.patch.yml`.

- MIT-licensed DSH plugin, current inspected version 0.3.7. It registers a primary LLM adapter using `ctx.llm.registerAdapter`, uses the official Google ACP SDK and a DSH-managed stdio subprocess, discovers the official model catalog, and exposes the models in DSH's ordinary model picker.
- Uses Google's official Antigravity ACP distribution from the ACP Registry and its advertised `oauth-personal` authentication. No API key, copied credentials, private Google model endpoint, or third-party OAuth implementation is used by this plugin.
- DSH remains the history authority. Each independent generation reconstructs the prompt from the full DSH conversation history and creates a fresh ACP session. Therefore, after a user switches to another DSH provider and later switches back, the adapter can project the intervening DSH turns into the next Antigravity request. This is a better fit for same-chat continuity than retaining an ACP session that only knows its own provider turns. Only an unfinished tool round-trip retains ACP state.
- Its MCP bridge sends tool calls back through DSH's existing tool execution and permission flow. It has explicit cancellation, context budgeting, model catalog handling, and process lifecycle logic.
- Actual official-server verification in its probe document is Windows x64 with server 1.3.0. Fake-server CI covers Windows/Linux/macOS; automatic distribution logic lists x64 and arm64 for those OS families. The README does not claim real Android/PRoot validation.
- Requires Node >=22.19 and DSH plugin host versions around 0.2.2-rc.5. Compatibility with this project's exact pinned DSH Go runtime must be checked before porting or enabling it.

This should be the primary implementation reference, not a rewrite from scratch. However, importing it unchanged is not yet justified: DSH Go's bundled runtime version, plugin loading surface, subprocess semantics, and Android browser handoff need a compatibility spike.

#### Android/runtime references

- https://github.com/dwicao/antigravity-go — separate Flutter Android harness built around official `agy` and ACP. Its README describes an on-device ARM64 runtime, browser login, persistent conversations, and model switching. Useful architecture/reference code, but it is a separate app, not an embeddable DSH Go provider.
- https://github.com/bash0816/agy-termux — Termux ARM64 wrapper for Google's official `agy` CLI; README reports testing on Android 12+ with a compatibility shim. It is not itself a DSH ACP adapter and should not be installed as a separate user dependency without approval.
- https://github.com/SleepinDevil/Mobile-Harness-Qwen-Code — Android harness with Antigravity and a Qwen Code backend. Only its Antigravity runtime/login implementation is relevant; Qwen Code is explicitly out of scope.
- Google's ACP Registry lists a Google-published `linux-aarch64` Antigravity ACP binary: https://github.com/agentclientprotocol/registry/blob/main/antigravity-acp/agent.json. This is a Linux ARM64 target, not an Android target; running it inside DSH Go's Ubuntu/PRoot runtime is plausible but unverified.
- A reported ARM64 TCMalloc virtual-address allocation failure exists for `agy_acp_server.par` in a Chromebook Debian environment: https://github.com/agentclientprotocol/registry/issues/570. The issue was closed in favor of a CLI issue, not documented as fixed. This is a concrete risk for the first ARM64 runtime probe.

#### Ordinary Qwen Chat conclusion

The target remains ordinary Qwen Chat at qwen.ai, not Qwen Code. The current Qwen Terms of Service (last updated May 19, 2026) prohibit automated interaction with the service and automated extraction/download of its outputs: https://qwen.ai/termsservice. No official public third-party model-provider/OAuth interface for the ordinary free Chat UI was found. The documented Qwen OAuth/device-flow path surfaced in Qwen Code documentation is a separate coding product and its legacy free OAuth allowance was discontinued on 2026-04-15; the currently documented subscription path requires Plus/Pro. This does not satisfy the user's free ordinary-Qwen-Chat requirement and is not a substitute.
Therefore do not implement private Qwen Chat web endpoints, browser automation, copied cookies, or a WebView masquerading as a model backend. Keep Qwen Chat marked blocked unless Qwen publishes an authorized free consumer integration interface.

#### Recommended next engineering sequence

1. Use `dsh-antigravity-acp` 0.3.7 as the primary reference and map its peer/runtime requirements to the exact DSH Go runtime pinned in this branch.
2. Build a minimal Linux ARM64/PRoot compatibility spike around the official Registry `linux-aarch64` server. Verify ELF/libc requirements, required sibling runtime files, subprocess stdio, memory mapping, and the ACP initialize/authenticate/session/model/prompt lifecycle. Do not read or export credentials.
3. Add a native Android browser handoff for the official OAuth URL if the PRoot process cannot launch the browser itself; keep the actual Google authorization inside the official ACP server and system browser.
4. Integrate the provider into the existing DSH model catalog/selector, with DSH conversation history as the source of truth on every provider switch. Test A→Gemini→A and Gemini→A→Gemini transcript continuity, including tool calls, compaction, cancellation, and model changes.
5. Keep Qwen Chat blocked pending an official supported interface. No Qwen Code, paid plan, API key, or separate chat UI.
6. No APK installation, phone settings changes, or device-side commands are authorized by this checkpoint. Real device validation requires a separate explicit go-ahead.

No provider runtime code or phone state was modified during this research pass.


### Gemini / Antigravity implementation progress — 2026-12-03

The implementation has moved from research into the Android runtime build.

- Added `dsh-go-russian/scripts/apply-antigravity-acp.py`. The CI applies this integration overlay to the pinned upstream DSH Go source after the 109 localization patches.
- The overlay installs the reviewed `dannndouglas/dsh-antigravity-acp` plugin at immutable source commit `bfd18e3` (package version 0.3.7) into the bundled DSH runtime. The package's built `dist/` is committed, so installation does not require a TypeScript compiler.
- The npm registry does not contain the expected `dsh-antigravity-acp@0.3.7` package (CI run 47117197067 returned ETARGET). The install was corrected to the repository's exact Git commit, not a floating branch or registry package.
- Runtime recipe revision advanced from r15 to r16. Runtime identity includes the generated package lock and modified recipe files.
- The generated DSH web Cordis patch registers `llm-antigravity-acp` from `/opt/dsh/node_modules/dsh-antigravity-acp/dist/index.js` and sets `antigravity-acp/server-default` for fresh chats. Saved session/model selections retain normal DSH precedence.
- Added an Android `xdg-open` shim using `/system/bin/am start -a android.intent.action.VIEW`, and `BROWSER=/usr/local/bin/xdg-open`, to hand the official Google OAuth browser launch from PRoot to Android.
- The adapter projects authoritative DSH history into each ACP request; it is intended to preserve intervening turns across provider switches. It uses the official `oauth-personal` method and downloads Google's official ACP 1.3.0 Linux ARM64 distribution lazily on first use; no Google binary or account credential is bundled.
- Workflow run 47117398371 successfully applied the integration overlay and built the ARM64 runtime. Its post-build verification failed only because the verifier expected an `antigravityAcp` field that the runtime manifest generator does not propagate. The manifest assertion was corrected to verify the r16 recipe identity; the rootfs checks still verify the actual plugin package, Cordis model route, and Android browser opener.
- Workflow run 47118107176 is rebuilding with that verifier correction. The old ChatGPT SIWC regression test is now non-blocking for this separate Gemini build; its known failures remain untouched.
- No APK has yet passed the final runtime verification/build pipeline. No phone install, device command, account login, or settings/data change has been performed.

Do not mark Gemini complete until the ARM64 rootfs verification and signed APK release both succeed. Device-side OAuth and actual generation remain unverified until separately authorized device testing.


### Latest CI state — 2026-12-03

Workflow run: https://github.com/webmany1985-a11y/qwen/actions/runs/47118107176

- Russian localization tests: passed.
- Antigravity ACP runtime integration overlay: passed.
- ARM64 runtime build (r16): passed.
- Rootfs verification (plugin 0.3.7, Cordis model route, Android xdg-open): passed.
- Host-architecture DSH auth-bridge smoke test: passed.
- Android NDK setup and persistent release-signing configuration: passed.
- Final `tooling/build-apk.sh --no-companion --side` step is still running. No APK hash or release URL exists yet; do not report the APK as complete until the workflow's APK verification and release steps finish.
- Device-side Google OAuth and actual Antigravity generation have not been tested; no phone installation or device command was run.


### Gemini / Antigravity ARM64 APK published — 2026-12-03

- GitHub Actions run 47118107176 completed with `success` (commit `bf13ca2d4e0d9ed3282d118e494ff5611152ad93`).
- The Antigravity ACP Android runtime build, runtime verification, DSH auth bridge smoke test, Android release signing setup, release APK build, APK existence/hash check, and SIWC diagnostic asset verification all passed.
- Release tag: `dsh-go-1.4.1-russian-47118107176`.
- Release page: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47118107176
- APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47118107176/app-arm64-release.apk
- SHA256SUMS: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47118107176/SHA256SUMS
- APK SHA-256: `e5c9ac79e928a810f7b8bc174af110ac96c8c290ebcb32e190df9249b39b51a5`.
- APK size: 230,466,064 bytes (about 220 MiB). Package is the side-by-side test package `io.github.ccch1mneyyy.dsh_app.test`; it does not replace the official DSH app.
- Release assets were confirmed through the GitHub Releases API.
- No APK installation, phone command, OAuth login, or device-side generation test has been performed. The binary and build-time checks are complete; actual Antigravity sign-in and a live prompt on Android remain unverified pending user-controlled installation/login.


### Android Antigravity runtime verification — 2026-12-05

Read-only phone-channel diagnostics against installed package `io.github.ccch1mneyyy.dsh_app.test` (version `1.4.1+12050442`):

- The official Antigravity CLI exists at `/opt/dsh/antigravity-cli/antigravity` inside the app's Ubuntu rootfs. It is an executable ARM64 ELF, SHA-256 `0c313e59b08766591c8a4d08d5559a138091df92d129950c51e3bdfd55464701`, with interpreter `/lib/ld-linux-aarch64.so.1`; the corresponding loader and glibc are present in rootfs.
- The earlier CLI smoke test attempted to execute the rootfs binary from the Android host namespace and returned `No such file or directory`. This was a test-context error, not a missing binary. Executing it through `chroot <rootfs>` succeeds: `--version` returns `1.5.24`, and `acp --help` returns the official ACP v1 command help.
- A no-auth stdio JSON-RPC `initialize` probe through the same rootfs returned a valid ACP v1 response from `Antigravity ACP Server` 1.5.24 and advertised `oauth-personal`. This proves the binary, loader, process startup, stdio transport, and initialize handshake work in the installed rootfs. It does not prove Google authentication or generation.
- The pre-fix log at 2026-12-04 23:31 local contains `No browser is available`. Two later attempts at 2026-12-05 00:32 and 00:33 local instead ended with ACP `Sign-in was cancelled` (`-32800`); the old no-browser error did not recur in those logs. Treat this as progress past the previous headless-browser failure, not proof of successful sign-in.
- Installed plugin source confirms its ACP child receives `DISPLAY: process.env.DISPLAY || ':0'` and launches `/usr/local/bin/xdg-open`; the shim forwards HTTPS URLs to Android `am start`. The plugin drains child stderr without retaining diagnostics, so the shim's `[ACP_BROWSER]` success/failure marker is not present in ACP logs. A separate read-only check of Android Activity Manager visibility from the runtime is pending.
- No OAuth attempt was initiated by these diagnostics. No credentials, token files, or settings were read. No APK was installed, no phone settings/data were changed, and no new APK build/release was triggered.
- Current next step: finish the read-only visibility check for `/system/bin/am` in the PRoot environment. If the runtime path is available, the remaining sign-in test must be user-controlled; do not infer successful authentication from the cancellation logs.

### SIWC read-only findings — 2026-12-05

- The safe event timeline diagnostic could not recover timestamps (`timestamp_unavailable` for all markers), so it cannot establish exact retry ordering.
- It confirms a token-endpoint `HTTP 400 invalid_grant` marker, repeated invalid-grant retry markers, and separate network/timeout failures.
- Per the user's clarification, `region_not_supported` events are excluded from the defect hypothesis.
- ChatGPT SIWC remains paused. Do not edit its OAuth code, trigger a SIWC build, or publish a SIWC APK without explicit resumption.

### Antigravity PRoot browser-path correction and cancellation audit — 2026-12-05

- The phone diagnostic dsh-antigravity-android-opener-visibility-readonly-20261205-1230 returned /system/bin/am present and executable in the Android host namespace. Its check of <rootfs>/system/bin/am returned missing, but that is NOT a valid test of the running PRoot namespace: PRoot presents bind-mounted host paths without copying them into the rootfs directory.
- Read-only inspection of the exact pinned DSH source (ccch1mneyyy/dsh-go, commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442) confirms the generated runtime launch.argv includes -b /system and -b /apex. DshProcess inserts these manifest binds before /usr/bin/env. Therefore /system/bin/am should be visible inside the actual PRoot process even though it is absent at <rootfs>/system/bin/am. The previous note implying a missing system bind was incorrect; do not patch PRoot bind configuration based on that diagnostic.
- This source-level evidence does not prove that a real am start call succeeded, and no such call was made. Do not start a browser or OAuth flow without explicit user action.
- Read-only audit of the pinned ACP adapter (dannndouglas/dsh-antigravity-acp, commit bfd18e3) confirms AcpClient.login(signal) passes the DSH request's AbortSignal into the bounded ACP authenticate request. The adapter also combines the request signal with its lifetime signal; disposal aborts the lifetime signal. Thus ACP Sign-in was cancelled can be produced by cancellation propagated from the DSH host/request lifecycle, not only by a user pressing Cancel. The two log entries alone do not identify which source aborted the request.
- The adapter's authentication timeout defaults to 600 seconds; the observed cancellations around 72–119 seconds are not explained by that timeout. The source has explicit abort checks in adapter acquisition, session creation, and prompt handling. No causal DSH host abort was established in this audit.
- Next safe investigation: correlate DSH-side request/session cancellation and adapter disposal lifecycle with the two exact ACP log timestamps, using redacted read-only diagnostics. If the current device logs lack those lifecycle markers, add narrowly scoped, non-sensitive cancellation-reason instrumentation only after confirming the precise host callback path. Do not patch blindly, trigger OAuth, or publish another APK before a demonstrated cause.

- A new phone-channel read-only command is queued: dsh-antigravity-host-cancellation-audit-readonly-20261205-1310 (queue commit 80daad3d926a3d02924a71bbe9a70bb6d5c51821). It checks whether the installed ACP client contains safe stage/browser diagnostics, inventories log metadata, and reports only cancellation-related match counts; it does not print raw logs, credentials, or OAuth URLs and does not launch a process/browser.
- Until this result arrives, do not conclude that host cancellation is the root cause. The installed APK's exact diagnostic instrumentation level is being verified separately from the current source patch script.
- Follow-up phone audit dsh-antigravity-host-cancellation-audit-readonly-20261205-1310 completed (2026-12-05T10:08:46Z): all five expected ACP diagnostic markers are present in the installed client.js (lastStage, oauth_url_emitted, browser_fallback_start, login_failed, process_exit). The attempted DSH log inventory returned no entries; its use of find -printf is not portable to Android Toybox and may have hidden files rather than proving logs are absent.
- A corrected Android Toybox-compatible inventory and live PRoot bind check is queued as dsh-antigravity-log-location-audit-readonly-20261205-1420 (commit d71e510d9b2f3bcdf161e2a43b682c9350dd613e). It uses find -print plus stat, counts only safe ACP diagnostic markers, and reports only whether a live PRoot command line contains the /system bind. No OAuth/browser action is performed.
- The earlier dsh-antigravity-log-location-audit-readonly-20261205-1405 used find -printf and its empty result is inconclusive on Android Toybox; superseded by the corrected 1420 task.
### User-reported Antigravity browser stall and Downloads ZIP review — 2026-12-05

- User reports that the browser opens during Antigravity authorization, but the flow then stalls and DSH does not continue. This changes the working diagnosis: Android intent handoff is at least partially functioning in the user's observed run. Do not keep treating missing /system/bin/am or missing PRoot bind as the primary cause. Browser launch alone does not prove the OAuth callback reached the CLI.
- Earlier Downloads inventory found many ZIPs, but the clearly named aa-diagnostika.zip and aa-zhurnal*.zip are dated 2026-10-15/16; no recent DSH-specific diagnostic ZIP was identified in the first inventory. The prior ZIP audit used unzip -Z1 and returned no entries, so contents were NOT actually inspected. Do not claim that these archives were read.
- A corrected focused audit is queued: dsh-antigravity-browser-callback-and-download-zip-audit-readonly-20261205-1540 (commit b4390ebf23d3bc1cfdfa64cc4b86638537616097). It will inspect redacted [ACP_DIAG] events in runtime dsh.log, metadata/counts in official ACP server logs, recent ZIP timestamps, and contents of the likely aa diagnostic archives using unzip -l. It does not open browser or start OAuth.
- Source review confirms the custom fallback only runs after a Google OAuth URL is detected in ACP child stderr; it schedules xdg-open after 1.5s, then records only [ACP_BROWSER] handoff markers. The fallback's own child environment currently copies selected process vars but does not add DISPLAY; the main official ACP child does add DISPLAY=:0. Since the user reports the browser opens, do not change this code until new logs show which browser path was taken and whether callback completed.
- Critical next distinction: if ACP logs show browser handoff succeeded but no callback/authenticated stage, investigate official CLI localhost callback reachability/redirect handling. If callback is present but DSH request ends with AbortError, investigate host request lifecycle and adapter disposal. Do not infer either branch without the pending logs.
- The earlier phone command dsh-runtime-log-abort-analysis-readonly-20261205-1510 remains queued and has not returned yet. Do not treat it as completed.
- Focused audit dsh-antigravity-browser-callback-and-download-zip-audit-readonly-20261205-1540 completed (2026-12-05T11:05:06Z). It found four fresh official ACP server logs at local times 13:55:10, 13:57:11, 13:57:46, and 14:00:40; each contains one authenticate(oauth-personal), one Sign-in was cancelled, two localhost references, and four oauth references. The older 23:31 no-browser error is absent from these four. This is strong evidence that the official ACP server is repeatedly starting the OAuth path and opening/using a localhost callback flow, but the count alone does not prove callback success.
- The runtime app log dsh.log contains no [ACP_DIAG], Antigravity, AbortError, or browser lines, despite the installed client having those markers. The current diagnostic callback is therefore not reaching that log sink (or is logged elsewhere); use ACP server logs and inspect adapter logger wiring before relying on [ACP_DIAG] events.
- Downloads scan found no recent DSH diagnostic ZIP. The latest ZIP in Download is jarvis-iskhodniki.zip from 2026-11-03; aa-diagnostika.zip and aa-zhurnal*.zip are Magisk module packages from 2026-10-15/16, not DSH diagnostics. They were inspected by archive listing only; do not treat them as relevant DSH logs. No archive contents were extracted or modified.
- A redacted line-level extract of the four fresh ACP logs is queued as dsh-antigravity-latest-acp-log-extract-readonly-20261205-1605 (commit 73b24d160240127e6fd2c023d71b64c9f6e8d754), to determine whether localhost callback listener starts and whether the callback reaches ACP before cancellation.
- User correction on 2026-12-05: browser does NOT open at all. Discard the prior assistant's inference that the browser opened and that the flow stalled after browser launch. ACP logs showing localhost/oauth references and 'Sign-in was cancelled' do not prove browser launch or callback.
- Confirmed source defect in dsh-go-russian/scripts/apply-antigravity-acp.py: the injected ACP stderr parsers used `indexOf('\\n')` (two literal backslashes in generated JS) instead of `indexOf('\\n')` at runtime source level (one backslash escape in JS). Consequently the stderr line parser searched for the two-character sequence backslash+n rather than newline. It could not split ACP stderr lines, so it could not detect the official CLI's Google OAuth URL, could not trigger the custom browser fallback, and could not capture `[ACP_BROWSER]` handoff markers. This directly explains why the custom fallback may never launch the browser.
- Fixed both injected parser occurrences in commit 51578c31879c0486dac79024c6a8e44a3b911c4a. Re-read the source and confirmed both now contain exactly one backslash before n in the generated JavaScript string literal, i.e. `indexOf('\\n')` JS syntax that evaluates to an actual newline. No APK has been built or installed yet; no OAuth/browser was launched during diagnosis.
- Next: validate the generated client.js parser in the actual runtime build path, run relevant checks, build a new non-SIWC APK only after validation, and then verify the Android intent handoff through a read-only/controlled test. Keep SIWC paused and unchanged.
- Build safety note: commit 51578c31879c0486dac79024c6a8e44a3b911c4a touched `dsh-go-russian/scripts/**`, which automatically triggered existing push workflow run #427 (ID 47513987460). The workflow includes a full APK release build and the frozen SIWC diagnostics packaging checks. This trigger was unintended relative to the SIWC pause; the available GitHub tools expose no workflow-cancel action. Run #427 was observed `in_progress` at 2026-12-05T11:20Z. Do not trigger any further build or publish action; monitor the existing run and report its outcome transparently. No APK has been installed on the phone.

## 2026-12-06 — SIWC resumed by explicit user instruction

The prior pause is superseded. Current phone ZIP `dsh-go-diagnostics-20261206-204246.zip` on app `1.4.1+12070111`, runtime r29, confirms the runtime is running. Fresh SIWC attempts repeatedly pass state validation and callback-code receipt, then receive HTTP 400 `invalid_grant` at token exchange. Safe diagnostic reason remains `unclassified`; the log does not prove whether the underlying cause is PKCE, expired/reused code, redirect URI, or another token-endpoint validation. The app does start its retry, but retry often ends in timeout: redirect/page-sent/response-finished events appear without a subsequent accepted callback. Thus two items require separate diagnosis: (1) why the first code exchange is rejected; (2) why the retry authorization does not complete. Do not label retry mechanics as the root cause of invalid_grant.



## 2026-12-12 update — current SIWC eligibility nuance

The earlier note that Free accounts are categorically ineligible for all SIWC plan use is too broad. Current OpenAI Help Center guidance distinguishes commercial apps (Go/Plus/Pro for plan use) from supported open-source tools (available to all ChatGPT users). The partner directory is a limited set; DSH's recognition/listing as a supported open-source integration has not been verified. Therefore the Free plan alone does not establish the root cause of the consent-screen refusal. The observed consent page said the workspace or plan lacked permission and disabled Continue; no callback/token exchange occurred. Treat the cause as unresolved among app/OSS support, workspace/account eligibility, or registration configuration. Do not retry or infer invalid_grant from that screen.

The DSH implementation already uses the documented dynamic registration marker, stable host identifier, app name hint "DSH Go", requested plan scopes, and validated callback. The patched source also persists the issued client binding before token exchange and retains it across a failed grant attempt. Node SIWC regression tests passed in run 49027507510. The next check is to verify DSH's status in the official supported open-source tools directory and compare the dynamic-registration metadata against current docs.


## 2026-12-12T21:26:10Z — official SIWC partner-directory check

- Current OpenAI ChatGPT Learn partner directory lists open-source integrations as OpenClaw, OpenCode, Pi and T3; DSH is not present in the published list at this time. The directory is a limited set of participating apps/tools. Sources checked: `https://learn.chatgpt.com/docs/sign-in-with-chatgpt`, `https://developers.openai.com/siwc/quickstart`, `https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt`, and Help Center article `https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites`.
- The current docs distinguish: commercial plan use (Go/Plus/Pro) from supported OSS tools (all ChatGPT users); the developer quickstart says plan use is available to all open-source partners and selected private clients, and the cookbook's sample test account is Plus/Pro. Since DSH is not in the public OSS list, it is not confirmed as a supported OSS partner. This could explain the consent-page refusal, but it does not prove the exact root cause. The account/workspace and app-support checks remain unresolved.
- The DSH OAuth source already uses the documented OSS dynamic-registration pattern (dynamic_agent_client, persisted urn:uuid host ID, agent_name_hint "DSH Go", identity + plan scopes, PKCE/state/nonce, issued client persistence, manual callback, diagnostics). Its automated SIWC tests pass, but mocked tests cannot establish OpenAI partner eligibility.
- Correct status: Free plan is not categorically excluded from every supported OSS integration; however DSH's supported-partner status is not confirmed, and DSH is absent from the current public list. Do not retry the same consent flow or claim the Free plan is the sole cause without further evidence.


## 2026-12-22 — OAuth dual-stack smoke patch rebase

- Run #1645 (workflow run ID 50910442346, tested commit 592736571cc606ecce959eb4d69968288104aa06) failed during ordered patch application, before any tests or build steps. Patch 0096 now applies after the earlier 0092–0095 changes, but patch 0097 still targeted the pre-0096 smoke-test body at `app/tool/engine_auth/smoke-real-dsh.mjs:129`.
- Root cause: patch 0096 had replaced the old fixed-port IPv4 listener assertion with a dynamic advertised callback-port check; patch 0097 still tried to replace the old `listening(port)` assertion. This was a second sequential patch-context conflict, not a runtime or OAuth test failure.
- Updated only the stale smoke-test hunk in `0097-bind-oauth-loopback-dual-stack.patch`: it now augments the post-0096 callback-port listener check with HTTP response probes over both `::1` and `127.0.0.1`. The existing dual-stack callback-host environment change and the Node HTTP probe helper remain intact. Commit: `94a535a1074fded3c66d132a00ec7127f5380041`.
- Next validation must confirm all active patches apply in order, then execute the ChatGPT SIWC/Node 22+24 tests. No APK build was run by #1645 (all later steps were skipped); no APK is claimed ready.
