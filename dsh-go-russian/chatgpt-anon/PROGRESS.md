# ChatGPT anonymous — DSH Flutter bridge progress

Date: 2026-12-12

## Implemented in source

- A DSH Flutter HTTP client for the Android anonymous endpoint's model list, limits and SSE conversation route.
- Request DTO and SSE delta applier, with assistant-only reply selection, PUA marker removal and text reset reporting.
- A local-only 127.0.0.1 OpenAI Chat Completions bridge, protected by an ephemeral bearer key.
- Provider registration through the existing ProviderActions API as an OpenAI Chat Completions custom route.
- A provider page entry, enable/disable action, model listing and quota display.
- Device id is DSH-generated and persisted in SharedPreferences. The transport does not send official package/version/User-Agent/device-tier headers, static Sentinel payloads or fabricated Play Integrity data.
- The bridge rejects function tools and multimodal content. JSON response mode is expressed as a prompt instruction. It fails closed if the upstream rewrites text after already streamed OpenAI deltas.
- Provider restoration is attempted when the local engine reconnects and when the Providers page is opened.

## Installer and tests

The installer at dsh-go-russian/scripts/apply-chatgpt-anon.py copies the Dart files into the pinned DSH source tree and adds the ChatGPT Anonymous card to ProvidersPage. It is idempotent and aborts if its source anchors drift.

Tests:
- chatgpt_anon_protocol_test.dart: message normalization, multimodal/tool rejection, request DTO, model parsing, delta operations, assistant echo filtering, PUA removal and SSE parsing.
- chatgpt_anon_runtime_test.dart: compile/import smoke test for runtime and page.
- Workflow dsh-go-russian-apply.yml now applies the installer and runs both Flutter tests.

## Not yet confirmed

- Flutter CI for this integration is pending.
- No live endpoint request has been sent. Model catalogue, endpoint acceptance of DSH's honest identity, Play Integrity requirements, quota and generation are unknown.
- No APK has been built or installed for this change.
- The local bridge's streaming/cancellation behavior has not been exercised on an Android device.
- No official-app identity spoofing or fabricated attestation is included.
