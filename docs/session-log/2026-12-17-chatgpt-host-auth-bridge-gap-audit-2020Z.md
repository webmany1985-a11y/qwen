# DSH Host auth bridge gap audit — 2026-12-17 20:20Z

## Pinned source and files
Repository: `ccch1mneyyy/dsh-go`; pinned commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
Read directly:
- `app/assets/engine/auth/index.mjs`, blob `78c3e9db53ca2d3df40f07ad704864f1789a20e6`
- `app/assets/engine/auth/bridge.mjs`, blob `8ff4aeb7b099fbb2f06d222e95cdbf662a438163`
- `app/assets/engine/auth/siwc/provider.mjs`, blob `4bfc70c5177e73ac5b9246bb12463404b5d6f712`
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/AppAuthGuest.kt`, blob `9fc751c2068f87368b491e066847eaf99a43df8c`
- `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/RuntimeController.kt`, blob `1df1a0e50f1bf790111946ab5aaaea51893f98a5`
- `app/pubspec.yaml`, blob `ee7d5f39c7e960943a312d510822f9bb63cf7b64`
- `packages/dsh_client/lib/src/subscriptions_api.dart`, blob `47c3e6aef127175ec358668f092e19d0c38d39bd`

## Confirmed Host-side integration gaps
- `index.mjs` exposes the appAuth Remote methods and owns a single optional `#siwc` object. It initializes SIWC from `./siwc/store.mjs` and `./siwc/oauth.mjs`, then registers `openai-siwc` from `./siwc/provider.mjs` under the LLM owner. There is no consumer ChatGPT provider or consumer credential bridge in this entrypoint.
- `bridge.mjs`'s `PROVIDERS` map contains only `openai-codex` and `anthropic`; `#spec` has a special-case for `openai-siwc`, then rejects any ID absent from that map. The appAuth begin/list/usage/signOut contract therefore cannot currently expose `openai-chatgpt-consumer`.
- `bridge.mjs` handles SIWC with a dedicated `spec.siwc` branch. Generic providers use `authorization.begin` and Host `credentials.readRecord/deleteRecord`; SIWC signOut calls `oauth.signOut()` and invalidates the adapter. A consumer route needs its own native auth and native credential lifecycle; adding its ID to the generic Codex/Claude map would incorrectly route it through the generic OAuth grant store.
- `bridge.mjs`'s existing usage method returns unsupported for SIWC. Generic usage reads the generic credentials grant and Codex calls web-host `chatgpt.com/backend-api/wham/usage`; this cannot be reused for consumer ChatGPT. Consumer usage must read the consumer native store and use the previously verified Android host/headers.
- `subscriptions_api.dart` currently exposes enum values `openai-codex`, `anthropic`, and `openai-siwc`. A consumer ID is absent from both enum and parsing, so even if the engine route existed the client would omit it from the typed subscription list.
- `AppAuthGuest.kt` copies only root `index.mjs` and `bridge.mjs` in its main module list; `writeSiwcFiles` separately copies the SIWC subtree and checks for its three required modules. A consumer asset subtree needs a separate explicit copy/validation path and must not be written under the SIWC directory.
- `RuntimeController.kt` writes the generic auth overlay, then separately writes SIWC files, starts `SiwcStoreBridge`, and exports only the SIWC endpoint environment variable. There is no consumer bridge start/stop/endpoint lifecycle.
- `pubspec.yaml` explicitly includes `assets/engine/auth/` and `assets/engine/auth/siwc/`; the consumer module directory must be added consistently with the actual asset-copy path.

## Adapter protocol boundary
- SIWC adapter confirms the DSH `LlmAdapter` seam and stream event vocabulary: text/reasoning/tool-call block start/delta/end, usage and finish; it also demonstrates cancellation via combined AbortSignals and stream reader abort.
- It is specifically built for `https://api.openai.com/v1/responses`, with Responses API model catalog and SIWC OAuth. None of its URL, request schema, login error codes, usage or OAuth storage can be reused as consumer protocol. Only the generic Host adapter contract/event-stream patterns are reusable references.
- The current SIWC source also reads a `/models` catalog. The consumer catalog was not confirmed in the Android source evidence; do not assume that endpoint exists for consumer ChatGPT.

## Search and integrity
- Searched qwen repository for app identity substitution / app_hash approval phrases; GitHub code search returned no matches. This does not prove no owner instruction exists outside the accessible repository; it remains unresolved.
- Read-only audit only. No pinned upstream source or qwen patch was changed in this audit. No build/runtime/APK/device/account/settings/network changes or live ChatGPT requests.

## Next implementation preparation
1. Keep provider IDs separate: Codex, SIWC and consumer.
2. Add a dedicated consumer state object to the appAuth service rather than overloading the generic OAuth grant store or SIWC store.
3. Extend the Remote contract and Dart enum/status mapping for the consumer provider, including sign-in phases, plan status, usage and pending sign-out/revocation state.
4. Add consumer assets and a dedicated native bridge lifecycle in AppAuthGuest/RuntimeController; native bridge owns AndroidKeyStore P-256 private key and encrypted atomic grant records.
5. Register a separate consumer `LlmAdapter` translating the Android conversation/SSE protocol only after remaining sentinel, quota and response-source evidence is complete.
6. Implement through qwen patch 0119+; update apply workflow's hard-coded patch count and README; validate with `[runtime-only]` first.
