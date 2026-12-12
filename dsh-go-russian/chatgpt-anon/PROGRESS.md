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


## 2026-12-12 — first runtime-only CI and follow-up corrections

- Workflow run 49023740471 on source HEAD 423c810d7652aab19e2c94b99c53bbfd1bf72609 completed SUCCESS.
- Installer applied the Dart files to the pinned DSH source tree. Both ChatGPT anonymous Flutter test steps passed (the workflow accidentally contained a duplicate step; the duplicate has since been removed). Russian localization tests, Node 22/24 OAuth tests, diagnostics tests, ARM64 runtime build, runtime-upgrade contract and real DSH auth-bridge smoke also passed.
- APK build/install was skipped by runtime-only. No APK was installed and no device/account/network/VPN/timezone settings were changed.
- Follow-up code correction after that run: local SSE response headers are now delayed until the first upstream text event, preserving an upstream HTTP 401/403/429 as an HTTP status rather than prematurely returning local HTTP 200.
- Follow-up test correction: Flutter runtime smoke test now imports ProvidersPage itself, so the injected card/import is compiled, not just the standalone page/runtime.
- Workflow duplicate Flutter test step removed. These follow-up changes require a fresh CI run on the new HEAD before they can be called verified.


## 2026-12-12T20:54:20Z — DSH Flutter bridge integration CI checkpoint

- Workflow run `49024368566` on exact source HEAD `97ea05bf8269903f91fe4a51c408925c7b1a9077` completed SUCCESS.
- Confirmed: ChatGPT anonymous Flutter protocol/runtime/provider-page compile test passed (one step, after duplicate cleanup); Russian localization regression passed; ARM64 Android runtime build passed; runtime-upgrade contract passed; Antigravity provider exclusion passed; real DSH auth-bridge smoke passed. APK build/package/install steps were skipped by `[runtime-only]`.
- The workflow installer copied the Dart protocol/client/runtime/page/tests into the pinned DSH source tree and patched ProvidersPage. The runtime smoke test imported ProvidersPage, so the injected card and imports compiled.
- Follow-up changes after that run are not yet CI-verified: lifecycle auto-restore across engine reconnects (`6d1abb2...`), one-shot read-only live model-list probe (`781f5ec...`), installer mapping (`2e47a85...`), opt-in workflow probe step (`b2ecc13...`), and mocked HTTP client contract tests (`7553364...`).
- The live probe performs only GET `/backend-anon/models` with a freshly generated DSH device UUID and ordinary headers. It does not send an official app identity, Sentinel blob or fabricated attestation, and it does not generate a message or consume inference quota. It runs only when commit message contains `[chatgpt-anon-live-probe]`.
- No live endpoint request has been made yet; endpoint acceptance remains unknown. No APK installed and no device/account/network/VPN/timezone settings changed.
- Next: run a fresh runtime-only workflow with the opt-in live model-list probe; inspect the exact HTTP result, then decide whether a genuine server-supported DSH identity/attestation path exists. Do not retry or impersonate on a 403.


## Live probe queued

This commit will run one read-only model-catalog GET using DSH identity only. No chat generation or account authentication is included.
