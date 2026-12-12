# ChatGPT anonymous — DSH loopback adapter

This is the next integration layer after the isolated Node protocol parser, transport and session work.

## Runtime design

- A DSH Flutter runtime starts an HTTP server bound only to 127.0.0.1 on an ephemeral port.
- The runtime obtains the anonymous endpoint's actual model catalogue before creating a provider route.
- The local bridge exposes only /v1/models and /v1/chat/completions, protected by a random local bearer key.
- It registers a hand-declared DSH openai-completions provider at the loopback URL using the existing ProviderActions API.
- Upstream requests use a persistent DSH-generated UUID in OAI-Device-Id, with ordinary JSON/SSE headers only. No official Android package/version/User-Agent, device tier, Sentinel failure payload, or fabricated Play Integrity data is sent.
- Chat history is replayed as role-labelled text per request; the endpoint conversation id is not shared across separate DSH chats.
- Text-only input is supported. Function tools and multimodal content are rejected explicitly. JSON response mode is expressed as a prompt instruction.
- If the upstream rewrites text after streaming has begun, the bridge fails closed because OpenAI Chat Completions deltas cannot retract emitted tokens.
- HTTP 403 (identity/eligibility/attestation unknown) and 429 (rate limit) remain distinct. No automatic POST retries.

## Source files

- chatgpt_anon_protocol.dart: request DTO, model parsing, SSE framing, delta application and assistant-only text extraction.
- chatgpt_anon_client.dart: HTTP transport and SSE-to-text event stream.
- chatgpt_anon_runtime.dart: loopback bridge, local bearer auth and provider registration.
- chatgpt_anon_page.dart: provider status, enable/disable and quota display.
- chatgpt_anon_protocol_test.dart: protocol regression tests.
- chatgpt_anon_runtime_test.dart: Flutter import/compile smoke test.
- ../scripts/apply-chatgpt-anon.py: idempotently copies source into the pinned upstream tree and inserts the provider card.

## Status and limitations

This code has not yet passed Flutter CI or a real endpoint request. The runtime deliberately fails if the endpoint rejects DSH's honest identity. It does not attempt to bypass attestation or anti-abuse checks. The upstream model catalogue, quota and actual inference are unknown until a non-impersonating request succeeds. The app integration is source-only until the workflow applies it and the resulting tests pass; no APK has been installed.


## Read-only endpoint probe

The one-shot tool chatgpt_anon_live_probe.dart performs exactly one GET to /backend-anon/models with a freshly generated DSH UUID. It is installed into app/tool by the installer and can be run only through the opt-in workflow marker [chatgpt-anon-live-probe]. It does not POST a conversation, consume inference quota, or send official app identity/attestation fields. The probe's HTTP result is the next required evidence before any live-generation claim.
