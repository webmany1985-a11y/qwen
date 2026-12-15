# DeepSeek source map

Patch 0115 is an ordered patch against the pinned upstream DSH Go source, not a standalone copy of the complete upstream application.

## Upstream base

Repository: https://github.com/ccch1mneyyy/dsh-go  
Base commit: `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`

## Files changed by patch 0115

- `app/lib/state/account_api.dart`
  - Adds `shouldInitializeDeepSeekDefaultModel`.
  - Reads `agent-default-model` settings before calling `session/initializeDefaultModel`.
  - Preserves unrelated provider selection and explicit `rememberLastSelection: false`.
- `app/lib/state/account_state.dart`
  - Runs default initialization once per API generation for an already-signed-in account view, including persisted credentials at startup.
  - Resets the guard after sign-out.
- `app/test/account/account_state_test.dart`
  - Covers pre-existing account startup, repeated signed-in snapshots, and sign-out/sign-in reinitialization.
- `app/test/account/account_api_test.dart`
  - New tests for the DeepSeek-only settings guard.

The full proposed source delta is preserved in `../patches/0115-deepseek-account-default-on-startup.patch`. The workflow applies the canonical ordered patch from `dsh-go-russian/patches/`.

## Verification boundary

The local unified-diff simulation previously matched all six patch hunks against the pinned base. That is not equivalent to `git apply`, Dart analysis, Flutter tests, APK build, or device inference. Record each of those independently in `../PROGRESS.md`.
