# Qwen Account Subscription integration candidate

Backend prototype archive: `inbox/qwen-subscription-prototype-20261211.tar.gz`
SHA-256: `c9be136baf0972bb6fc32299b3c192e8b1d203585adf90715b749d220b1355bd`
Archive size: 11,394 bytes (Node module, its 9-test suite, README).

The adapter uses Qwen Account device-code OAuth and the published OpenAI-compatible account endpoint. It is for Plus/Pro only; Free and Lite are not eligible. It does not launch Qwen Code, use QwenCloud billing, or scrape the Qwen Chat UI.

`apply-qwen-subscription.py` applies the DSH appAuth bridge, local loopback provider route, Subscription enum/status/UI and EN/ZH/RU strings to the pinned source tree. It fails closed on source-anchor drift and verifies the archive SHA-256.

Integration regressions:
- `qwen-subscription-bridge.test.mjs`: AuthBridge plan listing, loopback route ownership/removal, unsupported usage, device-code handoff and completion.
- `qwen_subscription_test.dart`: provider wire ID and plan-status parsing.

The marker `[qwen-subscription-tests]` is test-only: it applies the transform and runs Node/Flutter tests but skips APK packaging. No live Qwen account sign-in or inference has been performed. The public OAuth client ID identifies Qwen Code; no DSH-specific OAuth registration or live DSH client acceptance is established.
