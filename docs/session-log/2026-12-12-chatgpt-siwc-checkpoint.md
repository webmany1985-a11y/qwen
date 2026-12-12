# DSH ChatGPT SIWC checkpoint — 2026-12-12

Checkpoint time: 2026-12-12T04:11:20Z

## Goal

Complete the ChatGPT provider integration in DSH Go. Current active provider remains ChatGPT. The immediate unresolved issue is the initial SIWC authorization-code token exchange returning HTTP 400 `invalid_grant`. Do not switch to another provider.

## Repository integrity

- Main repository: `webmany1985-a11y/qwen`
- Branch: `dsh-go-russian-integration`
- Branch HEAD at the time of this checkpoint's first creation: `b4f5668b7cd0d71a0adfa624b33fffc8967f003f`. Later documentation-only commits advanced the branch; latest known HEAD before this refresh: `4a76f0ea48aa33f327ad219e02ce7ac94bc73c06`. Always fetch the live branch HEAD before resuming or editing.
- Last tested source/workflow SHA: `10cc4f5291fd5f264efdeb6c27605b04c75aa00d`
- Compare `10cc4f5...` → current HEAD `b4f5668...`: documentation-only changes in `DSH-SESSION-LEDGER.md`, `providers/chatgpt/PROGRESS.md`, and session-log documents. No source/workflow changes after the successful test run.
- GitHub remote state inspected. Local git worktree status is unavailable in this session and is not claimed.
- No unrelated provider/source files were changed.

## User-approved priority

The user explicitly redirected the work away from repeat authorization and back to the original callback/token exchange. The project must diagnose the first exchange, not loop through new authorization attempts. Do not ask the user to repeat already-known context or say “continue” before doing available work.

## Device evidence — original callback works

Archive:
- `dsh-go-diagnostics-20261211-211746.zip`
- SHA-256: `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`
- mtime: `2026-12-11 21:17:47.859 +0300`
- per-event timestamps are not present in the extracted event lines; only archive mtime is available.

Raw `engine.log` counts:
- `callback_state_accepted=2`
- `callback_code_accepted=2`
- `browser_callback_received=2`
- `token_exchange_started=2`
- `token_endpoint_failure_status_400=2`
- `token_exchange_invalid_grant_retry=2`
- `callback_retry_redirect=2`
- `callback_retry_page_sent=2`
- `callback_retry_response_finished=2`
- `authorization_state_fingerprint=5`

Two initial callback-bearing attempts:
1. attempt `0f1c679e-fe51-4d11-919d-7dabe3223cdc`, request ID `ba4d585a-f8c9-4c80-ac49-876a9ab3389c`
2. attempt `99e1f350-f19c-4c47-b3ed-3bf3fafb33c4`, request ID `d7864518-c2e9-4c52-94f4-ed92cd9e5123`

For each: callback listener ready → notification delivered → state accepted → code accepted → browser callback received → token exchange started → HTTP 400 string `invalid_grant`, reason unclassified. The old build then sent a retry redirect and finished its response, but no second callback arrived after either redirect.

Seven later browser authorization starts had notification delivered/manual prompt pending but no accepted callback and no token exchange. Do not count them as token-exchange failures. Five included state fingerprint events.

## Source audit and conclusion

Pinned upstream: `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.

- The original upstream `oauth.mjs` already had an automatic retry loop after `siwc_invalid_grant`.
- Patch 0107 introduced the same-tab HTTP 302 retry lifecycle and held the first callback HTTP response for the possible redirect.
- The callback itself was accepted in the device archive. The failure occurred after it, at token exchange.
- Source-level audit found the intended token request uses issued client ID from callback, authorization code, original PKCE verifier, same redirect URI and resource `https://api.openai.com/v1`. No definite source mismatch in those fields was found. Raw request values were not logged, so this is not proof of actual wire values.
- Exact server-side cause remains unknown. The response body had no usable description. The full request IDs above are the strongest correlation evidence.
- OpenAI SIWC errors/recovery docs say preserve status, body shape, code and request ID. The separate ChatGPT plan-use permission is checked via `chatgpt.tokens.use.direct`; lack of that scope is a distinct entitlement block, not the same as token endpoint `invalid_grant`.

## Source changes now in branch

New transform:
- `dsh-go-russian/scripts/apply-siwc-single-attempt.py`
- It bounds SIWC to one authorization attempt, removes retry helper `redirectReply`, `heldResponse`, `canRedirect()`, second notify/authorize branch, retry-only state/events and held-response finish logic.
- It restores immediate HTTP 200 on the initial accepted callback: `Authorization response received. Return to the app.`
- On first `invalid_grant`, the token exchange fails visibly; no second authorization is started.
- Request parameters, scopes, PKCE generation, state validation, token parsing, and fail-closed plan entitlement checks are not changed.
- Regression tests now cover one exchange only, safe request ID diagnostics, stale-state rejection and immediate callback response before exchange completion.
- Workflow source/package guards reject reintroduction of retry-only code.

Related commits:
- `a567e2afc4c4d1bb7cd4f62cddef3a9a86e25bbc` — initial single-attempt transform
- `52d0bf7de3976cf6d5b022da3636cd9c1cb0f3bd` — workflow invocation/source guard
- `c3961141f538e6df93213ea3339ed78acbbcced4` — package guard
- `0156454fb1cb5e6af55327d95db7117e72b8b1e3` — corrected helper anchor after #884 failure
- `10cc4f5291fd5f264efdeb6c27605b04c75aa00d` — tests-only run trigger for full callback lifecycle cleanup
- Current HEAD after documentation-only commits: `b4f5668b7cd0d71a0adfa624b33fffc8967f003f`

## CI evidence

Successful tests-only workflow #886:
- Run ID: `48928882686`
- Job ID: `150485977939`
- Source SHA: `10cc4f5291fd5f264efdeb6c27605b04c75aa00d`
- Conclusion: SUCCESS
- Transform output: `SIWC_SINGLE_ATTEMPT_OK; one initial callback is acknowledged immediately and exchanged once.`
- Static source checks passed; no retry-only browser lifecycle markers remained.
- Node 22 OAuth/SIWC suite: 89 tests, 88 passed, 0 failed, 1 skipped.
- Node 24.22.1 OAuth/SIWC test step: success.
- Flutter diagnostics bundle: 24 passed.
- Russian localization/regression: 131 passed.
- Tests-only run skipped Android runtime/APK/package/artifact steps. No new APK was built.

Earlier runs:
- #884 failed at transform step because the redirect helper anchor omitted an existing comment. Fixed by commit `0156454...`; #886 passed.
- #880 passed the earlier one-attempt loop change but still left retry callback lifecycle. Superseded by #886.
- #876 built an old retry APK from source SHA `60aa058b5d10ec7e0de6ac97711408feddd36210`; do not use/install it. APK SHA-256 `32fce5222280430bda9b513d2e76c2ee83c74312ff4a4cf43fcc6333c4934712`, artifact ID `16595679981`. It predates the final single-attempt cleanup.

## Server-side evidence packet

File: `docs/session-log/2026-12-12-openai-invalid-grant-support-evidence.md`

Contains the full request IDs, attempt UUIDs, endpoint, observed sequence, archive provenance, client-side audit, investigation questions, and an unsent copy/paste support request. No raw OAuth secrets are included. No support ticket has been sent; OpenAI backend logs are inaccessible through current tools.

## Separate entitlement issue

The screenshots show ChatGPT plan-use consent unavailable/Continue disabled. This must remain separate from the token endpoint 400. If the eventual OAuth grant lacks `chatgpt.tokens.use.direct`, sign-in may be retained but inference must stay disabled. Do not treat this as the cause of the earlier `invalid_grant`.

## Safety and execution constraints

- No APK installed.
- No new OAuth attempts made during this work.
- No device/account/region/time/network/VPN/settings changes.
- No provider switch.
- No secrets logged.
- Do not build another diagnostic APK merely to reproduce the already-known 400. Build only after a concrete source correction or when a device test adds material evidence.
- Do not claim the integration works; server-side `invalid_grant` and live inference remain unverified.

## Next steps

1. Use the full request IDs `ba4d585a-f8c9-4c80-ac49-876a9ab3389c` and `d7864518-c2e9-4c52-94f4-ed92cd9e5123` with OpenAI Support to request server-side correlation. The prepared draft is in the evidence packet; it has not been sent.
2. If OpenAI identifies a specific mismatch or server-side condition, make only the corresponding source change and add a regression test.
3. Re-run the relevant Node 22/24 and Flutter tests on the new SHA.
4. Only then decide whether a new APK is needed for an on-device check. Do not install without the user's explicit approval.
5. After token exchange succeeds, separately verify granted scopes, account entitlement, streaming, cancellation, sessions and live inference. Keep Free and paid plan verification distinct.

## First message for a new continuation

“Продолжаем DSH по checkpoint `docs/session-log/2026-12-12-chatgpt-siWC-checkpoint.md`. Сначала проверь текущий HEAD/ветку и прочитай checkpoint, затем продолжай с server-side correlation двух полных OpenAI request IDs. Не повторяй старый аудит, не запускай повторную авторизацию и не собирай APK без конкретной причины.”


## Checkpoint refresh — 2026-12-12T04:12Z

- The OpenAI support request draft was appended to `docs/session-log/2026-12-12-openai-invalid-grant-support-evidence.md` in commit `7c7e92bfb12b8ca9fca3fab2d6f62d45306f65e8`; it has not been sent.
- Tests-only #886 remains the final source validation; later commits are documentation-only. Fetch the live branch HEAD when resuming.
