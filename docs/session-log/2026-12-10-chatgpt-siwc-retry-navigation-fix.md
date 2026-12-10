# ChatGPT SIWC — подтверждённый сбой повторной навигации и исправление

UTC checkpoint: 2026-12-10T20:43:58.642Z
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
HEAD at checkpoint: `8dde9e2af30fbdb43d6de014dbc80a1813627f1a`
Priority: `docs/DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md` remains controlling. ChatGPT/SIWC is still the first active provider; Gemini, Qwen, Claude and DeepSeek are not advanced by earlier premature investigations.

## Device evidence (read-only)

Phone-channel task: `dsh-siwc-current-safe-log-audit-202612102035`.
Queue commit: `e15159c0c4b6e4b00623ec668597cf6ff3245867`.
Result: `telefon-kanal/gotovo/dsh-siwc-current-safe-log-audit-202612102035.json`, result commit `a21eef00cdce76419bfb7a6b9a60d77e65d74696`, completed `2026-12-10T20:35:44Z`, `itog=ok`.

The phone reports installed app versionCode `12101931` / versionName `1.4.1`, runtime `r34-dsh0.2.2-rc.1-node24.22.1-ubuntu24.04.5-58487ab654a0`. The current `dsh.log` is 647,000 bytes. Safe event counts: `token_endpoint_failure_status_ = 10`, `token_exchange_ = 44`, `openai-siwc: = 506`, `attempt_failed = 24`.

Recent R34 event sequences show callback state and code accepted, token exchange started, HTTP 400 `invalid_grant`, then `callback_retry_redirect`, `callback_retry_page_sent`, and `callback_retry_response_finished`. No second `callback_state_accepted` or second `token_exchange_started` appears in the sampled retry sequences. Historical detailed read-only result `gotovo/dsh-go-openai-retry-attempt-details-20261206t111829.json` confirms two separate attempts ending `attempt_failed ... code=timeout` after the retry response finished. Thus the retry response was sent, but the browser did not complete the second authorization callback. This is separate from the still-unclassified first token-endpoint `invalid_grant`.

## Source finding and change

Effective source is reconstructed from pinned upstream `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`, 113 ordered patches, then SIWC transforms in `.github/workflows/dsh-go-russian-apply.yml`.

The previous effective `redirectReply` emitted HTTP 303 with a `Location` header and also attached an HTML body containing a meta refresh. A browser follows the 303 and does not render/execute that body; the supposed HTML fallback was therefore inert. Existing tests checked response status/header/body presence and simulated the next callback from the Location header, but did not check a renderable fallback page. Device logs showed the retry page response finishing without the second callback.

Changed `dsh-go-russian/patches/0109-siwc-single-http-redirect-for-retry.patch` to preserve the renderable HTML retry response from patch 0108 rather than replacing it with 303. Commit: `6e7b540234e61b6572030c8a8ca37cd54c7a10c1`.

Changed `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py` so the final effective response is HTTP 200 HTML with:
- meta-refresh navigation;
- JavaScript `window.location.replace(...)` fallback;
- visible manual Continue link;
- no `Location` header, so the browser actually renders the page.

The redirect target is escaped for HTML attributes; the script target escapes `<`; existing no-store/no-referrer response headers remain. Regression tests now assert status 200, absence of Location, HTML content type, meta refresh, link and script navigation, parse the script target, and simulate the second callback for both object-shaped and string-shaped `invalid_grant` responses.

Transform update commit: `14a90e40778569afbb1f426f684bcd129c652021` initially exposed a stale transform anchor; test-only run #770 failed at transform application with `provide HTML fallback ... expected exactly one match, found 0`. Corrected the transform anchor to match the post-0108/post-0109 source and corrected the second string-error test. Correction commit: `8dde9e2af30fbdb43d6de014dbc80a1813627f1a`.

## CI

- Baseline test-only run #768 / `48641930349`, commit `d957543bc058a471228f0e9d4f5bcd30d3aa4739`: SUCCESS; all 113 patches and the prior transform applied. This was before the retry-page fix.
- Run #770 / `48642584423`: FAILURE at the stale transform anchor described above; no tests or APK build ran.
- Run #771 / `48642829089`, current fix commit `8dde9e2...`: in progress at checkpoint. All 113 patches applied; SIWC transform guard passed; OAuth/SIWC tests passed under Node 22 and Node 24.22.1; provider diagnostics tests passed. Russian localization tests were still running.
- The `[siwc-tests]` marker skips APK packaging/build/install. No APK was built or installed in this checkpoint.

## Scope and next action

No phone settings, region, timezone, VPN, network, account, credentials or provider quota were changed. The phone task was read-only; no sign-in or model prompt was initiated. No Codex was used.

The first HTTP 400 `invalid_grant` remains unclassified; do not claim its server-side cause is solved. This change addresses the confirmed missing second callback after retry. Next: verify run #771 completion. If all regression suites pass, build a new R35 APK from the tested source for user-side validation; do not install it or change the phone without explicit approval. The decisive device check is a second callback after the retry page, followed by token exchange success and a real ChatGPT response. Stay on ChatGPT until the roadmap's completion criteria or a documented technical blocker are met.
