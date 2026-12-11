# ChatGPT — post-update device diagnostics and current blockers

UTC: 2026-12-11T16:19:15.197144Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Verified branch HEAD before documentation update: `97d313ba937690782458fc6c998abc2fdcbf311f`
Scope: ChatGPT SIWC only. No source changes.

## Device archive

- Latest archive found on device: `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261211-191113.zip`.
- Generated: `2026-12-11T16:11:13.032770Z`; size 26,305 bytes; SHA-256 `17b6a3f552fd4350add1b68c32bc4639e7fa5d5b5be894b38e6ef3c64c800e3f`.
- ZIP integrity: all six entries passed (`providers.json`, `engine.log`, `summary.json`, `settings.json`, `app-evidence.json`, `app-errors.json`).
- Installed app reports `1.4.1+12112201`, versionCode `12112201`. Workflow #862 logs independently confirm build #862 generated exactly versionCode `12112201` (run `48796970695`, job `150024580664`, source SHA `68fd6da65847b23deaa2ec924e0031fe716e9181`).
- Runtime: phase running, TAWC/root active, bundled and installed runtime r15 match, no launch/runtime error, safe mode off, local connection connected.
- This confirms the user-installed app corresponds by versionCode to #862. It does not confirm OAuth or inference success.

## Raw engine.log evidence

The retained raw log has 10 ChatGPT attempts and 4 callback/token-exchange paths:
- One earlier attempt ended as `region_not_supported`.
- Three attempts reached accepted callback/state/code and token exchange, then received HTTP 400 `invalid_grant`. Safe diagnostic classification was `shape_string/code_invalid_grant/reason_unclassified`; no usable server explanation was present. Request IDs recorded in this archive:
  - `41d1424f-fd6a-4387-b773-0f160173dd5c`
  - `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`
  - `d7864518-c2e9-4c52-94f4-ed92cd9e5123`
- Each of those three invalid_grant attempts sent the same-tab retry HTML page and recorded response finish, but no second callback followed before timeout. These are retained historical attempts; they do not prove the retry behavior of the newly installed #862 build.
- Six later attempts did not reach callback/token exchange. Four carry the new one-way authorization-state fingerprint marker present in the #862 APK; three of those timed out and the latest was still pending at archive export. Thus the new build's retry path has not yet been exercised by a fresh post-update invalid_grant.
- No successful token exchange, identity verification, grant save, authentication success, or OpenAI Responses request is evidenced in this archive.

The aggregate `providers.json` counters do not match the bounded raw log: it reports 21 attempts, 14 token exchanges, 3 region failures, 9 generic token failures and 16 timeouts, while the raw log excerpt has 10 attempts, 4 exchanges, 1 region failure and 3 invalid_grant events. Aggregation window/scope is unresolved; use raw attempt sequences for per-attempt claims and do not treat aggregate counters as exact live counts.

`app-errors.json` contains one Codex usage-limit error only. It is not a ChatGPT SIWC failure and must not be conflated with this diagnosis.

## Installed APK payload verification

Local APK `/mnt/data/DSH-Go-1.4.1-ChatGPT-diagnostic-862-ARM64.apk` SHA-256:
`fcfec5c0602460149599e154b2009fea0ea5c101c0212cfa644999211f2d9da6`.

The APK payload was re-read. Its `oauth.mjs` includes:
- HTTP 200 retry HTML with meta-refresh, `window.location.replace`, and visible Continue link;
- state fingerprint diagnostics;
- token endpoint status/error-shape/code/reason/Request-ID diagnostics;
- retry response lifecycle markers.
Its `bridge.mjs` includes the dedicated `invalid_grant` UI mapping. Embedded hashes:
- oauth.mjs: `e293e44500e78906287a9485b46c17f436c8377e9681f15ea0e627ce9e873b03`
- bridge.mjs: `28abf328ff447cd6dcd1fb66b88112c89b7cbda13025ce07b4d57f1303ff588d`

CI #862 passed the build, runtime regression, SIWC diagnostics payload guard, retry-handler payload guard, APK verification and artifact upload. It did not prove live sign-in. No new APK was built or installed in this audit.

## Current eligibility and error distinctions

Fresh official OpenAI documentation checked on 2026-12-11:
- SIWC Quickstart says eligible Plus/Pro users can use their ChatGPT plan in an open-source app. Identity-only sign-in uses `openid profile email`; plan usage requires separate Responses scopes.
- The Help Center says anyone can sign in with ChatGPT, while use of a ChatGPT plan in supported apps requires an eligible Go/Plus/Pro/Business plan.
- Errors/recovery says a successful exchange without `chatgpt.tokens.use.direct` should retain identity-only sign-in and disable plan inference; a direct-admission 403 can reflect policy/region; `subscription_sharing_user_not_eligible` is a distinct 403 inference error.
- OpenAI's SIWC sign-in recovery says an authorization-code `invalid_grant` requires discarding that code and starting fresh authorization with the issued client ID. DSH's tested retry follows this rule.
Sources:
  - https://developers.openai.com/siwc/quickstart
  - https://developers.openai.com/siwc/token-sharing-open-source/sign-in
  - https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
  - https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites

The project checkpoint records the active account as Free. Free identity sign-in is allowed, but Free plan-backed inference is not documented as eligible for this open-source SIWC route. DSH currently requests plan scopes and does not expose a separate identity-only mode. This is a confirmed product/eligibility blocker for Free plan inference; it is NOT proof that Free caused the observed HTTP 400 `invalid_grant`. That 400 remains unclassified and requires server-side Request-ID correlation. The one region_not_supported event is separate; no new region rejection was recorded by the four fingerprinted post-update attempts.

## Failed audit attempt

The first focused extraction attempted to use `python3` on the device shell; the binary is unavailable (`python3: inaccessible or not found`). The task did not provide the intended parsed result. It was replaced with a read-only grep/unzip extraction without Python, which completed successfully. No device state was changed.

## Status and next step

- Confirmed: #862 is installed by matching versionCode; runtime is healthy; APK contains the intended new diagnostics and retry HTML.
- Confirmed: previous callback-bearing attempts still show three unclassified HTTP 400 invalid_grant responses and no second callback after retry pages.
- Confirmed: four attempts with the new state-fingerprint marker did not reach callback; therefore the newly installed retry flow has not been live-tested.
- Confirmed: Free plan-backed inference is not eligible/documented for this open-source SIWC route; identity-only sign-in is a separate capability not yet implemented.
- Unknown: server-side cause of the historical invalid_grant; whether the retry HTML successfully navigates in the real browser; paid Plus/Pro live inference.
- Next: continue read-only source design review for an explicit identity-only Free sign-in path without enabling inference; do not silently downgrade scopes after invalid_grant. For live validation of #862's retry handler, a new post-update callback-bearing attempt is required. Do not build another diagnostic APK.
