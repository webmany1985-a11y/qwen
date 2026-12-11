# ChatGPT — evidence: plan-use consent screen on Free account

UTC evidence window: 2026-12-11T18:16:41Z–18:17:27Z (device screenshot clock 21:16:41–21:17:27, UTC+03).
Repository: `webmany1985-a11y/qwen`
Branch: `dsh-go-russian-integration`
Source HEAD inspected before this note: `5e760fef7aa855266a085e0d45c8872fd381f1d8`.
Type: screenshot and read-only diagnostics correlation. No source, device, account, plan, region, or network settings changed.

## Direct screenshot observations

1. `Screenshot_2026-12-11-21-16-41-239_com.android.chrome.jpg`:
   - OpenAI page title: “Подключить DSH Go к ChatGPT”.
   - Identity section is populated with the authenticated ChatGPT account (PII intentionally not copied into this record).
   - Separate “Тарифный план ChatGPT” permission asks to allow DSH Go to spend ChatGPT plan limits.
   - OpenAI displays: “Необходимое разрешение недоступно. Нельзя продолжить с этой рабочей областью и планом.”
   - “Сменить план” is enabled; “Продолжить” is disabled; “Отменить” is available.
2. `Screenshot_2026-12-11-21-17-04-834_com.android.chrome.jpg`:
   - The “Цены” page is open with personal-use plans; Free is shown at £0/month, Go £7/month, Plus £20/month.
3. `Screenshot_2026-12-11-21-17-27-924_com.android.chrome.jpg`:
   - ChatGPT web UI is open and profile menu shows Free.
   - This confirms the visible account plan was Free at the time of these screenshots.

## Interpretation and boundaries

- Confirmed: OpenAI authenticated the account identity enough to display it in the DSH Go connection page, but did not make the requested ChatGPT-plan-usage permission available for the selected workspace/plan. The continue action was disabled.
- Confirmed: the browser route then displayed pricing; the user returned to the ChatGPT UI, whose profile showed Free.
- Strongly supported: the immediate blocker in this exact browser flow is the unavailable plan-use consent, not a missing callback listener or a browser launch failure.
- Not established by these screenshots: whether workspace selection alone, Free plan eligibility, or their combination caused the unavailable permission. Do not claim the screenshot alone isolates the exact policy predicate.
- Not established: whether the browser emitted an OAuth callback/error to DSH during this screenshot sequence. The device diagnostic ZIP inspected afterward was stale.
- The latest phone task `dsh-chatgpt-after-plan-screen-readonly-20261211b` completed successfully at `2026-12-11T16:39:09.193513Z`, but it found only `/storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261211-191113.zip`, generated at `2026-12-11T16:11:13.032770Z` (local mtime 19:11:14 +03), SHA-256 `17b6a3f552fd4350add1b68c32bc4639e7fa5d5b5be894b38e6ef3c64c800e3f`. This archive predates the screenshots by more than two hours and cannot establish the callback result for this browser flow.
- The older archive includes previous callback/token-exchange events and historical `invalid_grant` retries; those remain separate evidence and must not be attributed to this screenshot event.

## Source/design implication

The pinned upstream SIWC implementation always requests `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct`. Its current DSH transform has no user-selected identity-only mode. The current parser requires an access token and therefore cannot persist a valid ID-token-only sign-in. The existing `access()` guard correctly refuses inference unless both plan-use scopes are granted and must remain fail-closed.

OpenAI's current SIWC documentation distinguishes identity sign-in from optional ChatGPT-plan usage. For open-source plan usage, the Quickstart identifies eligible Plus and Pro users; the Errors and Recovery guide says no inference must occur without `chatgpt.tokens.use.direct`. A separate identity-only path can therefore improve sign-in/status UX, but it will not enable Free plan inference. Do not represent it as a solution to the user's Free inference goal.

## Next concrete step

Do not change the existing plan-use scope set or weaken the inference guard. First decide the source-level product behavior for the observed denial: either keep the current flow and surface a clear “plan use unavailable” result, or implement a separately selected identity-only sign-in mode with an explicit “no ChatGPT inference” status. Before attributing any callback result to this screenshot, obtain a fresh diagnostic export created after the 18:17Z browser attempt. Keep historical `invalid_grant` investigation separate.
