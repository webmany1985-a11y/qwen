# DSH direct Gemini API integration — 2026-12-10

## Decision and scope

The requested Antigravity OAuth-entitlement extraction / direct use outside Google's official CLI runtime is not implemented. This note records a separate supported route: the user's own Gemini API key from Google AI Studio, sent to Google's documented Gemini OpenAI-compatibility endpoint.

No Google OAuth token, Antigravity credential, API key, account setting, device setting, or APK was accessed or changed.

## Verified DSH capability

Reviewed pinned upstream DSH Go commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` and the current integration branch `dsh-go-russian-integration` at commit `6a5a4f987a59e97d63c6d9c9582951d9c353cffe`.

The existing built-in `llm-pi-ai` custom-provider path supports:
- OpenAI Chat Completions protocol (`openai-completions`);
- user-supplied Base URL and model IDs;
- provider API keys stored through the DSH credential store and Android Keystore-backed provider-key vault;
- model discovery and manual model declaration;
- streaming and tool-call handling through the existing OpenAI-compatible adapter.

Relevant upstream files:
- `app/lib/state/providers_state.dart`
- `app/lib/state/provider_backend.dart`
- `app/lib/state/provider_keys.dart`
- `app/lib/ui/providers/provider_form_page.dart`
- `packages/dsh_client/lib/src/providers_api.dart`
- `packages/dsh_tavern/lib/src/llm/model_client.dart`

The public integration repository is a patch package over pinned upstream DSH Go; it does not contain a separate full application source tree. No new application patch is required for the basic Gemini OpenAI-compatible route.

## Provider configuration

Create a custom provider in DSH with these values:

- Name: `Google Gemini API`
- Protocol: `OpenAI Completions` / `OpenAI-compatible`
- Base URL: `https://generativelanguage.googleapis.com/v1beta/openai/`
- API key: the user's own Gemini API key created in Google AI Studio
- Model ID: `gemini-4-hydrogen` (current official Google OpenAI-compatibility example as checked on 2026-12-10; use a model currently available to the user's API project)

If model discovery fails, add the model ID manually. Do not append `chat/completions` to the Base URL; DSH's OpenAI adapter appends the operation path.

Google's official OpenAI-compatibility documentation explicitly shows this Base URL, Gemini API key, Chat Completions request, streaming, function calling, and image input:
https://ai.google.dev/gemini-api/docs/openai

Google's documented REST example uses `Authorization: Bearer <GEMINI_API_KEY>` for this OpenAI-compatible endpoint. This is a Gemini API key, not an Antigravity OAuth access/refresh token. Do not substitute Antigravity OAuth credentials.

## Important boundaries and verification status

- This route is the standalone Gemini API product, billed/limited according to the user's Gemini API project and key; it does not use or unlock Antigravity subscription entitlements.
- The API key must be entered directly into DSH's provider form by the user. Never paste it into chat, GitHub, project notes, diagnostics, or source code.
- No key was available to the assistant, so no live model request or account-specific eligibility/quota check has been performed.
- No source code or APK changes were made. The configuration is supported by the already-present custom-provider feature.
- Gemini's OpenAI-compatible endpoint does not imply full parity with every native Gemini API feature. Verify each needed capability in Google's compatibility documentation before relying on it.

## Audit trail

- Current DSH branch head checked via GitHub: `6a5a4f987a59e97d63c6d9c9582951d9c353cffe`.
- Upstream DSH Go pin from `dsh-go-russian/README.md`: `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Current provider support confirmed in the upstream source files listed above.
- Official Google docs opened on 2026-12-10: https://ai.google.dev/gemini-api/docs/openai
