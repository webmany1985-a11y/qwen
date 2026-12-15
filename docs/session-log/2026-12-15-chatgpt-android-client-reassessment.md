# ChatGPT Android-client replacement — owner priority update and diagnostics checkpoint

Date: 2026-12-15 UTC
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`

## Owner direction

The owner explicitly changed the active ChatGPT priority: investigate and build a DSH-owned Android client intended to replace the official ChatGPT Android app in the user experience, targeting the ChatGPT Android backend route rather than repeating the legacy anonymous web/MWeb probes.

This reopens the Android-host candidate. It does not retroactively change the historical closeout of the current Anonymous build.

## STOP-THE-LINE state before edits

- Branch HEAD before source edits: `624189b8e7e4586327bc8b3df770beb6fee927af`.
- Branch was fetched from GitHub immediately before edits.
- The current ChatGPT Anonymous runtime/test files were read from that branch.
- No local git working tree was available through the GitHub connector; repository branch and file/blob refs were used as the remote source of truth.
- No APK was built, installed, published, or downloaded to a device in this stage. No device, account, network, region, VPN, timezone, or application settings were changed.
- No prompt, conversation prepare, challenge response, or generation request was sent.

## Source findings

### Existing Android-host candidate

The current DSH client already has a requirements-only probe:

- `POST https://android.chat.openai.com/backend-anon/sentinel/chat-requirements`
- Body: `{}`
- Uses the persistent DSH-owned `chatgpt_anon_device_id`.
- Sends truthful DSH Android client type and DSH User-Agent.
- Does not send `OAI-Package-Name`, official ChatGPT package identity, Play Integrity, cookies, browser context, Sentinel/PoW/Turnstile/Arkose values, or a prompt.
- It does not call conversation prepare or generation.

The previous physical-device UI task tapped this diagnostic button, but no safe response fields/status were captured. The recorded result therefore remains inconclusive. The prior 403 from the legacy conversation endpoint is not evidence that this distinct Android-host requirements route was rejected.

### Android app identity

The pinned DSH Android source uses its own package identity (`io.github.ccch1mneyyy.dsh_app`; side build suffix `.test`), its own signing certificate, and a sideload-oriented targetSdk 28 configuration. It is not the official ChatGPT Android package.

The official Play Integrity contract binds the verdict to the requesting app's package name and signing certificate. A genuine DSH integrity token would identify DSH, not ChatGPT. Adding the SDK alone cannot make DSH an official ChatGPT app. The remaining technical question is whether OpenAI offers/accepts a genuine DSH client identity or another authorized Android-client credential. No such server-side enrollment/allowlist contract has yet been confirmed.

No package spoofing, forged attestation, identity rotation after refusal, or challenge bypass is part of this implementation.

## Change made

To prevent another lost Android-host preflight result, a safe summary is now written through Flutter `debugPrint` immediately after the requirements response is parsed.

The summary includes only:
- HTTP status and JSON-valid flag;
- token presence, never token value;
- force-login boolean;
- PoW, Turnstile, SO and Arkose presence/required status;
- whether an error code exists;
- response-key count, body length, and whether Cloudflare mitigation metadata exists.

It excludes device ID, token values, response body, arbitrary persona/error strings, cookies, and prompts.

A regression test was added to assert that the log contains the safe gate flags and does not contain the mock token or persona value.

Files changed:
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime.dart`
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime_test.dart`

Commit chain:
- Runtime change: `b3e8978372af8adc74ba677d27572a38b4ff86a4`
- Test addition: `7d9e20d40b3a8cb66fb6ee1a135bc8b15b40e431`
- Import-order cleanup: `8164d7dbb4f99bbd5ace05e61a733874b866a88e` (current HEAD at checkpoint creation)

Final file blobs read back:
- Runtime: `73d08bd9cff955981eaf03b260e3b5a54199ed42`
- Runtime test: `be6d5b26352abbc5f055a7abfd5ad5a11f559409`

## CI status

Two runtime-only workflow runs were observed on their exact source commits:
- Run `49620134855`, source SHA `b3e8978372af8adc74ba677d27572a38b4ff86a4`, job `152812846598`: in progress at last check.
- Run `49620143938`, source SHA `7d9e20d40b3a8cb66fb6ee1a135bc8b15b40e431`, job `152812876411`: in progress at last check.

Both runs had completed patch application and resource validation and were at Flutter setup. The final HEAD `8164d7dbb4f99bbd5ace05e61a733874b866a88e` differs from the second tested SHA only by Flutter import ordering. No CI success is claimed for the final HEAD. Fetching live job logs while the jobs were in progress returned GitHub `404 BlobNotFound`; this was a log-availability error, not a test failure.

The workflow is runtime-only; APK packaging/publishing must remain skipped. Verify the exact run conclusion and test/analyzer steps before claiming the source change is validated.

## Separate official integration discovery — not a silent route substitution

Current OpenAI documentation now describes an open-source Sign in with ChatGPT flow that can grant eligible ChatGPT Plus/Pro plan usage to an app through OAuth credentials and the public Responses API. It uses:
- PKCE and a registered/dynamically issued client ID;
- user consent for `chatgpt.tokens.use.direct` and `resource.invoke`;
- `GET https://api.openai.com/v1/models`;
- `POST https://api.openai.com/v1/responses` with `store=false` and `stream=true`.

OpenAI explicitly says this plan-use flow should use the public Responses API and not ChatGPT `backend-api` endpoints. It is therefore a distinct supported integration route, not the private Android-app backend route requested by the owner. DSH's historical SIWC attempts had a consent/eligibility blocker and an earlier `invalid_grant`; DSH partner eligibility and a live paid-plan inference result remain unconfirmed. Keep this as a separate fallback candidate, not as evidence that the Android-host route works.

References:
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://developers.android.com/google/play/integrity/verdicts

## Next steps

1. Read the terminal result and relevant test/analyzer logs for runs `49620134855` and `49620143938`; then obtain a runtime-only CI run for final HEAD if required.
2. Keep the Android-host requirements diagnostic strictly no-prompt. After a validated diagnostic APK is built, do not install it until the owner explicitly authorizes that specific install.
3. On a device, capture the safe preflight line from logcat/diagnostic export and classify the actual Android-host requirements response. Do not infer its status from the old UI task.
4. Only if the server response exposes a legitimate login/enrollment/credential path, implement that exact path with DSH's real app identity and genuine credentials. If it explicitly requires official ChatGPT package attestation, record the exact server gate and do not counterfeit it.
5. Keep real inference, streaming completion, cancellation, session continuity, and quota attribution as separate acceptance checks. A successful catalogue or requirements response is not a working provider.


## Documentation correction

- The Android developer reference URL in the reference list above had a domain typo. Correct URL: https://developer.android.com/google/play/integrity/verdicts . No technical conclusion changes.


## Diagnostics-export scope correction

- Re-read the pinned diagnostics exporter and bundle implementation. The standard ZIP includes native engine log, app error log and bounded app evidence; it does **not** include Android logcat. The new Flutter `debugPrint` summary is therefore available through Android logcat, not automatically in the standard ZIP. The device follow-up must collect the relevant logcat lines or add a separately tested app-evidence export path; do not assume the ZIP contains them.


## CI failure diagnosis and runtime-only Maven resolution fix — 2026-12-15

- Re-polled runtime-only run `49620216400` (job `152813132205`, source SHA `8164d7dbb4f99bbd5ace05e61a733874b866a88e`). It failed at Gradle task `:app:mergeArm64DebugAssets`, resolving `org.bouncycastle:bcutil-jdk15to18:[1.81,1.82)`, pulled by `org.bouncycastle:bcpkix-jdk15to18:1.81`. Maven Central returned HTTP 429 for `maven-metadata.xml`. This is a dependency-resolution/rate-limit failure, not a Kotlin source compile diagnostic. APK build/package/publish and all later checks were skipped by the `[runtime-only]` marker.
- The compile-only Gradle init script configured mirrors but omitted the exact BouncyCastle version pins already present in the release-build init script. Added matching `resolutionStrategy.force` pins for `bcutil-jdk15to18:1.81` and `bcprov-jdk15to18:1.81` to the compile-only `beforeProject` configuration.
- Change committed to `.github/workflows/dsh-go-russian-apply.yml` as `2a15ac5068e707530d625cfc7adb2c2167d3b53c`; parent `b8b88627edee60e002981fccdaf1de464c9f243f`; workflow file blob `7b8bcd46e3de0f5306566240135cc840321d2a6d`. Diff review confirms only the 8-line comment/pinning block was added.
- New runtime-only CI run `49627388682` is in progress on the exact new HEAD `2a15ac5068e707530d625cfc7adb2c2167d3b53c`. No success claimed yet.
- Owner clarified that Sign in with ChatGPT has already been attempted and does not work for this project. Mark it as previously tested/failed and do not propose or retry it absent materially changed eligibility or service behavior. The active target remains the owner's Android-client replacement route.
- Next: inspect run `49627388682` through the Kotlin compile and downstream test steps; if it fails, diagnose the exact new error. If it passes, build a diagnostic APK artifact only (no install), then continue the Android-host probe. Device-side logcat capture still requires the owner's device interaction or a supported device/logcat connector.


## Earlier runtime-only CI runs completed successfully — 2026-12-15

- Rechecked the two earlier runtime-only Actions runs rather than relying on the prior in-progress snapshot. Run `49620134855` on source SHA `b3e8978372af8adc74ba677d27572a38b4ff86a4` and run `49620143938` on `7d9e20d40b3a8cb66fb6ee1a135bc8b15b40e431` both completed with conclusion `success`.
- Both runs passed Android Kotlin source compilation, Antigravity metadata contract regression, OAuth/SIWC regression tests on Node 22 and Node 24, provider diagnostics regressions, ChatGPT Anonymous session-header seam tests, bridge protocol/integration compile tests, Dart analysis, Russian localization regressions, runtime build, runtime upgrade-path checks, and real DSH AuthBridge smoke test. APK packaging and live ChatGPT network probes were skipped as intended by `[runtime-only]`.
- These successes cover the safe diagnostics source and test before the import-order-only cleanup commit `8164d7d...`. They do not prove the final cleanup SHA, the later Maven pin fix, an APK, or live Android-host acceptance.
- Run `49620216400` on `8164d7d...` separately failed due Maven Central HTTP 429 for BouncyCastle dynamic version metadata. The compile-only Gradle pin fix is being checked by run `49627388682` on `2a15ac5068e707530d625cfc7adb2c2167d3b53c`.


## Prior diagnostic APK signing baseline — 2026-12-15

- Inspected earlier diagnostic APK workflow run `49532557762` (source `f9e812f31896383e1ef610e34d2d060660f5d242`). Persistent Android signing secrets were present; log explicitly reports `PERSISTENT_ANDROID_SIGNING_KEY_CONFIGURED`. Build and APK verification succeeded; upload artifact `16880325154` (`dsh-go-1.4.1-russian-arm64-apk`) exists.
- That APK predates the new Android-host preflight safe-summary logging and its regression test, so it is not the diagnostic build needed now. The next `[diagnostic-apk]` build should use the same persistent signing secret; compare signing certificate fingerprints before telling the owner it can update the installed side-by-side DSH app.
- Previous APK SHA-256: `45694e85d96114d586fd7fb968789f4af795281e90d1ccc540eb8572cd93364b` (historical artifact only; not the upcoming build).


## Final-source runtime-only CI checks progressing — 2026-12-15

- Run `49627388682` is validating workflow-fix SHA `2a15ac5068e707530d625cfc7adb2c2167d3b53c`. Confirmed success so far: Android Kotlin source compilation (step 18), Antigravity metadata contract (19), OAuth bridge/SIWC regression suites on Node 22 and Node 24 (22, 24), unified provider diagnostics (25), ChatGPT Anonymous DSH session-header seam (26), ChatGPT bridge protocol/integration Flutter tests (27), Dart analyzer (28), Russian localization tests (34), integrated source-tree artifact upload (36), runtime download cache (37). The `[runtime-only]` marker intentionally skipped all live probes and APK packaging; no account authorization or generation request was sent.
- ARM64 runtime build (step 38) is currently in progress. Runtime upgrade contract, Antigravity exclusion, AuthBridge smoke, and completion of the job remain pending.
- Next after full success: trigger one `[diagnostic-apk]` build (not `[final-apk]`), verify persistent signing, APK SHA-256 and artifact; do not install it or change the device. Owner can then choose whether to install and tap the no-prompt Android-host requirements button. The prior diagnostic APK predates this logging change.


## Runtime-only CI fully green — 2026-12-15

- Run `49627388682` completed `success` on exact workflow-fix SHA `2a15ac5068e707530d625cfc7adb2c2167d3b53c`.
- Passed: Android Kotlin compile; Antigravity metadata contract; OAuth bridge/SIWC local regression tests on Node 22 and 24; unified provider diagnostics; ChatGPT Anonymous session-header seam; ChatGPT bridge protocol/integration Flutter tests; Dart analyzer; Russian localization; ARM64 runtime build; runtime upgrade-path contract; Antigravity runtime exclusion; host DSH installation; AuthBridge smoke.
- Skipped intentionally under `[runtime-only]`: all live ChatGPT model/generation/sentinel/MWeb probes, Android NDK setup, release APK packaging, APK tests/upload, and publication. This CI did not send a live ChatGPT prompt or consume account quota.
- Branch source baseline is unchanged from the tested code; subsequent commits are documentation-only. Current next action: trigger one `[diagnostic-apk]` build to package the current safe Android-host preflight diagnostics. It will upload an Actions artifact only; no release publication and no device installation.


- Extracted previous APK artifact `16880325154` and inspected its JAR/v1 signing certificate with `keytool -printcert -jarfile`. Baseline SHA-256 certificate fingerprint: `9E:26:C3:C1:57:96:0F:E9:04:A0:36:63:61:4B:47:8A:F7:29:C4:19:CA:43:89:20:AE:1D:B8:62:79:BF:74:43` (subject `CN=DSH Go Release, OU=Android, O=DSH Go, C=NL`). Compare this exact fingerprint with the new diagnostic APK before advising an in-place update.
