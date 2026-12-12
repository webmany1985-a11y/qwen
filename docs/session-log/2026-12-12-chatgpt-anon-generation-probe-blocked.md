# ChatGPT anonymous generation probe — HTTP 403 blocker

Timestamp: 2026-12-12T21:09:10Z  
Repository: webmany1985-a11y/qwen  
Branch: dsh-go-russian-integration

## Live results

### Model catalogue

Workflow 49025020789, source SHA e6344fa4dc8e38f2b29fa332eae6035a2782e2ca, SUCCESS.

\`\`\`
probe=anonymous_models http_status=200 model_count=5
model_id=gpt-5-6
model_id=gpt-5-6-mini
model_id=gpt-6
model_id=gpt-6-mini
model_id=auto
\`\`\`

This was a GET with a fresh DSH UUID and ordinary headers. The generation probe's own model-list GET also succeeded because it reached the stage=request model=auto marker.

### Generation

Workflow 49026253619, source SHA c2ed9f6142b65e03290574c1eb17e1eaf0420095, concluded FAILURE because the probe correctly returns a nonzero exit status for an upstream refusal.

\`\`\`
probe=anonymous_generation stage=request model=auto
probe=anonymous_generation result=blocked http_status=403 category=forbidden_or_ineligible
detail={"detail":"Unusual activity has been detected from your device. Try again later. (6fbd9bc6-546d-4ca9-819f-279e2902e709)"}
\`\`\`

One POST was sent with a DSH-generated UUID and ordinary JSON/SSE headers only. No official Android package identity, static Sentinel payload, or fabricated Play Integrity evidence was sent. No retry was attempted. The response is a server-side refusal; it does not prove a specific account plan, quota state, or Android-device result.

## Code validation

The same run's Node 22 and Node 24.22.1 OAuth/SIWC regression suites passed, provider diagnostics passed, and the ChatGPT anonymous Flutter protocol/client tests plus runtime/ProvidersPage import test passed. The new bounded request-body and malformed SSE JSON tests passed.

The run did not reach ARM64 runtime build or APK packaging because the live POST probe failed first. The earlier runtime-only run 49025020789 did build the ARM64 runtime successfully, but that SHA predates request-body hardening and the Dart 413 constant correction.

A previous pre-correction run 49026033285 failed Flutter compilation because it used the nonexistent HttpStatus.payloadTooLarge member. The source was corrected to HttpStatus.requestEntityTooLarge in 9a16766363b153f61d22ccb0a56b098839c98e4f; the later Flutter tests passed.

## Current status

- Confirmed: model catalogue GET is reachable and returns five model IDs from GitHub Actions runner.
- Confirmed: one anonymous conversation POST from that runner is rejected with HTTP 403 unusual-activity response.
- Confirmed: local Flutter protocol/client tests pass, including request-size/UTF-8/SSE regressions.
- Not confirmed: real inference, streaming, quota, account attribution, Android device acceptance, or runtime build on the latest code.
- Blocker: upstream 403 unusual-activity refusal. Do not retry or attempt identity/attestation/network evasion.

## Next safe work

Add mock-only local bridge integration tests to prove local /v1/models, OpenAI chat completion SSE formatting, and upstream 403/429 propagation; then run a runtime-only ARM64 build on the latest code without invoking the live POST probe. Keep the generation probe opt-in and disabled unless the server supplies a legitimate documented DSH identity/attestation contract or the refusal is otherwise legitimately resolved.
