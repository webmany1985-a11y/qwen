# DSH ChatGPT Play Integrity and model-picker audit — 2026-12-17

## Public Android auth integrity flow

Additional source inspection of the verified run-15 APK artifact identified a public Play Integrity cookie flow, distinct from the internal DeviceIntegrityService route:

1. Public Standard Integrity API wrapper:
   - defpackage.asa0.a(long cloudProjectNumber) checks that com.android.vending is enabled; otherwise it throws PlayStoreDisabledException.
   - It constructs PrepareIntegrityTokenRequest and prepares the StandardIntegrityTokenProvider.
   - defpackage.csa0.a(String requestHash) constructs StandardIntegrityTokenRequest with the requestHash and requests the signed token.
   - com.openai.integrity.impl.g is the app-facing provider around these operations.
2. The official cloud project number is passed by see0 case 15 as 4906872596L to asa0.a. This is a source-confirmed constant, not a DSH-owned project number.
3. cnf0 is the public Play Integrity cookie manager. It obtains a Standard Integrity token through tyu0, builds qyu0 from the integrity response, and submits it through b70/llq0. The confirmed path segments are playintegrity and preauth_playintegrity. The exact base URL remains unknown because the un6 network-client class/base configuration is not in the source export.
4. The resulting cookie is stored under _playintegrity or _preauth_playintegrity in the app cookie store. z5j1 Auth0WebLogin retrieves it and attaches preauth_cookie and preauth_cookie_failed to the authorization flow. This is distinct from the main conversation X-Sentinel-Payload and from the internal-only sentinel/chat-requirements endpoint.
5. The auth flow uses DPoP signing and may conditionally request preauth cookies depending on flow context. Do not treat the browser/Auth0 path as the selected DSH solution without resolving the project decision; however, the Play Integrity cookie path is evidence that the official first-party login depends on more than a bearer token.

## Package and Play Integrity compatibility

- Official app's Standard Integrity preparation uses cloudProjectNumber 4906872596.
- DSH pinned applicationId is io.github.ccch1mneyyy.dsh_app.
- Google's official Play Integrity documentation says the Standard API prepares the provider with a Google Cloud project number and requests tokens bound to a requestHash. The resulting verdict includes requestPackageName; Play Integrity data also includes package name, version, signing certificate and Play license status. The server is expected to validate these details against the protected request.
- Therefore, DSH cannot assume that calling the official app's cloud project number from its own package produces an accepted OpenAI token. Do not reuse OpenAI's project number as if it were DSH's, spoof package/signature, or fabricate an integrity token. DSH could have its own Play Integrity project linked to its own app, but whether OpenAI's backend accepts that identity is unknown.
- This is a concrete compatibility question behind the unresolved app-substitution mechanism. It is not proof that the backend rejects DSH; only server-side behavior can establish that, and no live probe was performed.

## Model picker discovery

- aqf0 is the Android ModelPickerViewModel. It consumes y3u/e3u model-picker data and updates gof0 model-picker state.
- y3u/e3u source was not included in the 6,247-class export. The exact model-catalog endpoint and response schema are therefore still unknown.
- x2u is a conversation/model coordinator, not a model catalog endpoint. u8l1 contains an internal-model registry marker but does not establish the public model list.
- Add y3u, e3u, d2o0, n3u and related model-picker classes to a later targeted export after the current 31-class run completes. Do not assume /backend-api/models.

## Failed local attempts

- A source-extraction command attempted to read yhg1.java from an incorrect archive path; asa0, csa0 and hyk1 had already been extracted, then the script stopped with KeyError. No source or repository files changed. The builder class remains unexported; this does not block the confirmed cloud-project/requestHash flow.
- A separate local grep attempt used bytes against str and failed with TypeError; the corrected search was run and found aqf0/y3u/e3u model-picker references. No project files changed.

## Evidence workflow state

Run 50148131423 / job 154638197361 remains in single-class debug decompilation at last poll. Five setup steps passed; callgraph, redaction and artifact upload are pending. A log retrieval attempt returned Azure BlobNotFound. Do not start a duplicate.

No DSH source patch, runtime/APK build, device/account/settings change or live ChatGPT authorization/inference was performed.
