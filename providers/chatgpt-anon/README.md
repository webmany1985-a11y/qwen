# ChatGPT anonymous Android protocol — isolated adapter foundation

This directory implements the reverse-engineered anonymous Android conversation protocol from the pinned Dart reference `lordmacu/chatgpt_free@ad21eea487783c56574202aa4140d2ae5b782c2f`. It is still not registered in DSH and has not been tested against the live endpoint.

## Included

- `protocol.mjs`: delta application, assistant-only text selection, UTF-8 SSE framing, LF/CRLF/bare-CR handling and JSON frame parsing.
- `request.mjs`: verified conversation request-body subset and option validation.
- `api.mjs`: model catalogue and per-device quota parsing without fabricated defaults.
- `transport.mjs`: HTTPS fetch transport, streaming, cancellation, timeouts and status-specific errors.
- `session.mjs`: session state, first-turn prompt, conversation continuation, rollback and history.
- `index.mjs`: module exports.
- `protocol.test.mjs` and `adapter.test.mjs`: deterministic parser and adapter regression tests.

## Identity and integrity boundary

The transport sends only a DSH-generated device identifier plus ordinary content negotiation and JSON headers. It does **not** impersonate the official Android ChatGPT package/version/device, set an official app User-Agent, send a static Sentinel failure blob, or fabricate Play Integrity evidence. No request is retried automatically after an ambiguous POST failure.

If the endpoint rejects DSH's honest client identity or requires a genuine attestation flow that is not supported by a documented server contract, the adapter must surface that blocker. It must not synthesize an attestation or silently downgrade identity.

## Verification

```sh
node --check providers/chatgpt-anon/index.mjs
node --test providers/chatgpt-anon/*.test.mjs
```

GitHub Actions workflow `ChatGPT anonymous adapter tests` runs syntax checks and the test suite on Node 22 and 24.

## Not yet implemented

- DSH loopback OpenAI-compatible bridge and provider registration.
- Live endpoint acceptance, account/entitlement status, model availability, quota, and real generation.
- Android runtime/build/install validation.

See [the adapter progress report](../../docs/session-log/2026-12-12-chatgpt-anon-adapter-transport-session.md) and `providers/chatgpt/PROGRESS.md`.
