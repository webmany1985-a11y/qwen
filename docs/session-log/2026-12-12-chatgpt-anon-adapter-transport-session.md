# ChatGPT anonymous adapter — request, transport and session layer

Date: 2026-12-12T20:31:42.000Z  
Repository: `webmany1985-a11y/qwen`  
Branch: `dsh-go-russian-integration`  
Parser baseline: `774b10b18a349ebaa4025c3ebc797a19695a52dc`  
Adapter implementation HEAD: `dfd475cc4c5db7c0f734af0c967480098531b507`

## What was implemented

The former parser-only directory now contains an isolated protocol adapter foundation:

- `request.mjs`: constructs the verified `/backend-anon/conversation` request DTO, including user message, optional system prompt, text attachments, JSON-mode instruction/retraction, model slug and supported per-turn flags. It does not invent temperature, top_p, max_tokens or other fields absent from the reference protocol.
- `api.mjs`: parses the live model-list and quota response shapes. Missing quota fields remain missing; no zero values or model aliases are fabricated.
- `transport.mjs`: fetch transport pinned to HTTPS `android.chat.openai.com/backend-anon`, with connect/idle timeouts, streaming bytes, caller abort, bounded error excerpts and separate HTTP status categories. It sends a generated DSH device id only. It deliberately omits official Android package/version/device headers, fixed Sentinel failure blobs and fabricated Play Integrity evidence.
- `session.mjs`: one-turn-at-a-time conversation state, system prompt on first turn, conversation id continuation, history staging/rollback, model discovery, per-device quota read and assistant-only text projection with PUA marker removal.
- `index.mjs`: public exports.
- `adapter.test.mjs`: deterministic mocked tests for request shape, unsupported options, model/limit parsing, honest headers, endpoint pinning, 403-vs-429 classification, byte streaming, abort, conversation continuity, text reset, preflight/mid-stream rollback, concurrency rejection and quota/model lookup.
- `.github/workflows/chatgpt-anon-protocol-tests.yml`: now syntax-checks all adapter modules and runs all adapter tests on Node 22 and 24.

## Verification

- Local Node 22.16.0: `node --test /tmp/dsh-chatgpt-anon/*.test.mjs` — 13 passed, 0 failed.
- GitHub Actions run `49022427677`, exact HEAD `dfd475cc4c5db7c0f734af0c967480098531b507`, completed SUCCESS.
- Node 22 job `150787003070`: 25 passed, 0 failed, 0 skipped.
- Node 24 job `150787002552`: 25 passed, 0 failed, 0 skipped.
- All changed source files were read back from GitHub after each write and matched the submitted content.

## Important limits

This is now a request/transport/session adapter foundation, **not yet a DSH-registered provider**. No live request was sent to the endpoint, so server acceptance of DSH's honest identity and its Play Integrity requirements remain unknown. A 403 must not be interpreted as quota exhaustion; a 429 is separately classified. No retry loop is added because an ambiguous failed POST may already have consumed a message.

There is still no local OpenAI-compatible loopback bridge, no Flutter UI/route registration, no Android build/install, and no live generation, streaming, cancellation or quota evidence. The DSH engine's ordinary custom-provider seam accepts OpenAI Chat Completions/Responses and Anthropic Messages; this endpoint's protocol is distinct, so a dedicated bridge/adapter is still required.

## Next implementation step

Build the DSH-local loopback bridge using the verified OpenAI-compatible custom-provider registration path, backed by this transport/session layer. It must preserve honest DSH identity, stop on server-side attestation/challenge requirements rather than spoofing them, support cancellation, and fail explicitly if the upstream stream rewrites text in a way OpenAI-compatible deltas cannot represent. Then run upstream Flutter tests and one controlled non-impersonating endpoint probe only if the bridge is wired and the request contract is ready.
