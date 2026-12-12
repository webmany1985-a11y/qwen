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
