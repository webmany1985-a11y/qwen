# ChatGPT anonymous Android protocol — research-only parser

This directory contains protocol parsing primitives extracted from the pinned Dart reference `lordmacu/chatgpt_free` (`ad21eea487783c56574202aa4140d2ae5b782c2f`). It is **not a registered DSH provider** and does not send network requests.

## Included

- `DeltaApplier`: JSON-patch-style `add`, `replace`, implicit `append`, `truncate`, `remove`, patch batches, and path-cursor restoration.
- `extractReplyText`: follows the reference rule: use the first text part when the author is `assistant` or author metadata is absent; reject explicit non-assistant roles.
- `readSse` / `readJsonFrames`: incremental UTF-8 SSE framing, LF/CRLF/bare-CR handling, `[DONE]` termination, and tolerant JSON-frame parsing.
- `protocol.test.mjs`: deterministic Node tests for the above behavior.

## Deliberately not implemented

There is no HTTP transport, no `X-Sentinel-Payload`, no fabricated Play Integrity result, and no headers impersonating the official ChatGPT Android package/device. The reference's static Sentinel failure blob is not genuine attestation. The reverse-engineered endpoint has no documented contract for an honest DSH identity or genuine DSH Play Integrity token. Until that server contract is established, registering a live provider would imply a working route that has not been demonstrated.

The module therefore provides a testable, isolated parser foundation only. It must not be presented as ChatGPT account-plan access, SIWC, or a working inference provider.

## Test

```sh
node --test providers/chatgpt-anon/protocol.test.mjs
```
