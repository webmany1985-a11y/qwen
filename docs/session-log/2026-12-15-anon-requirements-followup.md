# DSH ChatGPT Anonymous — 15 December live preflight addendum

Timestamp: 2026-12-15T13:40Z
Repository: webmany1985-a11y/qwen
Branch: dsh-go-russian-integration
Related audit: docs/session-log/2026-12-15-vpn-route-and-anon-client-audit.md

Phone-channel task dsh-current-anon-requirements-and-engine-errors-20261215t1345z completed at 2026-12-15T13:39:55Z with result ok. Queue commit: 098cb664b382f81ed18e65a4c9aeebdc4f46e68f. Result commit: 705bf2465d42b1d70b9b79345ceeb5ef544411ba.

Latest device ZIP at task time: dsh-go-diagnostics-20261215-160011.zip, size 20,931 bytes, generated 2026-12-15T13:00:11.377238Z. This is newer than the 15:38 ZIP used in the prior audit.

providers.json records ChatGPT provider id openai-siwc with 18 browser-authorize notices, 9 authentication timeout failures and 9 authentication-attempt failures. It does not record Anonymous events. This is an instrumentation gap, not evidence that the Anonymous adapter was unavailable.

app-errors.json retains the two generic Connection error records at 12:37:02Z and 12:37:32Z, plus four upstream Anonymous HTTP 403 Unusual activity records: 12:37:47Z (correlation 04fbc88e-31b5-4930-9411-efa14fe60d49), 12:57:34Z (5f0e0737-2208-4629-a2a6-dc568615e024), 12:59:39Z (3e9c03e0-ba2d-4512-8fb4-e80cf15c6dae), and 12:59:54Z (1547672d-ab50-4667-8aff-e9d6c0943898). The last three are additional device-log observations; this audit did not send any generation prompt. No claim is made about who initiated those app attempts.

A fresh requirements-only request from the phone completed with curl exit 0 and response length 88,716 characters. Safe extracted fields: persona=chatgpt-noauth, force_login=true, and three nested required=true flags. The task intentionally did not print token values or full response. Prior exact-key evidence on the same route identified required PoW, Turnstile and so; the current output is consistent with that gate but the current task's filtered output did not label the three nested keys.

The latest task's engine.log grep did not find matching ChatGPT/Anonymous markers. This reinforces the need to improve safe request/event attribution; it does not explain the two generic Connection errors.

Conclusion: VPN routing is no longer the leading explanation. The DSH UID is covered by tun0 routing, the egress country is DE, ChatGPT landing is HTTP 200, but Anonymous requirements still explicitly force login and require challenge material. The installed client still uses the retired legacy /backend-anon/conversation route and its recorded generation attempts are refused with HTTP 403 Unusual activity. Local compatibility HTTP 400 is resolved. Live inference remains blocked and unconfirmed.

Next: do not send another unchanged legacy generation request. Continue source research for a truthful DSH route with a legitimate challenge/login path, or return to SIWC diagnosis per the approved ChatGPT plan. Keep the two generic Connection errors separately unattributed. No APK, source runtime, device settings, or account state was changed in this follow-up.
