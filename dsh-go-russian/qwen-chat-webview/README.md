# Qwen Chat WebView prototype — REJECTED / DO NOT INTEGRATE

This directory is retained only as historical research evidence. The visible-WebView DOM/SSE approach is **not an approved DSH provider implementation** and must not be copied into runtime or APK builds.

The inspected gateway automates the Qwen Chat UI and extracts model output. Qwen's Usage Policy identifies scraping/model-output extraction and reverse engineering as prohibited. The previous transform and Flutter protocol test are retired. The build workflow no longer invokes them, and the transform script now exits immediately if called.

The active Qwen engineering direction is separate: Qwen Account Plus/Pro device-code OAuth and the published OpenAI-compatible account endpoint described in:

- `dsh-go-russian/qwen-subscription/README.md`
- `docs/session-log/2026-12-11-qwen-account-subscription-oauth-route.md`
- `dsh-go-russian/inbox/qwen-subscription-prototype-20261211.tar.gz`

That paid route is not Qwen Chat Free, does not bundle Qwen Code, and is not yet wired into DSH appAuth/UI/runtime. Do not revive the WebView/DOM bridge.
