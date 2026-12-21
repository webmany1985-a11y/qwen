# 2026-12-21 — Android model picker source-export gap

## Local evidence recheck

- Re-opened `/mnt/data/perdex_latest/auth-sources/classes2/defpackage/aqf0.java`. JADX identifies it as `com.openai.feature.conversations.impl.models.IntelligenceModelPickerViewModel`.
- `aqf0` constructor receives `y3u`, stores it as `V1`, and derives its observable picker state from `y3u.h`; it also reads `e3u` picker state and model-group data. This confirms the picker is backed by a dedicated service/state layer, not by a route inferred from the conversation endpoint.
- The source export has 6,264 files, but `y3u.java`, `e3u.java`, `d2o0.java`, and `n3u.java` are absent. Only `aqf0.java` and `x2u.java` are present among the targeted model-picker/coordinator classes. The missing service and response classes prevent reconstructing the network call and serializer from this export.
- Rechecked `/mnt/data/perdex_latest/dex-auth-strings.txt`: it contains no `/backend-api/models`, `default_model_slug`, `intelligence_presets`, or `model_slug` route/DTO markers. It does contain the known conversation routes and the internal sentinel path; those do not establish a model-catalog endpoint.
- `x2u` is `ConversationModelCoordinator` and its constructor wires conversation/model state, but its presence does not identify the catalog service endpoint. Do not conflate this coordinator with `y3u`'s model-picker data source.

## Consequence

- The exact Android model catalog route and response contract remain unverified. Patch 0132 therefore correctly blocks model listing and inference startup rather than guessing `/backend-api/models`.
- The next static evidence unit is to export `y3u`, `e3u`, `d2o0`, `n3u` and only their proven service/serializer dependencies from the original APK. The existing GitHub Actions export path has been repeatedly failing before runner steps; do not launch blind retries. Seek an alternative evidence path or a diagnostic that exposes the pre-runner failure first.
- No live network request, account, phone, device or source APK was modified.