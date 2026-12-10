# DSH — correction: Antigravity is not the Gemini target route

Date: 2026-12-10
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Phone evidence repository: `webmany1985-a11y/telefon-kanal`

## Controlling decision recovered from the 10 December history

The controlling Gemini objective is **Google-account / Google AI Plus plan access inside DSH without depending on Antigravity entitlement, Antigravity quota, or Antigravity-only regional eligibility**. Antigravity is not an acceptable final Gemini route for this requirement.

The authoritative handoff `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md` explicitly says:
- DSH must use the user's Google AI Plus-authorized access, not Antigravity's entitlement, quota, plan classification, or regional restrictions.
- The selected research direction was to identify the actual Google OAuth credential, issuer/client, scopes, audience, refresh contract and target backend, and only then build a separate provider/runtime adapter.
- The acceptance test is a real Gemini inference in DSH that does not consume Antigravity entitlement and does not hit Antigravity-only location checks, followed by a real DSH MCP tool round-trip.
- Gemini Developer API / AI Studio API keys, Vertex billing, Antigravity ACP/CLI quota, or another paid tariff must not be silently substituted.
- The former Antigravity ACP integration and its quota/location results are diagnostic history only, not the target entitlement path.

This objective was made explicit in commit `a3255f557bd3b2b4a89835ff02911de2c08c44f9` (2026-12-10 14:32Z, “make independent Google AI Plus token use primary goal”). The official Google blocker was recorded in `b52eaa68367400f8d96865d06c67143d5dc9ab2d` (14:38Z). The Google-account OAuth partner-flow investigation was recorded in `394248fdfe8f9dcfe49a6c104ca686c5e01a1ce8` (14:44Z).

## Why Antigravity was rejected as the target

1. **Wrong entitlement boundary.** The official ACP route authenticates a Google account inside Antigravity, then sends inference through the Antigravity runtime/backend. It spends Antigravity entitlement; it does not transfer Google AI Plus / Gemini Apps subscription quota into an independent DSH Gemini service. Google AI Plus may have a baseline Antigravity quota, but that is still Antigravity quota and does not satisfy the controlling requirement.

2. **Server-side geographic denial.** On 10 December the installed CLI's own eligibility check returned: account not eligible for Antigravity because the service was not available in the detected location. ACP FetchConfig repeatedly returned HTTP 403 `PERMISSION_DENIED`, detected location `BY`. Belarus was not on the published Antigravity availability list. This is a service-side gate, not a DSH executor bug or an OAuth callback problem. Do not alter device/account region, timezone, VPN, network, or attempt to bypass it.

3. **Quota exhaustion is a separate blocker.** Live ACP prompt attempts returned HTTP 429 `ResourceExhausted / Individual quota reached`, with reset intervals around 119 hours. The 403 location check and 429 quota response are distinct. Fixing DSH's MCP bridge or ACP initialization cannot remove either service-side restriction.

4. **The direct-token experiment was not an AI Plus route.** The discovered 587-byte file `~/.gemini/antigravity-cli/antigravity-oauth-token` is an Antigravity CLI credential store. Redacted probes confirmed access/refresh/expiry fields. Direct `loadCodeAssist` and model-catalog probes returned HTTP 200 and exposed Hydrogen, but `currentTier` / `paidTier` values were not returned and no prompt generation was run. The adapter called Antigravity `loadCodeAssist` / `streamGenerateContent` with `ideType: ANTIGRAVITY`; it was therefore still an Antigravity backend path, not independent AI Plus inference. It was removed from production runtime by commit `e83a579cac03bae8e11528f430d2e843fa8ba512`. Do not restore it or use its token as a generic bearer.

5. **Policy/partner boundary.** Google's published restrictions prohibit reusing Antigravity or Gemini CLI OAuth credentials outside their intended runtime as a raw third-party model proxy. The 9 December Google AI Ultra third-party coding-agent pilot uses a distinct Google-account OAuth/entitlement flow (including `generative-language.peruserquota` and `interactions:createPerUserQuota` in the reviewed OpenCode implementation), but it is restricted to Google AI Ultra and named allowlisted partner apps. Google AI Plus and AI Pro are excluded; DSH is not listed. OpenCode's OAuth client credentials cannot be copied or repurposed for DSH.

6. **Other Google routes are not substitutes.** Google AI Studio plan linking does not include AI Plus for external developer usage; Gemini API / Vertex use separate API-key or Cloud billing. Those paths do not consume the user's Google AI Plus plan allowance and were explicitly excluded unless the user changes the requirement.

## Exact 10 December evidence reviewed

### Phone channel: `webmany1985-a11y/telefon-kanal`, branch `main`

- `gotovo/dsh-live-antigravity-installed-runtime-audit-20261210.json` — completed 05:51:22Z. Installed CLI/runtime identity; ACP logs contained 473 location-related 403s in the selected log window and no prompt/generation events in that window.
- `gotovo/dsh-post-region-change-eligibility-zip-r2-20261210-061905z.json` — completed 06:19:53Z. Official CLI `1.5.27` eligibility command explicitly failed because the account was not eligible in the current location. ZIP integrity passed.
- `gotovo/dsh-antigravity-acp-error-correlation-20261210.json` — completed 05:53:37Z. 473 `PERMISSION_DENIED (403)` / `Detected location: BY` / `fetch_config failed` events; no `session/prompt` or `streamGenerateContent` in that selected log.
- `gotovo/dsh-live-acp-auth-quota-correlation-r4-20261210-062635z.json` — completed 06:32:11Z. Prompt attempts reached `session/prompt` and `streamGenerateContent`, then failed with HTTP 429 `Individual quota reached`; reset text was about 119h39m. Separate older logs in the same report had 473 location 403s.
- `gotovo/dsh-gemini-oauth-store-metadata-20261210-1349.json`, `...1354.json`, `...1358.json`, `...1403.json` — read-only metadata/structure/expiry checks. The store was present, mode 0600, size 587 bytes; access/refresh/expiry fields existed; auth method was `consumer`. Secret values were not emitted.
- `gotovo/dsh-gemini-oauth-direct-loadcodeassist-probe-20261210-1410.json` — HTTP 200 for Antigravity `loadCodeAssist`; no response body or secrets emitted.
- `gotovo/dsh-gemini-oauth-model-tier-probe-20261210-1413.json` — `loadCodeAssist=200`, model list=200, but `CURRENT_TIER=not_returned`, `PAID_TIER=not_returned`.
- `gotovo/dsh-gemini-oauth-catalog-keys-probe-20261210-1419.json` — model IDs included Hydrogen; currentTier/paidTier key presence was observed, but values were not obtained. **None of the seven token/catalog probes ran a prompt or proved AI Plus quota attribution.**

### Main repository: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`

- `docs/GEMINI-GOOGLE-AI-PLUS-IMPLEMENTATION.md` is the controlling Google AI Plus handoff and records the non-Antigravity target.
- `DSH-ANTIGRAVITY-ACP-TERMS-AUDIT-2026-12-10.md` establishes that the unmodified official CLI through ACP/MCP can be structurally consistent with Google's supported ACP interface. That is a terms/interface finding only; it does **not** make ACP suitable for the user's entitlement/region requirement.
- `DSH-GEMINI-API-OPENAI-COMPAT-INTEGRATION-2026-12-10.md` documents Gemini API-key billing as a separate route and explicitly says no key or live inference was tested.
- The later synthetic ACP/MCP tests and runtime-only #765 validate the bridge and packaged ARM64 runtime. They do not prove live Google generation, AI Plus entitlement, quota attribution, or location-independent access. They must not be used to reverse the target decision.

## Contradictory records and correction

Later 10 December notes in `DSH-ACCOUNT-PLAN-UNIVERSAL-ADAPTER-RESEARCH-2026-12-10.md`, `DSH-SESSION-LEDGER.md`, and `DSH-PROJECT-CONTEXT.md` say to keep Antigravity ACP as the Gemini implementation path and describe the ACP/MCP smoke as the active implementation increment. Those statements conflict with the controlling AI Plus handoff and its explicit “diagnostic history only, not target path” rule. They were later assistant-generated planning/summary drift; no inspected commit demonstrates a user-approved change to the controlling requirement. The technical ACP tests may remain in history, but they do not authorize treating Antigravity as the final Gemini route.

The previous assistant response compounded this by treating the terms audit's “supported ACP interface” conclusion as if it proved product suitability. It does not. A route can be permitted as an ACP UI wrapper and still be unacceptable because it consumes the wrong entitlement and is blocked by the user's server-detected location.

## Correct Gemini status and continuation rule

**Status: BLOCKED — no verified, Google-supported, AI Plus account-plan inference route for DSH that avoids Antigravity entitlement and Antigravity regional checks was identified on 2026-12-10.**

- Do not continue Antigravity ACP/MCP as the selected Gemini model-provider implementation.
- Do not restore the raw Antigravity token adapter or call Antigravity private model endpoints directly.
- Do not reuse Gemini CLI OAuth or another partner's OAuth client credentials.
- Do not substitute Gemini API key / Vertex / Cloud billing.
- Preserve the existing ACP source, tests, CI results and phone logs as historical diagnostic evidence only; do not delete them without a separate review.
- Continue Gemini research only if Google publishes an AI Plus-compatible partner OAuth/entitlement route or explicitly onboards DSH. Keep this provider blocked until then.
- Continue the other four provider families independently; a Gemini blocker must not halt Qwen, Claude, ChatGPT or DeepSeek work.
- No phone/account/region/VPN/network/timezone changes and no APK install without explicit user approval.

## Important CI distinction

ACP validation #126 and runtime-only #765 passed the synthetic ACP→MCP→DSH tool round-trip and packaged ARM64 runtime smoke. Those are valid technical test results, but they do not change the Gemini product decision above. No live Google generation or AI Plus quota attribution was established by those tests.
