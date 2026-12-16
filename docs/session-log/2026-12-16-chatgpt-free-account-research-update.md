# DSH — ChatGPT Free account research update

**Recorded:** 2026-12-15T22:34:56Z (2026-12-16 01:34:56 UTC+03)  
**Repository:** `webmany1985-a11y/qwen`  
**Branch:** `dsh-go-russian-integration`  
**Branch HEAD at start of update:** `265d766acb8c8eded076a69e5caccf8475556a95`  
**Latest application/source HEAD:** `7c6aed4684fcdcdd3214ba837a6796536967e3bf`  
**Goal:** ChatGPT Provider using the owner's ChatGPT Free account; no Codex substitution and no separate OpenAI API billing.

## 1. STOP-THE-LINE / repository state

- Confirmed the repository and requested branch exist.
- GitHub compare `9c7aafd98cd63baaaef339d82c992f6bb017f9ca...dsh-go-russian-integration` reports the branch ahead by 3 commits, behind by 0. Its latest HEAD is `265d766acb8c8eded076a69e5caccf8475556a95`.
- Compare from code baseline `7c6aed4684fcdcdd3214ba837a6796536967e3bf` to the branch reports 7 commits ahead, 0 behind. The latest code baseline remains `7c6aed4684fcdcdd3214ba837a6796536967e3bf`; the newer branch commits are documentation/checkpoint updates. Latest HEAD commit `265d766...` only removes trailing whitespace from the research checkpoint.
- The GitHub connector does not expose a local clone or `git status`. No local working-tree cleanliness claim is made.
- The earlier apparent commit `3a33bc68e82d4fc010a22985d6a8a1c5bc37465b` and run `49246140807` are on `main`, not the target working branch. Do not use them as DSH branch evidence. Their unrelated build failed because that workflow looked for `/home/runner/work/qwen/qwen/gradlew` at repository root; this is not evidence that the DSH integration branch fails to compile.
- Current branch active ordered patch series remains 117. Patches 0118/0119 remain deferred; no SIWC retry or Codex route was activated.

## 2. Current CI

- Workflow run `49663226235` (#1519) targets exact code SHA `7c6aed4684fcdcdd3214ba837a6796536967e3bf`.
- At 2026-12-15T22:34:56Z, job `152967223810` remained in progress at step 18, `Compile Android Kotlin sources (no APK packaging)`.
- Confirmed completed successfully: restore patches 0001–0009; apply all 117 active patches; SIWC invalid_grant mapping guard; ARB/XML validation; Flutter setup/dependency resolution; font preparation; L10n generation; Gradle 9.3.1 setup; Maven mirror configuration.
- Not yet run at this poll: later Android compile completion, ChatGPT Anonymous mocked bridge tests, OAuth tests, provider diagnostics, cross-provider tests, runtime packaging and other downstream steps.
- Workflow source blob `79b952f73a71a54eb18c18af1d819c31e385fff1` confirms `[runtime-only]` skips APK packaging. The live Anonymous probes are separately gated by explicit commit-message markers; none is present in `7c6aed...`. Therefore this run does not send a live prompt or prove provider inference. It is not an APK/device test.
- The documentation-only current HEAD `265d766...` has no workflow run associated with it; the code test result must be attributed to `7c6aed...`, not the documentation HEAD.

## 3. DSH ChatGPT implementation findings

Read the current branch versions of:
- `DSH-PROJECT-CONTEXT.md`
- `DSH-SESSION-LEDGER.md`
- `docs/session-log/2026-12-16-chatgpt-free-account-deep-research.md`
- `dsh-go-russian/README.md`
- `dsh-go-russian/chatgpt-anon/README.md`
- `dsh-go-russian/chatgpt-anon/PROGRESS.md`
- `chatgpt_anon_client.dart`
- `chatgpt_anon_runtime.dart`
- `chatgpt_anon_sentinel_probe.mjs`
- `chatgpt_anon_guarded_generation_probe.mjs`
- `.github/workflows/dsh-go-russian-apply.yml`

Findings:
- The active Anonymous client uses DSH-generated UUID/device identity and calls `android.chat.openai.com/backend-anon/*`. It does not carry the user's ChatGPT OAuth bearer token, browser cookie, ChatGPT account ID or verified official-app identity. It is not a ChatGPT Free-account adapter.
- The adapter does implement local DSH loopback bridging, model catalog parsing, SSE handling, cancellation and session mapping, but this is anonymous transport functionality, not account-backed ChatGPT Free usage. It is text-only; it does not implement image/vision or required external DSH tools.
- Existing legacy anonymous generation returned HTTP 403 `Unusual activity`; exact root cause remains unknown.
- The 2026-12-14 requirements probe returned HTTP 200 but reported `force_login=true` and required proof-of-work, Turnstile and SO checks. The no-message prepare request returned HTTP 200 and a conduit token. The guarded generation probe correctly skipped before sending any prompt when these requirements were present. No challenge was solved or fabricated, and no prompt was sent.
- A successful anonymous response in future would still not prove Free-account authentication, Free entitlement or consumption of the user's Free quota. Do not relabel this route as the requested provider.
- The guarded probe and its CI workflow on `main` are not the target branch's current validation; the branch's `[runtime-only]` workflow gates live probes off.

## 4. Updated official OpenAI documentation review (2026-12-16)

Reviewed current official sources:
- Help Center: https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites
- SIWC Quickstart: https://developers.openai.com/siwc/quickstart
- SIWC open-source overview: https://developers.openai.com/siwc/token-sharing-open-source
- SIWC open-source sign-in: https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- SIWC models and inference: https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- SIWC errors and recovery: https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery
- ChatGPT Learn partner directory: https://learn.chatgpt.com/docs/sign-in-with-chatgpt
- OpenAI cookbook: https://learn.chatgpt.com/cookbook/articles/sign-in-with-chatgpt

Key facts:
- The current Help Center says anyone can use ChatGPT identity sign-in. It distinguishes plan usage in participating commercial apps (Go/Plus/Pro/Business eligibility) and separately says supported open-source tools remain available to all ChatGPT users. This wording alone does not establish that every Free account can authorize plan-backed inference in every open-source client.
- The SIWC Quickstart describes eligible Plus and Pro users for open-source ChatGPT plan usage. The OpenAI cookbook's example also requires an eligible Plus or Pro account and says Plus/Pro are needed to test the plan-use path.
- The ChatGPT Learn partner directory currently lists OpenClaw, OpenCode, Pi and T3 under open-source integrations. DSH is not in that displayed list. This does not by itself prove DSH cannot qualify as an open-source client, but it does not establish DSH as a currently listed supported integration.
- The supplied DSH authorization screenshot is direct account-specific evidence: the selected account shows Free, and the DSH consent screen says the requested permission is unavailable for this workspace/plan with Continue disabled. It does not expose a structured OAuth/Responses error code, so do not invent one.
- Official SIWC flow requires identity scopes separately from plan-use scopes `offline_access resource.invoke chatgpt.tokens.use.direct`, with resource `https://api.openai.com/v1`. A valid identity token without the direct-plan scope must not be used for inference.
- Official inference uses `GET /v1/models` for account-specific catalog and `POST /v1/responses` with `store=false`, `stream=true`. Success requires terminal `response.completed`; a started stream that later fails is not success.
- Documented structured errors include `subscription_sharing_user_not_eligible` (403), `subscription_sharing_usage_limit_exceeded` (429), `subscription_sharing_usage_unavailable` (503), and `subscription_sharing_route_not_supported` (403). Do not attribute any of these to DSH without observing the exact response.
- The public documentation contains a wording difference between the broad Help Center sentence about open-source tools and the Plus/Pro eligibility examples in the SIWC developer documentation. Preserve this discrepancy; the owner's actual disabled consent control is the strongest account-specific observation.

## 5. Official Android APK

- No original Play Store-installed ChatGPT APK/split set is present in the current uploaded files or the inspected repository paths.
- The prior deep-research checkpoint documents the public package ID and App Links fingerprint, but those public records do not substitute for inspecting the original APK's manifest, components, signer, DEX, OAuth client configuration, local checks or network implementation.
- APK reverse-engineering remains blocked pending the original installed APK and matching split set. Do not claim APK inspection has been performed.

## 6. Status and next actions

**CONFIRMED**
- Target branch HEAD: `265d766acb8c8eded076a69e5caccf8475556a95`.
- Latest code HEAD under test: `7c6aed4684fcdcdd3214ba837a6796536967e3bf`.
- 117-patch application and pre-compile CI steps passed on run `49663226235`; Android Kotlin compilation was still running at the recorded poll.
- The current Anonymous route is not account-authenticated and cannot prove Free quota usage.
- The supplied Free-account consent screenshot shows the plan-use permission unavailable in DSH.

**NOT CONFIRMED**
- A supported ChatGPT Free plan-use route for DSH.
- Any real ChatGPT Free inference, streaming, cancellation or quota attribution in DSH.
- The exact server-side reason for the old anonymous 403 or the exact structured OAuth error behind the screenshot's disabled consent.
- Official ChatGPT APK internals, because the original APK/splits are absent.
- Final CI result for run `49663226235`.

**Next:**
1. Poll run `49663226235` against exact SHA `7c6aed...`; record final Android compile, tests and runtime result.
2. Keep SIWC patches 0118/0119 deferred unless new account eligibility evidence changes; do not retry the same disabled Free consent flow.
3. Keep Anonymous closed as a non-working Free-account candidate unless new evidence changes the challenge gate; do not repeat the same failed POST or bypass proof-of-work/Turnstile/SO.
4. Continue official Android APK analysis when the original APK/split set is available; until then do not invent manifest or network details.
5. Do not mark ChatGPT Provider complete. Do not start another provider while the owner has explicitly reopened ChatGPT as the only active target.

No application source, workflow, provider settings, device settings, account settings, APK installation, OAuth attempt, live prompt, challenge response, Codex quota or API billing was changed or used during this update.


## Addendum — official installed APK inventory and CI route-guard correction (2026-12-15T22:37–22:39Z)

### Installed APK now confirmed

The earlier statement that the original APK was absent referred to the uploaded files/repository, not to the phone. A read-only package inventory through the phone channel confirms the official Play Store-installed app:
- package `com.openai.chatgpt`;
- versionName `1.2026.342`, versionCode `2634224`;
- minSdk 32, targetSdk 37;
- installer `com.android.vending`;
- base APK size 106,037,336 bytes; SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

The first on-device static inventory task completed but produced no manifest/DEX evidence because `toybox strings` is unavailable. A second read-only grep/unzip inventory task and a separate bounded static-string task are queued; no result is yet recorded.

A separate task created six 20-MiB (last part ~1.1 MiB) temporary chunks under `/data/local/tmp/dsh-chatgpt-base-parts-20261215t223722`. Their SHA-256 values and the original source SHA are in phone-channel result `gotovo/dsh-chatgpt-base-apk-chunk-readonly-20261215t223722.json`. These chunks have not been transferred to the model workspace. Do not delete or transfer them without explicit authorization; do not treat them as analyzed APK content. The original installed APK was not modified.

### CI failure and exact cause

Run `49663226235` (#1519), code SHA `7c6aed4684fcdcdd3214ba837a6796536967e3bf`, completed with failure at workflow step 21, `Verify current OpenAI route scope (Codex and SIWC)`.
- Android Kotlin source compilation (step 18) passed.
- Antigravity model metadata contract regression (step 19) passed.
- Node 22 setup (step 20) passed.
- Exact failure: `The existing ChatGPT-labelled Codex route is missing`.
- Root cause confirmed: active patch `0100-openai-route-labels.patch` intentionally changes `openai-codex` route `displayName` from `ChatGPT` to `Codex`. The workflow guard still expected `displayName: 'ChatGPT'`; it was stale and contradicted patch 0100. This is a test assertion mismatch, not a provider runtime failure.
- Corrected only the route-scope assertion in `.github/workflows/dsh-go-russian-apply.yml` to require `displayName: 'Codex'` and updated its success message. The guard still requires separate SIWC diagnostic route coverage and `planEnabled: false` / `status: 'unsupported'`, and still rejects a direct `openai` route.
- Fix commit: `37d13630643ca8072e7072e4a3f247a0a5c3eca8`; workflow blob `490b340f8b679648bb3abec05dfebadc018fef93`. No provider source, auth, token, endpoint or model code was changed.
- New runtime-only validation run `49665319496` (#1520) was queued for exact commit `37d136...`. Await its result before claiming the correction passes CI.

### Current checkpoint

- Current DSH branch HEAD at this addendum: `37d13630643ca8072e7072e4a3f247a0a5c3eca8`.
- ChatGPT Free inference remains unimplemented/unconfirmed. Codex remains separately labelled and must not be used as a substitute.
- Next: poll run `49665319496`; poll phone mailbox for the two read-only APK static inventory tasks; continue analysis using their outputs only. The temporary chunk files are not authorized for transfer/deletion at this checkpoint.

---

## 2026-12-16 — New owner priority and APK audit checkpoint

The active task is official ChatGPT Android APK/DEX research followed by genuine ChatGPT Free integration in ordinary DSH chat. Open DSH-CHATGPT-ACTIVE-TASK.md first in every new chat. This supersedes previous SIWC-as-active, Anonymous guest solution and next-provider/Gateway instructions. Parent branch SHA before docs update: 06248a060fda0f3d91a06b6b62576a94a02236c2; CI #1536 / run 49670323912 succeeded on that SHA. Detailed static evidence and limitations: docs/session-log/2026-12-16-chatgpt-official-apk-audit.md.