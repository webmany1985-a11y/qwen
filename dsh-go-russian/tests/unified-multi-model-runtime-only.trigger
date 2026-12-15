Purpose: apply ordered patches 0116 and 0117 and run the pinned DSH source regressions for A→B→C→A provider selection inside one existing session and provider-neutral model capability parsing.
This is a runtime/source test only. It must not build or publish an APK, install anything, access provider accounts, send live prompts, or consume provider quota.
Targeted Flutter regression step: model_selection_scope_test.dart, model_invalidation_scope_test.dart and model_sheet_test.dart.
Targeted pure-Dart contract regression: packages/dsh_client/test/models_test.dart verifies explicit supported/unsupported/unknown states and legacy Host compatibility.
