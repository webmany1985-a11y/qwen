# DSH ChatGPT provider checkpoint

Checkpoint time: 2026-12-12T21:28:00Z  
Repository: webmany1985-a11y/qwen  
Branch: dsh-go-russian-integration  
Current HEAD: df531bd0c775b378805b9a8c7730a17f1f8adc4f  
Latest source/CI-tested code SHA: fde6fb5146e5820f8e493b9b7390240a712473b6

## Goal and scope

Continue the approved DSH ChatGPT-first integration. The current work covers two distinct routes:
1. Anonymous Android protocol route at https://android.chat.openai.com/backend-anon.
2. Official Sign in with ChatGPT (SIWC) plan-use route.

Do not conflate their failures. The anonymous route has a live POST 403 unusual-activity response. The SIWC route has a browser consent/permission refusal before callback; no token exchange occurred.

## Implemented code

### Anonymous adapter and DSH bridge

- Node adapter modules under providers/chatgpt-anon/: protocol.mjs, request.mjs, api.mjs, transport.mjs, session.mjs, index.mjs, tests, README.
- Flutter DSH provider files under dsh-go-russian/chatgpt-anon/: protocol, client, runtime, page, protocol tests, runtime tests, model catalogue probe and one-shot generation probe.
- Installer: dsh-go-russian/scripts/apply-chatgpt-anon.py.
- Workflow: .github/workflows/dsh-go-russian-apply.yml.
- DSH registers an OpenAI Chat Completions-compatible loopback provider at 127.0.0.1. It sends a DSH-generated device UUID only. It does not impersonate official Android package identity, send a static Sentinel payload, or fabricate Play Integrity evidence.
- Request body bounded at 2 MiB; 30-second idle timeout; invalid UTF-8 and malformed SSE JSON fail explicitly; SSE supports CRLF/LF/bare CR in Node parser.
- Runtime status distinguishes route registration from verified inference. It shows generation unverified until a successful turn, shows upstream errors, and clears the error after a successful turn.
- Local bridge tests cover bearer authentication, /v1/models, upstream 403/429 propagation, unsupported function-tool rejection, SSE-to-OpenAI chunk conversion, and status recovery.

### SIWC

- Pinned DSH OAuth path uses dynamic_agent_client, persisted urn:uuid ext_agent_host_id, agent_name_hint "DSH Go", identity + plan scopes, resource parameter, PKCE, state/nonce validation, issued-client persistence, safe diagnostics, manual callback, and one invalid_grant retry.
- SIWC tests include callback lifecycle, pending registration persistence, invalid_grant retry, scope loss, safe diagnostics, and bridge error mapping.
- The SIWC implementation is source-tested; no real user consent or token exchange is confirmed.

## Verified CI and live evidence

- Node adapter workflow 49022427677: 25/25 tests passed on Node 22 and 25/25 on Node 24.
- Runtime-only workflow 49025020789, source SHA e6344fa4dc8e38f2b29fa332eae6035a2782e2ca: GET /backend-anon/models returned HTTP 200 and five models: gpt-5-6, gpt-5-6-mini, gpt-6, gpt-6-mini, auto. ARM64 runtime build passed on that older source.
- Run 49026033285, SHA d735452946af8be89e2903edfdde51190a9d6ecc: Flutter compilation failed because HttpStatus.payloadTooLarge was used. Corrected to HttpStatus.requestEntityTooLarge in 9a16766363b153f61d22ccb0a56b098839c98e4f. Failure preserved in ledger.
- Run 49026253619, SHA c2ed9f6142b65e03290574c1eb17e1eaf0420095: Flutter tests passed; one live POST returned HTTP 403 category forbidden_or_ineligible with detail "Unusual activity has been detected from your device. Try again later." correlation ID 6fbd9bc6-546d-4ca9-819f-279e2902e709. No retry.
- Run 49026807915, SHA 6cf85713c9f5402e28bea82f351bbe7967aa1d1c: 20 Flutter tests passed; ARM64 runtime build and auth/runtime contract smoke passed.
- Final runtime-only run 49027507510, SHA fde6fb5146e5820f8e493b9b7390240a712473b6: 21 Flutter tests passed; Node OAuth/SIWC tests 89 total, 88 pass, 0 fail, 1 skipped; provider diagnostics and localization passed; ARM64 runtime build passed; runtime-upgrade path contract and auth bridge smoke passed. APK packaging/upload/publication were skipped.
- Integrated source-tree artifact from run 49027507510: dsh-go-russian-upstream-integrated.zip, artifact ID 16639396983, SHA256 3d1b19f839870e3d7ba1ea918b3455d9195c8621b7102238e084884de9dd9df8. This is not an APK.
- Source SHA fde6fb5.. was tested. The later branch commits through current HEAD only change documentation/ledger plus the generation probe's text-reset buffer; no production provider/runtime source changed after the tested SHA.

## Current blockers and uncertainty

### Anonymous route

- Model catalogue GET is confirmed HTTP 200 from GitHub Actions runner.
- One conversation POST is confirmed HTTP 403 unusual activity. No assistant text was returned.
- Root cause is not established: could be server-side anti-abuse/eligibility, client identity, runner egress, or request validation. Do not retry the POST, change egress, or spoof official identity/attestation.
- No Android-device inference is confirmed.

### SIWC route

- The consent screen showed workspace/plan permission unavailable and Continue disabled; no callback or token exchange followed. Do not mislabel this as invalid_grant.
- Current OpenAI public directory lists open-source integrations OpenClaw, OpenCode, Pi, and T3; DSH is not listed at present.
- Current Help Center says supported open-source tools remain available to all ChatGPT users; commercial plan usage is for Go/Plus/Pro. Developer quickstart says plan use is available to all open-source partners and selected private clients; the cookbook sample describes eligible Plus/Pro users. DSH's supported-OSS-partner status is not confirmed, so do not claim Free is categorically excluded from every OSS integration. The consent refusal may relate to app support/partner status, account/workspace eligibility, or registration; exact cause unknown.
- SIWC code tests pass, but mocked tests cannot establish OpenAI partner eligibility or complete a real browser consent.

## Constraints preserved

- No Codex usage.
- No static Sentinel payload, official Android package impersonation, or fabricated attestation.
- No retries of the anonymous POST after unusual-activity 403.
- No device/account/network/VPN/region/timezone settings changed.
- No APK installed. APK packaging was skipped. Device installation still requires explicit approval.
- All work and failures appended to DSH-SESSION-LEDGER.md and provider progress docs.

## Next steps

1. Verify DSH's eligibility/registration path for the official open-source SIWC plan-use flow; compare current implementation to OpenAI's current dynamic-registration requirements. Do not assume a Free-plan restriction is the sole cause.
2. Keep the anonymous generation probe disabled unless a legitimate server-side change or documented DSH identity/attestation contract resolves the refusal.
3. Continue source-level testing and documentation. A real SIWC browser test requires the consent screen to allow Continue and the user to complete the browser step.
4. Only after a supported route is confirmed, build the release APK. Do not install it without explicit user approval.

## First message for a new continuation

Continue DSH ChatGPT integration from repository webmany1985-a11y/qwen, branch dsh-go-russian-integration, current HEAD df531bd0c775b378805b9a8c7730a17f1f8adc4f. First verify branch HEAD and read this checkpoint plus the latest DSH-SESSION-LEDGER.md and dsh-go-russian/chatgpt-anon/PROGRESS.md. Do not repeat completed tests. The local anonymous DSH bridge and ARM64 runtime passed CI, but live anonymous POST is blocked by HTTP 403 unusual activity; SIWC consent is blocked before callback and DSH's supported open-source partner status is unverified. Continue with official SIWC partner eligibility and any independent source-level work; do not retry anonymous POST or use identity/attestation/network evasion.

## Final note — official DevKit comparison

The OpenAI public sign-in-with-ChatGPT DevKit was inspected. Its local SDK confirms the same dynamic client registration, stable host ID, issued client persistence, PKCE, scope validation, and Responses API completion pattern already present in DSH. The DevKit package is a private workspace package under a Noncommercial license; no source was copied or vendored. DSH's custom implementation remains in place and has passed its regression suite.

The current OpenAI Help Center distinguishes commercial plan use from supported open-source tools, while the public open-source directory lists OpenClaw, OpenCode, Pi, and T3; DSH is not listed. The developer quickstart says plan use is available to open-source partners and selected private clients. DSH's partner/support eligibility is therefore not confirmed. The observed consent-screen denial still has no callback/token exchange, so its exact cause is unknown.

Final checkpoint branch HEAD: df531bd0c775b378805b9a8c7730a17f1f8adc4f.
