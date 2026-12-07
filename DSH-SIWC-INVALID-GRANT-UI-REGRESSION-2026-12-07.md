# DSH SIWC — invalid_grant UI mapping regression — 2026-12-07

## New finding from rereading the full project context and effective build pipeline

The primary token-endpoint failure remains the first authorization-code exchange returning HTTP 400 `invalid_grant`. No OAuth request-field defect has been established. A separate concrete integration regression was found in the error-to-UI path.

### Exact regression

1. Patch `0081-fix-oauth-manual-callback-and-region-errors.patch` changes the SIWC runner to call `describeFailure(error)`, so SIWC errors can be translated through the shared actionable Russian error map.
2. Patch `0082-run-auth-regression-tests-and-map-errors.patch` extends `describeFailure()` for store, identity, plan permission, callback, timeout, network, authorization rejection, and sign-out errors. Its tests only exercise `describeFailure()` directly; they do not exercise the SIWC-specific `#runSiwc()` catch branch.
3. The later post-patch transform `scripts/apply-siwc-callback-trace.py` rewrites the entire `#runSiwc()` method. Its replacement reintroduces a hard-coded ternary that recognizes only `siwc_access_denied`, `siwc_network`, and `siwc_sign_out_incomplete`; every other SIWC error, including `siwc_invalid_grant`, becomes `ERRORS.generic`.
4. Therefore the earlier shared error mapping was present in the patch series but silently bypassed by the final source transform. This is an effective-build regression, not merely an upstream omission.

### Corrective changes committed (no APK)

- Added patch `0113-surface-siwc-invalid-grant-diagnostic.patch`:
  - adds a dedicated Russian `ERRORS.invalidGrant` message;
  - explicitly says the server returned `invalid_grant` without a reason;
  - says Free-plan usage in a third-party app may be unavailable, without claiming this is the confirmed cause;
  - directs the user to OpenAI Support with the private Request ID;
  - adds a bridge-level regression test that makes `siwc.oauth.signIn()` throw `siwc_invalid_grant` and asserts that the user-facing failed step contains the dedicated message.
- Updated `scripts/apply-siwc-callback-trace.py` so its final `#runSiwc()` replacement calls `describeFailure(error)` instead of restoring the hard-coded three-code mapping.
- Updated the integration workflow patch count from 112 to 113 so patch 0113 is included in the ordered patch application.

Commits:
- `c16654f72668b6e0a48dfa398809d8daf51b868b` — add patch 0113.
- `c0ac0145fd2222a49dc034bea96364488cadcc65` — preserve detailed mapping in callback-trace transform.
- `3b06af1071b0930e935e8724175c783d80904fd1` — include patch 0113 in workflow sequence.

### Validation status and limits

- Re-fetched the committed patch, transform, and workflow and confirmed the patch contains the integration test, the transform now uses `describeFailure(error)`, and the workflow iterates through 113 patches.
- The Node regression test has been added but has NOT yet been executed against the fully transformed source. The normal integration workflow is manual/full-build and must not be triggered merely to run this test, because it would proceed to APK packaging.
- No APK build, install, device login, OAuth parameter change, VPN change, or Codex change was performed.
- This correction improves the accuracy of the failure message only. It does NOT repair the OpenAI token endpoint's rejection and must not be represented as fixing the primary login.

## Primary diagnosis remains

ChatGPT Free is not documented as eligible for plan-backed inference in the OSS SIWC flow. Independent reports show a close Free-to-Plus correlation for the same first authorization-code exchange failure, but OpenAI's own recovery documentation describes missing plan permission after a successful exchange, not as a guaranteed `invalid_grant`. Thus Free eligibility remains a leading explanation for this user's incident, not a proven server-side cause. The exact reason requires private OpenAI Support correlation using the two request IDs already recorded in the main checkpoint. Do not ask for a repeated login or paid upgrade as a diagnostic.
