# DSH ChatGPT patch delivery and Host integration audit — 2026-12-17

## Delivery path recovered

The qwen working branch is not docs-only. `dsh-go-russian/` contains an ordered patch series (118 patches at this checkpoint), source overlays and scripts. `.github/workflows/dsh-go-russian-apply.yml` clones the pinned upstream DSH source, applies patches 0001–0118 in order, applies the existing overlays, runs tests, and can build the ARM64 runtime/APK.

- The patch loop hardcodes `1..118`; a consumer implementation delivered as patch 0119 must update that loop and the README patch count.
- The workflow path filter already includes `dsh-go-russian/patches/**` and `dsh-go-russian/scripts/**`. A new overlay directory would also need a path-filter entry.
- Commit marker `[runtime-only]` still runs tests, the ARM64 runtime build and auth smoke; it skips NDK/APK packaging. This is the safe validation trigger for the first consumer-provider implementation stage. Do not use `[final-apk]` until the user-approved final-build stage.
- Existing `chatgpt-anon` overlay is always applied and tested by the workflow. It is a legacy anonymous/guest route and is not the approved consumer ChatGPT solution. Do not repurpose its endpoint or claim it satisfies a real Free account. Whether to hide/remove its UI when the consumer provider lands is a separate patch decision.
- Patch 0118 explicitly protects the Codex label/route distinction. Keep `openai-codex`, `openai-siwc`, and the new consumer route separate.

## Existing Host and UI integration

Pinned DSH source `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
- `app/assets/engine/auth/index.mjs` registers the `appAuth` Remote service and SIWC adapter. It currently imports/registers `openai-siwc`; no consumer ChatGPT adapter exists.
- `app/assets/engine/auth/bridge.mjs` lists `openai-codex` and `anthropic`, plus SIWC as a separate path. Codex/Claude login uses the generic `ctx.authorization` OAuth flow; SIWC uses its own provider and store. Neither is the native consumer route.
- The existing `AuthBridge.#queryUsage` uses `https://chatgpt.com/backend-api/wham/usage` for the Codex grant. The official Android app's usage request is `GET https://android.chat.openai.com/backend-api/wham/usage` with `OAI-App-Brand: chatgpt`; do not reuse the Codex usage path or grant.
- `packages/dsh_client/lib/src/subscriptions_api.dart` has `Subscription.chatgpt = openai-codex`, `Subscription.chatgptOfficial = openai-siwc`, and Claude. A consumer route needs a new, distinct wire ID (proposed: `openai-chatgpt-consumer`) and must not relabel either existing route.
- `SubscriptionBackend` already exposes begin/poll/answer/cancel/signOut and usage/profile state. It is a UI integration seam for native first-party prompts, but the consumer credential store must not be the generic Host credentials store without proving encryption/atomic refresh behavior.
- `AppAuthGuest.kt` copies `app/assets/engine/auth/index.mjs` and `bridge.mjs` into `/opt/dsh-app/auth`; it separately copies SIWC modules. `RuntimeController.kt` starts `SiwcStoreBridge` only when the auth overlay is written, passes its endpoint in the environment, and closes it on process exit/failure. A consumer bridge can follow this lifecycle with a separate asset subtree, environment variable, key alias and file.
- The app asset manifest currently includes `assets/engine/auth/` and `assets/engine/auth/siwc/`; a consumer asset directory must be added explicitly.
- `AppSecureStorage`/FlutterSecureStorage exists on Android, but it is a Dart-side service not directly exposed to the JS Host. `SecureSecretStore` is scoped to `remote.*`. SIWC's AES-GCM/HMAC local-socket bridge is provider-specific and must not be reused as the consumer store.

## Correct architecture boundary

A consumer implementation should consist of a new `LlmAdapter` provider registered through `llm.registerAdapter`, a native first-party auth controller exposed through the existing subscription UI contract, and a dedicated native credential/DPoP bridge. It should use the official Android native authorization and conversation protocols, not:
- Codex OAuth or Codex usage;
- SIWC/DCR OAuth or `/v1/responses`;
- the anonymous `backend-anon` route;
- generic API keys;
- the browser/Auth0 redirect flow as the active solution;
- the internal-only `sentinel/chat-requirements` route.

Proposed distinct provider ID: `openai-chatgpt-consumer`. Keep the old Codex and SIWC routes unchanged until a separate reviewed UI cleanup patch is ready.

## App identity decision remains unresolved

Searched the current project context, integration decision, active task, root session ledger and continuation ledger for the owner-approved technical substitution mechanism. The accessible repository notes repeat that it must be recovered from a later finalized discussion, but do not record the mechanism. Do not infer package replacement, signing-key migration, app hash substitution or installer behavior. DSH's pinned applicationId is `io.github.ccch1mneyyy.dsh_app`; official first-party auth can conditionally include an app hash derived from actual package/signing identity. No impersonation or live authorization probe was attempted.

## Targeted evidence workflow state

The 31-class follow-up workflow was updated on evidence repo `webmany1985-a11y/telefon-kanal` main:
- Workflow file commit `7bb00a7e97fbf1377792103e5c2e4b8080098b9f`.
- Automatically triggered workflow run `50148131423`, job `154638197361`.
- At last poll, setup, APK verification, Java 17 and pinned JADX setup passed; step 6 (single-class debug decompilation) was still in progress; callgraph/redaction/artifact steps pending; no artifact yet.
- Do not launch an overlapping duplicate. Poll this run and verify the artifact before using it.

No DSH source patch, runtime build, APK build/install, device/account/settings/network/region change or live ChatGPT authorization/inference was performed in this stage.
