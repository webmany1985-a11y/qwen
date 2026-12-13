Purpose: run the current SIWC source pipeline on the branch HEAD after the app-return and region-error transforms were added.
Scope: apply all 114 pinned patches, token/callback diagnostics, bounded fresh-authorization retry, Android app-return transform, and region-error mapping; run tests-only validation.
Expected: Node SIWC/OAuth tests, provider diagnostics, bridge tests, Flutter diagnostics and localization checks pass; APK packaging is skipped.
No device installation, OAuth attempt, account change, or settings change is authorized by this trigger.
