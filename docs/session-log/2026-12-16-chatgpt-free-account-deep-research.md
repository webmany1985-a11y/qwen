# DSH — ChatGPT Free account / Android client deep research

**Recorded:** 2026-12-15T22:30:55Z (2026-12-16 01:30:55 UTC+03)
**Repository:** `webmany1985-a11y/qwen`
**Branch:** `dsh-go-russian-integration`
**Baseline HEAD:** `7c6aed4684fcdcdd3214ba837a6796536967e3bf`
**Owner's current priority:** ChatGPT Provider using the user's ChatGPT Free account; no Codex substitution and no separate OpenAI API billing.

## 1. Scope and authority

The owner's new 2026-12-16 task explicitly reopens ChatGPT as the active provider target. It supersedes the older 2026-12-15 project-context note that had handed off to DeepSeek. The approved provider roadmap (2026-12-10) and ChatGPT execution plan (2026-12-11) were read from the uploaded files. The current task further narrows the target to a supported, truthful user-account route and explicitly excludes fabricated identity, token, OAuth-client or attestation data and bypassing server access checks.

The repository's GitHub connector is the remote source of truth available in this session. It does not expose a local clone or local `git status`; therefore no local working-tree cleanliness claim is made. Branch API read-back confirmed the baseline HEAD above. The latest commit diff contains one change only: an appended line in `dsh-go-russian/tests/unified-multi-model-runtime-only.trigger`; no application source change was introduced by that commit.

## 2. Current baseline and CI

- Current branch HEAD: `7c6aed4684fcdcdd3214ba837a6796536967e3bf`.
- Parent: `5ef5fd673f8fdc3d42c0b990a52efbc2ac733811`.
- Latest commit: `test(dsh): rerun 117-patch runtime baseline after CI guard fix [runtime-only]`.
- Active ordered patch series: 117 patches. `dsh-go-russian/README.md` explicitly says patches 0118/0119 are deferred and are not applied by the active workflow.
- Workflow run #1519, run ID `49663226235`, is in progress on this HEAD. At the last inspection, Android Kotlin source compilation was in progress; the run had not completed. The commit has the `[runtime-only]` marker. The workflow source gates live Anonymous probes on separate explicit markers (`[chatgpt-anon-live-probe]`, `[chatgpt-anon-generation-probe]`, `[chatgpt-anon-sentinel-probe]`, `[chatgpt-anon-mweb-probe]`) and excludes APK packaging for `[runtime-only]`; none of those probe markers is present in the commit message. No live prompt or APK build is part of this run.
- A separate pinned-compaction inspection run #163, run ID `49663226273`, completed successfully; it is not evidence of ChatGPT provider behavior.
- The previous full runtime-only baseline run `49627388682` succeeded on SHA `2a15ac5068e707530d625cfc7adb2c2167d3b53c`. It validates source/runtime regressions only; live ChatGPT probes and APK packaging were skipped. It is not CI for the current HEAD.

## 3. Source audit: existing DSH ChatGPT paths

Reviewed current branch files:
- `dsh-go-russian/chatgpt-anon/README.md`
- `dsh-go-russian/chatgpt-anon/PROGRESS.md` (blob `d268bb3582e7028af48a94a09bb1d6b83ceb2bd0`)
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_client.dart`
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_runtime.dart`
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_sentinel_probe.mjs`
- `dsh-go-russian/chatgpt-anon/chatgpt_anon_guarded_generation_probe.mjs`
- `dsh-go-russian/deferred/chatgpt-subscription-oauth-route-0118.patch` (blob `116ec7c095e05dd7afae6561f40b9bb0276eaa39`)
- `dsh-go-russian/deferred/chatgpt-oauth-hardening-tests-0119.patch` (blob `eabf2742312429903c11a033fe193c3bcb311fc7`)
- `dsh-go-russian/README.md` (blob `3d188eac80062698dff9362117be7c99efb3e00b`)
- pinned upstream `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`: `app/assets/engine/auth/bridge.mjs`, `app/assets/engine/auth/siwc/oauth.mjs`, Android manifest and Gradle configuration.

The Anonymous client is a distinct, reverse-engineered transport. Previous evidence in the append-only ledger records:
- legacy Android `/backend-anon/conversation` generation: HTTP 403 `Unusual activity`;
- earlier Android requirements preflight: HTTP 200 but `force_login=true` with PoW, Turnstile and SO requirements;
- web/MWeb routes also reached authentication/challenge gates;
- no route returned a real answer;
- the later in-app Android-host requirements-only diagnostic did not surface a safe response/status and is inconclusive, not a confirmed server rejection.
The exact root cause of the 403 remains unknown. These results do not prove Free quota exhaustion or a particular Play Integrity rejection.

The reference project `lordmacu/chatgpt_free` was already inspected in the ledger. It uses a fixed Sentinel payload representing a Play Integrity failure and impersonates official Android package identity; that approach was rejected and must not be copied. No fake attestation, package impersonation, device-ID rotation, challenge solving or other protection bypass is to be introduced.

### SIWC / Codex route separation

The pinned upstream auth bridge registers `openai-codex` with display name `ChatGPT`; that label is not proof of normal ChatGPT Free inference. It is the Codex subscription route. Do not select it or spend Codex quota for this project.

Patch 0118 introduces a separate Pi AI `openai` subscription OAuth route, with a stable DSH installation UUID and `chatgpt.tokens.use.direct`; patch 0119 adds scope checks and tests. This is the SIWC/plan-use path, not the Android app backend path and not a Free-specific route. Both patches are currently deferred and outside the active 117-patch series. The owner previously reported SIWC was tried; the ledger records a real OAuth callback/state acceptance followed by token endpoint HTTP 400 `invalid_grant`, reason `unclassified`, request ID `d7864518-c2e9-4c52-94f4-ed92cd9e5123`. That failure's exact cause is unknown and must not be relabelled as a Free entitlement response.

No new condition justifying another SIWC attempt was found in this research. Do not reactivate 0118/0119 or repeat SIWC merely to re-run the same consent flow.

## 4. Free-plan evidence and official SIWC documentation

The supplied 2026-12-11 screenshots were inspected:
- the ChatGPT account menu shows plan `Free`;
- the plan comparison page shows Free;
- the DSH Go authorization consent page shows identity information but states in Russian that the required permission is unavailable for this workspace and plan; the Continue button is disabled.
Personal account identifiers in the screenshots are intentionally not copied into this record.

Official documentation:
- [Sign in with ChatGPT Quickstart](https://developers.openai.com/siwc/quickstart) describes identity sign-in separately from optional plan usage and identifies eligible Plus/Pro users for open-source plan usage.
- [OpenAI Help Center: Using your ChatGPT plan in other apps and sites](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites) says commercial app plan usage is for eligible paid plans, while also saying supported open-source tools remain available to all ChatGPT users.
- [OpenAI Cookbook: Sign in with ChatGPT in an open-source app](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt) describes eligible Plus/Pro users.
- [SIWC errors and recovery](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery) says a valid ID token without `chatgpt.tokens.use.direct` must not proceed to inference; `subscription_sharing_user_not_eligible` is a 403 entitlement/policy denial, and the same request/OAuth flow must not be retried in a loop.
- [SIWC native mobile guidance](https://developers.openai.com/siwc/native-mobile) specifies system-browser authentication (Chrome Custom Tabs on Android), exact registered HTTPS callback/App Link or website-backend callback, and PKCE; it does not document the internal OAuth implementation of the official ChatGPT Android application.

There is an ambiguity in the public wording: the Help Center's open-source-tools sentence is broader than the Quickstart/Cookbook's explicit Plus/Pro eligibility examples. Do not silently resolve this contradiction. For the actual account shown in the supplied screenshots, the observed consent page refused the required plan permission. Current conclusion: Free identity sign-in may be possible, but Free plan inference through the documented SIWC plan-use route is **not confirmed**. No actual `subscription_sharing_user_not_eligible` response was captured in this DSH session, so do not claim that exact server error occurred.

The documented SIWC open-source protocol, if later independently eligible, is:
- dynamic first registration via `client_id=dynamic_agent_client`, app name hint and stable `ext_agent_host_id`;
- external system browser, PKCE S256, state and nonce;
- loopback callback at `127.0.0.1` or the documented mobile HTTPS App Link/backend callback;
- identity scopes `openid profile email`; plan-use scopes `offline_access resource.invoke chatgpt.tokens.use.direct`;
- token exchange at `https://auth.openai.com/api/accounts/oauth/token`, no client secret for the OSS dynamic registration;
- verify ID token against OpenAI JWKS and check granted scopes;
- account-specific model list from `GET https://api.openai.com/v1/models`, filtering `visibility=list`;
- inference at `POST https://api.openai.com/v1/responses`, with `store=false` and `stream=true`.
The official guide explicitly says not to route this SIWC plan-use flow through ChatGPT `backend-api`. This is a ChatGPT-plan Responses API integration, not access to the user's ChatGPT conversations and not an implementation of the official Android app's private client protocol.

## 5. Official Android application identity: public evidence only

The official Google Play listing identifies the application as ChatGPT by OpenAI and uses package ID `com.openai.chatgpt`:
https://play.google.com/store/apps/details?id=com.openai.chatgpt

OpenAI's public `https://chatgpt.com/.well-known/assetlinks.json` associates:
- package: `com.openai.chatgpt`
- SHA-256 certificate fingerprint: `B2:4F:4B:FB:B3:CF:29:3F:93:87:03:B9:D8:70:27:C1:10:2C:C3:6D:C4:FA:20:69:10:E0:89:27:DB:40:47:3C`

This is public Digital Asset Links association data for App Links / credential sharing. It is not a copy of the APK, a decoded AndroidManifest, proof of the server's checks on every inference endpoint, or an OAuth client ID.

Pinned DSH source at `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` sets:
- `namespace` and normal `applicationId`: `io.github.ccch1mneyyy.dsh_app`;
- side builds append an application ID suffix;
- the manifest's visible custom URI route is `dshgo://` for DSH share codes;
- no OpenAI HTTPS App Link / OAuth redirect filter was found in the inspected manifest.
The previous DSH diagnostic APK signer fingerprint recorded in the ledger is `9E:26:C3:C1:57:96:0F:E9:04:A0:36:63:61:4B:47:8A:F7:29:C4:19:CA:43:89:20:AE:1D:B8:62:79:BF:74:43`; this is not the official ChatGPT fingerprint above. It is a historical DSH artifact, not a signature check of a current APK.

Android's Play Integrity documentation says a server can verify package name, certificate digest, version code, app-recognition verdict, app-license verdict and device-integrity verdict. This describes what Play Integrity can provide in general; it does not establish that OpenAI requires each signal on the Anonymous, web or mobile authenticated endpoints. The only route-specific evidence presently available is the previously observed challenge/force-login response. Root cause remains unknown.

## 6. Official APK availability and required evidence

No original ChatGPT APK or split APK set is present in the current uploaded files under `/mnt/data`; the available files are the DSH roadmap, ChatGPT execution plan and three browser screenshots. No official APK binary was found in the DSH repository files inspected.

Therefore the following official-APK facts remain **uninspected**: exact AndroidManifest.xml components/intent filters, target/min SDK, version code/name of the user's installed version, actual signing block and signer certificate, OAuth client IDs/redirect URIs embedded in the binary, local integrity checks, network stack, session storage, model catalog and generation request implementation.

Artifacts required for that phase:
1. Original Google Play-installed `com.openai.chatgpt` `base.apk` and every split APK for the same installed version (not a repackaged third-party APK).
2. Read-only package metadata: `pm path com.openai.chatgpt`, `dumpsys package com.openai.chatgpt` versionName/versionCode and signingInfo, plus Play install source if available.
3. APK verification output: `apksigner verify --print-certs`, `aapt2 dump badging`, `apkanalyzer manifest print`, `apkanalyzer dex packages`, and `unzip -l`.
4. If protocol tracing is later needed, a narrowly scoped, user-initiated official-app sign-in and ordinary generation trace with credentials, cookies, authorization headers and personal content redacted. Do not capture or persist secrets.

No APK was installed, no device settings were changed, and no new account login, OAuth exchange, prompt, challenge response or live provider request was performed during this research.

## 7. Findings and status

**CONFIRMED**
- Current repository branch and HEAD above; active patch series remains 117.
- Current workflow #1519 is runtime-only and still in progress at the last poll; live probe markers and APK packaging are not enabled by this commit.
- Official app package ID and public App Links certificate fingerprint are published by Google Play / OpenAI assetlinks.
- DSH package identity differs from official ChatGPT's published package identity.
- DSH source's `openai-codex` route is not the same route as a dedicated `openai` SIWC plan-use route.
- Supplied screenshots show a Free account and a consent page that says the requested plan permission is unavailable.
- Existing Anonymous generation did not return a real answer; the 403 root cause remains unknown.

**HYPOTHESIS — NOT PROVEN**
- The official Android client may use additional first-party client/session/attestation signals. Play Integrity can expose such signals, but there is no route-specific proof that OpenAI uses them on the tested endpoint.

**BLOCKED**
- Deep inspection of the official ChatGPT APK: binary absent.
- Confirmed ChatGPT Free inference through a supported third-party route: no eligible, documented and successful route established.
- Real generation/streaming/cancellation and quota attribution in DSH: not proven.

## 8. Next concrete steps

1. Obtain the original installed Google Play APK/split set and inspect it read-only. Do not install or alter anything on the device.
2. Continue the official-client source/protocol analysis only after APK inspection; separate local app identity, OAuth client registration, token scopes, account entitlement and server admission.
3. Do not repeat SIWC for the same Free account/consent condition, do not reactivate patches 0118/0119 without a material eligibility change, and do not route through Codex or a paid API key.
4. Keep Anonymous closed as a non-working candidate unless new, legitimate evidence changes the route; do not retry the same legacy generation POST or fabricate attestation.
5. Poll workflow #1519 and record its final result against exact HEAD `7c6aed4684fcdcdd3214ba837a6796536967e3bf`. Source tests/runtime success must not be described as APK or live inference success.

No application source, workflow, provider settings, device settings, account settings, APK installation, or provider quota was changed/used in this research stage.


## Addendum — static transport/runtime source review (2026-12-15T22:32:47Z)

Additional line-level review of:
- `chatgpt_anon_client.dart`, blob `c634e354af36b17f17b35a77eb0409e5f8aebc76`;
- `chatgpt_anon_runtime.dart`, blob `73d08bd9cff955981eaf03b260e3b5a54199ed42`;
- `chatgpt_anon_protocol.dart`, blob `91e52e14cae82e6fbc8f6223b1f3dfca4f2f61c3`;
- `chatgpt_anon_sentinel_probe.mjs`, blob `bda087b4dd79931ae0b78c42c259dd0e8898cf41`;
- `chatgpt_anon_guarded_generation_probe.mjs`, blob `261ec81d4d283db71341d93d7caf05722fdec287`.

### What this implementation actually is

The Android Anonymous adapter is not a ChatGPT Free-account adapter. The normal transport calls `android.chat.openai.com/backend-anon/models`, `/backend-anon/conversation/init`, `/backend-anon/conversation/{id}` and `/backend-anon/conversation`. It sends a DSH-owned `OAI-Device-Id` and target-path/language/trace headers. It does not send an Authorization bearer, ChatGPT account ID, OAuth access/refresh token, browser cookie or official package/signature proof. Its Android-host preflight identifies itself as `OAI-Client-Type: android` but uses the explicit DSH User-Agent `DSH/1.4.1+1 (Android)`. This is anonymous access, not authenticated use of the owner's Free account.

The anonymous model list is derived from the anonymous endpoint's catalogue and optional `versions.enabled/slugs` metadata. It is not tied to an authenticated account or a ChatGPT Free entitlement. The `conversation/init` result is the anonymous route's limits metadata, not proof of the user's Free-plan quota.

The adapter does implement meaningful transport mechanics in source: SSE parsing, bounded response reads, server-selected model slug capture, citations, request abort via `http.AbortableRequest`, and DSH session cursor persistence. Anonymous conversation IDs are tied to the same DSH device identity; the source itself notes anonymous conversations are not listable and another device may receive 404. This is not access to the user's ChatGPT history/session.

Feature limitations are explicit:
- only text prompts are sent to the upstream conversation endpoint;
- text attachments are flattened into prompt text (up to 16 files, 256 KiB each, 1 MiB combined);
- images/vision are not implemented in this adapter;
- required function-tool calls and unsupported response formats are rejected; optional DSH tool offers are ignored and no Tool Gateway tool is executed;
- the request builder sets `history_and_training_disabled: false`; do not describe this Anonymous request as opting out of history/training.

The web-host guarded-generation probe is deliberately fail-closed. It requires the requirements endpoint to return a usable no-auth persona (`chatgpt-noauth`), `force_login=false`, no required PoW/Turnstile/SO/Arkose challenge, a valid Sentinel requirements token and a conduit token before it will issue one generation request. It does not solve or fabricate challenges. Current `[runtime-only]` workflow does not enable this probe.

### Consequence for the requested goal

Even if the Anonymous endpoint later returned a successful answer, it would prove anonymous service access only. It would not prove the user's ChatGPT Free account was authenticated, that Free-plan quota was consumed, or that the provider uses the user's account entitlement. Therefore this adapter cannot be marked as the requested ChatGPT Free Provider. Keep it separate as an experimental anonymous route, with no more same-condition live probes absent new evidence.


## Addendum — installed Google Play APK inventory (2026-12-15T22:37:09Z)

A read-only package inventory was completed through the existing phone channel. The official ChatGPT app is installed on the device from Google Play:

- package: `com.openai.chatgpt`;
- versionName: `1.2026.342`;
- versionCode: `2634224`;
- minSdk: 32; targetSdk: 37;
- lastUpdateTime: `2026-12-14 17:02:20`;
- installerPackageName reported by `dumpsys package`: `com.android.vending`;
- firstInstallTime: `2026-11-22 12:15:15`.

Installed APK set:
- `base.apk`, reported size 101 MB, SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`;
- `split_config.arm64_v8a.apk`, 20 MB, SHA-256 `8526de12520178643f33809d1127c2c8fe926146b13cf68ccdf89f61169e2e5a`;
- `split_config.ru.apk`, 1.1 MB, SHA-256 `a94b255a22e93b5fd62e6ccd2d209a75720bf9a13ed3468d3e17f818d76354a9`;
- `split_config.xhdpi.apk`, 386 KB, SHA-256 `2e8cc2b130f85c00c3b45515c1ee3de6d271ac8810bed6d62292aeb11002e5fd`.

The package manager displayed an internal signature identifier `9d0cd2`; this is not a SHA-256 signing-certificate fingerprint and must not be compared to the App Links fingerprint. The device has `unzip`, but no `apksigner`, `aapt/aapt2`, `apktool` or `apkanalyzer` command was found. The attempted `cmd package get-install-source` command is unsupported on this Android build (`Unknown command: get-install-source`); the package dump's `installerPackageName=com.android.vending` is the available install-source evidence.

A read-only transfer request for the original 101 MB `base.apk` failed with the exact channel limit: `Файл 101 МБ больше предела 25 МБ`. No APK was installed or modified. A separate xhdpi split export was reported successful by phone task `dsh-chatgpt-xhdpi-split-export-20261215t223546`; it is not the base APK and does not provide the app's DEX/manifest analysis.

A second read-only task is queued to extract ZIP structure plus selected manifest/DEX strings without outputting token values: `dsh-chatgpt-apk-static-strings-20261216-0136`. A temporary chunked copy of the base APK would require creating files on device; that has not been done and is not authorized by the current read-only scope. Continue with the static string inventory while waiting for that result.

---

## 2026-12-16 — New owner priority and APK audit checkpoint

The active task is official ChatGPT Android APK/DEX research followed by genuine ChatGPT Free integration in ordinary DSH chat. Open DSH-CHATGPT-ACTIVE-TASK.md first in every new chat. This supersedes previous SIWC-as-active, Anonymous guest solution and next-provider/Gateway instructions. Parent branch SHA before docs update: 06248a060fda0f3d91a06b6b62576a94a02236c2; CI #1536 / run 49670323912 succeeded on that SHA. Detailed static evidence and limitations: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.