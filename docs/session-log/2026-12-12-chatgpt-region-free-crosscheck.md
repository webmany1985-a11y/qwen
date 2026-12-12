# ChatGPT — cross-check of region history and Free plan entitlement

UTC: 2026-12-12T11:27:41.669Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
HEAD before journal update: `ab5b5cc19ddda9d7c0f96b0cbcf49538545af0ca`
Scope: read-only repository/device-evidence review plus current public OpenAI documentation. No source, device, account, network, VPN, region, timezone, or credential changes.

## Region findings

- The historical Germany / timezone / VPN notes found in the older ledger entries around 2026-12-09 belong to Google Antigravity/Gemini eligibility and quota, not to a demonstrated successful ChatGPT SIWC route. They describe Google FetchConfig / AICode location eligibility, not OpenAI.
- The latest ChatGPT-specific handset evidence is different: on 2026-12-12, seven distinct SIWC token-exchange attempts were explicitly rejected with OpenAI `region_not_supported`. A separate unauthenticated `GET https://api.openai.com/v1/models` returned HTTP 403 `unsupported_country_region_territory`.
- The phone egress probe recorded public IP `46.216.90.70`, Cloudflare `loc=BY`, `colo=WAW`, `warp=off`, `gateway=off`; Android default network was LTE/MTS, interface `rmnet_data2`, capability `NOT_VPN`. Thus the latest measured handset route was not the remembered Germany/VPN state.
- Same IP later received HTTP 401 on repeated unauthenticated API GETs and HTTP 200 on HEAD to auth/chatgpt roots through another Cloudflare POP. This variability does not erase the seven explicit SIWC region rejections; HTTP 401/200 on unauthenticated probes is not successful SIWC or inference.
- The last recorded handset egress measurement is from 2026-12-12 10:00Z; no newer completed handset egress result was found in the currently inspected records. The current chat's coarse France estimate is not handset egress evidence.
- Current official OpenAI supported-country list includes Germany and France, and does not include Belarus. This confirms Germany is a supported country in principle; it does not show the phone was egressing through Germany during the seven rejected SIWC attempts.

## Free plan / authorization findings

- Screenshots from 2026-12-11 show the authenticated ChatGPT account as Free and the separate permission to use ChatGPT plan limits as unavailable; Continue was disabled. The exact policy predicate (Free alone vs workspace/account policy) was not isolated by the screenshot.
- Current OpenAI SIWC Errors and Recovery documentation says: if OAuth succeeds but `chatgpt.tokens.use.direct` is absent, retain identity sign-in but disable plan inference; do not proceed to inference. A direct-route 403 can separately represent policy/permission such as serving region; `subscription_sharing_user_not_eligible` is a distinct Responses-stage eligibility error.
- Source review: DSH requests plan-use scopes in its existing full SIWC flow and keeps inference fail-closed when plan permission is missing. The separate identity-only design review found that an explicit identity-only mode is not implemented. Adding identity-only sign-in would improve account status UX but would not provide Free plan inference.
- Therefore the observed Free account's plan-use consent is a confirmed entitlement gate for this account/session, but the exact OpenAI policy reason remains unknown. It is not evidence that the earlier token-endpoint `invalid_grant` was caused by Free.

## Separate invalid_grant finding

- Two historical callback-bearing attempts reached accepted state/code and then received HTTP 400 `invalid_grant` with no classifiable response detail. Request IDs are retained in the private evidence packet; no request IDs were sent to Support.
- Client-side audit and tests cover callback parsing, duplicate/replay protection, concurrency, PKCE verifier scope, opaque code URL/form round-trip, Node Fetch serialization and Node 24 parity. No source mismatch was found in the intended client ID, code, verifier, redirect URI or resource fields. Actual wire bytes and server-side rejection reason remain unknown.
- This issue is distinct from the seven explicit region rejections and the later callback timeouts. Do not patch OAuth parameters speculatively.

## Workflow in progress

- Existing run `48968179842`, job `150612664249`, source SHA `229a1de1da51c63f55f79f137e45476a8b9589ef` remains in progress. At the time of this note: 32 steps succeeded, 0 failed, APK build step active, 12 pending. User explicitly said to let this already-running build finish. No duplicate workflow was started.
- This build does not resolve upstream country or plan entitlement gates. No APK was installed and no phone/account/settings action was performed.

## Next action

1. Let run `48968179842` finish; inspect the exact final result and artifact integrity only.
2. Do not start another APK build.
3. For region, use a fresh read-only handset egress probe only when the phone channel runner can process the existing queue; the last egress result remains BY/NOT_VPN. Do not change VPN, network, region or timezone.
4. Keep Free plan consent, region admission, and historical `invalid_grant` as three separate failure classes. No speculative OAuth changes. Continue source-side work only where a concrete DSH defect is demonstrated.


## 2026-12-12T14:50Z — diagnostic APK build completed and artifact independently verified

- Existing workflow run `48968179842` completed with conclusion `success`; job `150612664249` also completed successfully. Source SHA remains `229a1de1da51c63f55f79f137e45476a8b9589ef`. No second build was started.
- All required job steps succeeded, including apply all 114 patches, SIWC invalid_grant mapping guard, resource validation, Node 22 and Node 24 OAuth/SIWC regressions, unified provider diagnostics, localization regression, arm64 Android runtime build, auth bridge smoke against real DSH runtime, release APK build, APK/SHA verification, SIWC diagnostics inside APK, single-attempt callback/app-return/token-exchange packaging guard, and artifact upload. Qwen Account Plus/Pro integration and Qwen OAuth tests were skipped by workflow design; this does not affect the ChatGPT-only scope.
- Workflow artifacts: APK artifact ID `16615221289`, name `dsh-go-1.4.1-russian-arm64-apk`, size 228,066,675 bytes; integrated source artifact ID `16614261630`, size 456,970,638 bytes. Both reported unexpired.
- Downloaded APK ZIP to `/mnt/data/dsh-go-1.4.1-russian-arm64-apk-16615221289.zip`; ZIP SHA-256 `9e735cd0bf37db0ba55f9c07b4a13812fc86930078fcd2e651f34b86f9c74ba3`; `unzip -t` passed. Archive contains `app-arm64-release.apk` and `SHA256SUMS`. Extracted APK to `/mnt/data/dsh-go-1.4.1-russian-arm64-16615221289.apk`; SHA-256 `69523ae8e175a8d3b9e7472747c034926a11597460594c5f07d766d7fe68a6fe`, matching embedded checksum exactly.
- APK v1/JAR signature check was run with `jarsigner -verify -verbose -certs`; the certificate validity date is 2054-04-15. The captured tail did not include the final overall verifier summary, and Android apksigner/v2-v3 verification was not performed. Do not overstate this as full Android signing verification.
- Phone channel: `telefon-kanal/ochered/20261212T092500Z-dsh-post-899-installed-full-diagnostic.json` remains present in the queue; no corresponding new result was found in the inspected `gotovo` directory. Do not enqueue a duplicate. The task is read-only and selects the latest diagnostics ZIP by mtime when executed. Therefore no fresh handset egress or post-build installed-app evidence is available yet.
- No APK installation, OAuth attempt, account/network/VPN/DNS/region/time change, or support contact. Live ChatGPT inference remains unverified. Next: wait for the already queued phone diagnostic to produce a result; then inspect it, and only use a fresh ordinary-network egress observation to decide whether one controlled SIWC attempt is appropriate.


### Follow-up verification — APK v1 signature

A complete second invocation of `jarsigner -verify -verbose -certs` on `/mnt/data/dsh-go-1.4.1-russian-arm64-16615221289.apk` explicitly ended with `jar verified.` and identified signer `CN=DSH Go Release, OU=Android, O=DSH Go, C=NL`. This confirms the JAR/v1 signature. It does not substitute for Android apksigner verification of v2/v3; `apksigner` is not available in this runtime. Local `aapt` is also unavailable, although the workflow's Android manifest/package verification step succeeded.


## 2026-12-12T15:00Z — phone command expiry and shell-command audit

- Audited the outstanding task in `webmany1985-a11y/telefon-kanal`: `ochered/20261212T092500Z-dsh-post-899-installed-full-diagnostic.json`, ID `dsh-post-899-installed-full-diagnostic-20261212-1225`. Its `sozdano` field was only `2026-12-12` (date without time). `telefon-kanal/README.md` explicitly says commands older than 10 minutes are rejected (`prosrocheno`). Therefore the task was malformed/expired on arrival; the absence of a result is not evidence that the phone is slow or offline. No matching response was found in the latest `gotovo` commits.
- Audited shell assumptions against the prior successful response `gotovo/dsh-post-899-installed-full-diagnostic-20261212-0946.json`: package ID `io.github.ccch1mneyyy.dsh_app.test`, archive directory `/storage/emulated/0/Download/DSH-Go`, and `find ... -printf` inventory method are confirmed. The prior successful output confirms runtime manifest wasn't at either guessed path (no manifest lines printed); avoid treating empty manifest output as a runtime failure. The archive has `summary.json`, `providers.json`, `settings.json`, `app-evidence.json`, `engine.log`; it does not contain `app-errors.json`. The earlier task also used a wrong `app-errors.json` member name. `stat -c`/`getprop`/`ip route` were unnecessary for this focused log read.
- Replaced the expired task with a concise read-only command: `telefon-kanal/ochered/20261212T150029Z-dsh-post-899-fast-diagnostic.json`, ID `dsh-post-899-fast-diagnostic-20261212t150029z`, created `2026-12-12T15:00:29.914Z` (full ISO timestamp, within queue TTL). Corrected shell output escaping after rereading the stored JSON. It selects the latest ZIP from the verified directory, checks archive integrity and SHA-256, reads summary/providers, and filters ChatGPT/SIWC engine events. No app/device/account/network setting changes.
- As of this check, no response for the new task had appeared yet; latest `gotovo` commits were still from 10:09Z. Do not infer completion. Next: poll for the exact task ID, verify `itog` and `vyvod`, then analyze the captured logs. No new APK build, install or OAuth attempt.

 
## 2026-12-12T15:19Z — egress routing and SIWC manual-prompt lifecycle
 
- Read-only handset task `dsh-routing-summary-20261212t151504` completed `ok` at `2026-12-12T15:15:55.861471Z`. Cloudflare trace: egress IP `57.129.0.97`, `loc=DE`, `colo=FRA`, WARP/Gateway off. This is the handset's observed egress at probe time; it does not establish physical location or the route used by every app request.
- HTTPS/TLS checks at the same probe: `chatgpt.com` HTTP 200, `auth.openai.com` HTTP 200, `api.openai.com/v1/models` HTTP 401 without an API key; TLS verification result 0 for all. These establish endpoint reachability, not SIWC authorization or plan inference.
- Android policy routing: `ip route get 1.1.1.1` from root resolves via `tun0`, table `tun0`, source `172.16.0.1`. Rules include multiple local-UID ranges routed through `tun0`; `tun0` table has default route via `tun0`. Thus the tunnel participates in system routing and may carry app traffic. Its owning app/UID and exact per-app route are not yet established. No settings changed.
- Queued a separate read-only tunnel-owner inspection: `telefon-kanal/ochered/20261212T151900-dsh-tun0-owner-inspect.json`, ID `dsh-tun0-owner-inspect-20261212t151900`, commit `12ad2d1f4a4a7e083354b49b5ec4341241c1ab3c`. Await its exact result; do not duplicate.
- Re-read applied SIWC patch `0101-siwc-manual-callback-and-safe-diagnostics.patch`. It waits 15 seconds after authorize URL notification, then calls `prompt({placeholder: 'Вставьте полный URL возврата из браузера', signal})` if loopback callback has not arrived; manual URL validation checks origin, path, state, duplicates, client ID and code/error consistency. It races the manual prompt against the loopback callback.
- Compared pinned upstream bridge source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`: `#onPrompt` creates a pending answer, publishes the placeholder and sets UI phase `open`/ `prompt`; `appAuth/answer` resolves it. The bridge's default overall attempt TTL is 10 minutes (`ATTEMPT_TTL_MS = 10 * 60 * 1000`). On timeout, the attempt aborts and the pending prompt is rejected. This explains the lifecycle structurally, but does not prove whether the installed app actually rendered the prompt or whether a user response was sent.
- Latest ZIP evidence remains the 15:00:59 archive SHA `303e64cef7e90fa368dd237d7a69427bbe0abc28046b19a425c3003387b0f000`; runtime healthy with TAWC root active/direct engine inactive. SIWC attempts in that archive ended after `manual_prompt_pending` with timeout; no successful token exchange or inference.
- Keep the causes separate: historical region rejections, Free plan-use consent unavailable, historical `invalid_grant`, and current manual-prompt timeouts. Germany egress/reachability does not retroactively resolve any of them. No OAuth retry, APK install, source logic change, or device/network/account setting change.

 
## 2026-12-12T15:20Z — VPN owner and DSH UID route confirmed; correction
 
- Follow-up phone task `dsh-app-vpn-route-uid-152000` completed `ok` at `2026-12-12T15:20:12.486825Z`. Package Manager reports DSH package `io.github.ccch1mneyyy.dsh_app.test` UID `10406`, versionCode `12121926`, versionName `1.4.1`; VPN package `com.fast.free.unblock.secure.vpn` UID `10393`, versionCode `202610120`, versionName `4.4.5`.
- `ip route get 1.1.1.1 uid 10406` returns `dev tun0 table tun0 src 172.16.0.1`. Thus the DSH app UID is positively covered by the active tunnel route. The VPN network's Android UID range reported in `dumpsys connectivity` includes UID 10406 (and also 10393); do not say the VPN app UID is excluded from that UID set. Android's protected underlying tunnel socket behavior is not established by this route lookup alone.
- Correction to the immediately preceding 15:19 chat wording: the earlier statement that the VPN client itself is excluded from the route was unsupported and is withdrawn. What is confirmed is the active VPN owner/package and that DSH UID 10406 resolves via `tun0`.
- The observed Germany egress is therefore consistent with DSH traffic being routed through this active VPN. It is not evidence of physical device location or that every Android app uses that path.
- No settings changed; no install, OAuth attempt, or source-code change.

 
## 2026-12-12T15:21Z — DSH prompt UI path audited
 
- Read pinned upstream UI source at `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`: `app/lib/state/subscriptions_state.dart` and `app/lib/ui/providers/subscription_sheet.dart`.
- `LoginSession` starts the bridge attempt, polls `appAuth/poll` every 1 second, resets missed-poll count on success, and exposes each returned `LoginStep` to listeners. Prompt answers call `appAuth/answer` immediately and then poll again. It gives up after 3 consecutive poll errors; no such UI poll failure is established by current phone logs.
- The subscription sheet's state listener opens the authorize URL on `LoginPhase.open`; `LoginPhase.prompt` renders `_PromptBody` with the supplied placeholder, a text field, paste action, and confirm button. Confirm calls the session answer method. This confirms the pinned app source contains a complete UI path for the manual callback prompt.
- Therefore the source design does not omit the manual prompt UI. The remaining unknown is runtime behavior: whether the sheet stayed mounted/foregrounded and actually displayed the prompt during the recorded attempt, and whether an answer RPC was sent. Existing logs show prompt pending then timeout but do not record a UI phase snapshot or answer event. No root cause assigned.
- Route evidence from the 15:20 task: installed DSH UID 10406; `ip route get 1.1.1.1 uid 10406` resolves via `tun0`. VPN package UID 10393; app version 4.4.5. This confirms DSH UID is covered by the active tunnel route. Do not claim VPN app UID excluded.
- No source edit/build/install/OAuth retry or device setting change.


## 2026-12-12T15:35–15:40Z — Fresh VPN egress, Free-plan consent evidence, and SIWC follow-up

- Read-only phone task `dsh-chatgpt-fresh-route-vpn-siwc-20261212t1534z` completed `ok` at `2026-12-12T15:35:30.409995Z`. Cloudflare trace: egress `57.129.14.137`, `loc=DE`, `colo=FRA`, WARP/Gateway off. OpenAI endpoint checks: `chatgpt.com` HTTP 200, `auth.openai.com` HTTP 200, `api.openai.com/v1/models` HTTP 401 without API key; TLS verification result 0. Reachability is confirmed; authenticated SIWC/inference is not.
- Same handset check: Android VPN `com.fast.free.unblock.secure.vpn`, UID `10393`, active `tun0`; DSH package `io.github.ccch1mneyyy.dsh_app.test`, UID `10406`; `ip route get 1.1.1.1 uid 10406` resolves through `tun0`. VPN UID range reported by Android includes DSH UID. No network or device settings were changed.
- Public network lookup for the exact egress `57.129.14.137` identifies OVH GmbH / AS16276 and a datacenter/VPN exit; Scamalytics reports medium risk score 55 and detects anonymizing VPN/datacenter characteristics. This is third-party IP intelligence, not evidence that OpenAI blocked or rejected the address. Sources: https://scamalytics.com/ip/57.129.14.137 and https://www.bigdatacloud.com/network-lookup/57.129.0.0/17.
- Revalidated that the newest phone diagnostics ZIP is still `dsh-go-diagnostics-20261212-160059.zip`, generated `2026-12-12T15:00:59.693259Z`, size 25,519 bytes, SHA-256 `303e64cef7e90fa368dd237d7a69427bbe0abc28046b19a425c3003387b0f000`; ZIP integrity passes. It is an older snapshot, not a fresh 15:35 capture. Runtime values in it remain `running`, no app runtime error, TAWC root active, direct engine inactive.
- Re-inspected the three user-provided 2026-12-11 screenshots. The ChatGPT consent page explicitly says the required permission is unavailable for the current workspace/plan and disables Continue; the subsequent pricing/account screenshots show the account on Free. This is evidence that the displayed Free account could not grant that plan-usage permission in that consent flow. It does not prove that every possible Free inference route is unavailable, and it does not establish the plan currently active after the screenshot date. Keep Free entitlement separate from region, callback, token exchange and inference.
- Source review: patched SIWC waits 15 seconds for the loopback callback, then calls the manual URL prompt. The pinned app UI polls `appAuth/poll` every second, renders `LoginPhase.prompt`, and submits through `appAuth/answer`; three consecutive poll errors fail the UI session. Bridge attempts expire after 10 minutes. Existing phone logs show `manual_prompt_pending` then `attempt_failed`, but do not expose whether the prompt was rendered or an answer RPC was sent. No root cause for the callback timeout assigned.
- Phone reports OS timezone `Europe/Berlin`; historical DSH launch lines contain both `TZ=Europe/Minsk` and `TZ=Europe/Berlin`. This is an environment difference across logged launches, not evidence that the Android timezone changed. No settings changed.
- A follow-up read-only phone task to capture current foreground activity, exact SIWC event codes and recent logcat was queued as `dsh-chatgpt-current-ui-auth-log-tail-20261212t1545z`; result pending at journal time. A previous 15:40 task was consumed from `ochered/` but no matching result file was visible in `gotovo/`; treat that attempt as incomplete and do not infer its output.
- No source edit, build, install, OAuth retry, account action, or device/network/VPN/time/region setting change. ChatGPT remains the only active provider; live inference remains unverified.


## 2026-12-12T15:38Z — First callback succeeds; token exchange is invalid_grant; runtime behavior differs from APK

- Read-only task `dsh-chatgpt-attempt-99e1-event-context-retry-20261212t1555z` completed `ok` at `2026-12-12T15:38:52.332877Z`. For attempt `99e1f350-f19c-4c47-b3ed-3bf3fafb33c4`, exact events are: `callback_state_accepted` → `callback_code_accepted` → `automatic_accepted` → `browser_callback_received` → `token_exchange_started` → token endpoint HTTP 400, response shape string, OAuth code `invalid_grant`, reason `unclassified`, request ID `d7864518-c2e9-4c52-94f4-ed92cd9e5123` → `token_exchange_invalid_grant_retry` → `callback_retry_redirect` → `callback_retry_page_sent` → second `manual_prompt_pending` → `callback_retry_response_finished` → `attempt_failed code=timeout aborted=false`.
- This establishes that the initial browser callback and state validation succeeded. The first hard failure is token exchange HTTP 400 `invalid_grant`; the precise provider-side reason is not exposed by the response diagnostic (`reason=unclassified`). Do not attribute this to region or plan entitlement. The subsequent timeout belongs to the second authorization flow and is a downstream effect of the retry path.
- Verified GitHub Actions artifact ZIP `dsh-go-1.4.1-russian-arm64-apk-16615221289.zip` again: SHA-256 `9e735cd0bf37db0ba55f9c07b4a13812fc86930078fcd2e651f34b86f9c74ba3`; embedded APK SHA-256 `69523ae8e175a8d3b9e7472747c034926a11597460594c5f07d766d7fe68a6fe`; `unzip -t` passes. Extracted embedded `assets/flutter_assets/assets/engine/auth/siwc/oauth.mjs`: exactly one `manual_prompt_pending` marker, one `token_exchange_started`, one `token_exchange_failed_`, bounded loop `for (let attempt = 0; attempt < 1; attempt++)`; zero occurrences of `token_exchange_invalid_grant_retry`, `callback_retry_redirect`, `callback_retry_page_sent`, `callback_retry_response_finished`. Thus the packaged APK source explicitly disables automatic reauthorization.
- The phone engine log contains the retry-only events absent from that APK. This is a confirmed code/runtime provenance mismatch for the recorded execution: the running engine behavior does not match the embedded APK source. Most likely area to verify is the separately provisioned runtime rootfs source/cache; exact cause remains unconfirmed until the queued rootfs hash comparison completes. Do not yet label the rootfs stale as a proven root cause.
- The 15:40 log-context extraction attempt failed: shell error `/system/bin/printf: Argument list too long` because the entire 336 KB engine log was placed in a shell variable. It was replaced by bounded streaming `grep -n -C` and completed successfully; do not repeat the failed whole-log shell-variable method.
- The 15:36 read-only foreground check showed DSH process PID 22155 alive while Android's resumed/focused activity was `com.openai.chatgpt/.MainActivity`; the recent logcat filter returned no matching SIWC/UI RPC entries. This does not establish whether the DSH prompt UI was mounted earlier in the recorded attempt.
- Read-only tasks queued for runtime rootfs OAuth/bridge source hashes and installed base.apk SHA-256: `dsh-runtime-oauth-source-vs-apk-hash-20261212t1539z` and `dsh-installed-apk-fingerprint-20261212t1540z`; pending at journal time. No install or app/data changes.
- No source edit, rebuild, OAuth retry, or device/account/network/VPN/time/region setting change. ChatGPT remains the sole active provider; live inference unverified.
