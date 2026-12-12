# ChatGPT anonymous — final runtime validation

Date: 2026-12-12T21:24:30Z  
Repository: webmany1985-a11y/qwen  
Branch: dsh-go-russian-integration  
Tested source SHA: fde6fb5146e5820f8e493b9b7390240a712473b6

## CI result

Workflow: [49027507510](https://github.com/webmany1985-a11y/qwen/actions/runs/49027507510) — SUCCESS.

- ChatGPT anonymous Flutter protocol and local loopback bridge: 21/21 passed.
- Node OAuth/SIWC: 89 tests, 88 passed, 0 failed, 1 skipped.
- Provider diagnostics: passed.
- Russian localization regression suite: passed.
- DSH auth bridge smoke and runtime upgrade-path contract: passed with synthetic test fixtures; not a real account login.
- ARM64 Android runtime build: passed.
- APK build/upload/direct-download steps: skipped by runtime-only marker.

ARM64 integrated source artifact: dsh-go-russian-upstream-integrated.zip  
Artifact ID: 16639396983  
Artifact ZIP SHA256: 3d1b19f839870e3d7ba1ea918b3455d9195c8621b7102238e084884de9dd9df8

This artifact is an integrated source/runtime tree, not an APK.

## DSH bridge behavior verified locally

Mock-only HTTP integration tests exercise:
- bearer authentication and /v1/models output;
- distinct upstream 403 and 429 mapping;
- function-tool rejection before any upstream POST;
- SSE assistant text translated to OpenAI Chat Completions chunks and [DONE];
- status transitions from unverified to upstream error and back to success after a successful turn.

The provider UI no longer implies that model-list access proves inference is available.

## Live endpoint evidence

- GET /backend-anon/models: HTTP 200 from the CI runner; five models were returned in run 49025020789: gpt-5-6, gpt-5-6-mini, gpt-6, gpt-6-mini, auto.
- One POST /backend-anon/conversation: HTTP 403, category forbidden_or_ineligible, detail "Unusual activity has been detected from your device. Try again later." correlation ID 6fbd9bc6-546d-4ca9-819f-279e2902e709.
- No retry was made. This response does not prove whether the cause is client identity, egress reputation, eligibility, or request validation. Root cause remains unknown.
- No Android-device inference was tested.

## SIWC status nuance

Current OpenAI Help Center guidance says anyone can sign in, commercial plan usage requires Go/Plus/Pro, and supported open-source tools remain available to all ChatGPT users. The directory is limited; DSH's supported-open-source status is not verified. The user's earlier consent screen showed workspace/plan permission unavailable and Continue disabled, with no callback or token exchange. This remains an unresolved app/OSS support, workspace/account eligibility, or registration issue. Do not state that Free is categorically excluded from every supported open-source integration.

The DSH SIWC implementation has dynamic client registration, stable host ID, app-name hint, requested plan scopes, PKCE/state/nonce validation, pending client-ID persistence, safe diagnostics, manual callback, and one invalid_grant retry. Node SIWC tests passed.

## Next steps

1. Verify DSH in the official supported open-source tools directory and validate the current SIWC registration metadata.
2. Keep anonymous POST probe disabled unless the server-side refusal changes through a legitimate supported route.
3. If SIWC permission becomes available, perform one controlled interactive browser test; do not infer success from mocked tests.
4. Build APK only after the next integration milestone; no device install without explicit approval.
