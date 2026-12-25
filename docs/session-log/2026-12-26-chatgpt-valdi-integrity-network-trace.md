# ChatGPT Consumer — Valdi integrity and conversation request trace — 2026-12-26

## Source evidence

- Public APK audit run #31: `51849089097`, artifact `17872909829`, downloaded and inspected locally from the public `qwen` repository.
- Verified package: `com.openai.chatgpt`, version `1.2026.342`, versionCode `2634224`; pinned base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Evidence file: `valdi-modules/module-strings.tsv`, module `assets/chatgpt_services.valdimodule`, source offsets approximately 70,456–85,247.

## Confirmed conversation flow

- `ChatGPTDirectResponseClient.streamResponse` resolves model and parent message, prepares the integrity provider, awaits its result, applies the returned `bodyPatchJson` to the conversation body, and constructs the request headers.
- The observed conversation headers are `Authorization: Bearer <session access token>`, `ChatGPT-Account-Id: <active account id>`, and `Content-Type: application/json`; the requirements provider adds `OpenAI-Sentinel-Chat-Requirements-Token`.
- The request is sent to `/backend-api/f/conversation`; continuation uses the source-confirmed `/resume` path and `x-conduit-token`.
- In this Valdi direct-response path, no DPoP header is constructed or attached. This is evidence about this conversation path only; it does not prove DPoP is unused by native OAuth, token refresh, account onboarding, or other network clients.

## First-party integrity is a separate required component

- `ChatGPTRequirementsIntegrityProvider.prepare` calls `getChatRequirements({})`, normalizes the response, and rejects when `requiresDeviceIntegrity` is true. Its normalized condition is derived from required `turnstile`, `proofofwork`, or `so` descriptors.
- `ChatGPTDeviceIntegrityProvider.prepare` calls the native `OAIDeviceIntegrityService.prepare` with access token, active account ID, base URL and conversation/parent IDs. It resolves a result containing integrity headers and a JSON body patch; failure and cancellation are explicit.
- The body patch adds an `app_attest_challenge` field. Returned headers are validated against an allowlist (OpenAI Sentinel-prefixed names and selected first-party headers). This is not equivalent to a DPoP proof.
- The current DSH transport deliberately fails closed when first-party challenges are required and does not implement the native OAIDeviceIntegrityService. No attempt was made to synthesize or bypass these signals.

## Impact on DSH implementation

- Do not attach the existing DPoP proof facade to the conversation stream based on the currently inspected evidence. The exact DPoP request-header consumer remains unidentified for other native flows.
- The current consumer transport's Bearer/account headers, requirements-token gate, conversation body, SSE and resume logic align with the observed Valdi request shape at the level already covered by tests.
- A genuine first-party integrity provider remains an implementation gap and may be a hard server-side requirement for some accounts/devices. DSH must stop and report this requirement unless a legitimate supported integration/enrollment mechanism is established.
- The production `provider.mjs`/host registration and authenticated account-selection lifecycle remain separate blockers.

## Verification boundary

- This is static source evidence from a public, signature-verified APK. No live ChatGPT account, login, inference request, device setting, APK installation, or server entitlement was tested.
- The full all-DEX JADX retry `51849705182` remains in progress at the decompilation step; this finding comes from the already available Valdi embedded-module source export, not from claiming the full DEX export succeeded.

## Next steps

1. Poll the active full audit and inspect its exported priority Java sources if/when available.
2. Trace the remaining DPoP `tnw` result consumer in native auth/account request classes; keep conversation transport free of speculative DPoP headers.
3. Implement and test the host registration and DSH-owned active-account selector using exact runtime contracts.
4. Keep first-party integrity fail-closed until a legitimate supported service integration is demonstrated.
