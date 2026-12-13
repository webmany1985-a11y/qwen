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

## Resumption checkpoint — 2026-12-13

The Qwen Account Plus/Pro prototype is being resumed as the active engineering task, separate from the ChatGPT SIWC diagnostic branch of work. The exact starting state and artifact hashes are recorded in `docs/session-log/2026-12-13-qwen-account-subscription-resumption.md`.

Next validation is intentionally test-only: verify the pinned-upstream transform, archive checksum, Node OAuth/proxy/AuthBridge suite and Flutter wire-model test. This marker must not package or publish an APK. Passing these tests will establish source integration only; it will not establish that Qwen accepts DSH as an OAuth client or that live account inference works.


## Source audit artifact

The test-only workflow now uploads the exact adapter module extracted from the pinned prototype archive as a short-lived CI artifact. This is for direct protocol/source review against the current official Qwen Account Subscription implementation; it does not change APK packaging or enable live account requests.


## Recovery hardening

The transform now persists a completed device-code token pair before the membership/userinfo lookup. If userinfo is temporarily unavailable, the grant remains available for a later status refresh; the recovered membership update is guarded by the current access token and persists the account subject. Failed model-catalog route setup stops the loopback proxy. Dedicated Node regressions cover both cases.


## Android package validation

The workflow marker [qwen-subscription-apk] applies the same Qwen Account Plus/Pro adapter, runs the Qwen OAuth/proxy/AuthBridge and Flutter model regressions, builds the arm64 APK, and verifies that the Qwen adapter is present in the packaged Flutter assets. It uploads a CI artifact only: it does not publish a release or install anything on a device.


The real-DSH auth smoke overlay also mounts the Qwen adapter module required by the static auth index import and expects the Qwen provider to appear signed out on a fresh home. This guards against a false `appAuth/list not found` caused by an incomplete smoke fixture.


The smoke-fixture copy and fresh-provider expectation are validated in the source-only run before another APK build.


Rebuild the Android arm64 artifact after the smoke-overlay correction; the source-only transform validation passed.
