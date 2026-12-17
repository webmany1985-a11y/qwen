# DSH ChatGPT — Consumer adapter seam confirmed in pinned Host source — 2026-12-17T21:21Z

## Source and repository boundary

- Read-only source: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Read `AGENTS.md`; it prohibits upstream commits/pushes without an explicit request. No upstream writes were made.
- qwen patch workspace remains `webmany1985-a11y/qwen:dsh-go-russian-integration`; the active branch changes in this stage are documentation only.

## Actual provider adapter contract

Source: `app/assets/engine/auth/siwc/provider.mjs` (21,479 bytes, fully retrieved).

- Imports `LlmAdapter`, `LlmError`, retry policy and attachment helpers from `@deepseek-ai/dsh-llm`; it imports pi-ai stream helpers from `@earendil-works/pi-ai/dist`.
- The adapter extends `LlmAdapter`, registers through `llm.registerAdapter([PROVIDER], new Adapter())`, and implements `providerInfo()`, `providerRetryPolicy()`, `listModels()`, `resolveModel()`, `prepareCall()`, and `stream()`.
- Model records include provider/id/name/input modalities, optional reasoning profile and context window. The adapter handles attachments, reasoning, tool-call events, usage, replay metadata and AbortSignal cancellation.
- `auth/index.mjs` registers the SIWC adapter. The AuthBridge has generic Codex/Anthropic provider routes and a separate SIWC special case; there is no consumer ChatGPT route.
- The SIWC implementation is only an interface/streaming harness. It uses `https://api.openai.com/v1/responses`, `openai-responses`, the Responses conversion/decoder and SIWC entitlement checks. Do not copy its API route, OAuth flow, entitlement gate or protocol into the consumer adapter.

## Implementation direction

- Add a distinct `openai-chatgpt-consumer` adapter, registered independently from `openai-codex` and `openai-siwc`.
- Reuse only the `LlmAdapter` lifecycle, model catalog contract, attachment normalization hooks, retry/error mapping and stream-event contract. Implement the Android ChatGPT consumer protocol, Conduit, Sentinel, DPoP, SSE parser and usage mapping from the verified Android source.
- Consumer auth must be its own native flow and provider-scoped credential store; do not route it through Codex OAuth, SIWC OAuth, API-key billing or generic session transfer.
- The Flutter subscription model and UI must expose a distinct consumer subscription; existing `chatgpt` maps to Codex and `chatgptOfficial` maps to SIWC. Keep consumer Free entitlement independent of SIWC `planEnabled`.
- The existing SIWC bridge/store implementation is a pattern only. The consumer path needs AndroidKeyStore P-256 DPoP signing and encrypted provider-scoped grant persistence; never collect a password through the current unmasked LoginStep prompt.

## Verification status

- Confirmed: adapter interface and registration seam, existing provider mappings, and SIWC-specific Responses API boundary.
- Not implemented: consumer adapter, native auth/DPoP bridge, secure grant store, consumer model/quota parser, tests or APK.
- No DSH source/build/runtime/device/account/network/settings changes; no live ChatGPT requests.

