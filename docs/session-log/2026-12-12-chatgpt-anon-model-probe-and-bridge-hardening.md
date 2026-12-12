# ChatGPT anonymous — model catalogue probe and Flutter bridge hardening

Timestamp: 2026-12-12T21:02:30Z  
Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`

## Live model catalogue evidence

Workflow run: [49025020789](https://github.com/webmany1985-a11y/qwen/actions/runs/49025020789)  
Exact source SHA: `e6344fa4dc8e38f2b29fa332eae6035a2782e2ca`  
Result: SUCCESS.

The opt-in, read-only GET to `https://android.chat.openai.com/backend-anon/models` printed:

```
probe=anonymous_models http_status=200 model_count=5
model_id=gpt-5-6
model_id=gpt-5-6-mini
model_id=gpt-6
model_id=gpt-6-mini
model_id=auto
```

The request used a newly generated DSH UUID and ordinary headers only. No official Android package identity, static Sentinel payload, or fabricated Play Integrity evidence was sent. The result is from the GitHub runner, not the user's Android device. It establishes catalogue GET access only; no POST inference, streaming, quota or plan attribution was tested in this run.

## Source hardening

- Bounded incoming local bridge request bodies to 2 MiB and a 30-second idle timeout; mapped oversized requests to HTTP 413 and idle/incomplete requests to HTTP 408.
- Decode UTF-8 only after bounded byte collection so multibyte sequences split across chunks remain valid; invalid UTF-8 fails explicitly.
- Malformed/non-object JSON SSE frames now fail explicitly rather than being silently ignored.
- Added deterministic tests for split UTF-8, oversized requests, invalid UTF-8 and malformed SSE JSON.
- Added an opt-in single-request live generation probe. It performs one GET for the current model list and one POST conversation with a short fixed prompt, DSH identity only, no retries, and distinct status reporting.

Source commits:
- Request bound helper: `2ccc029e3cbc4301f41568dd25730a4c1a6a467b`
- Runtime integration: `bca5f9d77b689c04b9ec6c72cf1543f1f8b9399e`
- Strict SSE parsing: `0d2c2e470cd9234c295bb67a81edf0b009c6a303`
- Regression tests: `a026e1176d8196aeb335eecde24fcdb044253886`
- Fixture correction: `e519bfab0a5206161aafcfdad3c68976eca89e6e`
- Generation probe script: `9df22ac0895c56345e6eb884f02948fa0f0921b3`
- Installer: `800896150df3a603d91ae5832f4dc7b6028f8b3a`
- Workflow step: `7ab3b1c149569fb0f7d049e92ded3a553445c4b3`

## Current verification boundary

The successful runtime-only workflow predates the request-body hardening and generation-probe changes. A new runtime-only run must compile/test those changes and execute the opt-in POST probe. The latest timezone-offset adjustment is also awaiting that next run.

No APK package/install, no device/account/network/VPN/region/timezone setting changes, and no Codex use. The provider is not considered working until POST inference and streaming are confirmed and the DSH bridge is tested end-to-end.
