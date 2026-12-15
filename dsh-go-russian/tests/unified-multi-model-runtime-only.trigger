Purpose: apply ordered patch 0116 and run the pinned DSH source regression suite for A→B→C→A provider selection inside one existing session.
This is a runtime/source test only. It must not build or publish an APK, install anything, access provider accounts, send live prompts, or consume provider quota.
Targeted Flutter regression step is now explicit in the workflow: model_selection_scope_test.dart, model_invalidation_scope_test.dart and model_sheet_test.dart.
