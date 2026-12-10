# DSH SIWC — Free eligibility and primary invalid_grant checkpoint
Date: 2026-12-07

## Confirmed official eligibility boundary
The current OpenAI SIWC Quickstart explicitly distinguishes identity sign-in from optional ChatGPT plan usage:
- Any existing ChatGPT account can sign in for identity; identity-only clients request `openid profile email`.
- Open-source app plan usage is documented for eligible ChatGPT Plus and Pro users.
- ChatGPT plan usage requires separate Responses API scopes; only when the user grants those scopes does the token response include an access token for eligible inference.
Sources:
- https://developers.openai.com/siwc/quickstart (lines 959–982)
- https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus (lines 55–58; eligible Plus subscribers)
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery (lines 959–967)

## Important distinction
The user's DSH SIWC account is confirmed to be ChatGPT Free. Free is not documented as eligible for ChatGPT plan usage in the open-source SIWC Quickstart. This means DSH must not promise model inference billed to the Free ChatGPT plan.

However, OpenAI's current specification says that after a successful OAuth exchange, if a valid ID token is returned without `chatgpt.tokens.use.direct`, the app should retain identity-only sign-in and disable ChatGPT-plan inference. Therefore Free eligibility explains why plan-usage permission may be absent, but it does NOT, by itself, prove why the first authorization-code token exchange returned HTTP 400 `invalid_grant`.

## Community correlation
OpenCode issue #55211 has the same observed post-browser-callback HTTP 400 during the SIWC code exchange. The original reporter explicitly confirmed Free; another commenter reported the failure stopped after resubscribing to a paid plan, while acknowledging uncertainty about causality. OpenCode issue #61503 independently records the same callback-complete/token-exchange-400 symptom on Free and confirms legacy Codex browser works. These reports strongly correlate Free with this failure pattern but do not expose OpenAI server-side proof of the cause.
Sources:
- https://github.com/anomalyco/opencode/issues/55211
- https://github.com/anomalyco/opencode/issues/61503

## DSH implementation evidence
The audited DSH SIWC implementation uses the documented authorization/token endpoints, dynamic first-registration client ID followed by the issued `oaiapp_...` client ID, exact loopback redirect URI, S256 PKCE verifier/challenge pairing, form-encoded authorization-code exchange, and expected resource. Existing regression tests cover these values. No proven client-side protocol mismatch has been found.
The live device trace shows callback/state/code accepted, then the first token exchange returns HTTP 400 `invalid_grant`. The response has no usable description; safe diagnostics report string-shaped error, code `invalid_grant`, reason `unclassified`. No token is saved.
The two server request IDs remain private support-correlation data and must not be posted to public issue trackers.

## Current conclusion
- Strongest product limitation: ChatGPT Free is not documented as eligible for SIWC ChatGPT-plan inference in open-source apps.
- Strongest observed failure correlation: public Free-account reports match the DSH first-exchange HTTP 400 pattern.
- Still unproven: that Free eligibility is the precise server-side reason for the token endpoint's `invalid_grant`. Official docs describe identity-only success after a successful exchange, not an expected `invalid_grant` for Free.
- Do not change PKCE, client ID, redirect URI, state, resource, or request encoding without new evidence.
- Do not ask the user to buy a paid plan, repeat OAuth, switch VPN, use API keys, or substitute Codex.
- Do not build/install an APK for this hypothesis.
- A supported identity-only implementation could authenticate the Free account but must explicitly keep plan inference disabled; that would not provide DSH model inference from the Free ChatGPT allowance.

## Next engineering action
Inspect whether the DSH sign-in UX and OAuth request should explicitly separate identity-only login from optional plan-usage consent. First perform a no-change source/test design review. Any implementation must:
1. Preserve the existing Plus/Pro plan-usage flow.
2. Allow identity-only sign-in without falsely marking the account as inference-capable.
3. Expose a clear disabled-plan status in the UI/provider diagnostics.
4. Never retry the same rejected token exchange blindly or bypass OpenAI eligibility.
5. Add regression tests for identity-only token response and plan-enabled token response before any source edit.


## Additional current Help Center clarification (checked 2026-12-07)
The Help Center article "Using your ChatGPT plan in other apps and sites" (updated six days ago) explicitly says:
- Anyone can sign in to participating apps with ChatGPT.
- Plan usage for participating commercial apps requires Go, Plus, Pro, or Business, subject to app/workspace controls.
- Supported open-source tools remain available to all ChatGPT users.
- If an app says the account is not eligible, signing in again or buying credits does not make it eligible.
Source: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites (especially lines 14–20, 112–118).

For this DSH open-source SIWC path, the more specific developer Quickstart still says eligible Plus and Pro users can use their ChatGPT plan in open-source apps (lines 959–982). Thus Free can authenticate identity, but Free plan-backed inference is not documented as eligible. The Help Center's "open-source tools remain available to all users" must not be interpreted as a grant of plan usage.

This makes the correct product behavior clearer: DSH may offer identity-only sign-in for Free, but must mark plan usage disabled and must not expose an inference-capable OpenAI provider. The observed HTTP 400 invalid_grant remains an unexpected failure mode, not the documented eligibility response. No scope downgrade or retry-on-invalid_grant should be implemented without a separate supported-flow review and regression tests.

## DSH scope behavior and next decision
Pinned DSH oauth.mjs defines a single scope string containing openid, profile, email, offline_access, resource.invoke, and chatgpt.tokens.use.direct. The code already computes planEnabled from the granted scopes and has a plan-permission-missing state; a successful response without direct plan permission is not supposed to enable inference. However, the initial sign-in always requests plan usage rather than offering an identity-only mode first.

This creates a possible product-flow improvement, not a proven fix for the current 400: separate the identity-only sign-in choice from the optional plan-usage consent/re-consent. A Free account can then finish identity authentication without DSH claiming model access. Do not silently downgrade scopes after invalid_grant: that code can represent other invalid authorization-code conditions, and the published recovery rule is to discard the code and restart authorization with the issued client ID.

The immediate blocker for the user's desired Free-plan inference is policy eligibility, not a proven DSH code defect. The immediate blocker for identity sign-in is still the unexpected token endpoint invalid_grant. Resolving the latter requires OpenAI support/server-side correlation with the request IDs already captured locally. Keep those IDs private; never publish them in this public repository.


## Exact current upstream scope audit (2026-12-07)
Pinned upstream file `app/assets/engine/auth/siwc/oauth.mjs` defines `SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'`. This combines the identity scopes and all three plan-usage scopes into every authorization attempt. The `resource` query parameter is also sent on every attempt, as required by the open-source sign-in guide's parameter table.

The current OpenAI registration/sign-in guide explicitly separates the scope groups: identity-only is `openid profile email`; plan usage is `offline_access resource.invoke chatgpt.tokens.use.direct`. It says to determine plan access from the token response's granted scopes, and a valid ID token alone is not permission to use the plan (guide lines 985–1007). The Quickstart says identity-only clients request only the three identity scopes, while clients using ChatGPT plans also request Responses API scopes.

DSH already gates inference in `access()` with `hasPlanPermission(grant.scopes)`, and its account status exposes `planEnabled`. However, `parseTokenSet()` currently requires a nonempty access token, bearer token type, positive expires_in, and an ID token on initial sign-in; it also requires a refresh token whenever `offline_access` is granted. The store and status model are therefore currently shaped around a full token grant, not a pure identity-only ID-token sign-in. A true identity-only mode needs a separately designed credential/account record and UI state; simply removing scopes from the URL or weakening parser checks would risk accepting incomplete credentials.

No identity-only fallback should be silently triggered after `invalid_grant`: OpenAI's open-source guide says to discard the code and restart authorization with the issued client ID retained for that attempt. It does not say to change scopes after that error. Any identity-only option should be explicit and separate from the plan-usage attempt, with tests for the exact identity-only token response shape and proof that model inference remains disabled.

Current assessment: this scope separation is a valid architecture gap for Free users who want account identity only, but it is not established as the cause of the user's first token-exchange `invalid_grant`. No source changes, tests, builds, device logins, or APK installation were performed in this checkpoint.


## Re-read of the full OpenCode #55211 thread
The original Free-plan report is a close match: browser approval completed, the callback was accepted, and the token exchange returned HTTP 400; legacy Codex browser login worked. A later commenter reported that after resubscribing to a paid plan the failure stopped, but explicitly said the timing/cause was not certain. This is a useful correlation, not server proof.

The same thread also contains a Plus user who had previously refreshed successfully, then later received HTTP 400 on refresh and on a fresh SIWC authorization; legacy Codex still worked. Thus the broader #55211 issue is not exclusively a Free-plan problem and may contain more than one failure stage/cause. Another detailed Linux reproduction in that thread independently isolated the 400 to the authorization-code token exchange after a valid callback, but did not obtain the server error body. It also documents an older OpenCode retry/client-ID bug; DSH's pinned upstream code already retains the issued client ID for its one documented retry, so that particular OpenCode defect is not transferable to DSH.

Do not present the issue thread as proof that upgrading resolves DSH. The Free-plan correlation remains strong but incomplete; the Plus refresh case prevents attributing every similar 400 to Free eligibility.

## Support-ready incident facts (not submitted)
App: DSH Go Android, version 1.4.1; ChatGPT account plan: Free; flow: Sign in with ChatGPT / open-source SIWC; stage: first authorization-code exchange after a successful browser callback and accepted state; endpoint: POST https://auth.openai.com/api/accounts/oauth/token; response: HTTP 400, error code invalid_grant, response body is string-shaped and contains no useful error_description; no token or verified identity is saved. The local diagnostic trace includes two request IDs, retained privately by the user. Ask Support to correlate those request IDs and clarify whether the rejection is caused by account/plan entitlement, dynamic client registration, authorization-code validation, or another server-side policy. Explicitly note that the app follows the published issued-client-ID retry rule and that the request IDs should be provided privately in the support case, never in a public issue.


## Проверка официального OpenAI SIWC DevKit: отдельная массовая ошибка refresh — 2026-12-07

Найден и прочитан открытый issue в официальном репозитории OpenAI DevKit: https://github.com/openai/sign-in-with-chatgpt-devkit/issues/5 (создан 2026-10-04, последнее обновление 2026-10-19).

В нём несколько независимых клиентов (официальный `@siwc/local` DevKit, Codegraff, T3 Code, pi) сообщают HTTP 400 `invalid_grant` на `grant_type=refresh_token`, в том числе на первый refresh токенов, выданных успешным authorization-code exchange. Один live reproduction показывает authorization_code → HTTP 200, а первый refresh спустя примерно час → HTTP 400 с `error_reason=refresh_token_invalidated`. Другой пользователь описывает корреляцию: refresh проходил при активной работе, но падал после нескольких часов простоя; это наблюдение сообщества, не установленная серверная причина. В комментариях есть подтверждение проблемы у Pro account.

Это важно как независимое свидетельство, что у SIWC dynamic-client/token-sharing есть серверные проблемы с жизненным циклом токенов даже у платных аккаунтов и в официальном DevKit. Это дополнительно предостерегает от объяснения всех invalid_grant одним только Free-планом.

Но этап ошибки другой: issue #5 — refresh_token grant ПОСЛЕ успешного первичного входа. У DSH текущий инцидент — первый authorization_code grant сразу после callback. Не переносить refresh_token_invalidated или гипотезу idle timeout на наш первый code exchange. Issue #5 не объясняет и не решает DSH primary invalid_grant.

Публичного подтверждения, что OpenAI исправила issue, в просмотренной истории нет. Не менять refresh или authorization flow на основании этого issue. Ссылку и факты сохранить для контекста при обращении в Support; чужие request IDs не нужны и не публиковать.

Источники: https://github.com/openai/sign-in-with-chatgpt-devkit/issues/5; https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions (документированный refresh contract).

Никаких изменений исходников, тестов, APK или действий на устройстве не делалось.


## Сильное совпадение: Pi #10300 — Free account, authorization-code invalid_grant — 2026-12-07

Полностью прочитан https://github.com/earendil-works/pi/issues/10300. Это прямой аналог по стадии: callback завершён, затем первый `grant_type=authorization_code` token exchange возвращает HTTP 400 `invalid_grant`; отказ возникает до ID-token verification и credential storage. Это не refresh issue.

Автор первоначального отчёта сообщил, что аккаунт был Free; после upgrade до Plus и повторного входа авторизация сработала. Позже другой участник написал, что у него тоже не работает на Free. Однако maintainer Pi справедливо отметил: `invalid_grant` сам по себе не доказывает plan eligibility и не позволяет локально объявлять любой Free account причиной; сервер может отвергать grant и по другим причинам. Сторонний upgrade-result — сильная корреляция, не универсальная серверная гарантия.

Это самое точное публичное совпадение с DSH на данный момент и делает Free eligibility наиболее вероятной гипотезой для нашего конкретного случая. Официальный SIWC Quickstart указывает Plus/Pro eligibility для open-source plan-backed usage; DSH запрашивает полный plan-sharing scope set, а не только generic identity scopes. Free identity-only sign-in и ChatGPT plan-sharing inference — разные функции. Не делать silent scope downgrade после invalid_grant.

Рекомендованная следующая работа в DSH — проверить и улучшить error-to-UI diagnostics для authorization-code invalid_grant: объяснить, что token endpoint отклонил обмен; для Free в plan-sharing flow eligibility является возможной причиной, но не подтверждённой; не утверждать категорично, что upgrade обязателен. Перед изменением проверить исходный error mapping и тесты. Альтернативное серверное доказательство — приватная корреляция уже сохранённых request IDs в OpenAI Support. Никаких повторных входов.

Источник: https://github.com/earendil-works/pi/issues/10300 (полный issue, включая комментарии 2–15); официальный контракт: https://developers.openai.com/siwc/quickstart и https://developers.openai.com/siwc/token-sharing-open-source/sign-in.


## Точная формулировка eligibility из актуального Quickstart — 2026-12-07

Официальный Quickstart (https://developers.openai.com/siwc/quickstart, строки 959–982) прямо указывает: eligible ChatGPT Plus и Pro users могут использовать ChatGPT plan для AI requests в open-source tools; identity-only clients запрашивают `openid profile email`, а plan-usage clients дополнительно запрашивают Responses API scopes. Это более специфичное правило для DSH open-source plan-sharing flow, чем общая формулировка Help Center о том, что supported open-source tools доступны всем пользователям (вход/доступность инструмента не равны plan-backed inference entitlement).

Итог: пользовательский Free plan не документирован как eligible для inference в DSH текущим plan-sharing flow. Наиболее вероятное объяснение первичного invalid_grant — отказ eligibility на стороне OpenAI, что согласуется с точным аналогом Pi #10300 (Free → Plus и успешный вход). Но invalid_grant сам по себе не доказывает эту причину; для окончательной атрибуции нужны серверные логи OpenAI по приватным request IDs.

Код не менялся: менять OAuth scopes или автоматически переходить на identity-only после invalid_grant нельзя. Это не даст Free plan inference и нарушит семантику recovery. Identity-only sign-in можно рассматривать только как отдельную функцию без inference.


## Independent DSH plugin real-service observation — 2026-12-07

Checked a second independent implementation: https://github.com/HackForJoy/dsh-openai-siwc. Its README says SIWC plan usage is for eligible Plus/Pro users and reports that Free is rejected during authorization-code exchange with HTTP 400 invalid_grant. Its protocol research note §16.1 documents a real-service test: Free was rejected at code exchange with no error_description; after the account became eligible, code exchange succeeded with the same issued client ID. Its real eligible-account verification was performed on DSH 0.2.1-rc.3. This is stronger corroboration than a forum report, but still the plugin author's observation, not OpenAI server telemetry.

Compared its src/oauth.ts and tests/integration/flow.test.ts with our pinned DSH Go SIWC code. Both use the same documented authorization/token endpoints, dynamic_agent_client only for registration, issued client ID for exchange, PKCE S256, loopback 127.0.0.1, resource=https://api.openai.com/v1, and scope set openid profile email offline_access resource.invoke chatgpt.tokens.use.direct. Both preserve the issued client ID and start a fresh authorization with a new code/state/nonce/verifier after invalid_grant. No meaningful request-parameter difference was found that explains our Free account failure.

Current assessment: Free eligibility is now the leading explanation for this user's initial invalid_grant. Do not keep changing PKCE, callback, redirect URI, host ID, resource, or scopes absent new evidence. A client-side change cannot grant plan entitlement the server does not provide. Do not claim that every invalid_grant means Free ineligible; the code is ambiguous. A separate identity-only sign-in mode would not provide model inference and must not be used as an automatic fallback.

No source or test changes, no APK build/install, no device login.


## Identity-only contract audit — 2026-12-07

A fresh review of the current official OpenAI SIWC documentation clarifies that identity-only is a supported authorization mode, not merely a generic concept:
- The SIWC Quickstart says identity-only clients request exactly `openid profile email`; clients that use ChatGPT plans additionally request Responses API scopes.
- The OSS registration/sign-in guide's scope table explicitly separates identity scopes (`openid profile email`) from plan-usage scopes (`offline_access resource.invoke chatgpt.tokens.use.direct`). It says inference must be gated on the granted `chatgpt.tokens.use.direct` scope.
- The OSS Errors and recovery guide says that after a successful OAuth exchange, a valid ID token without `chatgpt.tokens.use.direct` must be retained as a sign-in while ChatGPT plan usage remains disabled.
- The generic public-client identity guide is explicit that an identity-only token response requires `id_token` only; `access_token` and `refresh_token` are not part of that contract. It requires signature/JWKS, issuer, audience, expiry and nonce validation.

Sources:
- https://developers.openai.com/siwc/quickstart
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- https://developers.openai.com/siwc/website (public identity-only client contract; separate from OSS plan usage)

### Exact gap in pinned DSH implementation

Reviewed pinned upstream source at `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
- `oauth.mjs::SCOPE` always requests all six scopes, so DSH currently has no explicit identity-only authorization mode.
- `parseTokenSet()` rejects any token response without a non-empty `access_token`, Bearer `token_type`, and positive `expires_in`. For an initial grant it also requires `id_token`; if `offline_access` is granted it requires `refresh_token`.
- Therefore a standards-compliant identity-only response containing only `id_token` cannot currently pass DSH parsing.
- The existing test named `missing plan scope retains the identity but never supplies an inference token` is narrower: its fixture still contains `access_token`, `token_type`, and `expires_in`; it omits `refresh_token` and plan scopes. It does NOT test a pure ID-token-only response.
- `access()` already gates inference on plan scopes before returning an access token, which is a useful existing safety boundary. However, the grant/store lifecycle currently conflates verified identity with an inference-capable token grant: `load()` treats any token field as a token grant and requires access/id token/expiry together; `registrationOf()` discards ID token; token refresh and sign-out assume a renewable grant.
- Android `SiwcStoreBridge.kt` stores an opaque encrypted JSON payload, so the native vault protocol itself does not impose the full-token schema. The schema constraints are in JS OAuth/store validation and lifecycle.

### Safe engineering conclusion

A separate explicit identity-only mode is technically plausible and now has a documented ID-token-only contract. It must not be implemented as a fallback after `invalid_grant`, and it must not be described as a fix for the current plan-sharing code-exchange failure. The identity-only request must be an explicit user-selected sign-in mode (identity scopes only), distinct from the existing full plan-sharing mode. Its account record must be discriminated from a renewable plan grant; it must retain only validated identity and the issued client binding (plus an ID token only if needed for documented `id_token_hint` reauthorization), expose `signedIn=true / planEnabled=false`, never fabricate access/refresh tokens or expiry, never invoke inference, and never attempt refresh-token revocation when no refresh token exists.

Before any source edit, prepare regression tests for:
1. identity-only authorization requests exactly `openid profile email` and preserves PKCE/state/nonce/issued-client rules;
2. ID-token-only token response validates signature, issuer, audience, expiry and nonce and is persisted as a distinct identity-only record;
3. identity-only status is signed in but plan-disabled; token/access calls fail closed without network inference;
4. reload/restart preserves identity-only status and reconnect uses the correct issued client and ID-token hint;
5. sign-out clears identity locally without attempting refresh-token revocation;
6. full Plus/Pro plan grant, refresh rotation, scope loss, and current invalid_grant retry behavior remain unchanged.

This is a product/architecture path for account identity, not a way to make ChatGPT Free allowance power DSH model inference. The current primary HTTP 400 `invalid_grant` remains unresolved and ambiguous; no evidence here proves that changing scopes will make that same flow succeed. Do not alter the current OAuth request or auto-downgrade after the server error.

No source or test files changed; no APK built or installed; no device login attempted.


## Official OpenAI DevKit source cross-check — 2026-12-07

Inspected the official repository `openai/sign-in-with-chatgpt-devkit`, specifically `packages/local/src/oauth.ts`, `packages/local/src/index.ts`, and `packages/local/src/types.ts`.

Its `tokenFields()` explicitly supports a successful identity-only token response:
- It always requires the returned `scope` string.
- If `access_token` exists, it validates Bearer token type and expiry and requires a refresh token when `offline_access` is granted.
- If `access_token` is absent, it rejects only when `offline_access` or `chatgpt.tokens.use.direct` was granted/requested in the returned scopes; otherwise it returns a connection with scopes and no credentials.
- `authorize()` still requires and verifies `id_token`, checks account identity, and returns a connected profile. The profile's `credentials` property is optional in the stored type.
- `safeSession()` reports `sharing=false` unless the profile is connected, has credentials, and has `chatgpt.tokens.use.direct`. Request execution independently rejects missing sharing scope or credentials before inference.
- `revokeConnection()` returns without attempting remote revocation when there are no credentials.
- The DevKit currently sends its complete scope set in `authorize()`; this is an implementation capable of retaining an identity-only result, not proof that its UI explicitly requests only identity scopes.

This is direct official OpenAI-authored OSS reference code for the exact dynamic/local application architecture. It confirms the intended data model: connected identity and plan-sharing credentials are separable. DSH's current `parseTokenSet()` and `load()` do not yet model that separation.

Test caveat: the inspected DevKit `authorization.test.mjs` covers an ID token with an access/refresh token response lacking the plan-sharing scope, but does not contain a dedicated fixture with only `id_token` and no `access_token`. The source's `tokenFields()` branch explicitly permits that shape, but its pure ID-token-only branch was not independently demonstrated by that test file.

Official reference sources:
- https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/oauth.ts
- https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/index.ts
- https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/types.ts
- https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/test/authorization.test.mjs

No DSH source or tests changed. No APK/device action.


## Critical scope-availability correction — 2026-12-07

The previous section's suggestion that DSH can simply offer a separate pure identity-only authorization mode in its OSS dynamic-registration flow was too broad and is corrected here.

OpenAI's current Quickstart gives a generic identity-only scope recipe (`openid profile email`), but OpenAI's dated OSS cookbook (Sep 28, 2026; author identified as OpenAI) explicitly states the availability boundary:
- ChatGPT plan usage is available to open-source projects and local personal projects.
- Identity-only integration is currently offered only to a select group of commercial partners.
Source: https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt (lines 956–960).

The supported OSS case is different: request the full OSS permission set, let the user choose whether to grant ChatGPT plan usage, then inspect the scopes actually granted. OpenAI's OSS Errors and recovery says that **after a successful OAuth exchange**, if the result contains a valid ID token but lacks `chatgpt.tokens.use.direct`, retain the sign-in and mark plan usage disabled; do not proceed to inference. Source: https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery (lines 962–967). The OSS registration guide separately defines the identity and plan scopes and says a valid ID token alone does not authorize plan usage: https://developers.openai.com/siwc/token-sharing-open-source/sign-in (lines 985–1007).

Implications for DSH:
1. Do NOT implement or advertise a user-selectable OSS flow that requests only `openid profile email` unless OpenAI explicitly confirms that DSH's OSS dynamic-client registration is allowed to use that identity-only product path. Current public availability documentation says it is not generally available to OSS projects.
2. It remains correct and necessary for DSH to handle the **successful-exchange / reduced-grant** case: valid ID token, returned scopes without plan permission, and potentially no access/refresh credentials. The official OpenAI DevKit's `tokenFields()` explicitly allows the no-access-token branch only when returned scopes omit `offline_access` and `chatgpt.tokens.use.direct`; it retains identity without inference credentials. The DSH parser currently requires an access token and cannot model that state.
3. This reduced-grant handling is not an automatic fallback after HTTP 400 `invalid_grant`. OpenAI's OSS recovery instruction applies only after a successful exchange. The user's observed first code-exchange HTTP 400 remains a separate unresolved server-side failure.
4. The most useful DSH engineering task, if pursued, is not a second OAuth scope mode. It is to support the official OSS result state after successful exchange: verified identity retained, no plan access, no fabricated credentials, inference blocked. Add tests for both (a) valid identity-only result after successful exchange with returned scopes excluding plan scopes, and (b) full plan grant. Keep current authorization request contract and invalid_grant retry unchanged.

This correction supersedes the earlier "separate explicit identity-only mode" recommendation in this checkpoint. No DSH source or tests changed; no APK built or installed; no device login attempted.


## Additional independent initial-exchange evidence — 2026-12-07

Re-read the full Pi issue #10300, not just its title/search excerpt:
https://github.com/earendil-works/pi/issues/10300

The original reporter reproduced a fresh browser sign-in whose callback page completed, followed by token endpoint HTTP 400 `invalid_grant` on both Windows and WSL/Arch. They later explicitly reported that the account was on ChatGPT Free, upgraded to Plus, and then the same login worked. Another commenter independently said Free did not work. This is a strong account-level Free→Plus correlation for the same initial authorization-code exchange stage, but it remains self-reported and does not expose OpenAI's internal rejection reason. The issue's maintainer correctly noted that `invalid_grant` alone does not prove a plan requirement or identify the failed server-side check.

Re-read OpenCode issue #55211:
https://github.com/anomalyco/opencode/issues/55211

It includes a separate Plus user who had previously succeeded, later saw failures after an idle period, and then fresh authorization also returned HTTP 400. This does not establish a clean first-ever Plus registration failure; it is consistent with a separate stale/invalidated session or backend condition. It is evidence that the symptom/status is not unique to Free, but should not be conflated with the user's first-ever code exchange.

Updated confidence:
- Free plan ineligibility is the leading explanation for this user's initial code-exchange rejection, with independent Free→Plus recovery observation in Pi.
- It is not proven to be the cause of every SIWC `invalid_grant`, nor does the OpenCode Plus report disprove the Free-specific correlation.
- Only OpenAI Support correlating the user's private request IDs can identify the exact server-side rejection reason.
- Do not ask for another login or recommend a paid upgrade as a debugging step. Do not change OAuth parameters based on these reports.


## 2026-12-07: comment-level verification and independent DSH implementation

The full comment history of Pi issue #10300 was re-read through GitHub's API. The issue's original title concerns ID-token persistence, so cite the exact comments for the separate login failure:
- https://github.com/earendil-works/pi/issues/10300#issuecomment-5958591766 — fresh browser callback success, then HTTP 400 `invalid_grant` on token exchange.
- https://github.com/earendil-works/pi/issues/10300#issuecomment-5960390752 — maintainer confirms callback/state/issued client ID and matching PKCE/redirect flow; bare `invalid_grant` does not identify the failed check.
- https://github.com/earendil-works/pi/issues/10300#issuecomment-5963493943 — reporter explicitly says account was Free, upgraded to Plus, and login then worked.
- https://github.com/earendil-works/pi/issues/10300#issuecomment-6023428548 — another commenter independently confirms Free plans do not work.

This is meaningful Free→Plus evidence for the same initial authorization-code exchange stage, but it remains self-reported correlation, not OpenAI server-side proof. Do not treat every `invalid_grant` as a plan error.

Independently reviewed https://github.com/HackForJoy/dsh-openai-siwc. Its README/troubleshooting explicitly report ChatGPT Free being refused at the code exchange with `invalid_grant` and describe Plus/Pro as supported tiers. The source uses the documented full scope set, dynamic registration followed by issued `oaiapp_...` client ID, same PKCE verifier/redirect URI/resource. Its author reports real-service validation with an eligible account; the Free-specific explanation is community implementation evidence, not an OpenAI-confirmed server reason.

Assessment: Free eligibility is now the strongest working explanation for this user's first exchange failure, supported by (1) official Plus/Pro eligibility documentation, (2) a direct Free→Plus success report at the same failure stage, (3) an independent Free confirmation, and (4) a second DSH SIWC implementation documenting the same observed refusal. Exact server reason remains unclassified until OpenAI correlates the private request IDs. Do not ask for another login or paid upgrade as a diagnostic; do not alter OAuth parameters/scopes or build APK on this hypothesis. No source/tests/device/Codex changes were made.


### 2026-12-07 official-docs recheck: distinguish open-source availability from plan eligibility

Rechecked the live official pages (current page snapshots on 2026-12-07):

1. OpenAI Help Center, “Using your ChatGPT plan in other apps and sites”, updated 6 days ago: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites . Lines 14, 18–21 say anyone can sign in; plan usage in participating commercial apps is available to Go/Plus/Pro/Business subject to app and workspace controls; supported open-source tools “remain available to all ChatGPT users”. The page does not clearly say that all Free users receive plan-backed inference in every open-source integration. Keep the distinction between identity sign-in, availability of an open-source tool, and eligibility for plan-backed inference.

2. OpenAI SIWC Developer Quickstart: https://developers.openai.com/siwc/quickstart . Lines 959–963 distinguish identity from optional plan usage; explicitly identify eligible Plus and Pro users for open-source plan usage. Lines 970, 982 describe the OSS plan path and identity scopes vs Responses API scopes.

3. OpenAI Cookbook article by OpenAI, dated Sep 28 2026: https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt . Lines 956–959 explicitly say eligible Plus and Pro users; OSS/local plan usage is available, while identity-only integration is currently offered only to selected commercial partners. Lines 1034–1036 specify a Plus or Pro account for testing; lines 1052–1087 describe the full OSS flow and the separation between identity and plan permission.

4. OpenAI OSS registration guide: https://developers.openai.com/siwc/token-sharing-open-source/sign-in . Lines 958–963 and 968–1004 confirm the required registration, scopes, issued client ID, PKCE/code exchange, and that ID identity alone does not grant plan use.

Interpretation: there is wording breadth in the Help Center (“supported open-source tools remain available to all users”), but the SIWC developer-specific docs and cookbook are more precise about plan-backed inference: eligible Plus/Pro. This does not mean a Free account cannot sign in for identity in every SIWC product; it means DSH's OSS plan-sharing flow is not documented as offering Free plan-backed inference. Do not convert this into a universal claim that every Free SIWC code exchange must return invalid_grant. The Free→Plus report in Pi and independent DSH implementation remain strong observed correlations, not server-side proof.

No change to the working diagnosis: Free plan eligibility remains the leading explanation for this user's first code-exchange HTTP 400, but not confirmed. No OAuth code/scopes changed, no identity-only fallback added (unsupported for OSS at present), no login attempted, no APK built, and Codex left untouched.


### 2026-12-07 SIWC redirect URI / host registration conformance re-audit

Rechecked the current OpenAI OSS registration guide, including its explicit callback requirements (live page snapshot 2026-12-07): https://developers.openai.com/siwc/token-sharing-open-source/sign-in . Lines 958-963 require the first registration's actual app-name hint and a stable host ID; lines 976-987 define required host ID, callback URI, scope, resource, state, nonce, and PKCE; lines 980-981 specifically require an HTTP loopback URI on 127.0.0.1 with /auth/callback and the exact same URI in authorization and token exchange.

Audited the pinned DSH upstream implementation at ccch1mneyyy/dsh-Go commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442:
- oauth.mjs binds its callback server to 127.0.0.1 on an ephemeral port and uses /auth/callback; the generated exact redirectUri is used in both authorization and authorization_code exchange.
- It starts first registration with dynamic_agent_client, includes ext_agent_host_id, agent_name_hint, PKCE S256, state, nonce, resource, and the complete scope set; it exchanges using the callback-issued oaiapp_... client ID, not dynamic_agent_client.
- store.mjs reads the persistent Android UUID and prefixes urn:uuid:; SiwcStoreBridge.kt persists that UUID atomically in noBackupFilesDir. This matches the documented host ID form and stable-host requirement.
- The invalid_grant path discards the code, retains the issued client ID in the in-memory attempt, and starts one fresh authorization with fresh state/nonce/verifier, matching the documented recovery rule.
- agent_name_hint is currently dsh-Go. OpenAI says this is display metadata and should be the app's actual name consistently; verify the exact product casing/spacing separately if needed, but this is not evidence for the token-exchange invalid_grant and must not be changed as a speculative fix.

Conclusion: the newly rechecked loopback URI, callback path, PKCE/code exchange binding, issued client ID, stable host ID, and one-retry behavior all conform to the current OSS guide in the pinned source. This eliminates a possible URI-format explanation; it does not explain the server's unclassified invalid_grant. Free plan eligibility remains the leading but unconfirmed explanation. No source changes, tests, login attempts, APK build, or Codex changes were made.


### 2026-12-07 OpenAI identity-vs-plan failure-stage clarification

Rechecked current OpenAI Help Center and SIWC OSS error/recovery documentation on 2026-12-07:
- Help Center “Sign in with ChatGPT” says identity sign-in is globally available to authenticated ChatGPT users, while separate delegated permissions and plan usage have their own eligibility and authorization controls: https://help.openai.com/en/articles/20001410-sign-in-with-chatgpt .
- Help Center “Using your ChatGPT plan in other apps and sites” says anyone can sign in to participating apps, but optional plan usage in participating commercial apps requires eligible Go/Plus/Pro/Business plans; this is a general help article and does not by itself establish the exact OSS dynamic-client behavior: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites .
- The current SIWC OSS “Errors and recovery” guide explicitly places “ChatGPT plan use isn’t enabled” after a successful OAuth exchange: if the result has a valid ID token but lacks chatgpt.tokens.use.direct, retain identity, mark plan use disabled, and do not proceed to inference: https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery .
- The current OSS registration guide says callback error=access_denied must be handled without exchanging a code; otherwise exchange the callback code using the issued client ID, exact redirect URI, PKCE verifier and resource. If the exchange returns invalid_grant, discard that code and begin a fresh authorization with the issued client ID retained: https://developers.openai.com/siwc/token-sharing-open-source/sign-in .

Impact on DSH diagnosis: this is a material clarification. Free-plan ineligibility may explain why plan-backed inference is unavailable, but the official documented path for a declined/missing plan permission is a successful exchange followed by identity-only/no-inference state—not an authorization_code invalid_grant. Therefore Free eligibility alone is NOT an adequate proven explanation for DSH's first token-exchange HTTP 400. The exact server-side reason remains unknown/unclassified and requires OpenAI Support correlation of the two private request IDs. Do not remove scopes, switch to an unsupported identity-only OSS registration mode, or claim a code fix based on this documentation. Preserve current OAuth request and recovery behavior until the server response is explained.

No user login was attempted, no source code or OAuth scopes were changed, no APK was built, and Codex was not modified.


### 2026-12-07 New conformance discrepancy: agent_name_hint display name

A fresh source-level comparison found one small, concrete mismatch not covered in the earlier callback/PKCE audit:
- OpenAI's current OSS registration guide says `agent_name_hint` must be the app's actual name and used consistently across installations; it is display metadata, not identity: https://developers.openai.com/siwc/token-sharing-open-source/sign-in .
- Pinned DSH source at `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` sends `agent_name_hint=dsh-Go` on first registration.
- The same pinned Android build configuration sets the actual application label to `DSH Go` (or `DSH Go 测试` for side builds), not `dsh-Go`.

This is a confirmed metadata consistency mismatch and should be corrected to the canonical production app name `DSH Go` in the OAuth registration hint before a future first-registration test. It is not established as the cause of the token endpoint's `invalid_grant`: the browser registration already returned an issued client ID and code, and OpenAI describes this hint as display metadata. Do not claim this fixes the primary failure; keep it as a low-risk conformance correction to include with the next properly justified source patch and regression tests. No code change, login attempt, or APK build was made in this audit.


### 2026-12-07 SIWC protocol re-audit (15:50 UTC+3)

Rechecked the pinned implementation against the current OpenAI OSS SIWC registration guide and errors/recovery page:
- Current registration contract explicitly requires a stable ext_agent_host_id; DSH Android store returns the required urn:uuid:<UUIDv4> form. The authorization request uses dynamic_agent_client only for first registration, receives the issued oaiapp_... client ID from callback, and exchanges with that issued ID. The pinned source does this correctly.
- DSH uses http://127.0.0.1:<ephemeral-port>/auth/callback; its authorization and token exchange share the exact same URI in an attempt. OpenAI's current guide permits the port to vary between attempts but requires scheme, host, and path to remain stable. DSH's path is consistently /auth/callback.
- DSH's PKCE verifier/challenge, fresh state/nonce, resource=https://api.openai.com/v1, scope set, and one-time invalid_grant recovery align with the published OSS flow. No new protocol defect explaining the first code-exchange 400 was found.
- One minor conformance mismatch remains: first registration sends agent_name_hint=dsh-Go, whereas the product's canonical display name is DSH Go. OpenAI says this is display metadata, not identity. Correct it to DSH Go in a future source patch, but do not claim it caused invalid_grant or that changing it alone fixes login.
- The current OpenAI errors/recovery page documents invalid_grant specifically among refresh-token failure codes; it does not define a cause or special remedy for invalid_grant on the initial authorization-code exchange. The registration page only instructs clients to discard the code and restart with the issued client ID. This reinforces that the token endpoint's bare error cannot identify the failed server-side check.

Diagnosis update: do not treat Free eligibility as proven cause. Official cookbook identifies Plus/Pro as eligible users for OSS plan-backed usage, while the separate missing-plan-permission branch is documented after a successful exchange. Community reports correlate Free accounts with code-exchange invalid_grant, but current official docs do not confirm that exact mapping. The first-exchange rejection remains unresolved and requires OpenAI Support to correlate the two privately retained request IDs. No sign-in attempt, code change, scope change, APK build, or Codex modification was performed.


### Additional comparison with OpenAI's official local DevKit

Compared pinned DSH oauth.mjs directly with OpenAI's official sign-in-with-chatgpt-devkit packages/local/src/oauth.ts. The core first-registration contract is the same: dynamic_agent_client, fresh state/nonce/PKCE, issued callback client ID, exact redirect URI, same resource, and public-client code exchange. This comparison did not reveal a different parameter that explains the initial invalid_grant.

It did expose a lifecycle conformance gap: the official Cookbook's first-registration sequence says to save the issued client ID before exchanging the authorization code, and the official DevKit exposes an onRegistration callback that persists the ID before tokenRequest(). DSH currently retains the issued ID only in memory during authorize(); its durable store requires a verified subject and only saves after successful token exchange and ID-token validation. DSH's in-process invalid_grant retry does preserve the issued ID, so this gap does not itself explain the already-observed first HTTP 400. It can, however, lose the registration binding if the app/process is interrupted after callback but before a successful exchange, and may cause a later attempt to start a new registration. Track as a separate robustness/conformance fix: add a pending-registration record that stores issued client ID before exchange, then atomically promote it only after verified identity; clear/retain it safely on terminal failure. Add interruption/restart tests. Do not claim this is the current invalid_grant root cause.


### 2026-12-07 Pending-registration persistence design and CI test route

Further inspection of pinned DSH source and current upstream main confirms the persistence gap is still present in both: after the dynamic callback, issued clientId is held only in the local `selected` variable; durable `store.save()` occurs only after token response parsing and signed ID-token verification. The existing Android SIWC bridge accepts opaque JSON records and writes them atomically through the encrypted vault, so no native schema change is required for a small tagged pending record.

Safe proposed representation: `{ clientId, pendingRegistration: true }`, containing only the validated issued client identifier and a discriminator. Do not persist authorization code, state, nonce, PKCE verifier, redirect URI, access/refresh tokens, or unverified identity. `load()` must recognize this exact minimal shape separately from verified account records; reject ambiguous/mixed shapes. Keep a distinct in-memory `pendingRegistration` value, use its clientId for the next authorization attempt after process restart, and keep `signedIn=false`, `planEnabled=false`. A callback for a first registration must be followed immediately by an awaited encrypted-store write before token exchange. On successful exchange + verified ID token, atomically replace pending metadata with the full verified grant. On first `invalid_grant`, keep the issued client binding and continue the existing one-time fresh authorization. On transient network/parse/identity failure, retain only the pending client binding for a future attempt; never elevate it to a signed-in registration. Explicit sign-out must clear pending registration, and failed persistence must abort before token exchange rather than silently proceeding.

Regression coverage required in app/tool/engine_auth/siwc-oauth.test.mjs:
1. New callback writes exactly the minimal pending record before the first TOKEN request (assert ordering and absence of secrets/tokens).
2. Simulated process restart loads the pending record and starts authorization with the issued client ID, not dynamic_agent_client; no new registration hint is sent.
3. Successful exchange and verified identity replace pending record with the normal grant and existing status/inference behavior remains unchanged.
4. First invalid_grant preserves the pending ID across retry; second failure preserves it for a later process restart.
5. Network failure after callback preserves only pending ID; malformed/forged ID token never becomes signed in and does not erase the pending binding.
6. Pending record status is signedIn=false and planEnabled=false; token() never returns a token.
7. Explicit signOut clears pending registration and subsequent fresh sign-in uses dynamic_agent_client.
8. Pending-record storage failure prevents any TOKEN request and returns siwc_store_failed.
9. Legacy verified grants and signed-out registration metadata load unchanged; malformed pending records fail closed.

Confirmed CI route on current upstream main: runtime job runs `node --test ... runtime/tests/*.test.mjs app/tool/engine_auth/*.test.mjs` under Node 24.22.1; `app/assets/engine/auth/**` and `app/tool/engine_auth/**` are in runtime path filters, so these changes trigger the relevant unit-test job. No source changes have been applied and no tests have been run in this session; this is a reviewed implementation plan, not a claimed fix. Separate minor cleanup remains to change first-registration agent_name_hint and its assertion from dsh-Go to canonical DSH Go, without presenting it as the invalid_grant fix.


### 2026-12-07 Pending-registration design refinement after latest upstream-main audit

Inspected current upstream main (oauth.mjs blob a09325503e924634171d81986a00247644063135; store.mjs blob c7275b74b5dd146395a90052a9cb24f0483c24bb), not just the older pinned commit. The pending-client persistence gap remains: `authorize()` selects only `registration`, `browserCode()` returns the issued `clientId`, and token exchange begins without any `store.save()`; persistence occurs only after parsing tokens and verifying the ID token. The existing Android store is an opaque encrypted JSON vault, so the state change belongs in JS OAuth lifecycle, not Kotlin bridge.

Important refinement to the earlier proposal: pending registration must be a separate state from verified `registration`, not represented as a fake account or merged into the verified registration shape. Current `load()` requires clientId + subject + email + scopes; `accountStatus()` and `clear()` assume a verified registration. Therefore introduce distinct `pendingRegistration` with strict minimal schema `{ clientId, pendingRegistration: true }`, and a separate parser branch. Keep `registration` null until verified identity is committed. A pending-only state must report signedIn=false and planEnabled=false; token()/replayScope() must remain unavailable. A deliberate sign-out must clear pending-only state rather than preserve it as reconnect metadata. For `newAccount:true`, define explicit behavior for pending-only state (clear pending binding before beginning a new dynamic registration, or deliberately reuse it only if product semantics say no account has yet been bound); don't accidentally preserve it while silently switching registration. Ordinary sign-in after restart should reuse pending client ID, but must not send identity hints because there is no verified identity.

Failure ordering: persist minimal pending record immediately after browserCode returns and before `exchange()`. If persistence fails, abort before token exchange. If exchange succeeds but ID-token validation fails, retain pending binding only; never save code/verifier/token or unverified claims. On valid identity, atomically replace pending record with full grant and set verified registration. Existing verified-account reconnect and sign-out paths must remain unchanged. Preserve pending client ID across the one-time invalid_grant retry and after second failure, but never treat pending metadata as a verified account.

This review also confirms current upstream main still sets first-registration agent_name_hint to `dsh-Go`; the exact display-name correction remains separate and non-causal. No source edits or tests executed; upstream repository source is not the same as the qwen project-context repository, so no fake code patch was committed. This refinement prevents the earlier implementation sketch from corrupting existing verified-registration/sign-out semantics.


### 2026-12-07 Effective-build audit: pending-registration work must target the transform layer

Re-read the exact DSH Russian integration workflow and its post-patch transforms. The packaged SIWC source is not simply upstream plus numbered patches: after applying patches 0001–0113, workflow runs `apply-siwc-token-diagnostics.py` and `apply-siwc-callback-trace.py`, then executes the SIWC regression suite. The pending-registration implementation must therefore be added to the effective transform path (or a numbered patch that runs before transforms), and its tests must be added to the test file after the same transformation sequence. Editing only clean upstream would not change the APK.

New CI safeguard committed: workflow now has a `tests_only` dispatch input. When true, it still checks out pinned source, restores/applies all patches and runs the OAuth bridge/SIWC tests, unified provider diagnostics tests, and Russian regression tests, but skips all 19 later steps including runtime build, APK packaging, artifact upload, and release publication. Commit: `f34b2f34ad77ebceb07ce8c57e1399419ddfd95f`. This creates a safe way to validate future SIWC source changes without producing an APK. It has not yet been dispatched or run.

Implementation refinement: minimal pending record must be recognized in `load()` as a separate exact schema `{clientId, pendingRegistration:true}`. It must not populate verified `registration`, signed-in status, ID-token hints, or inference credentials. `authorize()` should resume using that client ID after process restart, write the pending record before the first TOKEN request, promote it only after successful token exchange and ID-token verification, and preserve it across network/identity failures and the bounded invalid_grant retry. `clear()`/explicit sign-out must delete pending-only state. Explicit `newAccount` while pending should clear the old pending binding before starting dynamic registration. When switching away from a previously verified registration, pending write semantics must be reviewed carefully so failed account switch does not leave stale in-memory verified registration pointing at a different on-disk pending record.

No OAuth source or test changes were applied in this pass; no regression tests were run; no APK was built. The earlier pending-registration plan is not yet a fix. Current effective build still uses issued client ID only in memory until token exchange and identity verification complete.


### 2026-12-07 Pending-registration implementation staged in effective build transform

Added the first actual source/test implementation to `dsh-go-russian/scripts/apply-siwc-token-diagnostics.py` (this script runs after patches 0001–0113 and before Node regression tests). The transform now:
- Adds a distinct in-memory `pendingRegistration` state.
- Recognizes only the exact persisted shape `{clientId, pendingRegistration:true}`; rejects extra/mixed fields.
- Saves that minimal encrypted-store record immediately after a valid first-registration callback and before the first authorization-code TOKEN request. A failed save aborts before exchange through the existing `storage()` error path.
- Reuses the issued client ID after process restart without claiming verified identity or sending ID/login hints.
- Promotes pending metadata to a normal grant only after token parsing and ID-token verification, then atomically saves the verified grant.
- Retains the pending binding through network errors, ID-token verification failures, and the bounded invalid_grant retry; explicit sign-out clears pending-only state. Explicit `newAccount` clears an abandoned pending-only binding before restarting dynamic registration.

Added regression cases for write-before-exchange ordering, restart/reuse, sign-out cleanup, malformed pending records, retention after invalid_grant, and retention after an untrusted ID token. Existing invalid_grant and invalid-identity expectations were updated to reflect the pending-only record. Source transform commit: `a31eb56ac7e61c9bb3bc8b3b5bdc07f0699f198a`; test transform commit: `17df847b70d3193e80405a994195c0e797b3b5b9`.

Validation status is deliberately not overstated: the transform has not yet been executed against the full patched source tree, the Node regression suite has not run, and the test-only workflow has not been dispatched. No APK was built. Before considering this implementation safe, run the new `tests_only=true` workflow and fix every failure; only then run broader source/CI validation. The change improves crash/restart correctness but does not explain or fix the server-side initial `invalid_grant` itself.


### 2026-12-07 CI findings while validating pending-registration transform

The new tests-only CI path is working as intended: all steps after the regression-test stage, including runtime build and APK packaging/publishing, are guarded off for `[siwc-tests]` pushes.

First tests-only run #565 stopped at patch application because pre-existing patch `0113-surface-siwc-invalid-grant-diagnostic.patch` had malformed unified-diff hunk counts. Corrected its three hunk headers; the patch now applies.

Run #566 then exposed an indentation mismatch in the effective OAuth source caused by patch 0107's same-tab retry refactor. Aligned the pending-registration transform with the effective eight-space nesting. Run #567 found the same indentation issue at the post-verification promotion point; aligned that anchor too. Run #568 then reached Node tests and reported two failures: (1) the 0113 bridge regression fixture passed an object where `AuthBridge` expects a capability factory; fixed to `siwc: () => siwc`; (2) the account-switch regression expected the previous verified registration to remain intact after a failed explicit switch. Refined pending persistence so a normal first-time dynamic registration is journaled before exchange, while `newAccount:true` account switching leaves the old verified registration untouched if the new switch fails. This is a deliberate single-slot-store trade-off: crash persistence is guaranteed for first registration, while explicit account-switch attempts preserve the previous binding instead of overwriting it with a pending record.

Current validation run #572 (`47826845118`) is in progress. Patch application and all post-transform source/test anchors completed successfully; ARB/XML validation also passed. The runner is currently in the Flutter setup/dependency phase; Node SIWC tests have not yet started in this run. Earlier Node run #568 had only the two failures described above; the pending-specific tests did not report failures in that run. No APK has been built or installed.


### 2026-12-07 Successful tests-only validation of pending SIWC registration

Run #572 / GitHub Actions run `47826845118` completed successfully on commit `28b00b3816223abeb3b6fada28187f45761ca822`. The effective source patch application and all post-transform anchors passed. Node OAuth bridge + SIWC regression suite: 81 tests, 80 passed, 0 failed (one skipped). Unified provider diagnostics tests passed. Russian localization regression tests passed. The test-only guards worked: all subsequent Antigravity integration, runtime build, APK build, APK verification, artifact upload, and release publication steps were skipped. No APK was built or published.

This is the first green validation of the pending-registration implementation in the actual effective patched build, not merely clean upstream. It verifies the current added cases for pre-exchange persistence, process restart/reuse, sign-out cleanup, malformed pending metadata, invalid_grant retention, untrusted ID-token retention, and preserving the old verified registration during a failed explicit account switch. It does not resolve the OpenAI server-side initial `invalid_grant` and is not a real-device OAuth test.

Next hardening item before considering APK eligibility: add an explicit regression that a pending-record secure-store write failure aborts before any TOKEN request. Then rerun the same tests-only workflow. Do not build an APK until that additional fail-closed case and the remaining broader checks are green.


### 2026-12-07 Additional fail-closed regression queued

Added one more test to the effective SIWC transform: if secure-store persistence of the minimal pending-registration record fails, sign-in must return `siwc_store_failed`, issue zero TOKEN requests, save no partial record, and remain signed out. Commit: `17625f0234d0fd677fe0c4ceb86bf8579ecf2f51`.

Tests-only run #573 / `47827421169` is currently in progress. The patch application step is running/completed without a reported failure; the workflow is in Flutter setup before Node regression tests. No runtime or APK build steps are enabled for this run. The previously completed run #572 remains green for all existing OAuth, diagnostics, and localization suites; the new storage-failure assertion is not yet validated.


### 2026-12-07 Run #573 confirms fail-closed secure-store behavior

Tests-only run #573 / `47827421169` completed successfully on `17625f0234d0fd677fe0c4ceb86bf8579ecf2f51`. Patch application, ARB/XML validation, OAuth bridge + SIWC regression suite, unified provider diagnostics tests, and Russian localization tests all passed. The added secure-store failure case is now verified: if persisting the pending-registration record fails, the flow aborts before a TOKEN request, writes no partial record, and remains signed out. All runtime/APK build, verification, upload, and release steps were skipped; no APK was produced.

Together with #572, this gives two consecutive green tests-only validations of the pending-registration hardening. It is not proof that the OpenAI server-side first-exchange `invalid_grant` is fixed and is not a real-device login test. Continue auditing persistence lifecycle edges before any APK build; do not ask for another sign-in attempt yet.


Detailed run #573 totals from the job log: OAuth bridge + SIWC suite — 82 tests, 81 passed, 0 failed, 1 skipped; provider diagnostics — 23 passed; Russian localization and remaining Flutter regression command — 131 passed. The job's build/runtime/release steps were all skipped.


### Additional source-audit finding: held browser response can become stale

The same-tab retry code stores the callback HTTP response in `heldResponse` while exchanging the authorization code. `canRedirect()` currently treats any non-undefined response object as redirectable; the inspected code does not clear this reference on a premature client/socket close. A browser tab closing or dropping the callback connection during token exchange may therefore leave a stale response object and make the retry redirect fail. This is a robustness gap in the retry path, not evidence about the root cause of the initial OpenAI `invalid_grant`.

Before APK consideration, add a deterministic client-disconnect regression, invalidate the held response on premature close, ensure `canRedirect()` returns false for a disconnected response, and verify that the original failure is surfaced cleanly without attempting a write to a dead socket. Preserve successful same-tab redirect behavior and manual callback fallback. No code change was made in this audit pass; #573 remains the last validated implementation.


### 2026-12-07 Browser disconnect retry hardening queued for tests

Implemented a focused source-transform change on commit `668dfe0dbe651a444cebf0d62c32dc873fde638c`: the held loopback callback response is invalidated on premature `close`, emits only the safe diagnostic `callback_response_disconnected`, and `canRedirect()` now requires a live, writable response. Added a regression that disconnects the browser socket while the mocked token exchange is pending, then returns `invalid_grant`; expected behavior is no second authorization attempt and a clean `siwc_invalid_grant` failure. This change is not yet validated. The next commit triggers the tests-only workflow; no APK build is authorized or enabled.


### Run #580 — held callback disconnect regression is green

Tests-only run `47829258824` succeeded. The held browser callback response is invalidated on premature socket close, and same-tab retry is permitted only while the response remains live. The regression test disconnects the browser while token exchange is pending, then supplies `invalid_grant`; it confirms no retry redirect is attempted and the flow returns `siwc_invalid_grant`. Exact totals: OAuth/SIWC 83 tests (82 passed, 0 failed, 1 skipped); diagnostics 23 passed; Flutter/localization 131 passed. All build/release steps skipped. No APK was produced. This is a retry-path robustness fix, not a root-cause fix for the initial OpenAI token-endpoint `invalid_grant`.


### 2026-12-07 Protocol request audit — no client-side mismatch identified

Reviewed the pinned OAuth source. The first dynamic authorize request uses `dynamic_agent_client`; the callback must return an issued client ID, which is passed unchanged into the code-exchange form. The same per-attempt PKCE verifier and exact loopback redirect URI are sent with the code. The exchange helper appends the fixed resource `https://api.openai.com/v1` and uses form-urlencoded POST, rejects redirects, and applies a 15-second deadline. After first `invalid_grant`, the code is discarded; the issued client ID is retained while state, nonce, PKCE verifier, and loopback redirect are freshly generated for the retry. This is internally consistent with the known SIWC recovery flow. No concrete request-field defect was found, so no speculative protocol changes were made. Root cause of the initial server response remains unknown.


### Run #581 — pending-registration/sign-out race validated

Tests-only run `47830865912` completed successfully. The new deterministic test pauses the secure-store write of the pending client binding, invokes sign-out, then releases the write. It confirms the authorization attempt is cancelled before any TOKEN request, sign-out clears the pending record, and the final state is signed out. Test totals: OAuth/SIWC 84 tests (83 passed, 0 failed, 1 skipped); provider diagnostics 23 passed; Flutter/localization 131 passed. All runtime/APK/release steps skipped; no APK produced. This is local lifecycle hardening and does not prove a fix for the OpenAI token endpoint's initial `invalid_grant`.


### 2026-12-07 Agent display-name hint correction — validation pending

Changed the effective SIWC transform so first dynamic registration sends `agent_name_hint=DSH Go`, matching the Android app's canonical label. The regression test now checks the exact value. Initial commit `664336f642dbec5a07763b923cdcd5eaec03e7fb` caused tests-only run #582 (`47834405487`) to stop at the transform's `replace_once()` because I had accidentally changed the upstream-source anchor as well as the replacement output. No OAuth tests or APK build ran. Fixed the anchor to continue matching upstream's literal `dsh-Go`, while retaining `DSH Go` as the emitted value and expected test value; correction commit `181783128686a790b98875c184ed11f53d24d369`. Branch readback confirms all three expected strings. Await a green tests-only run before considering this conformance correction validated. It is not evidence that the initial `invalid_grant` is fixed. No login or APK activity.


### 2026-12-07 SIWC registration display-name correction — test findings

The official OpenAI registration guide says `agent_name_hint` must be the app's actual name, consistently used across installations, and is display metadata. It is included only for initial dynamic registration; returning registrations omit it. The DSH production label is `DSH Go`, so the transform now emits that exact value and the upstream regression assertion is rewritten to expect it. Official guide: https://developers.openai.com/siwc/token-sharing-open-source/sign-in.

CI findings:
- #582 (`47834405487`) failed before tests because the first edit accidentally changed the transform's upstream source-match anchor; no OAuth tests or APK build ran.
- #583 (`47834621988`) successfully applied all 113 patches and the transform, but the SIWC suite had one failure: upstream test `dynamic signup sends exact callback/PKCE and rejects unrelated callbacks` still expected `dsh-Go`, causing its `notify` assertion to reject. The other 82 tests passed and one was skipped. All runtime/APK/release steps were skipped.
- Fixed this by adding a second exact transform for the upstream test assertion. Commit `644698b9f41571972eb62e4682ea9eb23c563bcf`.
- Tests-only run #584 (`47834898791`) successfully applied all patches and reached the OAuth/SIWC regression stage; that stage completed successfully. Provider diagnostics stage was still running at the last check. Runtime, APK, verification, upload and release steps are guarded off for this run.

No evidence here changes the root-cause diagnosis: the metadata mismatch is non-causal unless server-side evidence says otherwise. No APK was built and no device login was attempted.


### 2026-12-07 Tests-only run #584 — canonical agent name fully green

Run #584 / GitHub Actions `47834898791` completed successfully on transform commit `644698b9f41571972eb62e4682ea9eb23c563bcf`. The effective source transformation now changes the first-registration `agent_name_hint` from upstream `dsh-Go` to the canonical `DSH Go`, and also rewrites the upstream test expectation so it validates the exact outgoing value. The source-match anchor remains `dsh-Go`, as required to match the pinned upstream file.

Results: OAuth bridge + SIWC suite — 84 tests, 83 passed, 0 failed, 1 skipped; provider diagnostics — 23 passed; Russian localization/Flutter regression — 131 passed. Patch application and transform validation passed. All Antigravity integration, runtime build, APK build, verification, upload and release steps were skipped. No APK was built or published.

The metadata correction is now validated in the effective patched source. It is only protocol metadata consistency; the initial server-side authorization-code `invalid_grant` remains unexplained. No device login was attempted. Official contract: https://developers.openai.com/siwc/token-sharing-open-source/sign-in.


### Run #586 and official SIWC contract refresh — 2026-12-07

Tests-only workflow #586 (`47835594504`, commit `88b01b0a7184db381ff997f4f3e44041e61203a0`) completed successfully:
- patch application and transformed SIWC guard passed;
- OAuth/SIWC 83 passed, 0 failed, 1 skipped (84 total);
- provider diagnostics 23 passed;
- Flutter/localization 131 passed;
- runtime and APK build/publish steps skipped.

The run also validates diagnostic privacy: test bridge authorization URLs contain synthetic private `state`, `id_token_hint`, and `login_hint` values, and the log assertion verifies these values are not emitted.

Rechecked current official OpenAI SIWC Registration and sign-in documentation:
- Initial dynamic registration uses the app's actual display name in `agent_name_hint`; DSH now sends `DSH Go`.
- Reuse the issued client ID after registration and keep the same host ID.
- Returning authorization may include the retained verified ID token as `id_token_hint` and validated email as `login_hint`; the ID-token hint may be expired and is only an account selector hint, not an authenticated session. DSH retains/sends these only for a verified prior account and removes the ID-token hint after explicit sign-out.
- The browser/bridge log regression test verifies these authorization hints are not logged.

Eligibility remains nuanced: the Help Center says supported open-source tools remain available to all ChatGPT users, while the Cookbook/Quickstart describes plan-backed inference for eligible Plus/Pro users. This is not sufficient to diagnose a Free account's first token-exchange HTTP 400 as an eligibility denial. DSH receives `invalid_grant` during code exchange, before it can inspect granted scopes. Free eligibility is therefore not a proven cause.

No device login requested, no support request submitted, no APK built. Initial server-side `invalid_grant` remains unresolved.


## SIWC official callback/host identity re-audit — 2026-12-07

Re-read the current official OpenAI OSS Registration and sign-in guide (lines 957–1005) and compared it directly with the pinned upstream DSH Go source at `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.

Newly explicit official callback rule: during reauthorization, OpenAI may omit `client_id` from the callback. The client must retain the exact issued client ID selected for that pending request; if the callback does include a different client ID, reject it. This is not a suspected DSH defect: the pinned `browserCode()` already implements exactly this behavior. When `selected` exists, absent callback `client_id` is accepted and the selected ID is returned; a supplied mismatching value is rejected. For first dynamic registration, it still requires a valid issued client ID in the callback. This distinction applies to later reauthorization/retry, not to the user's first-ever dynamic-registration exchange that failed with HTTP 400.

Host ID was also traced end-to-end. Pinned `store.mjs` obtains it from the Android secure-store bridge; `SiwcStoreBridge.kt` persists a UUID in `context.noBackupFilesDir/openai-siwc.host-id` using `AtomicFile`, and returns it as `urn:uuid:<uuid>`. It survives normal process restarts and app updates while app data remains, and is distinct per installation/host. The OAuth flow sends this same value on each authorization attempt. The host ID is not included in the pending-registration record because it is maintained separately by the native vault.

No new mismatch found in callback client binding or host ID persistence. The existing SIWC transform's pending registration, callback disconnect and sign-out race work remains tests-only validated by CI #586 (84 SIWC tests: 83 passed, 1 skipped; 23 provider diagnostics; 131 localization; runtime/APK steps skipped). No source changes, no APK, no device login, and no support case.

Official source: https://developers.openai.com/siwc/token-sharing-open-source/sign-in (especially lines 957–1005). Local pinned source: `app/assets/engine/auth/siwc/oauth.mjs`, `app/assets/engine/auth/siwc/store.mjs`, and `app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/SiwcStoreBridge.kt`.

Current root-cause conclusion unchanged: the primary first authorization-code `invalid_grant` is not explained by this callback/host audit. Free plan eligibility remains a leading but unproven server-side explanation; no client-side protocol defect has been established.


## Current official documentation refresh — 2026-12-10

Rechecked the current OpenAI documentation rather than relying only on the 7 Dec snapshot.

1. OpenAI's open-source SIWC cookbook, dated 28 Sep 2026, explicitly says eligible ChatGPT **Plus and Pro** users can use their plan in an open-source app. It says a Plus or Pro account is needed to test the plan-usage flow. It distinguishes identity sign-in from optional plan-backed inference.
   - https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt
2. The SIWC Quickstart likewise describes eligible Plus and Pro users for open-source plan usage.
   - https://developers.openai.com/siwc/quickstart
3. The Help Center says anyone can sign in to participating apps, but plan sharing for commercial apps requires Go, Plus, or Pro. It separately says supported open-source tools remain available to all ChatGPT users; this does not explicitly state that Free users receive plan-backed Responses inference.
   - https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
4. The SIWC error guide says that after a successful token exchange, if a valid ID token is returned without `chatgpt.tokens.use.direct`, the app must retain identity-only sign-in and disable plan inference. It also says not to proceed to inference without that scope.
   - https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery

**Updated decision:** ChatGPT Free identity-only sign-in is possible in principle; Free plan-backed inference remains undocumented and unproven for this OSS flow. DSH must not expose the account as inference-capable unless the actual granted token includes `chatgpt.tokens.use.direct` and a real Responses request completes. Do not silently downgrade scopes after the observed first-exchange `invalid_grant`; the official recovery path requires discarding the code and starting a fresh authorization with the issued client ID retained.

**Codex is explicitly excluded by the user.** Do not build, launch, test, or use Codex CLI/app-server as a Free ChatGPT substitute. A prior Codex path consumed Codex allowance and does not prove general ChatGPT Free allowance. The OpenAI Help Center now describes app-shared usage as ChatGPT Work and Codex allowance; this still does not establish a general Free chat allowance for DSH.

This update does not resolve the primary first authorization-code `invalid_grant`. The current evidence supports a blocked/unproven Free inference status, not a proven server-side cause for that particular 400.

