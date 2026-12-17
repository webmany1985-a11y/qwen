# DSH ChatGPT checkpoint — 2026-12-18

## First message for a new session

Continue DSH ChatGPT consumer integration from this checkpoint. First verify the current qwen branch HEAD and the two in-progress GitHub Actions runs below. Read `DSH-CHATGPT-ACTIVE-TASK.md`, this checkpoint, and the latest session log before editing. Do not repeat completed evidence research or use SIWC/Codex/Anonymous/API-key/browser fallbacks as the consumer route.

## Goal

Ship a real ChatGPT consumer account integration in DSH with actual Free-plan entitlement/quota. New provider ID: `openai-chatgpt-consumer`. Existing `chatgpt -> openai-codex` and `chatgptOfficial -> openai-siwc` remain separate. The consumer provider is not implemented yet.

## Repositories and pinned source

- DSH source: `ccch1mneyyy/dsh-Go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`.
- Delivery repo: `webmany1985-a11y/qwen`, branch `dsh-go-russian-integration`. Latest code/workflow commit: `c65f8c7cde43d422b4d210a84b946f7d283dab76`; all subsequent commits are documentation/checkpoint-only. Query the branch ref at session start for the exact current HEAD.
- Evidence repo: `webmany1985-a11y/telefon-kanal`, branch `main`, HEAD `2ff6adb1e0bf97c37440fb6908b5112e47f71d7b`.
- qwen patch series contains 119 active patches. Patch 0119 is only the secure login prompt UI prerequisite; it is not the consumer provider.

## In-progress workflows

1. qwen runtime-only run #1539: run ID `50167389838`, job ID `154706129329`, commit `c65f8c7cde43d422b4d210a84b946f7d283dab76`. It has applied 119 patches and passed resource validation; at last poll Flutter setup was in progress. It includes Central-first Maven mirrors and retries for transient network failures. `[runtime-only]` skips APK packaging.
2. `telefon-kanal` evidence run #9: run ID `50165568686`, job ID `154699728422`, commit `2ff6adb1e0bf97c37440fb6908b5112e47f71d7b`. At last poll the 38-class single-class decompilation step was in progress; no artifact yet. Fallback now runs for every nonzero JADX auto exit. Add `vdi1` to a later run if not closed.

## Recent confirmed events

- Run #27 corrected evidence: artifact `17167051275`, SHA-256 `06e55d6994e8712991496ae2073077214069c4403db894895fd6abf97ed642ad`, unzip valid, graph 306,823 nodes / 1,075,859 edges, usable.
- Run #27 had 13/33 classes with auto_exit=3 and partial Java output: `np,dw,qoe1,bne1,lle1,aqf0,y3u,d2o0,pf91,o7j1,tyu0,cnf0,z5j1`.
- Evidence workflow commit `2ff6adb1...` changed the fallback gate and default targets to 38 classes; current run #9 is executing that change.
- Patch 0119 initial commit `73573d9...` failed apply because the promptTitle hunk omitted Russian `ссыл/адрес` context already added by patch 0081. Commit `d864988...` fixed the patch; compare confirms only patch 0119 changed. Run #1538 applied all 119 patches successfully.
- Run #1538 (`50166007221`, job `154701296112`) failed at step 18 before source compilation because Aliyun Google Maven returned HTTP 502 for Gson 2.13.2; 38 other dependency failures had the same network/mirror cause. Later tests/runtime smoke were skipped.
- Commit `c65f8c7...` changed Gradle repository order to Central-first, added named Central/Google fallbacks, and bounded retries for 5xx/network errors. Run #1539 is the verification run.

## DSH package identity blocker

- Current DSH application ID: `io.github.ccch1mneyyy.dsh_app` (side-build suffix `.test`). Official ChatGPT package: `com.openai.chatgpt`.
- Android in-place updates require matching application ID and signing certificate/proof-of-rotation. Otherwise uninstall is required and erases app data. The owner-approved substitution mechanism is not present in accessible notes. Do not invent or change package/signing/install/data-migration behavior.

## Remaining technical gaps

- First-party native flow: GET `/api/accounts/authorize` is default email/OTP; POST `/api/accounts/authorize/native` is for Google SocialTokenExchange; POST `/api/first_party_authorize/next` advances steps. `tn8/ug8` final token/code mapping remains open.
- DPoP exact `oby0/rby0` serializer fields and complete payload claims remain open.
- Main send callers `l9c/wt11/txq/whu/uhu`, Sentinel requestHash/header forwarding and SSE details remain to be closed by the current export.
- Usage `soe1` fields are mapped, but nested serializers and Free-plan attribution remain open.
- Model picker `aqf0/y3u/e3u` uses ModelsRepository/fetchModelData; exact catalog endpoint/schema remains open.
- DSH needs a separate encrypted consumer grant store and AndroidKeyStore P-256 DPoP signer; do not reuse SIWC storage or official app SharedPreferences.

## Non-actions / constraints

- No consumer login, token exchange, model list, prompt generation, streaming, cancellation or Free quota attribution has been verified.
- No DSH APK has been built with the consumer provider. Runtime-only runs are not APK builds.
- No device installation or app/account/settings/network changes. No credentials or secrets collected. No live consumer API calls.
- Continue with source/CI/evidence work autonomously. Ask the user only for a genuinely necessary interactive login/CAPTCHA/identity action or explicit approval to install an APK.

## Next steps

1. Poll run #1539 and diagnose exact Gradle/network results.
2. Poll evidence run #9, download and verify artifact, inspect classes and graph; include `vdi1` in follow-up if needed.
3. Close static auth/send/DPoP/Sentinel/Conduit/SSE/model/quota gaps.
4. Implement the distinct consumer adapter plus encrypted native store and tests as patch 0120+.
5. Run `[runtime-only]`, then a full APK workflow only after the consumer route is actually integrated and verified.



## Addendum — runtime CI and evidence audit status (2026-12-17T22:28Z)

- Runtime-only qwen run #1539: `50167389838` / job `154706129329` completed SUCCESS on tested commit `c65f8c7cde43d422b4d210a84b946f7d283dab76`. All 119 patches applied; resources validated; Gradle Kotlin compilation succeeded (`BUILD SUCCESSFUL`, 170 actionable tasks); the configured Node/Flutter regression suites, provider diagnostics, model-switching/capability tests, ARM64 runtime build and host DSH auth smoke passed.
- Integrated-source artifact `17167244819`, 657,909,498 bytes, SHA-256 `740949bd9649618cac82b64eeb07359389e0fe97280cb46dc42caf418ad6ddc5`.
- This run was explicitly `[runtime-only]`: APK signing, packaging, APK validation and release upload were skipped. It is not a DSH APK build/device test and does not implement or prove ChatGPT consumer login/inference.
- Evidence repo run #9 `50165568686` / job `154699728422` remains in progress at targeted single-class JADX step 6 after APK reconstruction/hash/ZIP validation and Java/JADX setup passed. Callgraph, redaction and artifact upload are pending; no artifact exists yet. The workflow has a 60-minute job timeout. Job-log retrieval returned Azure BlobNotFound 404, which is not a workflow failure result. Do not start an overlapping export.
- Next: poll run #9; verify the uploaded artifact, all targeted source hashes, per-class auto/fallback exits, callgraph, redaction and independent secret scan. Then target only unresolved classes. No DSH provider source/runtime/device/account/settings or live consumer requests changed.
- Append-only detailed records: `DSH-SESSION-LEDGER.md` and `providers/chatgpt/PROGRESS.md` (entries timestamped 2026-12-17T22:28Z).


## Repository integrity verification — 2026-12-17T22:29Z

- Latest verified branch head after this documentation update: `65b706c464db889002daf98efca2c78be0e6421` (the append-only ledger/progress update commit). Previous checkpoint `df5a85cd7d0cca0d6822807e1bfb405cc3a467ad` compared with tested source/workflow commit `c65f8c7cde43d422b4d210a84b946f7d283dab76` as 13 commits ahead / 0 behind, with documentation-only paths and no source/workflow changes. No workflow run is associated with `df5a85c`; run #1539 therefore validates `c65f8c7`, not the documentation-only head. The evidence workflow is independent in `webmany1985-a11y/telefon-kanal`.


## Addendum — evidence audit #9 partial result and continuation harness (2026-12-18)

- qwen runtime CI #1539 remains SUCCESS on tested source SHA `c65f8c7cde43d422b4d210a84b946f7d283dab76`; it is runtime-only, not APK packaging/device test.
- Evidence run #9 `50165568686` / job `154699728422` completed with targeted step failure at `defpackage.ud8`: JADX says class is marked `DONT_GENERATE` and cannot be saved by current single-class settings. 33 target classes were exported before interruption; fallback succeeded for classes whose auto exit was 3. Later targets `ywk0, lg8, tn8, ug8` were not reached. Callgraph step skipped; source index absent. Redaction passed (6/6 self-tests, 114 text files).
- Partial artifact `17170398164`, 215,156 bytes, SHA-256 `ee70c38c6a5b95a4a52156ad8001d22b8da013dbcfa3be298a56bb90e576956b`. Original APK reconstructed hash `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, ZIP integrity OK, 11 DEX.
- Updated evidence workflow in `telefon-kanal` commit `660d35cf4f91f407c6a160550ac254cca6c7a926` to isolate each JADX exit status and continue after an individual failure; follow-up targets `ud8,ywk0,lg8,tn8,ug8,vdi1`. A push run was not yet visible when checked; verify workflow status before assuming it launched.
- No DSH provider source/runtime/device/account/settings or live consumer requests changed. Next: get the follow-up audit running, resolve DONT_GENERATE class via alternate DEX-level inspection if necessary, complete callgraph/redaction/source-index, then update provider gap map.


## Addendum — follow-up audit running and partial static findings (2026-12-18T01:45+03:00)

- Corrected evidence workflow push run `50175497958`, job `154734415844`, commit `660d35cf4f91f407c6a160550ac254cca6c7a926` is confirmed. Setup, checkout, APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX 1.5.7 passed; targeted class export is still running; callgraph/redaction/upload are pending.
- Partial class evidence: `vft` issues `sentinel/chat-requirements` with body `{}`; headers are not established from this class. `cnf0` calls Play Integrity refresh using `_preauth_playintegrity` and `_playintegrity`; `z5j1` includes a DPoP signing-key failure/lifecycle path, not the complete proof chain. `aqf0/y3u` model picker classes do not establish catalog endpoint; `qoe1/xme1/lle1` expose quota/credit serialization fields without Free-plan attribution. Conversation send/SSE, exact header forwarding, full token exchange and Free entitlement attribution remain unresolved.


## Addendum — completed evidence audit #9 and expanded audit #10 (2026-12-18T01:55+03:00)

- Audit #9 run `50175497958` completed SUCCESS. Artifact `17172053172` (7,850,593 bytes), SHA-256 `b1187dcf5bf705eb70e29bf546833356a6d2d19eab04d4a1c43aea8405e0036a`; downloaded ZIP SHA-256 matches and ZIP integrity test passed (20 files).
- Original APK integrity reconfirmed: expected/actual SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, 11 DEX. `ud8` cannot be emitted by JADX single-class auto or fallback (both exit 1, 0 Java); exact DONT_GENERATE error persists. `ywk0,lg8,tn8,ug8,vdi1` exported (5 source hashes). Callgraph generation exit 0; redaction 6/6 and 20 text files.
- Partial structures: `ywk0` serializes publicKey/challenge/deviceSignature; `tn8` contains ug8 + two strings + eaz; `ug8` is polymorphic base with mg8 payload and rg8 discriminator; `vdi1` has 7 fields including enum shh1 and integer. Do not infer exact protocol semantics without call-site evidence.
- Expanded audit #10 run `50177063158`, commit `40b0862a91cf6d09eb48e4d6f6db0fa1018b1256`, queued; target list covers attestation serializers, Sentinel, DPoP and conversation transport classes. Poll job, download/verify artifact, then correlate source and callgraph.
- No DSH consumer adapter, live login/inference or APK build yet. No device/account/settings changes.


## Continuation addendum — evidence audit #10 poll (2026-12-18)

- Canonical ChatGPT route was re-read from `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md` and `DSH-CHATGPT-ACTIVE-TASK.md`: official Android app architecture research and evidence-based DSH reuse remain primary. SIWC/Anonymous/Codex/API billing remain excluded as active solutions.
- Evidence run #10: `50177063158`, job `154739846752`, evidence-repo source commit `40b0862a91cf6d09eb48e4d6f6db0fa1018b1256`. Setup, checkout, APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX 1.5.7 setup passed. Targeted single-class decompilation remains IN_PROGRESS at step 6; callgraph, redaction and artifact upload have not started; no artifact is available.
- Job-log download returned Azure BlobNotFound HTTP 404 twice. This is an unavailable log endpoint, not a workflow failure conclusion. Evidence workflow source blob `cc029b5bb679d6877ffccac0969b7bdcb0beee5e` has 24 targeted classes and isolates each JADX result; fallback runs only when auto mode emitted no Java file.
- No DSH source/provider implementation, APK packaging, device, account, settings, region, time, network or VPN changes. No live ChatGPT requests.
- Next: poll run #10 until terminal. If successful, download and independently verify artifact digest/ZIP/source index and inspect the target sources and callgraph. If failed/timed out, preserve exact failure and retry only the unresolved target subset.


## Owner-intent recovery — Android app substitution (2026-12-18)

- Previous conversation history recovers an explicit owner direction from 2026-12-15: repackage the original OpenAI ChatGPT Android APK and assign it DSH's package ID; the user rejected delivering DSH as a separate app with its own package identity. The product goal is DSH replacing the official ChatGPT Android app as the familiar entry point, with the real account/plan/models and history/attachments/settings transferred as far as technically possible.
- Current project DSH application ID recorded in source/docs: `io.github.ccch1mneyyy.dsh_app`; official app ID: `com.openai.chatgpt`.
- The prior discussion did not specify a verified signing strategy, installer/update mechanism, proof-of-rotation path, or exact data-migration guarantees. Therefore the owner intent is now recovered, but technical feasibility and server-side app identity acceptance remain unproven. No package/signature/device changes were made.
- Next research: statically map package-bound manifest/resources/native dependencies and cryptographic identity/attestation callsites; distinguish mechanical repackaging from backend-trusted official identity and Android update/data migration constraints.
