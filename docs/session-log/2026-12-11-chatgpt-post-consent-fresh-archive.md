# ChatGPT — свежий архив после экрана plan-use consent

Дата проверки: 2026-12-11  
Телефонный task: `dsh-chatgpt-after-consent-screen-readonly-20261211-1848`  
Task result: `webmany1985-a11y/telefon-kanal/gotovo/dsh-chatgpt-after-consent-screen-readonly-20261211-1848.json`  
Task completed: `2026-12-11T18:49:11.534370Z`  
Тип: read-only; `menyaet=false`.

## Архив

- Device path: `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261211-211746.zip`
- `generatedAt`: `2026-12-11T18:17:46.874513Z`
- Device-local mtime: `2026-12-11 21:17:47.859341111 +0300`
- Size: 25,882 bytes
- SHA-256: `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`
- ZIP integrity: passed; all checked entries report OK.
- Installed app: `1.4.1+12112201` / versionCode `12112201` (diagnostic build #862).
- Runtime summary: phase `running`, error `null`; local host state `connected`.

The archive was generated 19 seconds after the last screenshot in the 18:16:41Z–18:17:27Z capture window. It is therefore temporally fresh enough to inspect the same browser session window, unlike the prior 16:11Z archive.

## Safe SIWC event findings

- Two callback-bearing attempts reached `callback_state_accepted`, `callback_code_accepted`, `browser_callback_received` and `token_exchange_started`.
- Both token exchanges returned HTTP 400, body shape `string`, OAuth code `invalid_grant`, diagnostic reason `unclassified`.
- Both attempts emitted `token_exchange_invalid_grant_retry`, `callback_retry_redirect`, `callback_retry_page_sent`, and `callback_retry_response_finished`. No subsequent accepted callback is recorded after either retry page.
- The later event stream contains multiple further browser authorization attempts that reached `notification_delivered` and `manual_prompt_pending`; five of these include the #862 one-way authorization-state fingerprint marker. The exported safe event sequence contains no later `callback_state_accepted` or `token_exchange_started` after those pending attempts.
- The archive does not expose per-event timestamps or attempt IDs in this bounded result, so the exact screenshot-to-attempt mapping is not proven. The generation time and sequence strongly correlate the latest pending browser attempt(s) with the screenshots.

## Interpretation

**Confirmed:** the installed #862 build served the retry HTML and the browser response finished; the retry handler was exercised on-device. It did not produce a subsequent accepted callback in the captured sequence.

**Strongly supported:** the immediate Free-account flow blocker is the external OpenAI plan-use consent screen: account identity is recognized, but the separate plan-use permission is unavailable and Continue is disabled. The latest device archive now corroborates that the browser authorization flow remained pending without a callback after the screenshot window. This is not a missing-listener diagnosis.

**Still unknown:** why the earlier token endpoint exchanges returned `invalid_grant`. The server diagnostic remains `reason_unclassified`; the Free plan-use consent denial is a separate stage and is not established as the cause of those HTTP 400 responses.

**Not proven:** the exact policy predicate behind the disabled permission (Free eligibility alone vs selected workspace policy or their combination). Do not infer it from screenshots alone.

## Consequences / next steps

- Do not build another diagnostic APK: #862 already contains the retry handler and the fresh archive confirms it was exercised.
- Do not repeat authorization just to reproduce the same consent screen.
- Preserve the inference fail-closed guard when `chatgpt.tokens.use.direct` is unavailable.
- Keep Free plan-use eligibility and historical `invalid_grant` as separate issues.
- Plus/Pro live inference, streaming, cancellation, session persistence and quota attribution remain unverified.
- No source, test, build, APK, device, account, plan, region, network or settings changes were made during this device poll.
