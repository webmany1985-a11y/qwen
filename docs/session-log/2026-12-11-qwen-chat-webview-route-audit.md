# Qwen Chat account route — source audit and DSH WebView candidate

Date: 2026-12-11 UTC
DSH repository: webmany1985-a11y/qwen
DSH branch: dsh-go-russian-integration
DSH HEAD before this audit: da309c40591bb695e0e6561052767b9334ba7de5
Pinned DSH Go upstream: ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442

## Product and plan evidence

- The target remains Qwen Chat / Qwen Studio consumer chat, not Qwen Code and not QwenCloud/ModelStudio developer billing.
- The App Store listing "Qwen - Alibaba AI Assistant" (app id 6757738627; developer shown as NTH POWER GLOBAL TECH SINGAPORE PTE. LTD.) advertises Free plus Lite, Plus and Pro purchases. Its description states 400, 2,000 and 10,500 monthly credits for the paid tiers. This confirms paid tiers in that Qwen-branded mobile app listing; it does not, by itself, prove that the exact same entitlement/catalog is exposed by chat.qwen.ai or that those credits map to Qwen Chat web inference. Keep the product/account linkage unverified.
- Qwen's official download landing page presents mobile App Store/Google Play routes. The exact relationship among Qwen Studio web, the newer Qwen mobile app and the paid app tiers still needs a same-account UI check; do not merge these products silently.
- The official Qwen Code docs at QwenLM/qwen-code commit 7bdee4b1cbe584a3f54a0bfcd5b69a4c05186fd1 say Plus/Pro subscriptions from chat.qwen.ai authorize Qwen Code and Agent through Qwen OAuth. Its device flow requests scope model:invoke profile:read; the membership inference route uses https://api.qwen.ai/compatible-mode/v1, refreshes tokens and fetches an account model catalog. This is a separate Code/Agent route and is explicitly NOT accepted as the Qwen Chat provider or as a replacement for Qwen Chat Free. Do not implement Qwen Code/Serve as the Qwen Chat solution.
- Public Qwen Chat catalog snapshots at https://chat.qwen.ai/api/models and /api/v2/models list qwen3.8-max, qwen3.7-plus and qwen3.7-max with is_visitor_active=true and access_control=null. The web snapshot is stale (the search cache reports a four-month-old crawl) and conflicts with newer Qwen product/model announcements such as Qwen4-Max. It proves only that a public visitor catalog endpoint exists, not that it is current, account-entitled or an inference contract. Do not hardcode this snapshot as the live DSH catalog.
- QwenCloud's December 2026 model changelog includes qwen4-max and other newer models, but that is the developer platform catalog and must not be copied into the consumer Qwen Chat catalog.

## Browser UI gateway research

Repository: https://github.com/yuga-hashimoto/qwen-chat-gateway
Inspected main commit: bb47eedfe97cb4590077c9ed02df00d592e782b2 (last commit 2026-06-02)
License: MIT.

The project controls the visible Qwen Chat web UI through a persistent Playwright browser profile. It expects a person to complete login in the browser, preserves that browser profile, and stops when a challenge/CAPTCHA is detected rather than solving it. It does not need DSH to read or export the user's Qwen session cookie/token. This is a technically relevant UI-automation candidate, not an official API contract.

Important limitations found in the actual source:
- BrowserSession launches a desktop Chrome/Edge executable with Playwright persistent context. It does not run directly inside the DSH Android app.
- QWEN_BROWSER_HEADLESS defaults to true in src/config.ts, despite the README's visible-browser wording. Any DSH adaptation must explicitly keep the user-visible WebView/browser visible for sign-in and challenge handling; no stealth, fingerprint spoofing, CAPTCHA solving or WAF bypass.
- src/server/routes.ts returns a static /v1/models list (qwen-web, qwen-web-image, qwen-web-video), not the signed-in account's actual model picker.
- The chat request schema accepts stream, but the route does not use it: it waits for gateway.chat() to return a completed text and emits one JSON response. There is no incremental SSE stream.
- There is no request cancellation propagation to the page's stop-generation control.
- The route flattens all messages into one prompt string; it does not map DSH session IDs to persistent Qwen conversations or verify session/history behavior.
- It does not expose account plan, current entitlement, quota balance, reset window or usage attribution.
- The single-request queue and default 60-second minimum interval are conservative and not a DSH production transport.
- The project has no live test evidence for current December 2026 Qwen UI selectors; its main branch was last committed in June 2026.

## DSH Android feasibility

Pinned DSH Go already includes webview_flutter, unrestricted JavaScript in WebViewPage and JavaScriptChannel bridges. app/lib/app.dart has a root Stack builder suitable for a persistent host. The custom provider layer supports OpenAI Chat Completions routes, and the engine ModelClient consumes streaming deltas and supports request cancellation. Therefore a DSH-native bridge is technically plausible:

1. A persistent Flutter WebView host loads chat.qwen.ai and keeps the normal WebView cookie jar on-device. The user manually signs in; credentials/cookies are never copied into Node, logs or provider settings.
2. A loopback-only local HTTP bridge (127.0.0.1, random local bearer) exposes /v1/models and /v1/chat/completions to the local DSH engine. It must not bind to LAN or remote hosts.
3. The WebView performs visible UI actions and reports DOM changes through a JavaScriptChannel. The local bridge converts those changes to OpenAI-compatible SSE deltas and forwards cancellation to the visible page's stop control.
4. Model discovery must read the live signed-in UI picker, not reuse the stale public catalog. Plan/credit/quota data must be reported only if the visible account UI exposes it and can be parsed reliably.
5. The initial stateless design can replay the complete DSH messages array into a fresh Qwen Chat conversation per request; this avoids pretending that a Qwen browser session ID equals a DSH session ID. It is inefficient and must be measured. A persistent conversation mapping requires an explicit stable DSH request/session identifier and regression tests.
6. Native Qwen Chat UI tools are not automatically equivalent to DSH tool-calling. The first adapter must declare its actual capabilities and must not fabricate OpenAI tool_calls.

This is a candidate architecture only. No DSH source was changed in this audit, no account was signed in, no prompt was sent, no quota was consumed and no device setting was changed. The Android WebView bridge, current selectors, live model picker, streaming, cancellation and plan/usage attribution remain unimplemented and unverified.

## Evidence classification and next action

- Qwen Chat Free: product confirmed; public visitor catalog snapshot found; no DSH-compatible inference route yet. Visible WebView bridge is the next implementation candidate.
- Qwen mobile app paid tiers: detected in the App Store listing; relationship to the exact web account entitlement and Qwen Chat web model catalog is not yet verified.
- Qwen Plus/Pro Qwen Code OAuth: official adjacent Code/Agent entitlement, explicitly out of scope as a substitute for Qwen Chat.
- QwenCloud/ModelStudio: developer billing, not a consumer-plan substitute.

Next implementation increment: add a DSH-native, loopback-only WebView bridge proof of concept with manual login, visible page, dynamic UI model discovery, true SSE, cancellation and explicit capability/usage status. First add source tests and a focused CI run; build one APK only after the package of changes is complete. Do not install it or alter the phone without explicit user approval.


## CORRECTION — visible Qwen WebView gateway is research-only, not an implementation candidate (2026-12-11)

The earlier recommendation for a DSH WebView + DOM/SSE bridge is superseded. The inspected yuga-hashimoto/qwen-chat-gateway automates the Qwen Chat UI and extracts generated model text from the page. Qwen's current Usage Policy expressly lists reverse engineering and model scraping among prohibited attempts to bypass safeguards/restrictions:
https://chat.qwen.ai/legal-agreement/usage-policy

Therefore do not implement that gateway's DOM extraction or automated response relay in DSH. The MIT license of the wrapper does not override Qwen's service policy. A plain user-operated browser surface that does not read/extract model output is a different product surface, not a DSH inference provider.

The Qwen Chat Free product and mobile-app paid tiers remain detected, but no permitted DSH account-based inference route has been verified. Qwen Code/Serve remains a separate product and is not a substitute. Developer API billing is also separate from consumer Chat quota. Continue researching Qwen Chat for a documented/authorized account route; do not use private inference endpoints, browser-session scraping, model-output DOM extraction, or copied session credentials.
