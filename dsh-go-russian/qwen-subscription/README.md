# Qwen Account Subscription prototype

Source bundle: inbox/qwen-subscription-prototype-20261211.tar.gz
SHA-256: c9be136baf0972bb6fc32299b3c192e8b1d203585adf90715b749d220b1355bd
Archive size: 11,394 bytes; contents: qwen-subscription.mjs, qwen-subscription.test.mjs, README.md.

The prototype implements Qwen Account device-code OAuth, Plus/Pro entitlement gating, dynamic model discovery, token refresh, a loopback-only OpenAI-compatible SSE proxy, cancellation, and Qwen 402 quota-reset metadata. It does not launch Qwen Code or scrape the Qwen Chat web UI.

Local Node test result: 9 passed, 0 failed (Node 24.22.1). No live Qwen account sign-in or inference was performed. DSH appAuth/UI integration is not yet wired; this archive is a tested backend prototype, not a release artifact.
