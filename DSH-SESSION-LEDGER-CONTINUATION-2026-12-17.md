# DSH append-only session ledger continuation — 2026-12-17

Repository: `webmany1985-a11y/qwen`
Working branch: `dsh-go-russian-integration`
Verified branch HEAD before this entry: `790d21c43ad29bc321f84610247a403b5d9267e1`
Official APK evidence repository: `webmany1985-a11y/telefon-kanal`
Scope: read-only official APK analysis and documentation. No DSH provider source/runtime, device, account, app, network, region, time, VPN or settings changes.

## 2026-12-16T21:22Z — repository integrity and route precedence rechecked

- Compared DSH branch against commit `790d21c43ad29bc321f84610247a403b5d9267e1`: identical, ahead=0, behind=0.
- Compared source baseline `c5540fa4c9ed07911be6707217d38888d3383ec9` to HEAD: 24 commits ahead, 0 behind. The compare endpoint reports only five modified files, all project documentation (ACTIVE-TASK, SESSION-LEDGER, GAP-MATRIX, APK audit, provider PROGRESS); no source files changed.
- Commit status checks for HEAD were empty; no DSH CI run validates this documentation-only HEAD.
- Re-read canonical integration decision and unified multi-model decision. Current approved primary route remains official Android APK architecture research followed by a separate ChatGPT consumer adapter in ordinary DSH chat. Route-B compatibility investigation remains reserved. SIWC, Anonymous, generic browser OAuth, Codex and API billing remain excluded as active solutions. Browser OAuth findings are static evidence only.
- Evidence: branch compare identical; baseline compare status ahead with only the five documentation paths listed above.

## 2026-12-16T21:20Z — evidence Run #25 completed and artifact independently validated

Evidence workflow commit: `49fe3711a160ceae05c9729979a7ca675babf407`
Run: `49905613167` (run number 6)
Job: `153804461569`
Conclusion: SUCCESS; all nine principal workflow steps completed successfully.
Artifact: `17049212866`, 7,926,097 bytes.
GitHub artifact digest: `sha256:aa4845f17e1487e94179b687cc0b3ace4b6cb02ca41c947a7147468f661bf835`.
Downloaded archive local SHA-256 independently matched the GitHub digest. ZIP integrity test passed.

APK verification:
- Expected base APK SHA-256: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Actual base APK SHA-256: identical.
- 11 DEX files present.
- Run #25 target set: `qgu, gyw, hos, td8, daz, baz, z9z, xme1, gne1, woe1, yoe1, cpm0, bc8`.
- All 13 expected Java source files were emitted. Source index SHA-256 verification: 13/13 exact matches against the extracted artifact.
- JADX 1.5.7 auto-mode statuses: exit 0 for `td8, daz, baz, z9z, gne1, yoe1, bc8`; exit 3 with one Java file emitted for `qgu, gyw, hos, xme1, woe1, cpm0`. Error counts in logs: qgu 12, gyw 14, hos 4, xme1 1, woe1 5, cpm0 1. These six outputs are usable as partial source evidence but not clean decompilations; alternative-mode review is required.
- Full call graph: exit 0; 306,823 nodes and 1,075,859 edges; target-edge excerpt 6,414 lines.
- Workflow redaction self-test: PASS, 6/6 cases. Redactor processed 34 text files. Independent local scan of the final extracted artifact for JWT-like strings, Bearer literals and common token/secret assignments returned 0 hits. Since the source index still matches the final post-redaction source files, no indexed Java source was modified by redaction in this artifact.

New source-confirmed details:
1. `daz` is the structured challenge object. Its serialized fields are `challengeId`, `challenge`, `purpose`, `issuedAt`, `expiresAt`, `signature`.
2. `z9z` is the envelope with `type`, `purpose`, `data`; `data` serializes as `daz`.
3. Combined with Run #24's verified `eaz` / `axk0` path: `eaz.a()` accepts only `DEVICE_KEY`, requires non-empty challenge ID and signature, checks issuedAt < expiresAt, and validates the challenge string through `gaz`. This is client-side validation; it does not prove DSH enrollment or server acceptance. Do not synthesize/forge the proof or app identity.
4. `td8` carries a required `rg8` value and optional `gg8` value. Exact semantic labels for these two members remain unresolved.
5. `xme1` serializes rate-window fields: optional `usedPercent` (Double), required `limitWindowSeconds` (integer), and required `resetAfterSeconds` (integer). `gne1` serializes a one-field `scope` string DTO (`ine1`).
6. `woe1.M` maps a window into UI state: remaining percentage is rounded/clamped from 100 - usedPercent; reset time is current time + resetAfterSeconds. `woe1.O` collects primary/secondary main windows, additional rate-limit windows, and primary/secondary code-review windows. These are client mapping facts, not live Free-account quota values.
7. Conversation data layer: `qgu` is `ConversationRepository`; it coordinates remote service calls and local cache. `gyw` is `ConversationCache` and includes message hydration/persistence. `hos` is the Conversation model (including local ID, remote ID and messages); `cpm0` is the large Message model. `qgu` calls `cpu.c/m/n` and uses `v771` for a typed remote fetch. The concrete `cpu` API contract was not in Run #25 and is the next export target. Local cache/cancellation behavior must not be mistaken for proof of a remote cancellation endpoint.

Run #25 error/limitations:
- Six JADX classes exited 3 despite emitting files; exact counts are recorded above. Do not label all 13 as clean decompilations.
- A job-log request for a still-running subsequent fallback job returned Azure `BlobNotFound` (HTTP 404). This is an artifact-log availability issue while the job was active, not a workflow failure.

## 2026-12-16T21:24Z — non-overlapping fallback and conversation API exports started

Fallback decompilation:
- Added read-only workflow `.github/workflows/chatgpt-apk-fallback-analysis.yml` in evidence repo.
- Evidence repo commit: `fbe300897eff3d04aa251124a7ef329a50fef811`.
- Workflow run: `49908465279`; job `153814740353`.
- Targeted fallback mode for the six Run #25 classes with JADX exit 3: `qgu, gyw, hos, xme1, woe1, cpm0`.
- At last poll, base APK verification, Java 17 and pinned JADX 1.5.7 setup passed; fallback decompilation was still in progress. No artifact yet.

Conversation API export:
- Added read-only workflow `.github/workflows/chatgpt-apk-conversation-api-audit.yml`.
- Evidence repo commit: `251fcefbd40c7208e4ba5aa6eb22458a8f8e70e1`.
- Workflow run: `49908886244`; job `153816261412`.
- Targets: `cpu, vav, qx9, gwa1, mou, uou, vou, v771, q771, p771, yes0, drt0, abb, p4c0`.
- Rationale: Run #25's call graph shows `qgu` delegates remote operations to `cpu.c/m/n` and `v771.c`; export the concrete service interface and request/result helpers before claiming the Conversation API contract is complete.
- At last poll, checkout, base APK hash/ZIP/DEX validation, Java 17 and pinned JADX setup passed; class export was in progress. No artifact yet.

## Current state / next steps

- Run #25 is validated and the challenge DTO, usage-window schema/UI mapping, and conversation repository/cache/model layer are better understood.
- Wait for the fallback-mode artifact; compare source output and hashes, inspect whether it materially repairs the six partial decompilations.
- Wait for the conversation API export; inspect `cpu`, `vav`, `qx9` and typed request/result helpers to map actual endpoints and body schemas behind `qgu`.
- Continue only with non-overlapping classes revealed by that source review. Reconcile auth, usage, conversation request, streaming, remote cancellation and integrity callsites into the gap matrix.
- Do not implement live auth, fabricate app identity/attestation, or claim ChatGPT Free generation. No real account login, model catalog, prompt generation, streaming, remote cancel or quota attribution has been tested.


## 2026-12-16T21:28Z — fallback decompilation completed and independently validated

Fallback workflow commit: `fbe300897eff3d04aa251124a7ef329a50fef811`.
Run: `49908465279`; job: `153814740353`; conclusion: SUCCESS.
Artifact: `17049014373`, 93,043 bytes; GitHub digest `sha256:8b4677d8ab4373dc1d940a0295d7dfc6e57295fa74ffb58f3ccde13eebe7051f`. Downloaded archive SHA-256 matched; ZIP integrity passed.

- Base APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Six fallback-mode classes all exited 0 and emitted one Java source each: qgu, gyw, hos, xme1, woe1, cpm0.
- Source-index hashes: 6/6 exact matches.
- Workflow redaction self-test: 6/6 PASS; 16 text files redacted.
- Independent local scan of the final extracted fallback artifact for JWT-like strings, Bearer literals and common token/secret assignments: 0 hits.
- Fallback source sizes: qgu 2,440 lines; gyw 3,887; hos 2,619; xme1 127; woe1 520; cpm0 10,438. Compared with auto-mode outputs, fallback emits substantially more method/control-flow material, especially hos and cpm0.
- None of the six fallback outputs contains literal `Method not decompiled`, `UnsupportedOperationException`, `return null;` or TODO placeholders. However, fallback mode produces low-level register/pseudocode-style Java and uses placeholder null initializers for some static fields that may be assigned in class initializers. Treat it as an alternate control-flow reconstruction, not normal maintainable Java or a proof of semantic correctness. Cross-check important methods against auto-mode source and callgraph before relying on behavior.

## Current evidence state after fallback

Run #25 auto-mode six nonzero JADX results are now covered by a successful fallback-mode export. This reduces the decompilation uncertainty for the conversation repository/cache/model and usage UI classes, but does not close the remote API contract. Conversation API export run `49908886244` / job `153816261412` was still in progress at last poll, at the class-export step. It targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0.

Next: inspect Run #26 API artifact when uploaded; correlate cpu methods c/m/n and v771 fetch with concrete request builders, endpoints and DTOs. Keep remote cancellation, generation streaming, account/plan and quota attribution open until source evidence or real approved tests establish them.


## 2026-12-16T21:33Z — uploaded recovery plans reconciled with controlling decision; additional exports started

- Read the uploaded `DSH-APPROVED-PROVIDER-ROADMAP-2026-12-10.md` and `DSH-CHATGPT-EXECUTION-PLAN-2026-12-11.md` in full. Their SIWC-first instructions are historical and superseded by the repository's owner-approved 2026-12-16 integration decision. Do not revive SIWC, generic browser OAuth, Anonymous, Codex or API billing as the active ChatGPT route. The controlling route remains official Android APK research (route A), with route B only a reserved compatibility investigation; DSH Free consumer generation remains the goal.
- Tried to fetch upstream DSH paths named in the older audit (`app/lib/secrets/secure_storage.dart`, `app/lib/state/provider_keys.dart`, `app/assets/engine/auth/index.mjs`, `app/assets/engine/auth/bridge.mjs`, `app/android/app/src/main/AndroidManifest.xml`) from the qwen fork branch. GitHub returned 404. Follow-up root guesses (`README.md`, `go.mod`, `pubspec.yaml`, `app/pubspec.yaml`, `AGENTS.md`, `CONTRIBUTING.md`) also returned 404. These paths belong to a pinned upstream baseline cited in the docs, not confirmed qwen-branch paths. No code was changed and no source-path assumptions were made. Available GitHub connector tools expose file fetch but not repository tree listing; source-tree discovery remains blocked through this connector, so no DSH source implementation was attempted.
- Attempted to fetch live job logs for Run #26 while it was active; GitHub returned Azure `BlobNotFound` (HTTP 404). This is a log-availability error, not evidence that the workflow failed.
- Started a separate read-only serialization/action export: evidence repo workflow commit `62276756adc7e18b43e9282860f601c87145096b`; run `49909960132`, job `153820157957`; targets `aos`, `zom0`, `kco`, `kgu`, `bo8`. Purpose: recover Conversation/Message serializer field names and trace fetch/delete/archive repository actions.
- Run #26 conversation API export remains active: `49908886244`, job `153816261412`; targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0. At this checkpoint both #26 and #27 had completed APK verification, Java 17 and pinned JADX setup; their class-export steps were still in progress. No artifact yet.


## 2026-12-16T21:35Z — serializer/action export #27 validated; implementation classes identified

Evidence repo workflow commit: `62276756adc7e18b43e9282860f601c87145096b`.
Run: `49909960132`; job: `153820157957`; conclusion: SUCCESS.
Artifact: `17051421396`, 8,496 bytes; GitHub digest `sha256:464813b29e7639f1aa0f2a30a01f048eea5ab2143e38a2667de37cc951871f35`. Downloaded archive SHA matched and ZIP integrity passed. Base APK expected/actual hash matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Five source hashes matched 5/5. Redaction self-test 6/6; 14 text files redacted; independent JWT/Bearer/token-literal scan returned 0 hits.

JADX auto statuses: `aos` and `zom0` exit0; `kco`, `kgu`, `bo8` exit3 but each emitted one source file. Source facts:
- `aos.serializer()` returns `zns.a`; `zom0.serializer()` returns `yom0.a`. These are only serializer factory wrappers; the actual Conversation/Message field descriptors are in `zns` and `yom0`, not in `aos`/`zom0`.
- `qgu.B(remoteId, flag, operation)` is a request-lifecycle wrapper: constructs `vrt0`, optionally seeds it from the cached conversation, tracks active requests, invokes the supplied operation, and cleans request state on success/failure. It is not itself the concrete HTTP endpoint.
- `qgu.f` uses `kco` case 1, which invokes `qgu.B(..., true, ...)` with a delete-related continuation (`xfu`/ `j2b`). Exact remote delete request remains to be mapped.
- `qgu.h` uses `bo8` case 2/default and `v771`; that continuation invokes `qgu.B(..., false, ...)` with `yfu`. Exact remote fetch request remains to be mapped.
- `qgu.y` uses `kgu` case 0 for `sendArchiveRequest`; the exported code updates `hrt0` local repository state through `jgu`, but does not yet prove the corresponding server endpoint.

Next implementation-level export: workflow commit `f7e6c343ddb465a7e42f00c0d5ef482a03667ba5`; run `49910948996`; job `153823?` (job ID not yet re-read at the time of this note). It targets serializer implementations `zns` and `yom0`, plus auto/fallback variants of `kco`, `kgu`, `bo8`. At last poll checkout was in progress; no artifact yet.

Conversation API export #26 remains active: run `49908886244`, job `153816261412`; class export step in progress, no artifact. Job-log retrieval returned Azure `BlobNotFound` while active; no conclusion about workflow failure.


## 2026-12-16T21:39Z — conversation API export #26 completed and artifact validated

Evidence repo workflow commit: `251fcefbd40c7208e4ba5aa6eb22458a8f8e70e1`.
Run: `49908886244`; job: `153816261412`; conclusion: SUCCESS.
Artifact: `17050503324`, 36,271 bytes; GitHub digest `sha256:3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`. Downloaded archive SHA matched and ZIP integrity passed. Base APK expected/actual SHA matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 14 source hashes matched. Redaction self-test 6/6; 32 text files redacted; independent JWT/Bearer/token-literal scan returned 0 hits.

Auto-mode statuses: `cpu, vav, qx9, v771, p4c0` exit3 but emitted source; `gwa1, mou, uou, vou, q771, p771, yes0, drt0, abb` exit0.

Source-confirmed architecture:
- `vav.j(cke1)` recognizes only HTTPS/443 requests to `android.chat.openai.com` whose path starts with `/backend-api` or `/backend-anon`. This is a route/host filter, not an endpoint list.
- `cpu` is the Conversation API wrapper constructed with `vav`. qgu callsites: `qgu.c → cpu.c`, `qgu.j → cpu.m`, `qgu.k → cpu.n`.
- Direct request builder chains: `cpu.c` constructs `abb` and uses `qao` + `m9v`; `cpu.m` uses `we1` + `jw`; `cpu.n` uses `dv90` + `h6` + `av`. Their concrete URL/body mappings are pending Run #29 export.
- `v771` is a typed-request registry: `c` registers and invokes a `p771` request with a callback; `a(q771)` cancels one matching in-flight request; `b()` cancels all registered requests. These are client-side task cancellations; no server-side cancellation endpoint is proven.
- `qx9` is the generic HTTP request executor. Its `l/m` paths handle `CancellationException` and request cleanup. This is again local request cancellation, not evidence of a remote cancel API.
- `q771` pairs a response/type serializer descriptor with a request object. `p4c0` is HistoryRepository and uses the same CPU/cache/state layer. `drt0` is a stateful operation object; exact semantics are still under review.

Next runs:
- Run #28 `49910948996`, job `153823703406`, commit `f7e6c343ddb465a7e42f00c0d5ef482a03667ba5`: `zns/yom0` serializer implementations and fallback decompilation for `kco/kgu/bo8`; still in progress at last poll.
- Run #29 `49911778723`, job `153826652670`, commit `6c953063f122e93ccb67f26756fd89fc09f296e1`: auto exports of `p5k1/qao/m9v/we1/jw/dv90/h6/av` and auto+fallback for `cpu/vav/qx9/v771/p4c0`; in progress at last poll.

The job-log retrieval 404s recorded earlier were transient Azure `BlobNotFound` while a job was active; Run #26 later completed and uploaded its artifact successfully. No live consumer login/generation or DSH source/runtime/device/account changes.


## 2026-12-16T21:44Z — Conversation/Message serializer implementation export #28 completed; repository tree discovery repaired

### Run #28 exact validation
Evidence repo workflow commit `f7e6c343ddb465a7e42f00c0d5ef482a03667ba5`; run `49910948996`; job `153823703406`; conclusion SUCCESS. Artifact `17052476481`, 28,065 bytes, GitHub digest and downloaded archive SHA-256 both `06661180b878452c19f3bfd3808e86236cb5b92862f39d451cd726e0ab3b93eb`; ZIP integrity passed. Base APK hash revalidated against `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Five target source hashes are in source-index; all emitted files present. Auto JADX exit3 for zns/yom0/kco/kgu/bo8; fallback exit0 for kco/kgu/bo8. Redaction step completed; independent scan of downloaded archive for JWT/Bearer/token-literal patterns is still to be run before using any serialized source beyond schema labels.

### Confirmed serializer schemas
- `zns.a` is the generated kotlinx.serialization descriptor for Conversation (29 fields). Descriptor includes remoteId, creationDate, modificationDate, hasServerCreationDate, currentLeafNodeId, title (Valdi shared title constant), moderationResults, safeUrlMap, sharedConversationId, defaultModelSlug, conversationOrigin, isWorkTrial, gizmoId, gizmoType, businessAgentContext, businessAgentPresentation, voice, asyncStatus, containsUnsentMessages, sugarItemId, sugarItemVisible, owner, isReadOnly, isStarred, isArchived, pinnedTime, consumerLockdownModeDisabled, isHiddenFromHistory. The first field is the shared Valdi ID constant.
- `yom0.a` is the generated Message descriptor (187 fields). Confirmed fields include parentId, streamingParentId, streamingParentRevision, conversationId, groupId, role, realRole, content, model, channel, recipient, recipientName, roleName, contributor, modificationDate, createdDate, moderationResult, finishType, isEmptyClientStoppedResponse, isFinishedSuccessfully, toolMetadata, attachments, sendStatus, endTurn, isLastMessageInConversation, locale, responseMessageId, remoteMessageId, isStream, asyncCompletionId, turnId, turnExchangeId, conversationStreamIndex, workingTurnId, modelSlug, serviceTier and other current-app metadata. First field is the shared Valdi ID constant. This is a serialization schema, not a complete API request contract.
- `kco`, `kgu`, `bo8` fallback output is register-style pseudo-Java. It exposes coroutine continuation constructor fields, but does not yet resolve cleanly to endpoint semantics. Keep remote delete/archive/fetch endpoint claims open.

### Run #26 completed
Run `49908886244` / job `153816261412` SUCCESS; artifact `17050503324`; downloaded ZIP SHA-256 `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`, matching GitHub digest. ZIP and base APK identity passed; 14/14 source hashes; redaction self-test 6/6; 32 files redacted. CPU request chains are documented above in the gap matrix. Independent secret scan should be repeated against the downloaded archive; no token material is intended.

### Repository tree access recovered
The earlier connector fetch_file 404s were caused by guessed paths, not a missing repository tree. GitHub REST tree fetch succeeded for qwen branch at prior HEAD `ab0c27996a2a1b5497820ebab3fb5825ba42cced` (389 entries, not truncated). This qwen repository is a DSH evidence/patch integration repository, not a full upstream DSH source checkout: it contains `.github/workflows/app` minimal build fixture, patch series and provider notes; the pinned upstream DSH source is referenced by `dsh-go-russian/README.md`. This explains why paths like `app/lib/secrets/secure_storage.dart` are not present in this repository. Do not treat 404s as source absence in upstream DSH.

### Current active evidence run
Run #29 `49911778723` / job `153826652670` in evidence repo remains in progress at last poll, exporting request executors/builders and fallback versions of `cpu/vav/qx9/v771/p4c0`. Do not launch overlapping exports. Next: poll #29, download/verify artifact, trace concrete HTTP paths/method/body/response from `qao/m9v/we1/jw/dv90/h6/av`; then update gap matrix and compare to Valdi bundle evidence.

No DSH provider source/runtime/device/account/settings changes. No ChatGPT login, Free entitlement check, live generation, streaming or quota test.


## 2026-12-16T21:46Z — pinned upstream DSH source baseline located and inspected

The complete recursive Git tree for upstream `ccch1mneyyy/dsh-go` at pinned commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` was retrieved successfully (11,424 entries, not truncated). This resolves the earlier path-discovery gap: those paths are not in qwen's patch/evidence repo, but do exist in the upstream baseline.

Read-only source inspection confirmed:
- `app/lib/secrets/secure_storage.dart`: Android/default path uses `flutter_secure_storage`; OHOS has its own HUKS channel. Explicit recover requires confirmation.
- `app/lib/state/provider_keys.dart`: custom-provider API keys are held in a separate vault under provider_key_<id> and healed into the engine credential store only for local engine routes.
- `app/lib/state/provider_backend.dart` and `packages/dsh_client/lib/src/providers_api.dart`: DSH already has an ordinary-chat custom provider seam (route config, model specs, credential refs, discover models), but this is an API-key/OpenAI-compatible route, not a ChatGPT consumer grant/session adapter.
- `app/assets/engine/auth/index.mjs` exposes appAuth list/usage/begin/poll/answer/cancel/signOut; `bridge.mjs` registers current OpenAI provider as `openai-codex`. That is not a consumer ChatGPT Free adapter. The current built-in subscription flow stores pi-ai grants via the engine credentials service; refresh remains pi-ai-owned.
- `app/android/app/src/main/AndroidManifest.xml` reviewed as part of the Android integration seam; no source changes made.

The qwen branch HEAD at checkpoint verification is `9850a4520f463c253b78b035667c2a673459cb1d`. Compared with prior project HEAD `790d21c43ad29bc321f84610247a403b5d9267e1`, changes are documentation only: ACTIVE-TASK, new append-only continuation ledger, gap matrix, APK audit log, provider progress. Combined status has no statuses and no push workflow runs for this docs-only HEAD. The qwen branch ref was read back and matched the commit. No source, build, device, account or settings changes.

Run #29 `49911778723` / job `153826652670` remained in progress at last poll, exporting native request builders/executors. Next action is to poll that run, validate the artifact and map request URL/body/response. No live ChatGPT Free authentication, quota test or generation has been performed.

## 2026-12-16T21:48Z — upstream SIWC entitlement/transport seam rechecked; Run #29 still active

Read-only upstream source inspection at pinned `ccch1mneyyy/dsh-go` commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
- `app/assets/engine/auth/siwc/oauth.mjs`: SIWC's plan gate is purely scope-based: `chatgpt.tokens.use.direct` plus `resource.invoke`. `status()` reports `planEnabled` from those scopes; it does not identify Free vs paid plan. Refresh is serialized and rotates refresh tokens; refresh response scope loss can invalidate the LLM route.
- The SIWC authorization code exchange posts to `https://auth.openai.com/api/accounts/oauth/token`; it binds PKCE verifier, callback URI, client ID and code, validates the ID token against OpenAI JWKS, and stores the grant only after identity validation. This is static code behavior, not evidence that a live authorization code exchange currently succeeds.
- `app/assets/engine/auth/siwc/provider.mjs`: the ordinary DSH adapter uses `https://api.openai.com/v1/models` for model discovery and `POST https://api.openai.com/v1/responses` for streamed inference, with Bearer access token, attribution headers, JSON body, `store:false`, and SSE decoding. It checks SIWC plan permission before listing models. This is a separate SIWC route, not the APK-native ChatGPT Android conversation endpoint currently under audit.
- `app/assets/engine/auth/bridge.mjs`: `appAuth/usage` explicitly returns `status:'unsupported'` for SIWC. Its `wham/usage` query applies to the distinct `openai-codex` grant and cannot be used as SIWC/ChatGPT Free quota evidence.
- `app/assets/engine/auth/index.mjs` wires the SIWC provider into the LLM owner and exposes the `appAuth` Remote methods. `packages/dsh_client/lib/src/providers_api.dart` confirms custom provider routes are hand-declared API-key/OpenAI-compatible endpoint profiles, not a consumer ChatGPT session adapter.
- No source files were changed. This inspection does not switch the active integration route away from the owner-approved APK-native research path and does not establish Free entitlement, live generation, streaming, or quota attribution.

Run #29 status rechecked:
- Evidence repo `webmany1985-a11y/telefon-kanal`; run `49911778723`; job `153826652670`.
- At 21:48Z job remained `in_progress`; setup, checkout, original APK verification, Java 17 and pinned JADX 1.5.7 setup were completed successfully. Export step “Export request executors and direct conversation request builders” remained in progress; redaction and artifact upload were pending.
- Artifact listing returned an empty list while the job was active.
- Fetching job logs returned HTTP 404 / Azure `BlobNotFound` at 2026-12-16T21:47:32Z. As with earlier active-run log retrieval, this is a log transport/availability failure, not a workflow conclusion. Do not retry log retrieval as if it were a source-export failure; poll the job and retrieve logs/artifact after completion.

Current next step: continue polling Run #29 without launching an overlapping export. On completion, inspect job step conclusions, download the artifact, verify GitHub digest/ZIP integrity/base APK identity/source hashes/redaction and independent secret scan, then map the concrete HTTP request builders and reconcile the APK-native endpoint contract with DSH's ordinary-chat adapter seam. Free eligibility and live quota remain open.

## 2026-12-17T04:05Z — Run #29 completed; verified HTTP pipeline artifact; request-builder follow-up queued

Run #29 final state and evidence:
- Evidence repo `webmany1985-a11y/telefon-kanal`; workflow run `49911778723`; job `153826652670`; conclusion SUCCESS. Steps 1–8 and cleanup completed successfully.
- Artifact ID `17051459677`, name `chatgpt-conversation-http-pipeline-6c953063f122e93ccb67f26756fd89fc09f296e1`, size 97,054 bytes, GitHub digest `sha256:797f9dff7fb76a3ee259c5a1fdbaf94e171456f13a837d512542ae033aa7f258`.
- Downloaded ZIP SHA-256 independently equals GitHub digest. ZIP integrity test passed. Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Artifact contains 40 files, including 18 Java source outputs. Source index has 18 entries; all paths exist and all 18 indexed hashes match the downloaded post-redaction source files. Independent local scans found 0 JWT-like, 0 Bearer-token-like, and 0 OpenAI-key-like matches. Workflow redaction self-test PASS (6/6); 40 text files passed through redaction.
- JADX 1.5.7 auto mode succeeded cleanly for `p5k1` and `dv90`; auto mode exited 3 for multiple other classes but emitted Java files. Fallback mode exited 0 for `cpu`, `vav`, `qx9`, `v771`, and `p4c0`. Treat fallback as register-style pseudocode, not fully reconstructed source.

Confirmed static APK HTTP transport facts from `vav` and `qx9` exports:
- `vav.j(cke1)` allows the native HTTPS filter only for host `android.chat.openai.com`, port 443, and first path segment `/backend-api` or `/backend-anon`. This is a host/path allow-filter, not a complete endpoint list and not authorization to use anonymous routes.
- `vav.a(...)` adds `oai-session-id` and `x-oai-convo-session-id` when a session ID is present, and `x-oai-turn-trace-id` when a trace ID is present.
- `vav.b(...)` builds a Ktor request with method initialized to `zic0.c` (the enum mapping still needs exact symbolic verification), applies request-header interceptors, conditionally adds `Priority`, conditionally adds `x-openai-web-sse-compression`, and conditionally adds `debug=true`; it then creates `plc0` and dispatches a generic coroutine request. The exact endpoint and body are delegated into request lambdas, not yet identified.
- `qx9.c(ikc0)` identifies eligible response streaming by checking a GET/POST method enum, presence of `X-OpenAI-Target-Path`, a non-special request attribute, and an `Accept` value containing the SSE media type. It is a streaming/request eligibility predicate, not the route itself.
- `qx9` telemetry extracts `request_path`, `request_method`, queue/request durations, transport and response status. Error telemetry distinguishes Authorization absent, DPoP, Bearer, or other; it does not disclose token values. This supports that both DPoP and Bearer schemes exist in the native networking stack, but does not map a specific ChatGPT Free grant.
- `cpu` request orchestration methods dispatch through wrapper/lambda classes including `pp`, `iz`, `dv`, `rv`, `hz6`, `s9v`, `nor`, `cav`, `ov`, `uv`, `de`, `vdb`, `we1`, `jw`, `dv90`, `h6`, and `av`. The first Run #29 export did not include enough of these classes to reconstruct route constants or JSON request bodies. Conversation CRUD path mapping remains unresolved.
- These are static APK code facts only. No live session, Free entitlement, generation, quota, cancellation parity, or endpoint compatibility test was performed.

Run #30 / follow-up request-builder export:
- Created read-only workflow `.github/workflows/chatgpt-apk-conversation-request-builders-audit.yml` in evidence repo `webmany1985-a11y/telefon-kanal`; commit `94c9852dae05baea0b2b9ec87500a6d75dca42a8`.
- Workflow run `49973061368` was observed queued after push. It targets the concrete request lambdas and transport wrappers referenced by `cpu`/`vav` (`u9v`, `v9v`, `lnb`, `plc0`, `c20`, `vdb`, `y9v`, `we1`, `jw`, `dv90`, `h6`, `av`, `pp`, `iz`, `dv`, `rv`, `hz6`, `s9v`, `nor`, `cav`, `ov`, `uv`, `de`, `pz8`, `ze1`, `dav`, `dw`, `tc00`, `nav`, `ee`, `qde1`, `hde1`, `i33`, `abb`, `lz8`, `p4`, `hr0`, `uw`, `tde1`, `iut`, `kut`, `rut`, `qjc0`, `kp`, `zgu`) with fallback when auto decompilation fails.
- This workflow changes only the separate private evidence mailbox, not DSH source. Continue polling run `49973061368`; do not launch a duplicate export.

Correction to preceding entry: Run #29 was still active at the earlier 21:48Z checkpoint, but subsequently completed successfully at 21:57Z and the artifact has now been independently verified as above. The earlier status was accurate at its timestamp, not the final state.

Next: poll Run #30, download and verify its artifact identically, then trace endpoint URL/path, HTTP method, request JSON serialization, SSE framing, response/error mapping and cancellation from concrete builder classes. Update the gap matrix and active-task docs only after those findings are grounded. No DSH source/runtime changes have been made.

## 2026-12-17T04:08Z — active-task and gap-matrix append verified; Run #30 export progressing

- Appended Run #29 verified transport facts to `DSH-CHATGPT-ACTIVE-TASK.md` (commit `9237203cc665ee09a7b65a942bb07b27e9b607a3`) and `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md` (commit `35cba64f408093bfb6b300f0c7b0d42ec56d1267`). Both updates were append-only; no earlier content was replaced.
- Compared qwen branch from prior HEAD `fa9fdbcebba25336b19afe3000fdcbb62afcd56a` to `35cba64f408093bfb6b300f0c7b0d42ec56d1267`: exactly three documentation files changed, additions only (ACTIVE-TASK +12; ledger +26; gap matrix +14); no source/runtime files changed. Combined commit status returned no statuses, so no CI result is available for this docs-only HEAD.
- Branch ref and ledger file were read back; branch HEAD equals `35cba64f408093bfb6b300f0c7b0d42ec56d1267`.
- Run #30 `49973061368`, job `154035794522`: setup, checkout, base APK reconstruction/identity verification, Java 17 and pinned JADX 1.5.7 completed successfully. Export step is still `in_progress`; redaction and artifact upload pending. No duplicate workflow started.
- Run #29 artifact local independent scan details: all 18 source-index hashes match downloaded source bytes; 40/40 files present; zero JWT-like/Bearer-token-like/OpenAI-key-like pattern hits. The source index was generated before redaction; all hashes still match because redaction made no content changes in these exported sources.

Next: poll Run #30 until the export/redaction/upload steps complete. If successful, verify artifact digest, ZIP, APK identity, source-index hashes, redaction and local secret scan; then trace concrete request URLs/methods/DTOs/SSE and cancellation. If Run #30 fails, inspect the precise failed step/logs and target only missing classes in a non-overlapping follow-up.


## 2026-12-17T04:10Z — Run #30 still exporting; CPU dispatch map expanded from verified Run #29 source

Run #30 poll:
- Evidence repo `webmany1985-a11y/telefon-kanal`; run `49973061368`; job `154035794522`; run head `94c9852dae05baea0b2b9ec87500a6d75dca42a8`.
- Job remains `in_progress`. Steps 1–5 (setup, checkout, original APK reconstruction/hash+ZIP verification, Java 17, pinned JADX 1.5.7) are `success`; step 6 “Export request lambdas, endpoint builders and transport wrappers” remains `in_progress`; redaction and upload are pending. Artifact list is empty while active.
- Job-log retrieval returned HTTP 404 with Azure `BlobNotFound` at `2026-12-17T04:10:31.3127207Z`. This is a log retrieval/availability error; it does not establish a workflow failure. No duplicate run was launched.

Additional static dispatch mapping from the already verified Run #29 artifact `17051459677`:
- Re-opened `defpackage/cpu.java` auto-decompilation (the exported CPU class is readable in auto mode). Its public coroutine methods dispatch into the following concrete wrapper/lambda classes; these are method-to-class mappings only, not endpoint claims:
  - `cpu.a`: `pp(uw)` or feature-flag alternative `iz(hr0)`.
  - `cpu.b`: `dv(l6)`.
  - `cpu.c`: `m9v(qao)`, with `abb` request data.
  - `cpu.d`: `rv(lz8)`; successful result is decoded through `kut`/ `rut`.
  - `cpu.e`: `uv(de)` or `iz(i33/tde1)`.
  - `cpu.f`: `ov(p4)`.
  - `cpu.g`: `s9v(hz6)`.
  - `cpu.i`: `cav(nor/iut)`.
  - `cpu.k`/`cpu.l`: `y9v(vdb)` path.
  - `cpu.m`: `jw(we1)`.
  - `cpu.n`: `av(h6/dv90)`.
  - `cpu.o`: `ze1(pz8)`.
  - `cpu.p`: `dw(dav)`.
  - `cpu.q`: `dv(hz6/tc00)`.
  - `cpu.r`: `uv(nav)`.
  - `cpu.s`: `iz(ee/hde1)`.
  - `cpu.t`: `ze1(i33/qde1)` or `iz(c20/qde1)`, selected by a feature flag.
- The mappings are grounded in the Run #29 artifact's `defpackage_cpu/auto/sources/defpackage/cpu.java`; exact URL/path constants, HTTP verbs, serialized bodies and response DTO semantics remain pending Run #30 class exports. Do not infer CRUD semantics from obfuscated method letters alone.
- No DSH source/runtime/device/account/settings changes; no live ChatGPT authentication, Free entitlement, generation, streaming or quota test.

Next: continue polling Run #30. When it completes, verify the artifact before using these lambda classes to claim endpoint contracts; if it fails, inspect the precise failing step and export only missing classes.


## 2026-12-17T04:14Z — pinned upstream credential seam rechecked; Run #30 still active

Read-only source review at pinned upstream `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`:
- `app/lib/secrets/secure_storage.dart`: `AppSecureStorage` wraps `flutter_secure_storage` on non-OHOS platforms; OHOS uses the `dsh/secrets` MethodChannel/HUKS path. The abstraction exposes read/write/delete/readAll and guarded OHOS recovery.
- `app/lib/state/provider_keys.dart`: `SecureProviderKeyVault` reads/writes only keys with prefix `provider_key_`; it is a separate local cache used to heal missing custom-provider API keys back into the local engine. It does not by itself establish secure storage for generic OAuth grants.
- `app/lib/state/provider_backend.dart`: custom-provider key writes are forwarded to Host credential RPCs via `client.setProviderKey`; remote-host keys are deliberately not copied into phone-local vault.
- `packages/dsh_client/lib/src/providers_api.dart`: profiles are constrained to OpenAI Completions, OpenAI Responses and Anthropic Messages; keys are credential references, not profile values. This confirms that the custom-provider profile is not the consumer ChatGPT session adapter seam.
- This is a source re-read, not a source modification. It reinforces the existing design requirement: a ChatGPT refresh token must use a provider-specific secure credential backend with explicit lifecycle/ownership; do not simply put it into custom provider API-key profile storage or assume the Host's YAML grant store is encrypted.

Run #30 poll:
- `49973061368` / job `154035794522` remains `in_progress`; steps 1–5 succeeded, export step 6 remains active, redaction/upload pending. Artifact list still empty. Run metadata updated_at remains `2026-12-17T04:07:12Z`, so no evidence of a recent runner update; this could be long-running decompilation or stalled runner, not yet a confirmed failure.
- Workflow source was reviewed: it exports 45 class targets sequentially with JADX auto mode and fallback only on nonzero exit; timeout is 90 minutes. Do not start overlapping duplicate while status is active. If the run reaches failure/timeout, use its exact logs and then split only the unexported targets into smaller batches.
- No DSH source/runtime/device/account/settings changes; no live ChatGPT auth or generation.


## 2026-12-17T04:24Z — canonical route and DSH adapter boundary revalidated

- Re-read the owner-approved ChatGPT integration decision `docs/DSH-CHATGPT-INTEGRATION-DECISION-2026-12-16.md`, active task `DSH-CHATGPT-ACTIVE-TASK.md`, and product decision `docs/DSH-UNIFIED-MULTI-MODEL-DECISION-2026-12-16.md` at branch `dsh-go-russian-integration`. The active route is official Android APK architecture research followed by a separate ChatGPT consumer adapter in ordinary DSH chat. SIWC/DCR/browser OAuth, Anonymous, Codex and API-key billing are explicitly inactive as ChatGPT solutions. The product remains one DSH-owned conversation with independent provider adapters and provenance.
- Read pinned upstream `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` `app/assets/engine/auth/siwc/provider.mjs` as a reference for the existing Host adapter contract only. It demonstrates the `LlmAdapter` seam and methods `providerInfo`, `listModels`, `resolveModel`, `prepareCall`, and `stream`, plus generic DSH event mapping and AbortSignal-based cancellation. This is historical SIWC code and was not activated or treated as a consumer ChatGPT route; do not copy its API endpoint/body or auth flow into the new adapter.
- Reconfirmed pinned upstream secure-storage seam from the prior review: `AppSecureStorage` is available for app-owned secure data, while the custom `provider_key_` vault is specifically for custom API keys. A separate provider-specific credential lifecycle/backend is required; no credential storage implementation was added.
- Run #30 `49973061368` / job `154035794522`, evidence repo `webmany1985-a11y/telefon-kanal`, head `94c9852dae05baea0b2b9ec87500a6d75dca42a8`: observed at `2026-12-17T04:24:13Z`, still `in_progress`; step 6 export active, redaction/upload pending, artifact list empty. Run metadata `updated_at` remains frozen at `04:07:12Z`. Job log retrieval continues to fail with Azure `BlobNotFound`; this does not establish a workflow failure. No duplicate run was launched.
- This was read-only research. No DSH source/runtime/device/account/settings changes. No live ChatGPT authentication, Free entitlement, generation, streaming or quota test.

Next: continue waiting for Run #30 to finish or reach its 90-minute timeout. On completion, verify the artifact and inspect concrete request builders; on failure, use exact terminal status and export only missing classes in smaller batches. Keep the active task on the official Android → DSH consumer adapter route.


## 2026-12-17T04:25Z — DSH adapter and secure-storage test harness reviewed

Pinned upstream `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` read-only review:
- `app/lib/secrets/secure_storage.dart` confirms `AppSecureStorage` delegates non-OHOS platforms to the injected/default `FlutterSecureStorage`; OHOS uses the `dsh/secrets` MethodChannel. It exposes read/write/delete/readAll and explicit, confirmed OHOS recovery. This abstraction is a candidate building block for a ChatGPT-specific credential vault; no claim is made here about the exact Android keystore implementation details.
- `app/test/secrets/secure_storage_test.dart` verifies Android/default and injected FlutterSecureStorage behavior with test mocks, OHOS channel behavior, error propagation, and separation of the existing `provider_key_` namespace. These are unit-level storage contract tests, not hardware-backed Android device validation.
- `app/tool/engine_auth/siwc-provider.test.mjs` (622 lines) provides a useful *test-harness pattern only*: mock `llm.registerAdapter`, fake credential/account state and fetch, SSE fixtures, and assertions for model catalog, normalized stream events, usage, malformed/unfinished responses, error mapping, cancellation, account replacement and no-network behavior when already aborted. It is the inactive SIWC provider test suite and must not be copied as an active SIWC implementation or used as evidence that ChatGPT consumer protocol works.
- Together with the already verified `LlmAdapter` seam, this gives a concrete test structure for a future separate ChatGPT consumer adapter once the official APK request builders and legitimate authentication/entitlement requirements are fully mapped. Adapter implementation remains gated on closing/classifying the APK protocol gaps.

Run #30 `49973061368` remained active at `2026-12-17T04:24:39Z`; export step 6 in progress, redaction/upload pending, no artifact. No DSH source/runtime/device/account/settings changes and no live ChatGPT account test.

Next: continue monitoring Run #30. When its artifact exists, validate it independently and inspect route/body/response DTOs. Only then complete the consumer adapter design and add mock protocol/credential lifecycle tests.


## 2026-12-17T04:27Z — Run #30 workflow static execution review

Read workflow `webmany1985-a11y/telefon-kanal/.github/workflows/chatgpt-apk-conversation-request-builders-audit.yml` at commit `94c9852dae05baea0b2b9ec87500a6d75dca42a8` (blob `bcd04ceadf621207ef94fca966d6727ca912cce1`), 129 lines:
- Step 6 loops sequentially over 45 JADX `--single-class` targets. Each class gets auto mode; fallback runs only when auto exits nonzero. There is no per-class timeout or heartbeat/artifact checkpoint. The job-level timeout is 90 minutes. Therefore a single slow/hung JADX invocation is a plausible explanation for the frozen job `updated_at`, but remains a hypothesis until logs/terminal state identify the class.
- The target list includes `defpackage.kp` and bare `zgu`, while earlier planning flagged possible `kpz0`/package qualification mismatch. This is a target-resolution hypothesis, not a confirmed missing class; inspect per-class logs/summary or artifact before changing targets.
- Redaction and artifact upload are separate steps gated by the redaction output and marked `if: always()`; they cannot provide intermediate export evidence while step 6 remains active.
- No workflow/source changes made. Do not start a parallel export while this run is active. If it times out, next run should be split into small deterministic batches with a timeout per class and an appendable per-target status file, preserving verified output and avoiding repeated classes.
- Poll at `2026-12-17T04:26:39Z`: run `49973061368`/job `154035794522` still in progress; step 6 active, steps 7–8 pending, no artifact. Job-log retrieval returned Azure `BlobNotFound` again. The run started `04:06:59Z`; no conclusion yet.

No DSH app source/runtime/device/account/settings changes. This entry records workflow inspection and hypotheses only.


## 2026-12-17T04:28Z — 2026-12-11 user screenshots re-examined: SIWC Free gate evidence

Inspected the three user-supplied Android Chrome screenshots dated 2026-12-11 (21:16–21:17 local):
- Screenshot at 21:16 shows the ChatGPT → DSH Go consent screen. The displayed account plan is ChatGPT Free; the requested permission is described as allowing DSH Go to use the ChatGPT plan limits. The page explicitly states that the required permission is unavailable and that the flow cannot continue with this workspace and plan; the Continue button is disabled and the page offers Change plan.
- Screenshot at 21:17 shows the ChatGPT Free web UI signed in and usable, so the failure is not evidence that the account itself cannot use ChatGPT Free in the browser.
- The following pricing screenshot displays a Free consumer plan and its listed text-chat capability. This is a dated screenshot of the account-facing pricing page, not a live current pricing check.
- Evidence interpretation: on this user's Free account, the attempted SIWC consent/permission path is denied even though ordinary ChatGPT Free web usage is available. This narrows the SIWC blocker to plan/workspace permission eligibility for that route, not a generic account-login failure. It does NOT prove that every Free account is ineligible, nor that all consumer ChatGPT routes are unavailable. The exact server-side entitlement/scope cause still needs safe response evidence or an authoritative route contract; do not infer it from the UI wording alone.
- This is consistent with the previously inspected SIWC source gate requiring scopes `chatgpt.tokens.use.direct` and `resource.invoke`; the screenshot is an actual account UI observation, while the source inspection is static evidence. Neither establishes the official Android native conversation endpoint contract.
- No account settings, plan, browser, phone or network settings were changed. No live token or credential data was collected.

Run #30 `49973061368`/job `154035794522` was still active at `2026-12-17T04:27:30Z`: export step 6 in progress; redaction/upload pending; no artifact. No job conclusion or logs available yet.


## 2026-12-17T08:25+03:00 — Run #30 completed; request-builder artifact independently validated

Run:
- Evidence repo `webmany1985-a11y/telefon-kanal`, workflow run `49973061368`, job `154035794522`, workflow commit `94c9852dae05baea0b2b9ec87500a6d75dca42a8`.
- Run and job conclusion SUCCESS; all export, redaction and upload steps completed.
- Artifact ID `17082508007`, name `chatgpt-conversation-request-builders-94c9852dae05baea0b2b9ec87500a6d75dca42a8`, size 440,987 bytes, GitHub digest SHA-256 `630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875`.
- Downloaded ZIP SHA-256 independently matches GitHub digest; `unzip -t` passed. Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Artifact contains 160 files and 78 Java outputs for 45 requested targets. 12 targets completed in JADX auto mode (exit 0); 33 auto invocations exited 3 but each fallback invocation exited 0 and emitted a source file. Treat fallback output as register-style pseudocode, not fully reconstructed source. `kp` and bare `zgu` both resolved and exported in auto mode.
- Source index has 78 entries. After accounting for the artifact's root-directory stripping of `audit/request-builders/`, all 78 paths exist and all 78 SHA-256 values match.
- Redaction self-test PASS 6/6; workflow redacted 160 text files. Independent local scan: zero Bearer-token-like hits and zero OpenAI-key-like hits. A broad three-segment/JWT regex gave 15 false positives from Java fully-qualified class names and JADX stack traces; manual inspection showed no JWT-like credential values. Do not describe that naive regex as a clean zero-hit scan.
- Exact useful endpoint evidence from auto-mode source:
  * `defpackage.u9v` constructs a `conversations` request with nested `messages`, `after` or `before`, and `num_turns`; optionally adds `Chatgpt-Project-ID` and `Chatgpt-Conv-Owner-ID`; method enum assigned `zic0.b`. This is a concrete conversation-history/list request builder, but the enum's HTTP verb still awaits mapping from `zic0`.
  * `defpackage.vdb` includes a `search/browse_turn_products` request with `conversation_id`, `message_id`, `offset`, optional `category`, `generate_filters`, and serialized `filters`; distinct product browsing feature, not chat generation.
  * `defpackage.nor` includes a `conversations` request with serialized `iut` payload, an optional boolean helper, 30s request timeout and method enum `zic0.b`. Request helper `br6.g(23,...)` still needs inspection to recover exact path and method mapping.
  * `defpackage.c20` includes a conversation rename request builder using path segment `conversation`, serializer `qde1`, method enum `zic0.e`; also separate `tbo/start_dot_thread` and `explore/interactions` builders. These are not message-generation evidence.
  * `defpackage.dav` builds `conversation` and `tbo` routes with serialized payloads; `defpackage.nav` builds conversation, tbo, and `/files/{file_id}/simple` routes. Their exact feature/verb semantics need helper mapping.
  * `defpackage.p4` uses literal `/v1/threads` and explicitly sets `X-OpenAI-Product-Sku: codex`; this is the separate Codex API path and must be excluded from the ChatGPT consumer adapter route.
  * `defpackage.hr0` logs failed Explore interactions to telemetry and records `/backend-api/explore/interactions`; this is telemetry/error reporting, not itself proof of a chat request.
- These source findings do not yet identify the ordinary ChatGPT message-send/generation endpoint, its complete body, response DTO mapping, SSE framing, entitlement/quota behavior, or remote cancellation.
- A follow-up bounded helper audit workflow was created in evidence repo main: `.github/workflows/chatgpt-apk-request-helper-audit.yml`, commit `423958b04c8f573818bd60e8e01ff66a25c86256`. It exports the HTTP method enum and URL/request-builder helpers, with a 240s timeout per JADX invocation and redaction. Its run is `49983579774`, status in_progress at initial poll. No overlap with Run #30 (which is complete).
- No DSH app source/runtime/device/account/settings changes. This is static APK evidence only; no live ChatGPT auth, Free entitlement or generation test.


## 2026-12-17T08:27+03:00 — Helper audit attempt #31 failed on workflow validation; corrected #32

- Added read-only helper audit workflow `.github/workflows/chatgpt-apk-request-helper-audit.yml` at evidence repo commit `423958b04c8f573818bd60e8e01ff66a25c86256`.
- Run #31 `49983579774`, job `154070223522`, FAILED at step 3 (APK assembly/validation), before JADX ran. Logs establish exact cause: the generated grep expression was over-escaped (`\\.dex` in the workflow source became a regex matching a literal backslash before any character), so the expected 11 dex entries were not counted. The APK concatenation itself succeeded; expected and actual base APK SHA-256 matched and ZIP integrity passed. This was an audit workflow bug, not an APK or DSH application failure.
- The unconditional redaction/upload steps still ran and created an effectively empty 352-byte artifact; it contains no usable decompilation evidence and must not be treated as a successful audit.
- Corrected workflow source in commit `6eec4f00465b659bf3c3605bb68a677d1b51ef12`; readback confirms grep expression is now `\.dex` and printf uses single escaped newline sequences. Added per-class 240-second timeout in the export step.
- New push-triggered Run #32 `49983682021` started on corrected HEAD `6eec4f00465b659bf3c3605bb68a677d1b51ef12`; at `2026-12-17T05:26:43Z`, job `154070559241` was in progress during checkout, with no artifact yet.
- Do not rerun the unchanged failed workflow. Corrected source has already been pushed; monitor Run #32.

No DSH app source/runtime/device/account/settings changes. This records the failed attempt and correction without deleting history.


## 2026-12-17T08:32+03:00 — Project checkpoint and gap matrix synchronized

- Appended current active checkpoint to DSH-CHATGPT-ACTIVE-TASK.md; commit `f4f8da5aab3c8cf19b29540fb7303c81a90d36be`, blob `0386e3526c00644af037b93314a62fa00516b6f8`.
- Appended Run #30 evidence and outstanding gaps to docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md; commit `c1da98dd18fe3192a0b8a58173c4e815f181ec70`, blob `9fb21685474421539df373150e5fb6e8696e5a88`.
- Verified branch ref at `c1da98dd18fe3192a0b8a58173c4e815f181ec70`; active task and gap matrix readbacks contain their new sections. The two commits are append-only docs changes; no source files changed.
- No push-triggered workflow runs were returned for the docs-only qwen commit; this is not CI validation of DSH source or app.
- A stricter local scan over the 160 redacted Run #30 text files found zero JWT header/payload/signature patterns, zero 20+-character three-segment token patterns, zero Bearer credential values, and zero OpenAI API-key-like strings. The earlier broad JWT regex's 15 hits were false positives in class names and JADX stack traces.
- Run #32 `49983682021` still active at `2026-12-17T05:28:51Z`, job `154070559241`, export step 6 in progress; no artifact yet. Its earlier step 3 APK verification passed on corrected workflow HEAD.


## 2026-12-17 — Run #32 completed; endpoint interpretation corrected

### Run #32 execution and artifact validation
- Evidence repository: `webmany1985-a11y/telefon-kanal`; workflow source commit `6eec4f00465b659bf3c3605bb68a677d1b51ef12`; workflow run `49983682021`; job `154070559241`; conclusion SUCCESS.
- Artifact ID `17083868508`, artifact name `chatgpt-request-helpers-6eec4f00465b659bf3c3605bb68a677d1b51ef12`; GitHub digest and local archive SHA-256 `5cbf4349cf121ac9d1f623cb67efe73b95ef1790c54e7e9532bd3fc95230fcc0` match.
- Local `unzip -t` passed. Artifact's `base-verification.txt` reports expected and actual original APK SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- `source-index.txt` contains 29 entries. After removing the known `audit/request-helpers/` prefix stripped by artifact upload, all 29 source files exist and all 29 SHA-256 values match.
- Redaction self-test was part of successful workflow. Independent scan of redacted text: zero Bearer credential-value hits; zero OpenAI-key-like hits. Broad three-segment/JWT pattern returned 10 false positives; manual review showed dotted Java type names and method signatures, not credential tokens. Do not claim that broad regex had zero hits.

### Static findings and correction
- `zic0` enum mapping confirmed: `b=GET`, `c=POST`, `d=PUT`, `e=PATCH`, `f=DELETE`; also HEAD, OPTIONS, TRACE and QUERY constants.
- Reinterpret Run #30 with this mapping: `u9v` conversation history/list builder uses GET; `nor` serialized conversations request uses GET; `c20` conversation rename builder uses PATCH. They are not POST message-generation evidence. Withdraw any earlier tentative inference that the `conversation` route from `c20` is a POST/generation candidate.
- `m9v` is a generic coroutine request executor accepting a request callback and transport `qx9`; `qao` is a synthetic multi-branch coroutine class. Their mapping through `cpu.c` does not identify a message DTO, endpoint or generation body.
- `rjc0` is a mutable Ktor request-builder/configuration object defaulting to GET. `vjc0` applies URL/configuration attributes. `br6.g` constructs/configures `rjc0` via `vjc0`; these are generic helpers.
- `wrr` contains auth/network option keys: NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity, BodyIntegrityCheck and related settings. This confirms available native framework controls, not a particular ChatGPT consumer auth grant or route behavior.
- Main consumer message-send/generation endpoint, complete request DTO/body, response DTO/SSE event mapping, entitlement/quota and remote cancellation remain unknown.

### Follow-up audit Run #3
- Added only four requested classes (`abb`, `m0u`, `ezg`, `nrt0`) to the read-only workflow target list. Evidence repo commit `f66fff4631240e02309ccf67f6af747ba124504f`; workflow run `49986438681`; job `154079515867`.
- Verified commit diff changes only the target list in `.github/workflows/chatgpt-apk-request-helper-audit.yml`; file was read back from GitHub and all four targets are present.
- Latest poll: job in_progress, export step active, artifact not yet published. Do not overlap another export; poll this run.

### qwen documentation synchronization
- Appended Run #32 evidence/correction to `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md`; commit `cb57bac8a934d75d08e0fa5b42aeb1e2dd058365`, new blob `821ebc78b334f66a6fc99fc2141dbc04fbd47eb5`.
- No DSH application source/runtime, device, account or settings changes; no live ChatGPT auth or generation.


## 2026-12-17 — Run #3 in progress; message-operation call-chain lead

- Rechecked qwen branch before documentation update: `dsh-go-russian-integration` HEAD `2cc8c687974f99fee0c850b297914a1a9478aff5`; no intervening branch movement was present.
- Reviewed the already validated Run #32 fallback output for `defpackage.cpu`. In method `c(oms, String, String, boolean)`, the code constructs `abb(String, String, boolean)`, wraps it in `qao` (constructor mode 2), and dispatches through generic executor `m9v`. On success it unwraps `dbb`, calls `dbb.a()` to obtain `zgu`, maps data through `uym1.l(...).j(...)`, creates `dos` with the original arguments, a converted metadata map, and the boolean, then returns a `mod1` wrapper.
- This is a concrete call-chain lead for a message/conversation operation, but its semantic purpose is NOT yet established. Run #32's `cpu` output is JADX fallback register-style pseudocode; do not infer an endpoint, HTTP verb, full body, or generation semantics from it.
- Run #3 specifically exports `abb`, `m0u`, `ezg`, and `nrt0` to resolve this lead and payload/serializer relationships. Evidence repo commit `f66fff4631240e02309ccf67f6af747ba124504f`; run `49986438681`; job `154079515867`. Latest poll: step 6 export still in progress; steps 1–5 succeeded; no artifact published.
- A fresh attempt to retrieve the live job log returned HTTP 404 `BlobNotFound` from GitHub/Azure log storage. This is a log retrieval failure only; it does not establish workflow failure or a stalled export.
- No DSH source/runtime, device, account, region, timezone, VPN, network, or settings changes. No live ChatGPT authentication or generation.


## 2026-12-17 — Run #3 validated; native POST /conversation candidate confirmed

### Run #3 execution and artifact integrity
- Evidence repo `webmany1985-a11y/telefon-kanal`; workflow commit `f66fff4631240e02309ccf67f6af747ba124504f`; run `49986438681`; job `154079515867`; conclusion SUCCESS.
- Artifact ID `17085104754`, size 120,539 bytes; GitHub digest and local ZIP SHA-256 both `e6a7c8998ab2be9d440123abbeabf7db5fb2a2240bb8953db343c7b60f5d95b7`. Local `unzip -t` passed.
- Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- Source index has 35 entries; after removing artifact upload's known `audit/request-helpers/` prefix, all 35 files exist and all 35 SHA-256 hashes match.
- Workflow log confirms redaction self-test PASS (6 cases) and 74 text files redacted. Independent scan of the 74 text/log/source files found no Bearer credential-value, OpenAI API-key-like, or JWT header/payload/signature pattern hits.
- JADX auto mode succeeded cleanly for `abb` and `m0u`; auto mode exited 3 for `ezg` and `nrt0`, but fallback emitted source. Interpret fallback output cautiously.

### Confirmed request-builder chain
- Run #3 `qao.invokeSuspend` branch 2 creates a new `rjc0`, assigns `rjc0.b = zic0.c` (Run #32 mapped `zic0.c=POST`), invokes `vjc0.b(rjc0, "conversation", new m0u((byte)2), 7)`, then assigns the `abb` object as request body and resolves serializer for `abb.class` through `wuz0.a/wuz0.e`; `nrt0.w` attaches serializer metadata and `plc0` wraps the built request.
- This confirms a native POST request on relative route segment `conversation` with serialized `abb` body. Combined with Run #29 native host/path filter (`android.chat.openai.com:443`, `/backend-api` or `/backend-anon`), this is strong evidence for the ordinary `/backend-api/conversation` route; exact fully resolved URL/base-prefix assembly still requires direct confirmation. Do not equate it yet with the full consumer generation/streaming contract.
- `abb` is a concrete Kotlin-serializable data class with two required strings (`a`, `b`) and an optional/default-false boolean (`c`). Its generated serializer is `yab.a`. Field names/semantic meanings are not yet established; do not guess them.
- `cpu.c(oms, String, String, boolean)` constructs `abb(str3,str4,z)`, calls the network executor through `m9v(qao(...))`, and on success unwraps `dbb.a()` to `zgu`, maps a conversation-like object, then constructs `dos(str3,str4,linkedHashMap,z2)`. This links the POST to a conversation operation and successful response processing, but complete response DTO and stream semantics remain open.
- In the request builder, optional `str2` is attached via `wrr.j`; Run #32 mapped `wrr.j` to the request attribute named `ConversationRequestId`. It is an attribute, not evidence that the string is a literal HTTP header.
- `m0u((byte)2)` invokes `py61.g(wwd1,new String[]{"new_branch"},false)`; exact URL query-builder semantics still need inspection. Do not report the query parameter as fully resolved until `py61` is exported.
- `ezg` and `nrt0` exports are mostly generic synthetic helper methods and do not add independent endpoint semantics.

### Run #4 follow-up
- Updated only the target list in evidence workflow `.github/workflows/chatgpt-apk-request-helper-audit.yml` to export `yab`, `py61`, `dbb`, `zgu`, `dos`, `mou`, `f7p0`, `e7p0`, and `z6p0`.
- Workflow commit `8fc8e2f81df7d72df742bbd3cb2a8f4e9d474ebd`; readback confirms all nine targets. Run #4 `49996361698` was queued at latest poll; await completion, then validate artifact before interpreting serializers/response wrappers.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. The endpoint/body discovery is static APK evidence only.


## 2026-12-17 — Additional candidate: cpu.g → s9v → hz6 may be the generation path

- Further inspection of Run #3 `cpu.java` shows a separate method `cpu.g(oms, String, String, String, boolean)`. It calls `p5k1.l(new s9v(new hz6(z, vav, str3, str2, ...), p5k1, p5k1.q(), ...), continuation)`; on success it takes the returned `zgu` and maps it through `uym1.k(zgu, str, str2, new jdc1(timestamp))`.
- This differs from `cpu.c`, which uses `m9v(qao(abb))` and the confirmed POST `conversation` builder. The separate `s9v/hz6` path may be the actual message-send/streaming operation; this is a hypothesis pending direct inspection of `hz6` and `s9v`, not a confirmed endpoint.
- Cross-check of `qao` branch 2: JADX auto output and fallback register-style output agree on method POST, relative route segment `conversation`, `abb` body, serializer lookup, optional `ConversationRequestId` request attribute and `plc0` wrapper. The auto invocation exited 3, so fallback corroboration is retained as additional evidence; neither output alone resolves the route's business semantics.
- Do not implement the consumer adapter based only on POST `conversation`. Run #4 currently exports payload/response helpers. After it finishes, the next narrow export should include at least `hz6`, `s9v`, plus `uym1` and any direct response/stream helper classes discovered in Run #4.


## 2026-12-17 — Corrected cpu.g interpretation; found a separate vav.e stream orchestration seam

- Reused the already validated Run #30 artifact `17082508007` (local SHA-256 `630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875`; ZIP integrity passed) and inspected exported `hz6` and `s9v` sources. This avoids repeating an unchanged APK export.
- Correction to the immediately preceding hypothesis: `cpu.g → s9v → hz6` is NOT the message-send path. `hz6` constructor byte 4 is used by `cpu.g`; its corresponding branch constructs a request with `zic0.b=GET`, relative route segment `conversation`, 45-second timeout, optional `Chatgpt-Project-ID` header and mixed-auth request attribute. It returns a `plc0` GET request. The successful response is decoded to `zgu` and mapped into a conversation object. Treat this as conversation fetch/read.
- `s9v` is a generic `qx9` request executor wrapper: it invokes a supplied request builder, dispatches through `plc0`, and handles either streaming or buffered execution according to its boolean flag. Its presence does not make the GET route a generation request.
- Separate lead in `vav.e(...)`: this orchestration method creates a `kvu` operation object, enters `b0x0Var.e.d(...)`, then works with `pdd0` and `lic` stream/lifecycle objects. It contains explicit cancellation propagation and event/lifecycle cleanup. It may be part of the ordinary chat turn pipeline, but no endpoint or body can be assigned yet; the callback/request builder and these supporting classes need targeted inspection.
- Do not use the prior ledger statement that `cpu.g/s9v/hz6` may be message-send as current guidance; this appended correction supersedes it.
- Run #4 remains active at last poll; its export step is still running and no artifact is available. A log-fetch attempt returned HTTP 404 `BlobNotFound` from GitHub/Azure storage; this is a log retrieval problem, not a workflow failure.


## 2026-12-17 — Run #5 queued for vav turn/stream callsite investigation

- While Run #4 remains active, queued the next read-only audit behind it using the workflow's existing concurrency group (`cancel-in-progress: false`); no overlap/cancellation of Run #4 is intended.
- Evidence workflow commit `7831cf127ec3206543a07fc07a92fd8c2ef03a5c`; run #5 `49997726662`, queued at latest poll.
- Added 22 targets referenced by the `vav.e`/ `vav.b`/ `vav.c` orchestration path: `b0x0`, `kvu`, `pdd0`, `lic`, `z9v`, `mav`, `q9v`, `gcr`, `z7f`, `lnb`, `j5u`, `gxg0`, `fwu`, `xzb`, `pzg`, `uav`, `txu`, `swo0`, `yea1`, `oks`, `qfu`, `lav`.
- Readback of workflow source confirms all 22 targets. Run #4 `49996361698` remains in_progress at export step 6 with no artifact; its initial APK/JADX setup steps succeeded.
- Purpose: identify the callback that configures the POST request in `vav.b`, the `vav.e` turn lifecycle, and the actual message-send/stream endpoint/body. These are leads, not confirmed endpoint semantics.


## 2026-12-17 — Revalidation of Run #30 helper artifact during current investigation

- Re-downloaded prior Run #30 artifact `17082508007` to reuse its already-exported `hz6`/`s9v` evidence instead of repeating APK decompilation.
- Local ZIP SHA-256 `630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875`; ZIP integrity passed.
- Rechecked `source-index.txt`: 78 entries, all 78 paths exist after accounting for the artifact's stripped `audit/request-builders/` prefix, all 78 SHA-256 hashes match.
- Independent scan across 160 extracted text/source/log files found zero Bearer credential-value patterns, zero OpenAI API-key-like patterns, and zero JWT header/payload/signature patterns.
- No source changes were made to DSH; this was read-only evidence reuse.

## 2026-12-17 — Run #4 serializer and conversation-branch operation confirmed

- Run #4 49996361698, job 154111879955, completed SUCCESS. Artifact 17090791417, GitHub digest and local ZIP SHA-256 both 5226894156246fadd013bf503eb0b659f3af1d2a10b7412e2e1ffe8326a4f94b; ZIP integrity passed.
- Original APK expected and actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. Artifact has 94 files; source index has 45 entries and all 45 paths/hashes match after accounting for the stripped audit/request-helpers/ prefix.
- Redaction/validation workflow step succeeded. Independent strict scan across 94 text/source/log files found zero JWT header/payload/signature patterns, zero Bearer credential-value patterns and zero OpenAI API-key-like patterns.
- Run #4 auto JADX succeeded for yab, dbb, zgu, dos, mou, f7p0, e7p0, z6p0; py61 auto exited 3 but emitted source and fallback exited 0. Treat fallback output as register-style pseudocode where applicable.
- yab serializer conclusively names the three abb properties: required conversationId, required messageId, and optional/default-false isContextTruncationContinuation.
- qao branch 2 sets POST, starts with relative route segment conversation, and attaches serialized abb. The m0u(2) callback adds new_branch through py61.g. Inspection of py61.g → f → e shows it appends encoded URI path segments to the URL path list (not query parameters); therefore the operation is POST on the relative path conversation/new_branch (native base-prefix assembly still not independently reconstructed here).
- This resolves the prior ambiguity: the POST conversation/new_branch body identifies an operation to create a new branch at a specified conversation/message, with a context-truncation-continuation flag. It is not the ordinary user-message generation request. Withdraw any earlier suggestion that this POST was a possible generation endpoint.
- dbb is a response wrapper around zgu; zgu is a 23-property response/data model, but its generated serializer field-name class ugu was not exported in this run. f7p0/e7p0/z6p0 form a generic success/error result wrapper, not generation semantics. dos is a four-field model created in the post-success mapping path; field names were not resolved here.
- py61 is a generic URI builder/path-segment utility. It is not a request DTO. Do not call new_branch a query parameter.
- Run #5 49997726662, job 154122980220, is now in_progress at export step 6; initial APK assembly and pinned JADX setup passed. No artifact yet. It exports the 22 vav turn/stream dependencies; poll and validate before interpreting.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT authentication/generation. All findings above are static APK evidence.
## 2026-12-17 — Additional vav POST/response-channel transport evidence

- Read the Run #4 auto-decompiled vav.java output and reused the already validated Run #30 c20.java export (Run #30 artifact 17082508007; ZIP SHA-256 630a5ffc36a640a25b9ad197b322549475d485ee1f854e057bb3b361fe18b875; prior source-index and ZIP checks passed).
- vav.b is a generic POST request executor: it sets zic0.c=POST, applies the caller-supplied Function1 to the mutable rjc0 request builder, runs request interceptors, applies optional Priority and x-openai-web-sse-compression headers, configures request timeout from txu, optionally adds debug=true, then dispatches via plc0(...).b(...). The Function1 supplies the request-specific URL/body; vav.b itself does not identify either.
- vav.b wraps the response callback as c20(..., mode 12). Run #30 c20 mode 12 obtains the response body as a channel (bodyAsChannel) and passes it to the caller-supplied Function5 along with response metadata and measured RTT/TTFB values. This confirms a streaming-capable response-body path, but not SSE event framing, parser semantics, or a chat-generation endpoint.
- vav.e is a turn/lifecycle coroutine: it creates kvu, emits it through b0x0.e.d, invokes a caller Function1 that yields lic, creates pdd0 and calls pdd0.B(lic,...), then performs lifecycle cleanup; cancellation is caught and propagated through the surrounding orchestration. This is evidence of a turn/stream lifecycle, not yet a route/body mapping.
- Run #5 49997726662 is still in progress at export step 6; its targets are intended to resolve the request-specific Function1 and the pdd0/lic/b0x0/kvu relationships. Keep route/body semantics unassigned until that artifact is validated.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation.
## 2026-12-17 — Deeper Run #4 vav call-flow inspection; Run #5 log retrieval issue

- Re-opened the locally mounted, previously validated Run #4 artifact at /tmp/dsh-run4 and inspected vav.java directly. This did not repeat decompilation or alter any artifact.
- vav.e signature accepts b0x0, several string/boolean parameters, a caller-supplied Function1, j5u, txu and gxg0. It emits a kvu lifecycle event through b0x0.e.d, invokes the supplied Function1, casts its result to lic, and calls pdd0.B(lic, b0x0, ...). It then closes/releases lic. This establishes that the actual request/stream implementation is injected by the caller callback; vav.e alone cannot reveal route/body.
- vav.b separately accepts caller Function1 to configure rjc0 and caller Function5 to consume the response. It constructs POST, applies the request callback, sets SSE compression conditionally, applies timeout and dispatches through plc0; callback is the route/body boundary.
- vav.f is a distinct retry/resume helper: emits kvu, selects xsu using a string identifier and mode, then handles completion/errors. vav.k/l/m are recovery/retry/error handling paths. Do not treat these as primary message-send route evidence.
- Run #5 remains in_progress at export step 6 with no artifact. Job-log retrieval was attempted once for job 154122980220 and returned exact HTTP 404 BlobNotFound from the GitHub/Azure log blob. This is a log-storage retrieval failure only; it does not mean the workflow failed. Avoid repeating this unchanged log-fetch path. Job status polling remains available.
- No source/runtime, device/account/settings changes, and no live ChatGPT auth or generation.

### 2026-12-17 — Added DEX call-site xref audit

- Created a separate read-only workflow in evidence repo `webmany1985-a11y/telefon-kanal`: `.github/workflows/chatgpt-apk-dex-callsite-audit.yml`. It assembles the pinned official APK, verifies SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`, checks all 11 DEX files, installs pinned Androguard 4.1.3, and resolves DEX cross-references/callers for `Ldefpackage/vav;->e` and `->b`, including caller instruction listings. This is static APK analysis only; no runtime or device changes.
- Initial workflow commit `ede7560fae18a275baaa5523d51dfc5f9f74e5da`, run `50006268597`, job `154144423390`; at last poll it was in progress at checkout. The first workflow revision had over-escaped newline delimiters in its report formatting.
- Corrected the report newline escaping in commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`; readback verified the corrected Python output line. Corrected workflow run `50006290243` was pending at last poll. Prefer its artifact for formatted output; first run remains separate evidence and must be interpreted cautiously.
- Existing Run #5 JADX export `49997726662` / job `154122980220` remained in progress at step 6 with no artifact. Neither audit has yet established a message-generation route/body.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Next: poll both audits, validate artifact hashes/source or DEX coverage/redaction, inspect exact callers, then append evidence and corrections to the three qwen documents.


### 2026-12-17 — Run #5 callback/lifecycle export validated

- Run #5 workflow `49997726662`, job `154122980220`, completed SUCCESS. Artifact `17094400454`, GitHub digest SHA-256 `dcd9b0d5b8593e431969899a55ac59953aa780fc8085921925f25535c8843f09`; independently downloaded ZIP SHA-256 matches, `unzip -t` passed. Base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Artifact has 160 files; source index has 78 entries, all 78 paths exist after accounting for stripped `audit/request-helpers/` prefix and all 78 source hashes match. Redaction self-test completed in workflow; independent strict scan across 160 text/log/source files: zero JWT header/payload/signature patterns, zero Bearer credential-value patterns, zero OpenAI-key-like patterns.
- Auto JADX source for `vav` confirms `vav.e(..., Function1 function1, ...)` creates a `kvu` lifecycle event, invokes the supplied callback (`function2.invoke(z9vVar2)`), casts the returned value to `lic`, hands it to `pdd0.B(lic,...)`, and releases it via `lic.b(null)` on completion/error paths. Thus the request/stream implementation remains injected through the callback; `vav.e` itself does not reveal route/body.
- `lic` is a stream/lifecycle interface with `b(Throwable)`, `c()`, `f()`, suspend `g(int,...)`, and `h()`. `pdd0.B` delegates it to `u9g0.e(lic, listener, continuation)`; this is lifecycle orchestration, not a network route.
- `kvu` is lifecycle metadata with fields boolean, two strings, optional `b821`, optional `j5u`; `j5u` holds three optional doubles. No endpoint/body semantics established from these DTOs.
- Additional call-flow: `vav.h(..., Function5)` returns coroutine backed by `mav`; `mav` invokes `vav.c(..., lav, mav)`. `vav.c` orchestrates `ta21.r0` with `gcr/z7f/q9v/lav/mav`. `lav` creates `kav` and calls the injected Function5 with `b0x0`, `txu`, `gxg0`, `kav`, and continuation. This is a separate callback chain associated with the `vav.c` path; do not conflate it with `vav.e`'s Function1 callback or assert the Function5's concrete implementation before caller/xref evidence.
- DEX call-site workflow initial run `50006268597` completed SUCCESS, but its 611-byte report exposed a target lookup defect: Androguard's `analysis.get_internal_methods()` scan reported zero overloads for `Ldefpackage/vav;->e` and `->b`, despite JADX source confirming those methods exist. This is a tooling/lookup failure, not evidence that the methods/callers are absent. Do not treat the initial report as a successful xref result.
- Corrected workflow run `50006290243` (commit `7875dd18b96e6ab5dc2418a7d007692076f4d37a`) passed APK verification and pinned Androguard installation; DEX analysis step was still in progress at last poll, no artifact yet. It remains to be validated; if it repeats the zero-target result or stalls, switch to direct DEX method/instruction scanning rather than the same internal-method lookup.
- No DSH source/runtime changes, device/account/settings changes, or live ChatGPT auth/generation. Main message-send route/body, response DTO/SSE framing, entitlement/quota and remote cancellation remain unconfirmed.


### 2026-12-17 — DEX scanner iteration defect and corrected rerun

- Direct DEX scan workflow commit `1cb0b0d964dfa609c00408bcb06cc3a266df322b`, run `50015652608`, job `154176029034` failed at step 6 after APK SHA-256 and ZIP checks passed and Androguard 4.1.3 installed. Exact Python error from job log: `ValueError: too many values to unpack (expected 2)` at `for dex_name, dex_bytes in dex_pairs`; `APK.get_all_dex()` returns DEX byte arrays, not name/bytes pairs. This is a scanner implementation defect, not APK evidence failure. Redaction self-test still passed (6/6); uploaded artifact contains only base verification and DEX list, no call-site evidence. Artifact `17098130921`, digest `8cc6004e975abd21d60fc7441bfbd9acf1e6a63e24043d5dd4f0027dc344a52b`; downloaded ZIP SHA-256 matched and ZIP integrity passed.
- Corrected iteration to `enumerate(dex_pairs)` and derive canonical DEX names (`classes.dex`, `classes2.dex`, …) in workflow commit `37a47180fcac7687fbd6e69ee3edd27ccda40d9f`. Corrected run `50015781654` was in progress at checkout at last poll; no result/artifact yet.
- Expanded JADX target list in commit `aadcfd332c3a169618e43254a4319dd6bcb89f5e` to include `kav`, `jav`, `oav`, `v9v`, `u9v` (in addition to existing helper/coroutine targets); run `50015718094` in progress at export step 6, no artifact yet. These classes are leads from vav.c/vav.g and adjacent coroutine chains, not confirmed vav.e callers.
- Corrected Androguard xref run `50006290243` still in progress at DEX analysis step 6 at last poll. Initial xref run `50006268597` did finish but reported zero target overloads despite JADX definitions; its result is a lookup defect and must not be interpreted as no callers.


### 2026-12-17 — Direct DEX scanner generator correction

- Corrected direct scanner run `50015781654`, job `154176600183`, failed at scan step 6 after APK verification and Androguard install passed. Exact Python exception from job log: `TypeError: object of type 'generator' has no len()` at `len(dex_pairs)`; in Androguard 4.1.3, `APK.get_all_dex()` yields a generator. This followed the prior unpacking defect; it is a second scanner implementation issue, not APK corruption or DEX parse failure. The artifact `17096993661` (digest `43477106e54f5cd84b3716c95350509ab0179d439a4d7324f713d6707488b513`) contains only the base verification and DEX list, no call-site evidence; ZIP digest validation still pending because the report was not used for conclusions.
- Fixed by materializing the generator with `dex_pairs = list(apk.get_all_dex())` in commit `76a12f3aebb49d4678db1f4b3145760f1250c6fe`; rerun `50016289467` queued at last poll. Direct scanner remains read-only and will not alter the APK.
- Expanded JADX run `50015718094` remains in progress at export step 6; job log retrieval for job `154176248656` returned exact HTTP 404 `BlobNotFound`. Status/artifact polling remains available; no export result yet.
- Corrected xref workflow run `50006290243` remains in progress at step 6 in the last status response. Do not treat either earlier xref run's zero-target report as absence of callers.


### 2026-12-17 — Direct DEX scan result is inconclusive; descriptor debug rerun

- Direct DEX scanner run `50016289467`, job `154178138432`, completed SUCCESS after the generator fix. Artifact `17098066894`, GitHub digest SHA-256 `a1af2ac6b1aaa7c0c72d7eed96b4594298bb8f0663356ae6f6b311f40d31705f`; downloaded ZIP SHA-256 matched and `unzip -t` passed. APK base hash matched and all 11 DEX files were enumerated. However, the report showed no `TARGET_DEF` rows and zero callsites for both `Ldefpackage/vav;->e` and `->b`. Because JADX source proves the methods exist, this is an unresolved Androguard direct-DEX descriptor/instruction lookup issue, not proof of no callers. Do not rely on the zero-callsite result.
- Added debug output for per-DEX class counts/sample descriptors, any class name containing `vav`, and instruction output/operands mentioning `vav` in workflow commit `8572e251b6eb6c80139b2c92a88bdab557cc70c6`. Debug run `50016812407` was in progress at the raw DEX scan step 6 at last poll; no artifact yet.
- Expanded JADX target run `50015718094` still in progress at export step 6; no artifact. Corrected Androguard xref run `50006290243` still in progress at analysis step 6; no artifact. These slow jobs remain under polling; the direct debug scan is the next quickest evidence path.


### 2026-12-17 — Corrected DEX descriptor and verified vav call sites

- Re-established qwen branch HEAD before documentation update: `0ae376771e70e4f639b6def4a4a924e58f09b0c6`. Evidence repository `webmany1985-a11y/telefon-kanal` is separate; no DSH source/runtime, device, account, app, network, region, time, VPN or settings changes were made.
- Debug DEX run `50016812407`, job `154179916884`, SUCCESS; artifact `17098970753`, SHA-256 `1709bd6265b8c2e00012212ed04a25861104cd98ed79dc02dee697c10b0e9f9b`. Its report enumerated all 11 DEX and established that the obfuscated class descriptor is `Lvav;`, not `Ldefpackage/vav;`. The previous zero-target report was caused by the incorrect descriptor; it was not evidence that the methods had no callers.
- Corrected the read-only workflow `.github/workflows/chatgpt-apk-dex-direct-callsite-audit.yml` to search `Lvav;->e(` and `Lvav;->b(`. Evidence-repository commit `99264f686fa652e38b5fc6a7403a37c72c9ee40b`; readback verified the exact target strings.
- Corrected DEX scan run `50017908434`, job `154183609278`, completed SUCCESS. Artifact `17098557218`, SHA-256 `efd3c8af39509843f6805f22d9b312acb4f7e5859cecad830a8a3e33f6dcdcb6`; downloaded ZIP SHA-256 matched; `unzip -t` passed. APK base SHA-256 expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX were scanned.
- Confirmed direct call sites: `Lvav;->e(` has 2 matches — `kav.invokeSuspend` in `classes8.dex` at code offset 186, and `z9v.invokeSuspend` at offset 46 (the coroutine continuation/resume path). The actionable caller is `kav.invokeSuspend`. `Lvav;->b(` has 3 matches — `fav.invokeSuspend` at offset 136, `jav.invokeSuspend` at offset 800, and `qav.invokeSuspend` at offset 434, all in `classes8.dex`.
- Source review of `vav.e` confirms it emits turn lifecycle metadata, invokes an injected `Function1` to obtain a `lic` stream/lifecycle object, passes it to `pdd0.B`, and performs cancellation/error cleanup. It does not itself establish the HTTP endpoint or request body. The next step is to inspect `kav` and identify the concrete callback supplied to `vav.e`.
- Existing JADX export run `50015718094`, job `154176248656`, was still in progress at export step 6 at the time of this entry; its target list includes `kav` and `jav` plus previously missing helper classes. No artifact yet. Inspect and validate it before queuing any further class export; then target only the callback/request classes revealed by `kav`.
- The older Analysis/xref run `50006290243` still uses the incorrect `Ldefpackage/vav;` descriptor and is not authoritative. Do not rely on its zero-target output. No live consumer login, generation, streaming, cancellation, Free entitlement or quota attribution has been tested.


### 2026-12-17T09:15:20Z — DSH documentation synchronization verified

- After the DEX call-site evidence was reviewed, appended the same 12-line, additions-only checkpoint to the four controlling records: `DSH-CHATGPT-ACTIVE-TASK.md`, `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md`, this append-only ledger, and `docs/session-log/2026-12-16-chatgpt-official-apk-audit.md`.
- Branch compare `0ae376771e70e4f639b6def4a4a924e58f09b0c6...c49dc1439ea87fe803a6003a3873d417ad85b88e`: ahead=4, behind=0. Exactly those four documentation files changed; each has 12 additions and 0 deletions. No DSH source/build/runtime files changed.
- Sequential documentation commits: ledger `43b0e3edab0859242646c96695027eb33d2903f8`; gap matrix `1d702bdc1a703124fff0579cd647269e8dc3c7cd`; active task `e7c0f0e256481314f1cfea1ee03c7b8e12f39f84`; APK audit log `c49dc1439ea87fe803a6003a3873d417ad85b88e`.
- All four files were read back from the working branch and the new entry was present. Current qwen branch HEAD after this sync: `c49dc1439ea87fe803a6003a3873d417ad85b88e`. No CI run was triggered for these documentation-only commits; no DSH source validation is claimed.


### 2026-12-17T09:15:49Z — Ledger HEAD correction

- The preceding synchronization entry correctly records the four documentation commits through `c49dc1439ea87fe803a6003a3873d417ad85b88e`, but its “current HEAD after this sync” was superseded by this additional append-only ledger commit. The final qwen branch HEAD is now `0a27cb449c63bcc39a0368570c865d65dbc8594e`.
- Re-compare from `0ae376771e70e4f639b6def4a4a924e58f09b0c6`: ahead=5, behind=0. Changed paths remain exactly the four documentation files; no source/build/runtime paths changed. The ledger has 20 additions because it contains both the 12-line DEX evidence entry and this synchronization/correction history. No CI or source validation is claimed.


### 2026-12-17 — Focused kav decompilation launched; broad export still stalled

- Rechecked actual qwen branch HEAD before this append: `1990fdb0e2487d3089c1fb9eba7be0e1bcf02efb`. This supersedes older ledger entries that name `0a27cb449c63bcc39a0368570c865d65dbc8594e`; that older value was an intermediate HEAD, not the current branch tip.
- Evidence repo `webmany1985-a11y/telefon-kanal`: broad JADX export run `50015718094`, job `154176248656`, is still `in_progress` at export step 6; artifacts list is empty. Job log retrieval returns Azure `BlobNotFound` HTTP 404, so no class output can be recovered from that route. It has not been declared failed.
- To avoid waiting on the oversized 57-class export, narrowed the same read-only workflow to only `defpackage.kav` and assigned a separate concurrency group so it can run independently. Evidence-repo commit `549c2660aaebc517aec7311b636b287ed3b3d9ae`; readback verified target list and concurrency group. Focused run `50020147199`, job `154191242344`, passed APK assembly/hash, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 setup; class export step 6 is `in_progress`; no artifact yet. Its live job-log endpoint also returns Azure `BlobNotFound` HTTP 404. Poll status/artifacts; do not treat as decompilation success until a validated artifact exists.
- Static evidence still identifies `kav.invokeSuspend` as a direct caller of `Lvav;->e(` in `classes8.dex`; this only prioritizes the class. The exact callback, route, body, response/stream mapping and server cancellation remain unconfirmed until `kav` source and linked classes are inspected.
- No DSH source/build/runtime files, device, app, account, settings, network, region, time or VPN were changed. No live ChatGPT auth or generation was attempted. This checkpoint records analysis/CI orchestration only; no DSH CI validation is claimed.


### 2026-12-17 — Focused kav source validated; next trace is vav.h caller

- Focused read-only JADX run `50020147199`, job `154191242344`, completed SUCCESS. Artifact `17100215992`, GitHub digest and downloaded ZIP SHA-256 both `b52c55cd30d4016810e4bfd6fe89d3d2d668fa37710b2bce4f277f82b686b690`; `unzip -t` passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. One class exported: `defpackage.kav`; auto JADX exit 3 with one Java output (type-inference warnings), fallback exit 0. Both source outputs exist and match their `source-index.txt` hashes: auto `9170706fbec6a9dcf2dc05233db73b2d880d99cd99539fe0a6f24a9390bc12cd`; fallback `232a55ed5e63750e0b2ad1eac0bf55f593dab89901059b18c2d4619da094d836`. Strict independent scan of the ZIP contents found no JWT-like token, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- Confirmed in `kav.invokeSuspend`: it invokes `vav.e(b0x0, String, String, boolean, Function1, String, j5u, String, String, txu, gxg0, continuation)`. The `Function1` is injected into `kav` through its `Function5.G` call; `kav` does not itself construct an HTTP URL or JSON body. Auto and fallback outputs both show the same `vav.e` call; DEX xref from the earlier validated all-11-DEX scan independently identifies `kav.invokeSuspend` as a direct caller.
- Previously validated `lav.java` shows `lav` constructs `kav` and passes it as the fourth argument to an outer injected `Function5`. `vav.h(..., Function5)` wraps that function in `mav`; `mav` then invokes `vav.c(..., lav, ...)`. This establishes the next trace target: find direct DEX callers of `Lvav;->h(` (and `->c(`) to identify the outer callback implementation that supplies the request/stream Function1. Do not equate this orchestration with a confirmed generation route.
- Started expanded raw DEX scan workflow after adding `Lvav;->h(` and `Lvav;->c(` to the existing `e/b` targets. Evidence-repo commit `cc2d984428cc846c1d04587705b587c07b3918e7`; readback verified all four descriptors. Run `50020675213`, job `154193045778`, passed APK assembly/hash, 11-DEX inventory and Python setup; pinned Androguard install is `in_progress`, scan not yet run, no artifact yet.
- Broad export `50015718094` remains `in_progress` at JADX export step 6 with no artifact; job log endpoint returns HTTP 404 `BlobNotFound`. It is superseded for the immediate next step by the validated focused `kav` export plus targeted DEX xref. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes or live ChatGPT auth/generation.


### 2026-12-17 — ZIP-order DEX scan corrects DEX filename attribution; vav.h callers confirmed

- Replaced the raw DEX scanner's `APK.get_all_dex()` enumeration-derived filenames with direct `zipfile.ZipFile` reads of actual `classes*.dex` entry names; pinned Androguard 4.1.3 now parses the exact named entry bytes. The earlier direct scan's class/callsite identities and offsets were right, but its `classes8.dex` labels were incorrect because enumeration order was not ZIP entry order. Do not retain those old DEX filenames.
- Corrected ZIP-order scan run `50021222940`, job `154194924177`, SUCCESS. Artifact `17100481926`, GitHub digest and downloaded ZIP SHA-256 both `c8a6ef5fd63d285ef81ce453715315382d4128697bedc7c36e4f4666f7949659`; `unzip -t` passed. APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX entries were parsed.
- Correct DEX locations/callers: `Lvav;->e(` — `kav.invokeSuspend` and `z9v.invokeSuspend`, both `classes6.dex`; `Lvav;->b(` — `fav.invokeSuspend`, `jav.invokeSuspend`, `qav.invokeSuspend`, all `classes6.dex`; `Lvav;->h(` — `b3t.invokeSuspend` and `l9c.invoke`, both `classes6.dex`; `Lvav;->c(` — `mav.invokeSuspend`, `classes6.dex`. This reconciles the DEX xref with JADX's `kav.java` header (`classes6.dex`). The authoritative caller offsets are in artifact `17100481926`.
- Focused JADX export for `defpackage.b3t` and `defpackage.l9c` is run `50021322922`, job `154195260914`; APK/JADX setup passed, class export step 6 remains `in_progress`, no artifact yet. Its purpose is to identify which outer Function5 callback invokes `kav` and supplies the inner Function1 request/stream factory.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send route/body and response/SSE semantics remain unconfirmed.


### 2026-12-17 — vav.h outer callers decompiled; request callback classes queued

- Focused JADX run `50021322922`, job `154195260914`, completed SUCCESS. Artifact `17101175394`, GitHub digest and downloaded ZIP SHA-256 both `aeaff031622580e2a4eab36798957e5d8716821fccf83b6c18e7dabbd7c1c08d`; `unzip -t` passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Two classes exported: `defpackage.b3t` and `defpackage.l9c`; auto JADX exit 3 with output and fallback exit 0 for each. All four source outputs match their source-index SHA-256 values (b3t auto `9f3f215aeb128b8fbe0dc471f689702eacd7985b5849a4764e26b0b290b0eb8d`, b3t fallback `c53b203ecd9e86f87344ac8992e08d844631af59fc0ffc58d870a58534821485`, l9c auto `743e35c1e2de86fc46e0db27fb2c504b8b098e04d2215ca5641472adf24a868c`, l9c fallback `b99443b8d27595960f7e9c50deb01b56623950dac3a341bb11aaca5dd4200f44`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `b3t.invokeSuspend` is a coroutine lambda owned by `u4t`; it reads a model slug from `hos.k` (defaults to `gpt-5`), then calls `vav.h(vav, model, null, null, null, new gav(vav, ...))`. It wraps the returned flow with `vdf/ab8/s2t/t2t`. This is a strong conversation-turn/streaming candidate, but the route/body still resides in the injected `gav` callback and is not yet proven.
- `l9c.invoke` is a synthetic multi-branch lambda; case 4 calls `vav.h` from a `j5n0` holder and supplies a `fav` callback. The other switch cases are unrelated UI/state work. Do not equate this second caller with ordinary chat generation until `fav` is inspected.
- Focused next export launched: `gav` and `fav`, evidence-repo commit `1638127975f2fab52344d009332ccebe1e683a24`, run `50021958625`, job `154197425965`; APK/JADX setup passed and class export step 6 is `in_progress`, no artifact yet. Goal: follow `gav/fav` into `kav.G`, identify the actual Function1 request/stream factory, then export only its concrete builder/DTO/parser dependencies.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Ordinary consumer message-send URL/body and response/SSE event contract remain unconfirmed.


### 2026-12-17 — fav resolves vav.b POST callback; txq is the request builder

- Focused JADX run `50021958625`, job `154197425965`, completed SUCCESS. Artifact `17099759400`, GitHub digest and downloaded ZIP SHA-256 both `1f268dd681375bc55c9cc0c012148b0ffcadba014101ab932f9777faa2635704`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both targets `gav` and `fav` exported; auto JADX exit 3 with source output, fallback exit 0. All four source-index hashes match (fav auto `7ea4fbafc058fa3829a34df8d250582a2f9abe24800fd1b85a29283c8c1ce669`, fav fallback `70cf930c5a4d9ac5ea5ef050fe825f43196c07afe602ae4095e5ccc38e259bfb`, gav auto `309ee135b93626b5b0d8846cb55db8bd4346578ba899bdc57f65121339fa3692`, gav fallback `fd9c95a056f624da333844f23bf4d9aee0874ffa5a55d930f6fcd59a0ce79044`). Strict independent scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `fav` is the Function5 callback supplied by the `l9c` caller of `vav.h`. Its `invokeSuspend` calls `vav.b(b0x0, txu, this.w, this.v-or-null, this.x, this.y, awg0, function5, new txq(vav, whu), continuation)`. In `vav.b`, the Function1 mutates the Ktor request builder and the Function5 consumes response channel/metadata. This confirms the concrete POST transport path and narrows the request URL/body builder to `txq` with `whu` configuration. It does not yet prove that this particular `fav` call is the ordinary user message-send route.
- `gav`, supplied by `b3t` from `u4t`, instead calls `vav.f(..., true)`; this is the retry/resume path, not the primary request. Keep it separate from `fav`/POST.
- Follow-up export for `txq` and `whu` is run `50022600424`, job `154199607863`; APK/JADX setup is pending/in progress at checkout, no artifact yet. Next inspect route/path assembly, query/body serialization, and callback dependencies; then identify response DTO/SSE parser. No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Direct POST callers separated: jav is resume; qav is primary-send candidate

- Focused JADX run `50023255942`, job `154201856510`, completed SUCCESS. Artifact `17100093991`, GitHub digest and downloaded ZIP SHA-256 both `2a6a7eab5d561b7c06731c75b6b3d09ca106ce8f0e25a6c849bc5080637d1350`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both classes `jav` and `qav` exported; auto JADX exit 3 with output, fallback exit 0. Source-index hashes verified for all four outputs (jav auto `089da833cb0709899c2edc58e1407fed9f52a722a66c3dc32a22b3e8eda082f4`, jav fallback `47d8cd3261243beb2da6e817877dd34002ac1e824b9ac8c30e967dc68e0c46aa`, qav auto `21b1d700cb512d0bd2e82a3695911b32301985466e34e0e5bba17c15b21ce768`, qav fallback `c778ab146d8b3bca3d8f0a23f7ec46ed0ee092adb16d95692acdd84a339d5cf7`). Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `jav.invokeSuspend` is another `vav.b` caller, but it constructs `whu` and passes `new txq(vav, whu)`; txq appends `f/conversation/resume` and a JSON body with `stream:true`. This is a confirmed resume/continuation request, not the initial user-message send. It is now separated from the primary-send search.
- `qav` is the remaining direct `vav.b` caller using a different Function1 request builder: `new hy(vav, fxuVarA, fxuVarA.j0, 19)`. It operates on an `fxu` payload/list and an optional `xl0` attachment/upload state before dispatching. This is the strongest current primary-send candidate, but endpoint and serialized body are not confirmed until `hy`/ `fxu` are inspected.
- Follow-up focused export `hy` and `fxu` launched at evidence-repo commit `64a1fb2f0a60763a5af2059d36c7230eb74f8463`, run `50023804599`; currently queued, no artifact yet. Next inspect route segments, payload serialization, upload dependencies and response consumer; then inspect any DTO/serializer/parser directly referenced by `hy`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav/hy identifies the primary conversation request path and body container

- Focused JADX run `50023804599`, job `154203722022`, completed SUCCESS. Artifact `17102555037`, GitHub digest and downloaded ZIP SHA-256 both `5c15d85392642741065b2d9acaf5db1f6b6fcf6c2f9716d13eb0388d01cdc083`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `fxu` auto JADX exit 0; `hy` auto exit 3 with output and fallback exit 0. Source-index hashes verified: fxu auto `0f3bc9b91b58b09d786f03c21bb763dec3320850a46c3b6debb5a29ff402f2d1`, hy auto `e8510bfeb6b5defde4a69216df6b7f94e24871aa588ca7023332917ae01b0223`, hy fallback `2ffb9d25053a318f7d3dc0a474b8074e21c79dbf1a7342bced08bed03cfbb748`. Strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `qav.invokeSuspend` is a direct caller of `vav.b` and supplies `new hy(vav, fxuVarA, fxuVarA.j0, 19)` as the Function1 request builder. `hy` case 19 adds path segments `f/conversation` and applies `wrr.a(..., "/f/conversation")`; it builds JSON from `fxu.Companion.serializer()`, adds `"stream": true`, and assigns it as the request body. This is the primary conversation-send candidate, distinct from the already identified `/f/conversation/resume` request.
- The builder has conditional branches for a submission-check hook (`fxu.k0`), attachment approval context (`fxu.d`), optional upload state (`xl0`), the `x-openai-beacon-google-auth: 2` header under a specific auth implementation, and query values derived from `fxu.a` and `fxu.r`. Exact host/base prefix, HTTP method enum value `zic0.c`, query-key names, and serialized `fxu` field names remain under verification; do not infer them from obfuscated member names.
- Focused serializer/method/helper export is run `50024619631`, job `154206512305`, targets `exu`, `dxu`, `zic0`, `ezg`, `py61`; export step 6 remains `in_progress`, no artifact yet. A previous 5-target run `50024407842` is also still in progress and has no artifact; the prioritized 3-target run is authoritative when complete.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Request contract is static APK evidence only; no consumer request has been replayed.


### 2026-12-17 — Conversation POST method and 61-field JSON schema verified

- Focused schema/HTTP run `50024619631`, job `154206512305`, completed SUCCESS. Artifact `17102301119`, GitHub digest and downloaded ZIP SHA-256 both `634fd12b16e25072ae45c7af7ec7a0942eb3382cf2b6c4d89fa5579dcfb34639`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `exu` serializer accessor auto exit 0; `dxu` auto exit 3 with output and fallback 0; `zic0` auto exit 3 with output and fallback 0. Source-index hashes verified for all five outputs; strict independent secret scan returned no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- HTTP method confirmed: `zic0.c` is exactly `POST`; `vav.b` assigns it to the request builder before invoking the supplied Function1. The main conversation route therefore uses POST.
- Path helper verified: `py61.g(wwd1, String[], false)` splits and appends the provided path segments to the URL builder. `hy` supplies `f` and `conversation`, plus `wrr.a(..., "/f/conversation")`. Query helper `ezg.z` inserts a query parameter into `jw7` using the supplied key constant; the concrete key is still being resolved from `wrr`.
- Serializer descriptor `dxu` declares exactly 61 JSON fields for `fxu`. Non-optional fields: `conversationId`, `action`, `messages`, `model`, `timezone`, `timezoneOffsetMin`. Optional fields: `parentMessageId`, `attachmentMimeTypes`, `modelSelection`, `historyAndTrainingDisabled`, `temporaryChatRequestsPersonalization`, `forceDisableFeatures`, `consumerLockdownModeDisabled`, `conversationOrigin`, `continueFromSharedConversationId`, `continueFromSharedPostId`, `forkFromSharedPost`, `continueFromSharedProjectConversationId`, `sharedProjectConversationOwnerId`, `conversationMode`, `suggestions`, `enableMessageFollowups`, `forceUseSse`, `forceUseSearch`, `clientReportedSearchSource`, `forceParagen`, `paragenUiTreatmentOverride`, `editParagenGenerationModeOverride`, `editParagenPromptTemplateOverride`, `variantPurpose`, `rewriteSourceMessageId`, `supportedEncodings`, `acceptedVoiceNoteAudioFormats`, `supportsBuffering`, `supportsWalletEnrollment`, `systemHints`, `mapSearchParams`, `isOnboardingConversation`, `isReasoningSkipped`, `noAuthAdPreferences`, `adsSignals`, `forceAdCreativeIds`, `adsDebug`, `skillsSettingsOverrides`, `branchingFromConversationId`, `branchingFromMessageId`, `isContextTruncationContinuation`, `thinkingEffort`, `serviceTier`, `cyberAccessProgram`, `suggestedAutomationType`, `chosenSuggestion`, `oneOffModelOverride`, `clientPrepareState`, `clientPrepareDispatch`, `clientPrepareSource`, `clientContextualInfo`, `localFunctionNames`, `tppWorkHandoffConversion`, `businessAgentContext`, `genuiStateSnapshots`.
- These 61 serializer fields align in declaration/constructor order with `fxu.a` through `fxu.i0`; `fxu.j0` (upload state) and `fxu.k0` (custom submission hook) are local-only and are not serialized. The request body is this serialized object plus `stream: true`. The message-list element type and action enum values are still being traced from `zs4`/`ixu`.
- Query/base/JSON-helper export run `50025573001`, job `154209760361`, targets `wrr`, `l7g0`, `h7g0`, `lnb`; export step 6 remains `in_progress`, no artifact yet. A separate raw DEX xref run `50025670897` adds the exact `qav` constructor callsite target and is scanning; it will identify the caller that constructs `fxu`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — Conversation query flags and request headers traced

- Query/base helper run `50025573001`, job `154209760361`, completed SUCCESS. Artifact `17101777397`, GitHub digest and downloaded ZIP SHA-256 both `641cbc6724d307ae6a300ddfbf29653a10564c46fb6ec7086ed62a59381005fa`; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. `wrr`, `l7g0`, `h7g0` auto exit 0; `lnb` auto exit 3 with output and fallback exit 0. Source-index hashes verified for all five source files; strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like or access/refresh-token assignment literal.
- `wrr.j` is the typed `ConversationRequestId` query/feature key object; `wrr.k` is `ProjectRequestId`. `ezg.z(value, jw7, key)` inserts a typed query parameter using that key object. Exact wire query-name mapping is pending `nv7/jw7` inspection. `wrr.a(jw7, route)` marks the request as `SensitiveFileRequestRoute` and disables HTTP logging; it is not the path appender. `py61.g` appends path segments to the URL builder. `wrr.r` allowlists `openai.com`, `chatgpt.com`, `chatgpt-staging.com`, `api.openai.org`, and `api.openai-staging.com`; this is host validation, not proof of the selected base host.
- `lnb` case 3 is the common request-header mutator used by `vav.b`. It sets `Cache-Control: no-cache`, `Connection: keep-alive`, optional `X-Sentinel-Payload`, optional `x-conduit-token`, then calls `vav.a` to set `oai-session-id`, `x-oai-convo-session-id`, and `x-oai-turn-trace-id`. It also adds `OAI-Echo-Logs` from the last ten internal echo-log entries. For the `qav` call, the four string arguments to `vav.b` map respectively to sentinel payload, conduit token, session ID, and turn-trace ID. Exact origin of these four values remains to be traced from the `qav` constructor caller.
- Main request contract is now: HTTP `POST`; URL path segments `f/conversation`; body is the 61-field serialized `fxu` DTO plus `stream: true`; query parameter is typed as ConversationRequestId; session/sentinel/conduit headers are injected by `lnb`; optional ProjectRequestId and auth/attachment-specific hooks exist. Exact base host/prefix and query wire name remain open.
- Message/action serializer export run `50026726563`, targets `xs4`, `ys4`, `hxu`, `gxu`, queued; raw DEX qav constructor-xref run `50026469148` is scanning. These will map message fields/action enum and trace the origin of `fxu` plus sentinel/session inputs.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — qav constructor caller traced to rav; exact-signature xref failure corrected

- Raw DEX run `50026469148`, job `154212926675`, completed SUCCESS. Artifact `17102503799`, GitHub digest and downloaded ZIP SHA-256 both `fa93e44ed9a05778db4538bbe5fa1242dc004b1d60b9ff11e3d49592de5f4479`; ZIP integrity passed and APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- First xref attempt used a fully qualified qav constructor descriptor and returned CALLSITE_COUNT=0. Diagnosis: Androguard's formatted method reference inserts spaces between descriptor tokens, so the exact contiguous string did not match. Changed target to prefix `Lqav;-><init>(`; corrected run `50026469148` returns 2 callsites, proving the class and constructor exist. One is the expected self-copy in `qav.G` at offset 58; the external constructor call is `rav.invokeSuspend` in `classes6.dex` at offset 1404. Do not treat the first zero as evidence of no callers.
- The next upstream owner of the serialized `fxu` payload and four transport strings is therefore `rav.invokeSuspend`. Focused JADX export for `rav` is run `50027135402`, job `154215171461`, currently at checkout/setup, no artifact yet. Inspect it to map the `fxu` construction, message/action values, sentinel payload, conduit token, session ID and turn-trace ID.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — rav launcher and serialized message schema verified; upstream caller scan underway

- JADX focused run `50027135402`, job `154215171461`, completed SUCCESS. Artifact `17103375321`; ZIP SHA-256 `97f5130b16d409986ccbf4b758a2b68b168c90c15075760d4a188a6824718d5b`, matching GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Source-index hashes for both `rav.java` exports independently verified: auto `9889a5cc1d23edc97c9696d499d4db29f45e88df5b5c2d12f11837face17706b`, fallback `588bcca92553393698e4b2b87979bc22f3e8da24bac8c76d23b0a5db3e0c0b77`. Auto JADX exit 3 with output; fallback exit 0. Strict independent scan of both source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rav.invokeSuspend` is the external caller constructing `qav` and `mav`. It receives an already-built `fxu` DTO, `vav` transport, and four String arguments plus `tyw`; it constructs `kpz0` from coroutine state and passes `fxu`, request state, `tyw`, `vav`, and the four strings to `qav`. The external DEX constructor xref is run `50026469148`, artifact `17102503799`, with exactly two qav-constructor hits: expected self-copy in `qav.G` and external construction in `rav.invokeSuspend` (classes6.dex, offset 1404). Initial fully-qualified-descriptor xref returned zero because Androguard output separates descriptor tokens; prefix matching fixed it.
- `rav` also derives three booleans from `fxu`: whether the request is a particular conversation mode with a first user message whose metadata flag is not true; whether a custom submission hook `fxu.k0` exists; and a mode/attachment condition based on `fxu.C`, `fxu.j0`, and `fxu.l == "tpp"`. These are passed to `mav` with the qav callback. Their product meaning is not inferred beyond the source logic.
- Message serializer `xs4` (auto export failed with partial source; fallback succeeded) confirms each `zs4` message serializes 10 fields: `id` (through `wwm0.a`), required `author` (`ct4`), optional `user` (`xt4`), optional `content` (`yr4`), optional `createTime` (`wgf0`), `status` (`ut4`), optional `endTurn` (Boolean), optional `channel` (String), optional `recipient` (String), and `metadata` (`rt4`). Exact nested field schemas and action enum values remain to be extracted.
- Request-context key class `wrr` confirms typed keys `ConversationRequestId` (value type `uet`), `ProjectRequestId` (value type `pux0`), and `SensitiveFileRequestRoute` (String); it also defines auth/integrity flags `NoAuth`, `DisableDPoP`, `RequestAccessToken`, `ManualUnauthorizedHandling`, `RetryExpiredAccessToken`, `MixedAuth`, `NoAccountId`, `NoIntegrityCheck`, `NoHttpLogging`, `FailOnPlayIntegrity`, and `BodyIntegrityCheck`. These are typed request-context attributes, not proven URL query-string parameter names. `wrr.r` allowlists the five OpenAI/ChatGPT production and staging domains already recorded above; this does not establish which host is selected for a given request.
- New raw DEX caller scan run `50029518986`, job `154223335640`, is still in progress at the invoke scan; it adds `Lrav;-><init>(` to the earlier vav/qav targets to identify the UI/orchestration method constructing `rav`. New JADX pipeline run `50029544417`, job `154223422148`, is still exporting `fxu`, `qav`, and `mav`; no artifact yet. Both workflows had passed checkout, original APK assembly/hash validation, and pinned tool setup before their active analysis steps.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. This remains static inspection of the original APK and its request pipeline.


### 2026-12-17 — qav/mav request preparation and fxu field mapping verified

- Focused JADX run `50029544417`, job `154223422148`, completed SUCCESS. Artifact `17103976700`; ZIP SHA-256 `dafb2f0319a02d0796ff63b8cfc5883f5704abaa79f9dcedfa4861d30eabc6d7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All five source-index hashes independently verified. Strict secret scan of source exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals. `fxu` auto exit 0; `qav` and `mav` auto exit 3 with source output and fallback exit 0.
- `qav` is the Function5 callback that prepares the final `fxu` payload and invokes `vav.b`. When `fxu.j0` upload state exists, it awaits upload/attachment handling via `xl0.c` for an already-known message or `xl0.a` for the first message; it then reduces the outgoing message list to the returned `zs4` message. It invokes the supplied callback, creates a copy of `fxu` with the selected message list, and calls `vav.b` with the original request context, `txu`, four String parameters, `awg0`, a Function5 callback, and `hy` case 19 as the final JSON body builder. Without upload state, it still invokes the callback and sends the original message list. This confirms attachment processing is upstream of the final `POST /f/conversation` serialization.
- `mav` is the orchestration wrapper around the send callback. It looks up model metadata using the model string (`fxu.f`); selects a request timeout using typed constants `wrr.p` (1 minute) or `wrr.q` (14 minutes), and creates a `txu` with that duration and a model eligibility boolean. It then prepares preflight/callback state and invokes `vav.c` before/around the Function5 send callback. The source establishes the timeout values and model lookup branch, but the complete business meaning of the booleans and preflight subcomponents is still under analysis.
- Raw DEX xref run `50029518986`, job `154223335640`, completed SUCCESS. Artifact `17104242977`; ZIP SHA-256 `5493a7f97799e14e157fafcadb91761f25d41245f5afb8f67facfcbb36f99bad`, matching GitHub digest; ZIP integrity passed. It scanned all 11 DEX files from the verified original APK. Exact external constructor caller for the conversation-send `rav(fxu, vav, ...)` is `f5n0.invoke` in classes6.dex, offset `0x530` (decimal 1328). Other hits include `v2n1.s` constructing a different `rav` overload and `np.invokeSuspend` constructing a list/export overload; those are not the conversation-send caller. The next focused JADX run is `50030236174` targeting `f5n0`.
- `fxu` JSON serializer `dxu` maps its 61 JSON fields in order to the Kotlin data object's fields `a` through `i0`: conversationId→a, action→b, parentMessageId→c, messages→d, attachmentMimeTypes→e, model→f, modelSelection→g, historyAndTrainingDisabled→h, temporaryChatRequestsPersonalization→i, forceDisableFeatures→j, consumerLockdownModeDisabled→k, conversationOrigin→l, continueFromSharedConversationId→m, continueFromSharedPostId→n, forkFromSharedPost→o, continueFromSharedProjectConversationId→p, sharedProjectConversationOwnerId→q, conversationMode→r, suggestions→s, enableMessageFollowups→t, forceUseSse→u, forceUseSearch→v, clientReportedSearchSource→w, forceParagen→x, paragenUiTreatmentOverride→y, editParagenGenerationModeOverride→z, editParagenPromptTemplateOverride→A, variantPurpose→B, rewriteSourceMessageId→C, supportedEncodings→D, acceptedVoiceNoteAudioFormats→E, supportsBuffering→F, supportsWalletEnrollment→G, timezone→H, timezoneOffsetMin→I, systemHints→J, mapSearchParams→K, isOnboardingConversation→L, isReasoningSkipped→M, noAuthAdPreferences→N, adsSignals→O, forceAdCreativeIds→P, adsDebug→Q, skillsSettingsOverrides→R, branchingFromConversationId→S, branchingFromMessageId→T, isContextTruncationContinuation→U, thinkingEffort→V, serviceTier→W, cyberAccessProgram→X, suggestedAutomationType→Y, chosenSuggestion→Z, oneOffModelOverride→a0, clientPrepareState→b0, clientPrepareDispatch→c0, clientPrepareSource→d0, clientContextualInfo→e0, localFunctionNames→f0, tppWorkHandoffConversion→g0, businessAgentContext→h0, genuiStateSnapshots→i0. The upload state `j0` and custom submission hook `k0` are local-only and are not among the 61 serialized fields.
- New follow-up runs: nested message DTO export `50029966775` is still in progress (targets `zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`); `f5n0` export `50030236174` is still in progress; transport class export `1f8a450b2060168aeadfc4aff7811c9270997793` has been committed and its workflow dispatch is pending confirmation (targets `vav`, `hy`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — f5n0 request-input adapter and complete top-level message DTO structure

- Focused JADX run `50030236174`, job `154225818476`, completed SUCCESS. Artifact `17103567424`; ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `8279ef5552b35814225cb990e33902405f06b105ae425dc17f64ae51dd051e82`, fallback `69241feeeb68a67042831f1245ad74f0d50ff4de3b99e85d81d2dfeb9cf36f79)); auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0.invoke` is the adapter that creates the conversation-send `rav`. It obtains `fxu` after client-prepare bookkeeping, updates the DTO with client prepare state/dispatch/source, calls a callback with the updated DTO and a Boolean, obtains display-density context, and constructs `rav` with `vav`, three captured String values, a fourth String supplied to its Function1 invocation, a `tyw` callback, and `dau.b`. The resulting mapping to the four `vav.b` header parameters is: parameter 1 = the String supplied to `f5n0.invoke`; parameter 2 = `dau.b`; parameter 3 = `f5n0.d`; parameter 4 = `f5n0.c`. Based on the already verified `lnb` mutator, these are respectively sentinel payload, conduit token, session ID, and turn-trace ID. The upstream origin/creation of these four values remains to be traced; do not treat their semantic names as evidence of how they are produced.
- The `f5n0` adapter uses a `lau` preparation registry and `cau`/ `bau`/ `p9u` state, records prepare telemetry through `t9u.a(...)`, then updates `fxu` through its copy helper before sending. This is a separate client-prepare layer, not proof of server-side entitlement or successful authorization. Next targeted export is `dau`, `lau`, `j5n0`, and `qq0`; DEX xref run `50030711922` adds `Lf5n0;-><init>(` to identify its construction site.
- Nested message DTO export run `50029966775`, job `154224891458`, completed SUCCESS. Artifact `17105275200`; ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matching GitHub digest; ZIP integrity passed; all nine source-index hashes independently verified. All nine targets (`zs4`, `ct4`, `xt4`, `yr4`, `wgf0`, `ut4`, `rt4`, `wwm0`, `ixu`) decompiled with auto exit 0. Strict secret scan found no JWT-like, Bearer credential-value, OpenAI-key-like, or access/refresh-token assignment literal.
- Message `zs4` structure is confirmed: `id` is typed `wwm0` (wire string wrapper); `author` is required `ct4` (role enum `ht4` plus optional author string and optional `ft4`); optional `user` is `xt4` (one String); `content` is a polymorphic `yr4`; `createTime` is `wgf0` (seconds+nanos instant); `status` is `ut4` with values `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; optional `endTurn` Boolean; optional `channel` and `recipient` Strings; `metadata` is `rt4` (large structured object, detailed schema pending). Action enum `ixu` has exactly `Next`, `Variant`, `Continue`. This refines the earlier 10-field schema without changing its wire field names.
- Transport export `50030399696` (targets `vav`, `hy`) remains in progress at JADX export. The new DEX xref run `50030711922` and prepare-state export run associated with commit `ee456012b0ab9486f24b0fff2de9c08dd84fa09d` have been dispatched/queued; confirm exact run IDs/status before treating them as running.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — vav transport and hy conversation body-builder contract verified

- Transport JADX run `50030399696`, job `154226367860`, completed SUCCESS. Artifact `17103084311`; ZIP SHA-256 `1b81259cfbae84dafa3edcca0b0b990dbcb4b52abcc0ab0ae356cc4705797882`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All four source-index hashes independently verified. `vav` and `hy` auto JADX exit 3 with output and fallback exit 0. Strict secret scan of all exports: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `vav.b` constructs the request builder with HTTP method `POST`, sets typed request-context attribute `MixedAuth` (`wrr.f`), invokes the supplied Function1 body builder, applies common request plugins, optionally adds `Priority`, optionally adds `x-openai-web-sse-compression` based on client capability and the supplied `awg0` state, then applies the four custom header values via `lnb`. It stores the `txu` timeout in the request builder and conditionally adds `debug=true`; it executes through `plc0.b`. This is the concrete transport implementation behind the previously confirmed POST.
- Exact four-header mapping is now cross-checked from both `vav.b` and `lnb`: parameter 1 → `X-Sentinel-Payload`; parameter 2 → `x-conduit-token`; parameter 3 → both `oai-session-id` and `x-oai-convo-session-id`; parameter 4 → `x-oai-turn-trace-id`. The mutator also adds `Cache-Control: no-cache`, `Connection: keep-alive`, and `OAI-Echo-Logs` (the last ten internal echo-log entries joined with commas). `vav.a` is the exact session/turn header setter.
- `hy` case 19 builds path segments `f/conversation`; marks `SensitiveFileRequestRoute="/f/conversation"` and `NoHttpLogging`; conditionally adds `x-openai-beacon-google-auth: 2` for a specific client implementation; enforces the custom submission-check service when `fxu.k0` exists, otherwise verifies that each outgoing message has the required approval context; and, when upload state exists, attaches either `RetryExpiredAccessToken` for conversation origin `tpp` or `ManualUnauthorizedHandling` for other origins. It serializes the 61-field `fxu` object, adds `stream: true`, and stores the JSON body in the request builder.
- The conversation ID (`fxu.a`) is inserted into the typed `ConversationRequestId` context key (`wrr.j`); if `fxu.r` is a project conversation, its project ID is inserted into typed `ProjectRequestId` (`wrr.k`). These are request-context attributes in the client builder, not proven URL query-string names. Their downstream transport/interceptor mapping remains to be traced. The base host/prefix is also still open; do not infer it from the host allowlist.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced conduit UUID extraction and f5n0 construction xref

- DEX xref run `50031227743`, job `154229201349`, completed SUCCESS. Artifact `17103947956`; ZIP SHA-256 `2667bacdea6170953efcae1f176c9a5f9ba9a255d9065a175b6398566a85ab9c`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It enumerated all 11 DEX files (classes.dex through classes11.dex) and traced 5 typed request-context fields. `Lf5n0;-><init>(Lj5n0; String; String; Lfxu; String; Lay0; Lqq0;)` has exactly two callsites: unrelated UI/layout lambda `v8n1.F` and conversation-send creator `h1t.invokeSuspend` (classes6.dex, offset 504). The latter is the only constructor overload used for the request pipeline. `ConversationRequestId` (`wrr.j`) has 36 references; `ProjectRequestId` (`wrr.k`) 12; `MixedAuth` (`wrr.f`) 96; `NoHttpLogging` (`wrr.i`) 39; `SensitiveFileRequestRoute` (`wrr.m`) 8. The request ID attributes are consumed across request middleware and conversation routes; exact network serialization is still being traced.
- Prepare-state JADX run `50030755760`, job `154227576370`, completed SUCCESS. Artifact `17104599369`; ZIP SHA-256 `5d757cd668ab78da2249859806c41a42af5252df29f3224e2271ef6e929a7f34`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `dau` auto exit 0; `lau`, `j5n0`, `qq0` auto exit 3 with output and fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `lau.d(String)` splits a token-shaped string, Base64URL-decodes its JWT payload segment, parses the JSON, and extracts the `conduit_uuid` claim. `lau.m(bau, ...)` invokes this extractor on `bau.a` and places the resulting string into `cau.a`; `lau.l(eau, fxu, ...)` validates prepare/completion reservation and message context before producing that `cau`. In `f5n0.invoke`, `cau.a` becomes `dau.b`, which is passed as `vav.b` parameter 2 and therefore becomes the `x-conduit-token` header. Thus the header value is the extracted `conduit_uuid` claim, not the complete token string. The exact upstream issuer/prepare endpoint and token validation path remain open; the extraction method alone does not establish signature verification.
- `lau` records client-side conduit prepare attempts/results, token-returned state, attempt IDs and durations; it tracks consumed/available prepare reservations and rejects context mismatches, missing prepare/completion, unavailable reservations and already-consumed values. This is a separate per-conversation prepare mechanism, not the ChatGPT account access-token refresh flow.
- Next source targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` are queued in run `50031967021`; these will establish the caller arguments and the conduit token object structure. The HTTP client/base/executor export `50031293439` (targets `rgc0`, `plc0`, `p5k1`, `c30`) remains in progress; no artifact yet.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — reconcile current request trace with previously verified public-app base URL and SSE handoff

- Correction/precedence note: the earlier statement in the 2026-12-17 vav section that the base host/prefix remained open is superseded by already verified public-release Valdi/DEX evidence in the canonical active task. The native API base is `https://android.chat.openai.com`; the primary conversation route is `POST /backend-api/f/conversation`. Current `hy` case 19 appends relative path segments `f/conversation`; the base client supplies the `/backend-api` prefix. The current `rgc0/plc0` export is to trace base configuration and request-context middleware, not to rediscover the already-confirmed host.
- Previously verified streaming contract remains applicable to the public release (11/11 DEX hashes identical): native direct worker uses SSE with reconnect disabled; `stream_handoff` resumes by POST to the supplied path plus `/resume`, carrying `conversation_id`, `model`, `offset`, `stream: true`, and `x-conduit-token`; at most three handoffs are supported. The present conduit analysis now explains that the `x-conduit-token` header value is sourced from the `conduit_uuid` claim extracted from the prepare result. Remote cancellation, authenticated WebSocket use in the main stream, and exact downstream request-context mapping remain separate open questions.
- This is a reconciliation of prior verified evidence, not a new inference from the `vav.j` SSE-compression host check. No change to DSH source/runtime/device/account/settings or live requests.


### 2026-12-17 — h1t caller narrows all four conversation header inputs

- Focused JADX run `50032462127`, job `154233482054`, completed SUCCESS. Artifact `17104628109`; ZIP SHA-256 `09bce20c6c7d03d0f4751326ca8041dff95156c4480007b914c1ea9a40b8871b`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `bbc1bbb46ed5daf830d1a49ac514edf36ff9210c3f702601d486864eab8a7d20`, fallback `79bf9b35878e9677ea28b4b226a405cf7b1499dbb34fe6917d474f8b7f4e49b7`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX xref already located the conversation-send constructor call in `h1t.invokeSuspend`; source now confirms it. `h1t` registers the active `eau/p9u` prepare state under a captured string in `lau`, awaits `w5y.E` to obtain the updated `fxu`, applies the attachment/custom-submission callback state, then constructs `f5n0` and wraps it in `dnd` with the conversation ID and parent-message ID. This is the UI/orchestration entry into the lower-level send pipeline.
- The four custom header values are now traced back one level: (1) `X-Sentinel-Payload` is the String passed at runtime to `f5n0.invoke(Object)`; its producer is still unknown. (2) `x-conduit-token` is `dau.b`, normally the `conduit_uuid` extracted by `lau` from the prepare result; if that extraction is null, `f5n0` falls back to the captured `h1t.X` String. (3) `oai-session-id` and `x-oai-convo-session-id` receive captured `h1t.Y` (stored as `f5n0.d`). (4) `x-oai-turn-trace-id` receives captured `h1t.u` (stored as `f5n0.c`). The `h1t.u` value is also used as the key/context for Conduit prepare bookkeeping and the callback objects `ay0/qq0`; exact semantic identity beyond those callsites is not assumed.
- `h1t` creates `dnd(j5n0, f5n0, qq0, fxu.conversationId, fxu.parentMessageId)`; the next target is `dnd` to trace the runtime String supplied to `f5n0.invoke` and therefore the source of `X-Sentinel-Payload`. Also inspect `v6p`, `w5y`, `u4t`, `ay0`, and `qq0` only if required by that call chain.
- The HTTP client/base/executor export `50031293439`, job `154229430156`, completed SUCCESS. Artifact `17103034958`; ZIP SHA-256 `f9e90b55bea4ec969f714e8ae5ad6e90351928acb328fdfcbb28374363542e35`, matching GitHub digest; ZIP integrity passed. Targets `rgc0`, `plc0`, `p5k1`, `c30`: `rgc0` and `plc0` auto exit 3 with output/fallback 0; `p5k1` and `c30` auto exit 0. `rgc0` is the configured Ktor HttpClient with installed plugins; `plc0` adapts `rjc0` to the client request executor; `p5k1` wraps that HttpClient plus app service/config dependencies. `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it is not itself proof of the ChatGPT account credential. The host remains the already verified `https://android.chat.openai.com` from the public-release audit.
- The new HTTP client/session config export run `50032925181` is queued (targets `qx9`, `wbr`, `k90`, `n90`, `xf8`, `c751`); the multi-target Conduit prepare export `50031967021` remains in progress (targets `h1t`, `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u`).
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — conduit prepare token object and client-side validity window verified

- Conduit prepare JADX run `50031967021`, job `154231803443`, completed SUCCESS. Artifact `17105707269`; ZIP SHA-256 `403203a9e23e2b76fe9b6a1acce0423845eabc1bb11781915595f8eb06cc5bcb`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 10 source-index hashes independently verified. `bau`, `eau`, `cau`, `w9u`, `z9u`, `y9u`, `p9u`, `s9u` auto exit 0; `h1t` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `bau` is the stored prepare-token record: `a` token string, `b` associated `fxu` request context, `c` attempt identifier, `d/e` time bounds. `eau` records a prepare attempt sequence/time and optional `bau`; `cau` records the extracted `conduit_uuid`, result metadata, original `bau`, and prepare outcome. `lau.d` extracts `conduit_uuid` from the JWT payload; `lau.m` performs consumption tracking and produces the `cau`; `lau.l` enforces context/reservation matching before completion.
- `lau.a` parses the prepare token payload's `iat` and `exp` claims and derives a bounded local validity window; the configured maximum is 60 seconds, with a 5-second safety margin in the time-bound calculation. It associates the token with the exact `fxu` context and a sequence/session attempt ID. The inspected method does not perform JWT signature verification; this is a statement about `lau.a` only, not a conclusion that no other component validates the token.
- Client-side prepare outcomes explicitly distinguish `fallback`, `context_mismatch`, `no_prepare`, `no_completion`, `reservation_unavailable`, `success_without_token`, `prepare_failed`, and `already_consumed`. These are internal prepare-state results, not HTTP status codes or account-entitlement outcomes. `s9u` telemetry names the operation `fast_conversation_prepare`, tracks `conversation_session_id`, model ID, whether a conduit token was returned, prepare count, request path `f`, and prepare/round-trip timing. This confirms Conduit Prepare is a short-lived per-conversation request-preparation mechanism, distinct from ChatGPT account OAuth refresh.
- The source confirms that the value passed as `x-conduit-token` is a `conduit_uuid` claim, with a fallback string if prepare does not yield one. The producer of `X-Sentinel-Payload` is still unknown; `dnd` is the next focused target because `h1t` passes the `f5n0` callback into that worker.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — traced X-Sentinel-Payload to the conversation integrity-token provider

- Focused DND JADX run `50033262928`, job `154236219533`, completed SUCCESS. Artifact `17105762531`; ZIP SHA-256 `97b3f9c2fd57a7aa3adcebb0e91be401e5bb3a06a203c4da00d67c601b05293d`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes independently verified (auto `e38fd78f3ef620130dd795862085af5d5ddfc36b61d5287c5760be04f6190c2a`, fallback `b981215dc515855d155bb9705b75666a86df61b85423720b55d0983765eed44f`). Auto exit 3 with output, fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `dnd` is the coroutine worker created by `h1t`; it receives `f5n0` as a Function1 callback plus `qq0`, conversation ID, and parent-message ID. In the normal conversation-send branch it checks feature flag `kbv.s0`. When the flag is false, it signals `px91.IntegrityToken` through the state callback, calls `dgt.c(conversationId, parentMessageId)`, and converts the result into the String passed to `f5n0.invoke`. This is the previously unknown producer path for header parameter 1 / `X-Sentinel-Payload`.
- On integrity-token success (`e7p0` containing `uft`), `dnd` serializes a `p3b` containing the two strings returned by `uft.a()` and `uft.b()`, wrapped in `r3b`, using the `q3b` serializer. On provider failure (`z6p0`), it serializes an `l3b` error object instead. If `kbv.s0` is true, it passes null to `f5n0` without calling `dgt.c`. Thus `X-Sentinel-Payload` is a serialized client integrity result/error envelope, not the Conduit JWT or ChatGPT account access token. Exact JSON property names and newline semantics remain pending serializer export.
- The canonical active task already records `dgt` as the app's conversation integrity-token provider using Play Integrity Standard API with cached/refreshable tokens. This callsite now proves that provider is wired into the main `POST /backend-api/f/conversation` send path. No attestation bypass, identity substitution, or live integrity request was performed.
- Next focused serializer run `50033773358` targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, and `kbv`; this will map the exact payload schema and the controlling feature flag.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — HTTP requester diagnostics and session identity config mapped

- HTTP client/session config JADX run `50032925181`, job `154235045152`, completed SUCCESS. Artifact `17106450013`; ZIP SHA-256 `e5ccf8951082175a3dc83c6890b06aa7aafbe78498014c51acb3c26359030625`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All seven source-index hashes independently verified. `qx9` auto exit 3 with output/fallback 0; `wbr`, `k90`, `n90`, `xf8`, `c751` auto exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `rgc0` is the configured Ktor HttpClient and plugin registry; `plc0` adapts `rjc0` request-builder state into `rgc0.c` execution; `p5k1` is the app request wrapper over that client. The already confirmed base remains `https://android.chat.openai.com/backend-api`; this export does not alter that conclusion.
- `qx9` common requester records structured request diagnostics: `server_request_id`, `http_status_code`, `api_error_code`, request path/method, queue duration, request duration, transport, and request outcome. On failures it walks wrapped causes to identify Ktor `ResponseException` and OpenAI `ApiServiceError`; it separately captures whether a DPoP header was present and whether Authorization used `DPoP`, `Bearer`, another scheme, or was absent. It also distinguishes cancellation, prefetch suppression, other result wrappers and HTTP/API errors. This supports separating authorization, API, network and streaming failures rather than treating every HTTP error as `invalid_grant`.
- `c30` is a session-identity/config DTO with `id-session` and `anonymous-session` variants; it carries a `k90` identity/profile plus session metadata. `k90` wraps profile/account state and app identity; `n90.a` combines the identity prefix and session identifier with `__` only when its Boolean mode is enabled. These classes describe client session identity; they do not themselves expose the account access token or prove a successful authorization.
- The next auth-context export is run `50034136555` (targets `z9k0`, `qdx`, `ibk0`, `xkc0`, `wkc0`), focused on the `ConversationRequestId`/`ProjectRequestId` middleware consumers and their interaction with `MixedAuth`. The integrity-payload schema export `50033773358` (targets `uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) remains in progress; the raw DEX xref update `50034287977` adds `h1t`, `dnd`, and `dgt.c` callsites and is in progress.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — integrity payload model and feature gate verified

- Integrity payload JADX run `50033773358`, job `154237990824`, completed SUCCESS. Artifact `17106955081`; ZIP SHA-256 `ff95f2545acd3e84e5c183395a13ca418c4021d6b99d4a14461b0551ca81aa92`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All six source-index hashes independently verified; every target (`uft`, `p3b`, `r3b`, `l3b`, `px91`, `kbv`) auto JADX exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Success payload structure: `uft` exposes two Strings through `a()` and `b()`; `p3b` stores those two optional Strings; `r3b` wraps `p3b`; the wrapper is serialized by `q3b`. Exact JSON property names are defined in serializer descriptor classes `n3b/m3b`, not yet exported, so they remain open rather than guessed.
- Failure payload structure: `l3b` wraps `j3b`, containing exception message and stack-trace text. The client truncates the stack-trace text to 1,000 characters before serialization. Thus the `X-Sentinel-Payload` value can be a serialized error envelope when the integrity-token provider fails, rather than an absent header. Exact error JSON property names are still pending descriptor export.
- Event enum `px91` has `IntegrityToken("integrity_token")` and `RequestSse("request_sse")`; the send worker emits the integrity-token event to its callback before calling the provider.
- The controlling `kbv.s0` feature flag is not a descriptive named flag in this APK: it is registered by opaque remote-config identifier `3594657685`. Source proves the branch behavior only: when `kbv.s0` is false, call `dgt.c(conversationId,parentMessageId)` and serialize its success/error result; when true, skip the provider call and pass null to the header builder. Do not invent a friendly flag name or assume its default value.
- Next serializer-descriptor export should target `n3b`, `m3b`, `k3b`, `g3b`, and `j3b` to resolve exact JSON keys. Auth-context export `50034136555` remains in progress; DEX xref `50034287977` remains in progress with h1t/dnd/dgt callsites.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or integrity requests.


### 2026-12-17 — raw DEX xrefs identify u4t as the conversation orchestration entry

- Raw DEX xref run `50034287977`, job `154239748637`, completed SUCCESS. Artifact `17106555772`; ZIP SHA-256 `f6ce7de02c9a2221a17c291007dbf2b86cd2966bec3dc3d7a2414d17e68ab61f`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. It scanned all 11 DEX files.
- `h1t.<init>` has two callsites: its generated `create` copy and the real external constructor call in `u4t.H0` (classes.dex, offset 1362). `u4t.H0` has a long parameter list containing the strings later captured by `h1t`; this is the next high-level orchestration method to decompile to identify the origin/meaning of the session, turn-trace and conduit-fallback strings.
- `dnd.<init>` has 12 callsites across unrelated coroutine variants; the conversation-send construction is `h1t.invokeSuspend` (classes6.dex, offset 534). `dgt.c` has two callsites: the main conversation-send worker `dnd.invokeSuspend` (classes5.dex, offset 190) and a second integrity-token caller `agt.invokeSuspend` (classes5.dex, offset 24). The latter is a separate path and should be inspected only after the main send path is complete.
- The next focused JADX run `50035050022` targets `u4t`; it is in progress at checkout/setup. No live integrity request or DSH runtime change.


### 2026-12-17 — request-context validation middleware distinguished from wire serialization

- Auth/context JADX run `50034136555`, job `154239227973`, completed SUCCESS. Artifact `17105934800`; ZIP SHA-256 `9e37b8c51309d53b1870b3adc021824efd21bee626dbc1d0fca357b056095008`, matching GitHub digest; ZIP integrity passed; original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All eight source-index hashes independently verified. `ibk0`, `wkc0` auto exit 0; `z9k0`, `qdx`, `xkc0` auto exit 3 with output/fallback exit 0. Strict secret scan: no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `z9k0.b(rjc0, ibk0)` is a request-context/path consistency validator. It checks that a supplied conversation ID agrees with the typed `ConversationRequestId` and/or URL `conversation_id` path segment; for project requests it checks the typed `ProjectRequestId`, `Chatgpt-Project-ID` header, URL `project_id`, or `gizmo_id` path segment. It returns an allow/deny Boolean for the plugin. This confirms these typed attributes are used to validate request-target context; it does not establish that they become URL query parameters or headers on the wire.
- `qdx` implements `AuthenticatedValdiApiService`, a separate Valdi API bridge rather than the native conversation sender. It conditionally sets `MixedAuth` on certain Valdi POST requests, applies route-specific timeout and sensitive-route context, and for `/backend-api/widget_server_action` extracts a project/request ID from the request body and stores it in the typed `ConversationRequestId` context. Do not conflate this Valdi bridge with the native `vav.b` conversation request.
- `xkc0` defines request retry metadata: `RequestRetryPolicy`, `RequestRetryObserver`, and `RequestBodyReplayAllowed`. `wkc0` has `None`, `Standard`, and `NonIdempotentConservative` policies. The effective retry policy selected for the main conversation POST is still unverified; do not assume POST is retried.
- This resolves one earlier open point: `ConversationRequestId` and `ProjectRequestId` are definitely consumed for context/path consistency and Valdi bridging, but their exact downstream representation in the native `vav.b` request remains open. Next focus is `u4t.H0` (the sole real caller of `h1t`) and the native auth/client plugin path, not further repeated analysis of `z9k0`.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — original APK submit-preparation callback and nested message DTO export verified

- Completed JADX run `50030236174`, job `154225818476`, SUCCESS. Artifact `17103567424` (`chatgpt-request-helpers-8320712b098bb1c1600473e90a1efedb81dc79c5`), ZIP SHA-256 `e87d02e257ffc96d3ee9f2d8fb4b5e0db2bc0f2c87ac9b000d8cf3405fa51bc1`, matches GitHub artifact digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both JADX outputs for `f5n0` were retained; auto JADX exited 3 with partial Java source and fallback exited 0. Both source-index hashes independently verified. Strict secret scan across both Java exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Completed nested message DTO run `50029966775`, job `154224891458`, SUCCESS. Artifact `17105275200` (`chatgpt-request-helpers-c33f85e07ef32626273216a7f64cc3418dbba728`), ZIP SHA-256 `593f487ba3a595b5c68373aa9d13152e1ee9a8f4a956f6f32b3e57a2c16b8999`, matches GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 matches `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All nine source-index hashes verified. All nine targets exported successfully (JADX exit 0). Strict secret scan across source files found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `f5n0` branch 0 is a submit-preparation/orchestration callback, not the HTTP serializer itself. It takes a `j5n0` owner, two String identifiers, an `fxu` request, another String, `ay0`, and `qq0`; removes pending preparation state from a synchronized map; merges/derives a prepared request context; emits preparation telemetry; updates `fxu` via copy with a prepared state value; invokes a callback with the updated `fxu` and a Boolean; reads Android display density relative to stable density; adds the resulting density value to another `fxu` copy; constructs `rav` with that request and transport. The path catches ordinary exceptions and serialization/timeout errors into typed results, while cancellation is rethrown. Exact semantics of the two String IDs and the prepared state remain open pending `j5n0`/owner inspection. `f5n0` has a second synthetic lambda branch for layout/scroll work; do not confuse it with branch 0's conversation submit-preparation path.
- `zs4` is the serialized message DTO with ten properties. Confirmed fields/types/defaults from constructor: required `id: String`, required `author: ct4`, optional `user: xt4`, `content: yr4` defaults to an empty/sentinel `i46.INSTANCE`, optional `create_time: wgf0`, `status: ut4` defaults to `FinishedSuccessfully`, optional `end_turn: Boolean`, optional `channel: String`, optional `recipient: String`, and `metadata: rt4` defaults to an all-null/default instance. The earlier label `InProgress`/other status enum names were corrected: `ut4` values are `InProgress`, `FinishedSuccessfully`, `FinishedPartialCompletion`; default is `FinishedSuccessfully`.
- `ct4` author DTO contains required `ht4` author enum plus optional String and optional `ft4` field. `xt4` is a one-String user DTO. `yr4` is a content interface with a polymorphic serializer (`xr4`), so its concrete content variants are not yet identified. `wgf0` is a seconds+nanos timestamp value type. `wwm0` wraps a MessageId String. `ixu` is an enum with `Next`, `Variant`, `Continue`; exact containing field/property still to be mapped. `rt4` is a large metadata DTO (many typed optional fields); exact JSON names/types require its serializer companion `qt4` and related serializers.
- Current follow-up JADX workflow run `50036583300`, job `154247661891`, was observed in progress after workflow commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; it targets `j5n0`, `ay0`, `qq0`, `qt4`, `ys4`, `wt4`, `tt4`, `gxu`, `ht4`, `ft4`, `wr4`. No artifact was available at the time of this record. An attempted exact target-list replacement expected a prior `vav/hy` list but the live workflow had already moved to `ix61`; no write was made by that failed attempt. Re-fetched the current file, confirmed its actual target list, then updated it with a new distinct concurrency group and the above focused targets.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation. Work remains static analysis of the verified original APK.


### 2026-12-17 — UUID helper inspected; do not equate UUID utility with session-ID provenance

- Successful JADX run `50036295541`, job `154246667922`, artifact `17107811318` (`chatgpt-request-helpers-1d5ece50350220b82bfbae0ba549ee1affb4be3e`). Artifact ZIP SHA-256 `5a0f5159840b3611c79d924f62bf32d7b95e1337db2d803873d890504378d5e7`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Strict secret scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Class `ix61` is a general utility, not yet proven to be a ChatGPT conversation/session ID generator. Its method `g()` creates a random UUID v4 from 16 random bytes; `j(String)` parses a UUID; `h(String)` lowercases a string; other methods handle unrelated layout, byte conversion, logging-route checks, and utility operations. The run/workflow label mentioning session-ID generation is not evidence that `ix61.g()` supplies the conversation session ID. Caller xrefs for `ix61.g()` and `ix61.j()` are now a follow-up requirement before attributing any generated UUID to session/request identifiers.
- Raw DEX scan run `50036915780`, job `154248822374`, is active on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`; checkout, APK assembly/hash verification, Python 3.11 and pinned Androguard 4.1.3 setup passed; scanning all 11 DEX files for qav/rav/f5n0/j5n0 and transport/request-context callers is in progress. JADX run `50036583300`, job `154247661891`, is active on commit `26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5`; checkout, APK verification, Java 17 and pinned JADX 1.5.7 setup passed; focused export of submit owner, message serializers, metadata serializer and related enums is in progress. No artifacts yet for either active run. A direct attempt to fetch logs before job completion returned GitHub `404 BlobNotFound`; job-step summaries remain available, so this is a log-access limitation, not evidence of job failure.
- Next DEX targets include the `f5n0` and `j5n0` constructors; add `ix61.g()` and `ix61.j()` caller scans on the next DEX pass. Next serializer pass should inspect `xr4/zr4` (polymorphic message content), `at4/bt4` (author serializer), and concrete content implementations after identifying them.


### 2026-12-17 — direct DEX caller chain for submit-preparation callback confirmed

- Raw DEX workflow run `50036915780`, job `154248822374`, completed SUCCESS on commit `44a25ef505209a6d339a6726cab9230ebaf5638b`. Artifact `17107777687` (`chatgpt-dex-direct-callsite-44a25ef505209a6d339a6726cab9230ebaf5638b`), GitHub digest and downloaded ZIP SHA-256 both `012caf5c44d57e04ad402b54c21b65ab62be4476d055e15928c31fb4afeb5e4b`; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 11 DEX files scanned. Strict scan of the redacted evidence found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX callsite counts: `qav.<init>` 2; `rav.<init>` 6 (three overload families); `f5n0.<init>` 2; `j5n0.<init>` 1; `h1t.<init>` 2; `dnd` method `c` 12; `vav.b` 3; `vav.e` 2; `vav.h` 2; `vav.c` 1; request-context typed key field refs `wrr.j/k/f/i/m` respectively 36/12/96/39/8.
- The conversation-specific `f5n0` constructor callsite is `h1t.invokeSuspend` in classes6.dex, offset `0x1f8` (decimal 504), descriptor `f5n0(j5n0, String, String, fxu, String, ay0, qq0)`. The other `f5n0` constructor callsite is a separate Compose/layout callback in `v8n1.F`; do not conflate it with conversation submission.
- `f5n0.invoke` constructs the conversation `rav(fxu, vav, ...)` coroutine at classes6.dex offset `0x530` (decimal 1328). Its outer owner `j5n0` is constructed at the only `j5n0.<init>` callsite, `k5n0.invoke` in classes.dex offset `0xd0`, with dependencies `vav`, Android `Application`, `dgt`, `lau`, `bs60`, and `yk91`. This is now the next source-level branch to inspect: `h1t` input construction and `k5n0/j5n0` ownership/state.
- `qav.<init>` remains constructed in two places: the self-copy inside `qav.G` and the real conversation caller `rav.invokeSuspend` in classes6.dex offset `0x57c` (decimal 1404). This confirms the end-to-end caller chain `h1t -> f5n0 -> rav -> qav -> vav.b` from DEX references, while the corresponding Java sources separately confirm request preparation and final HTTP serialization.
- The DEX workflow's next run `50037361196` (run #17) adds `ix61.g()` and `ix61.j()` caller scans to verify whether the generic UUID helper participates in any session/request ID path; it was queued after run #16 because both use the same concurrency group. A separate JADX run `50036583300` (run #36) remains in progress on the `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4` target set. Follow-up helper runs are being queued for alternate send paths/content serializers and then `h1t/k5n0/v8n1/dnd` preparation ownership.
- Two tooling errors were handled without changing project source: the first helper workflow edit failed because the update call omitted the required current blob SHA; re-fetched the file and retried with the exact SHA successfully. An earlier attempt to fetch logs for an active GitHub job returned `404 BlobNotFound`; job-step summaries and final run status were available and the DEX run ultimately passed.
- No DSH source/build/runtime, device/account/settings, network/region/time/VPN changes; no live ChatGPT auth or generation.


### 2026-12-17 — ConversationCoordinator session/turn IDs traced to concrete fields and callsites

- Successful JADX run `50035050022`, job `154242374315`, artifact `17105328850` (`chatgpt-request-helpers-bbcbbae8b5d8d6d8abfbfc0e97fa5e7eb53c8a88`). ZIP SHA-256 `d1517ed806e210193d50eb8cf39ba238a0e3090815746a565f25d2d25b927213`, matching GitHub digest; ZIP integrity passed. Original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Both source-index hashes verified. Auto JADX exit 3 with output; fallback exit 0. Strict secret scan of both source exports found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- `u4t` is the official app's `ConversationCoordinator` implementation. Its constructor assigns final field `Z1 = ix61.g().toString()`; interface method `w()` returns `Z1`. Within this class, `Z1` is used as the conversation-level session ID, including an explicit analytics `session_id` property and calls into `lpd1.g`.
- The same coordinator has a separate turn ID state in field `a2`. Method `S()` (interface `c0t.S`) returns the current `a2`, creating a UUID with `ix61.g()` when absent and logging `ensureTurnId new_turn_session_id=`. Method `b0()` begins/rotates a turn ID, reusing a prepared turn ID when appropriate or generating a new UUID; logs distinguish `beginTurnId`, `rotated_turn_session_id`, and `reusing_prepared_turn_session_id`. These are different scopes: `Z1` is the conversation session ID, `a2` is the turn session ID. Do not call both simply "session ID" in the adapter contract.
- In `u4t.H0`, the conversation session ID `Z1` is passed as an explicit argument into the `h1t` submit callback. The method also prepares a turn identifier and writes `turn_trace_id` into analytics metadata. The exact mapping of `a2`/turn ID, the other three String values, and Sentinel/conduit values into `h1t -> f5n0 -> rav -> vav.b` arguments and final headers is still pending the active `h1t` source export. This confirms the origin of the conversation session ID but does not yet prove every HTTP header value.
- Raw DEX workflow run `50037361196`, job `154250343681`, completed SUCCESS. Artifact `17107961358`, GitHub digest and downloaded ZIP SHA-256 both `2cf2081f5c772cfec837b270fdad7258f16a5b0a66f763c9b4971cad2df82b3d`; ZIP integrity passed. Original APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX files scanned; strict scan found no JWT-like, Bearer credential, OpenAI-key-like or access/refresh-token assignment literals. `ix61.g()` has 600 callsites across the APK and `ix61.j(String)` has 10; this high count confirms `ix61` is a generic UUID utility, not a session-specific API. The source-level `u4t` references above identify the concrete conversation/turn-ID uses. `ix61.j` is used for parsing/validation in assorted UUID consumers; it is not itself the source of IDs.
- Current follow-up JADX runs `50036583300` (#36), `50037508146` (#37), and `50037672159` (#38) are still in progress at the export step. Run #36 targets `j5n0/ay0/qq0/qt4/ys4/wt4/tt4/gxu/ht4/ft4/wr4`; #37 targets alternate send paths and polymorphic content serializers; #38 targets `h1t/k5n0/v8n1/dnd/tyw/dau/eau/bau/cau/z9u`. No artifacts yet. These overlapping evidence-only runs do not change DSH source or the phone.
- The previous note that `ix61` was not yet proven to participate in session IDs is superseded by this source evidence; the generic UUID utility itself is not session-specific, but `u4t` uses it for both conversation and turn session IDs. Earlier history is retained unchanged.


### 2026-12-17 — j5n0 service role and message serializer enums clarified

- Completed JADX run #36 50036583300, job 154247661891, SUCCESS. Artifact 17106424762 (chatgpt-request-helpers-26a8b6e539fc0eb97a9161cdd5ff7edb87f256d5), GitHub digest and downloaded ZIP SHA-256 both b41d44d06fe17ea43bff0c8f4fdc72a3444028e007be764943255ab1e8d8832f; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. j5n0/ay0/qq0 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- j5n0 is a ConversationCoordinator dependency/service, not the owner of the conversation session ID. It stores vav, Application, dgt, lau, bs60 and yk91 dependencies; its methods perform message lookup/retrieval operations through the conversation API. The actual conversation/session state owner is u4t (ConversationCoordinator), whose Z1/a2 fields were established above. DEX shows k5n0.invoke constructs j5n0 once; u4t receives it as a dependency. This corrects the earlier shorthand calling j5n0 the outer owner; retain the old wording only as history, not as the current interpretation.
- Message author enum ht4 values include user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card and unknown. ft4 is a nested optional author field containing an optional ht4 plus a Boolean; exact JSON property names still require its serializer companion. Message status ut4 values are InProgress, FinishedSuccessfully and FinishedPartialCompletion; default is FinishedSuccessfully. The ixu enum's JSON values are next, variant and continue (confirmed in gxu case 0); these are not the same as message status values.
- Serializer companions still need one level deeper: qt4.serializer() returns pt4 for rt4 metadata; ys4.serializer() returns xs4 for zs4 message; wt4 returns vt4 for xt4 user; tt4 returns ut4 for status. Author ct4 requires at4/bt4/kt4/et4 and polymorphic content yr4 requires xr4/zr4 plus concrete implementations. wr4 is a two-property DTO (List and sr4) not yet mapped to a semantic name. These serializer targets are in the next focused pass.
- Current follow-up JADX runs #37 50037508146 and #38 50037672159 remain in the export step with no artifacts. #37 targets alternate send paths and polymorphic content serializers; #38 targets h1t/k5n0/v8n1/dnd/tyw and preparation-state classes. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — alternate send entry points and polymorphic message-content discriminator decoded

- Completed JADX run #37 50037508146, job 154250829530, SUCCESS. Artifact 17108292130 (chatgpt-request-helpers-49d5e3dfda8f03f2ee5e2cae468b474c5326883f), GitHub digest and downloaded ZIP SHA-256 both bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 13 source-index hashes verified. fav/jav/kav/at4 auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Author DTO ct4 serializer at4 confirms JSON keys: required role (ht4 enum), optional name (String), optional metadata (ft4). ht4 role values: user, assistant, system, developer, critic, tool, onboarding, onboarding:plus, model_first_landing, home_feed_card, unknown. ft4 has an optional ht4 and Boolean; its JSON keys are still pending et4 serializer export.
- Message content yr4 is polymorphic. zr4 selects the concrete serializer using the JSON discriminator content_type: text -> m46; error -> t05; execution_output -> z05; code or tether_browsing_code -> im4; multimodal_text -> wg5; system_error -> i46; user_editable_context -> w66; model_editable_context -> bg5; thoughts -> s46; reasoning_recap -> zv5; developer_content -> px4; computer_output -> wp4; unrecognized/default -> s56. i46 is an empty system_error content singleton. Concrete payload property names/types remain to be exported.
- DEX callsite evidence confirms three distinct direct callers of vav.b: fav.invokeSuspend, jav.invokeSuspend and qav.invokeSuspend. qav is the already-established main conversation send path; fav/jav are additional callers whose business meaning remains unassigned. vav.e has two direct callers, kav.invokeSuspend and z9v.invokeSuspend. Do not assume these alternate paths are equivalent to normal message submission until their owner and payloads are mapped.
- The current follow-up JADX run #38 50037672159/job 154251397483 remains at the export step, targeting h1t/k5n0/v8n1/dnd/tyw and preparation-state classes; no artifact yet. Its purpose is to map the conversation/session, turn-trace, Sentinel and conduit strings passed into rav/vav.b.


### 2026-12-17 — nested message serializers and 239-field metadata inventory committed

- Completed JADX run #40 50039340845, job 154257133531, SUCCESS. Artifact 17108576543 (chatgpt-request-helpers-792ab5c3fa2a31a95205fea324e54604fbce78e2), GitHub digest and downloaded ZIP SHA-256 both 6d0de871797efde020eb6a5076c59964fe54589785e8664e9aa4ac3fca2e86e2; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. pt4 and xs4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- xs4 message serializer confirms the exact 10 JSON keys: id, author, user, content, createTime, status, endTurn, channel, recipient, metadata. id uses the MessageId wrapper; author uses ct4; user uses xt4; content uses polymorphic yr4; createTime uses timestamp p95; status uses ut4; metadata uses rt4. xt4 user serializer vt4 confirms required JSON key name. ut4 values/default are InProgress, FinishedSuccessfully (default), FinishedPartialCompletion. ct4 serializer at4 confirms role/name/metadata.
- pt4 is the rt4 metadata serializer with exactly 239 optional JSON properties. The complete ordered property-name inventory is now committed separately at docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md (commit 14149125a4021e5b50d762141182903eae0a4ae6). This is optional message metadata, not a second set of top-level fxu request fields; the default all-null rt4 is omitted by xs4. The inventory intentionally records names/optionality, not all nested runtime types. ft4's dt4 serializer and author enum fallback still await a focused pass.
- New follow-up evidence runs: #38 50037672159 succeeded, artifact 17108042541, and was analyzed to map h1t/f5n0; #39 50039327465 remains in export for 12 concrete content types; #41 50040021133 remains in export for Sentinel/conduit origin; DEX #18 50040044143 remains scanning u4t.Z0/dgt.c callsites; #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These runs all assemble and verify the same original APK hash before analysis.
- No DSH source/build/runtime or device/account/settings changes. Header mapping is now source-confirmed: vav.b's four string arguments flow to X-Sentinel-Payload, x-conduit-token, oai-session-id plus x-oai-convo-session-id, and x-oai-turn-trace-id respectively. Exact token value origins are being documented in the next entry from h1t/f5n0/dnd source.


### 2026-12-17 — HTTP header argument values traced through h1t/f5n0/lnb

- Completed JADX run #38 50037672159, job 154251397483, SUCCESS. Artifact 17108042541 (chatgpt-request-helpers-2e522422ba428dd8822572fc70f2dee6504d1a40), GitHub digest and downloaded ZIP SHA-256 both d85e6b9a29359b0d9b383b9f5ec81f77b319031358182d779e564065f81ea383; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 15 source-index hashes verified. h1t/k5n0/v8n1/dnd/tyw auto JADX exited 3 with output and fallback exited 0; remaining targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Source-level parameter mapping is now closed across vav.b -> lnb case 3 -> f5n0 -> rav -> qav:
  1. qav first string (from rav.s, the Function1 argument supplied by dnd) is written to HTTP header X-Sentinel-Payload. dnd passes a serialized result from j5n0.dgt.c(conversationId, parentMessageId) into f5n0; the call is tagged with px91.IntegrityToken telemetry. This is the app's integrity/sentinel payload path, not an OAuth access token.
  2. qav second string (rav.v, from dau.b) is written to x-conduit-token. f5n0 takes it from the prepared conversation state cau.a, falling back to the H0 str15 value when no tracked preparation exists. h1t stores pending eau/p9u preparation state in lau.l keyed by the H0 first string, then f5n0 consumes it and updates fxu.clientPrepareDispatch separately. Exact token internals still await s9u/lau/dgt serializers.
  3. qav third string (rav.t) is the H0 second String argument, which the callsite passes as u4t.Z1. This is the ConversationCoordinator's conversation-session UUID; vav.a writes it to both oai-session-id and x-oai-convo-session-id.
  4. qav fourth string (rav.u) is the H0 first String argument. H0 passes this through h1t and f5n0 to vav.a as x-oai-turn-trace-id. H0 is called from u4t.Z0; the exact upstream source of Z0's str4 is the remaining DEX #18 caller-trace task.
- Keep these identifiers distinct: u4t.Z1 = conversation session ID; u4t.a2 = turn-session ID maintained/rotated by ConversationCoordinator; H0's first String = x-oai-turn-trace-id header value. No source evidence equates the turn-session ID a2 with the turn-trace header value.
- f5n0 consumes the dnd-generated integrity payload and the prepared-state/conduit string, constructs rav, and passes the four strings to qav. qav calls vav.b; vav.b constructs lnb case 3, which writes Cache-Control no-cache, Connection keep-alive, X-Sentinel-Payload, x-conduit-token, both session headers, x-oai-turn-trace-id, and OAI-Echo-Logs (last ten internal echo entries). This exact header mapping supersedes earlier uncertainty about the four string arguments.
- Remaining verification runs: #39 50039327465 still exports concrete message content types; #41 50040021133 still exports dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes; DEX #18 50040044143 scans u4t.Z0 and dgt.c callers; #42 is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. These are evidence-only jobs. No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — concrete message content classes exported; turn-trace callsites confirmed

- Completed JADX run #39 50039327465, job 154257091151, SUCCESS. Artifact 17109401709 (chatgpt-request-helpers-e18763eeadca8a6fe21e2c3401d19bfec6289fa3), GitHub digest and downloaded ZIP SHA-256 both fe261e03436088d14fa4a89c339fa3e2d43cb6aa227a97f942eb73539571b05c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All 12 source-index hashes verified. All 12 content classes exported with JADX exit 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Concrete yr4 content classes are now source-confirmed: m46(text) carries List<String> parts; im4(code/tether_browsing_code) carries two String properties; z05(execution_output) carries two Strings; wg5(multimodal_text) carries a list; w66(user_editable_context) carries three optional Strings; px4(developer_content) carries a list; s46(thoughts) carries a list; zv5(reasoning_recap) carries a String plus type; wp4(computer_output) carries required ffd0 and optional up4; t05(error) is a structured object; bg5(model_editable_context), i46(system_error), and s56(unknown/default) are singleton/sentinel variants. Exact JSON property names for each nontrivial variant are still pending their companion serializers (k46/gm4/y05/vg5/v66/etc.).
- DEX workflow run #18 50040044143, job 154259546291, completed SUCCESS. Artifact 17108982391, GitHub digest and downloaded ZIP SHA-256 both a57b206a2686747dc40ad02d61901c6a7b5b3a6f64bfe65fab4a11dfcfb255dd; ZIP integrity passed; original APK expected/actual SHA-256 matched 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; all 11 DEX files scanned. Strict scan found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- DEX confirms u4t.Z0 has two callsites: u4t.Y0 (normal coordinator submit method) and w2t.invokeSuspend (a separate coroutine path). Z0's H0 call passes its argument str4 as the x-oai-turn-trace-id source; u4t.Z1 remains the conversation session ID. Next inspect w2t and trace the Y0 caller to determine how str4 is produced. dgt.c has four DEX callsites across dnd.invokeSuspend (the conversation submit path) and agt.invokeSuspend (another path); the two conversation-specific dnd callsites pass fxu.conversationId and fxu.parentMessageId to the integrity provider.
- Current evidence run #41 50040021133 remains exporting dgt/r3b/p3b/uft/px91 and lau/s9u preparation classes. Run #42 (commit f7593778980cf98b1f1d128658739dc3c42346af) is queued for dt4/jt4/p95/lt4/uwm0/st4 serializers. Follow-up run #43 will export content serializer companions and w2t/agt to finish field and caller mapping.
- No DSH source/build/runtime or device/account/settings changes.


### 2026-12-17 — nested author metadata and timestamp/message-ID wire encodings confirmed

- Completed JADX run #42 50040290701, job 154260401412, SUCCESS. Artifact 17108148776 (chatgpt-request-helpers-f7593778980cf98b1f1d128658739dc3c42346af), GitHub digest and downloaded ZIP SHA-256 both 013299d46cfd7b988698963670497bd3692953c0401f368ec4e6fcabf2c2e01c; ZIP integrity passed; original APK expected/actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. All eight source-index hashes verified. dt4 and st4 auto JADX exited 3 with output and fallback exited 0; all other targets auto exited 0. Strict secret scan across Java/text/log outputs found no JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.
- Nested author metadata ft4 JSON keys are realAuthor (optional ht4 enum) and isSystemInitiatedConversation (optional Boolean, default false). ct4 remains role/name/metadata. This completes the message author nested schema.
- Message timestamp p95 serializes wgf0 Instant as a numeric Unix timestamp in seconds (not an object with seconds/nanos). MessageId wrapper wwm0 is serialized as a primitive JSON string; uwm0's internal descriptor name value does not mean the wire form is an object.
- lt4 is the polymorphic content serializer wrapper for yr4, with JSON property content and default singleton i46. The inner content object uses its own content_type discriminator. st4 is a custom rt4 metadata serializer: it normalizes special object-valued parent_id/async_completion_id cases and handles elicitation_metadata.plugin_data separately before returning the metadata object. The full 239 optional metadata property names remain inventoried in docs/DSH-CHATGPT-MESSAGE-METADATA-SCHEMA-2026-12-17.md.
- kt4/jt4 implement special author-enum deserialization normalization for one enum ordinal. JADX reports an enum visitor error and labels Critic as a fake field, so do not infer which semantic role that ordinal maps to without a raw bytecode check; the visible role names are known, but that one normalization edge is not yet resolved.
- Follow-up runs: #41 50040021133 remains exporting Sentinel/conduit helpers; #43 50041315370 is exporting concrete content serializer companions plus w2t/agt; DEX #19 was just queued to trace u4t.Y0/w2t entrypoint callers. No DSH source/build/runtime or device/account/settings changes.


---

### 2026-12-17T12:57Z — Run #41/#43 reviewed; run #44 queued

- Verified official APK evidence workflow run #41 `50040021133`, job `154259469253`, SUCCESS; artifact `17109975565`, SHA-256 `4625360bb0ac82035455b80574a05295694d18f7a43d2c97c6056f791fcf8909`. Downloaded ZIP integrity passed; original base APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 15/15 source-index entries matched; independent 34-file secret-pattern scan zero hits. JADX dgt/lau/t9u auto exit 3 but emitted source; fallback exit 0. Other classes auto exit 0.
- Verified run #43 `50041315370`, job `154263913555`, SUCCESS; artifact `17109518387`, SHA-256 `a231cf08ad12e746285e2d0d917e0af3d88cf00fd3f5433de58cf0c8e046ef1f`. Downloaded ZIP integrity passed; original APK SHA-256 matched; all 25/25 source-index entries matched; independent 54-file secret-pattern scan zero hits. JADX u66/hp4/w2t auto exit 3 with source output; fallback exit 0. Other classes auto exit 0.
- Confirmed `dgt` constructs a serialized Play Integrity request DTO `kk11` using app/config identity, conversation ID, device/app identifier and parent-message ID, then calls the Play Integrity Standard API provider. Cached integrity-token validity and refresh are handled separately. This proves client-side wiring only; server enforcement remains unknown.
- Confirmed `lau` is the Conduit token prepare/handoff manager: JWT payload parsing for `conduit_uuid`, `iat`, `exp`; token/context/attempt/expiry tracking; completion/fallback selection with context and reservation checks; single-use token consumption. Exact `ldc1` HTTP endpoint and DTO remain unknown.
- Confirmed message content JSON fields for text, code/tether browsing, execution output, multimodal text, user context, thoughts, reasoning recap, computer output, structured errors and developer content. `content_type` is the polymorphic discriminator; nested serializers expose their own `contentType` field.
- `w2t` awaits `qft.e` and calls `u4t.Z0`; its role as a normal user submit path is not established. The exact upstream origin of the turn-trace String and `u4t.Y0` caller remain open.
- Audited pinned DSH source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`: existing custom `llm-pi-ai` routes are API-compatible OpenAI/Anthropic routes; existing `appAuth` ChatGPT route is `openai-codex` SIWC; provider-key vault is for custom API keys and is not the generic OAuth grant store. No ChatGPT consumer adapter exists in this seam. Previously verified Host generic OAuth grant file remains plaintext at `$DSH_HOME/.credentials.yaml`; secure storage is a prerequisite before any refresh-token persistence.
- Evidence repo workflow default target list updated in `.github/workflows/chatgpt-apk-targeted-analysis.yml` by commit `340029bb685068ab1455e239d72c85831744b870`; workflow run #44 `50058962564`, job `154324434103`, was `in_progress` at checkout. Targets include `u4t`, `kk11`, `ldc1`, Conduit state/DTO classes, `fxu`, `cpm0`, `qft`, `dn11`.
- No DSH source/build/runtime or device/account/app/settings/network/region/time/VPN changes. No live ChatGPT login/generation. Next: poll #44, validate artifact and source hashes, then trace `u4t.Y0` and inspect the `ldc1` service/DTO boundary.

### 2026-12-17T13:05Z — run #44 remains in JADX export; in-progress log endpoint unavailable

- Re-polled evidence workflow run `50058962564`, job `154324434103`: still `in_progress` at step 6 (targeted JADX export); steps 1–5 passed; DEX callgraph, redaction and artifact upload remain pending. Artifacts endpoint returned an empty list.
- Attempted to retrieve the live job log via `fetch_workflow_job_logs`; exact result: HTTP 404 Azure `BlobNotFound` (“The specified blob does not exist”). This is a log-availability failure while the job is active, not evidence that the workflow failed. Do not retry the unchanged log endpoint repeatedly; continue polling job/artifact status.
- No source or device changes.## 2026-12-17T14:10Z — Run #46 validated; Conduit caller audit #47 started

- DSH branch verified at `e680fbf2c26018d8b51b02bdc48d5160ea646758`; commit is documentation-only (`providers/chatgpt/PROGRESS.md`), source checkpoint compare shows no DSH implementation source/test/build/runtime changes. Current branch: `dsh-go-russian-integration`.
- Evidence repo `webmany1985-a11y/telefon-kanal`: Run #46 `50069310758`, job `154360303154`, SUCCESS; artifact `17123303631`, GitHub digest and downloaded ZIP SHA-256 both `7f2364ee31f4278ee8519ffdf8e82c9a0a84b99115df8c65b440540760a56b06`. ZIP integrity passed; original APK expected/actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files present; all 10/10 targeted source-index hashes matched; all 10 fallback JADX exports exited 0; independent scan of Java/text/log output found zero JWT-like, Bearer-value, OpenAI-key-like or access/refresh-token assignment matches.
- Run #46 source findings: `vav.j` is a host/scheme/port/path filter for HTTPS/443 `android.chat.openai.com` requests under `/backend-api` or `/backend-anon`; it is not an endpoint list. `vav.b` is on the conversation send path and adds `x-conduit-token` when supplied, alongside session/trace headers. `zbt` confirms the conversation request lambda passes the `fxu` request object to the HTTP execution layer and conditionally sets `x-conduit-token`. `dxu` confirms the `fxu` conversation request serializer includes `clientPrepareState`, `clientPrepareDispatch`, and `clientPrepareSource`. `mnw0` handles the prepare result and passes the returned string into `lau.a` for token/state handling; `w9u` carries two ints, a string, `fxu`, and a long. None of these files establishes the Conduit prepare URL/method/body/response DTO.
- Correction to the working hypothesis: `vav.e` is coroutine orchestration around an internal callback/dispatch path; its source alone is not the Conduit HTTP endpoint. The next required evidence is the `kav` caller and its callback/request dispatch types.
- Added read-only evidence workflow `.github/workflows/chatgpt-apk-conduit-caller-audit.yml` in `telefon-kanal`; commit `a243e698e68b6c74c3d50e32bc03bcf08f7cf834`; run #47 `50073002686`, job `154373195880`, was in progress at checkout when recorded. Targets: `kav`, `t651`, `kvu`, `xzb`, `fau`, `rau`, `kow0`, `i8x`, `j5u`, `rnb1`. No DSH source, build, runtime, device, app, account or settings changes; no live ChatGPT login or inference.
- Next: poll #47; validate artifact digest/ZIP/APK/source-index/redaction before inspecting output. Trace the concrete `kav` callback and only claim a Conduit endpoint when URL/method/body/response are source-confirmed.



### 2026-12-17T14:18Z — Corrected secure-grant storage gap after pinned Host audit

- Read pinned Host source ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442. Found SiwcStoreBridge.kt (blob f08ef37ae536e481248d8c3b302acd6a4afccf28) and siwc/store.mjs (blob c7275b74b5dd146395a90052a9cb24f0483c24bb): same-UID abstract socket, per-launch HMAC-SHA256 challenge, 64 KiB bounded grant, AES-256-GCM AndroidKeyStore key, AtomicFile under noBackupFilesDir, clear deletes key and ciphertext, save acknowledgement-loss readback.
- RuntimeController.kt blob 1df1a0e50f1bf790111946ab5aaaea51893f98a5 starts this bridge only when normal-mode appAuth overlay and SIWC files are written; publishes per-launch endpoint and closes on process exit/start failure. AppAuthGuest.kt blob 9fc751c2068f87368b491e066847eaf99a43df8c confirms SIWC files are separate optional modules.
- Precise correction: secure Android OAuth-grant storage exists, but it is hard-coded to one SIWC grant/file/key alias/endpoint namespace and only mounted for SIWC. No generic provider-scoped ChatGPT consumer grant backend is confirmed. Do not reactivate SIWC as the inference route or persist ChatGPT refresh tokens in plaintext $DSH_HOME/.credentials.yaml.
- Candidate: generalize the existing native vault/socket design into provider-scoped atomic grant records, with separate namespaces, rotation/logout and lifecycle/readback tests. Design only; no code change or test performed.
- Run #47 50073002686 / job 154373195880 remained in fallback JADX export at the last poll; continue polling and validate artifact before analysis.


### Scope clarification — pinned Host source vs DSH patch workspace

The AndroidKeyStore SIWC vault findings above are from the pinned upstream Host source commit 3b9fbbbb5953ad1afc383ddec16bd63bc02c3442 in ccch1mneyyy/dsh-go. The active webmany1985-a11y/qwen repository is a DSH patch/workflow workspace and its current tree does not contain those base app source paths. Therefore this is confirmed in the pinned upstream source reference, not yet independently verified in a built APK from the current qwen branch. Reuse requires checking the exact base revision used by the target DSH build and adapting the patch workflow; do not assume the vault is present in every installed/current build.


### 2026-12-17T14:19Z — Run #47 decompilation active; live log endpoint unavailable

- Re-polled evidence run 50073002686 / job 154373195880. Checkout, original APK verification, 11-DEX inventory, Java 17 and pinned JADX 1.5.7 setup all completed successfully; targeted fallback decompilation is still in_progress. Redaction and artifact upload are pending.
- One attempt to retrieve the active job log returned HTTP 404 Azure BlobNotFound: “The specified blob does not exist” at 2026-12-17T14:19:26.5859620Z. This is a log-availability failure, not evidence that the workflow failed. Do not retry the same live-log endpoint while the job remains active; poll run/job/artifact status instead.
- No DSH source/build/runtime, device, app, account or settings changes. No live ChatGPT account request or inference.


## 2026-12-17 — Run #47 caller/dispatch export validated; Run #48 callback implementation export active

- Run #37 `50037508146` / job `154250829530` was independently re-downloaded and validated: artifact `17108292130`, GitHub digest and ZIP SHA-256 `bc8040fa559c5f347ebe63de152edddb741b21b9c6521f5439f41a419d22658b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 13/13 source-index hashes matched; independent sensitive-pattern scan found 0 JWT/Bearer/OpenAI-key/access-refresh-token assignment matches. Existing `kav` source was already in this artifact; no need to repeat its export.
- Run #47 `50073002686` / job `154373195880` SUCCESS; artifact `17127080620`, GitHub digest and downloaded ZIP SHA-256 `0736467c2888f50005b081a70785667ff1c5769d118ee5263b2304c6cede72a2`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 10/10 source-index hashes matched; all 10 fallback JADX exports exited 0; redaction self-test 6/6 passed; 24 text files redacted; independent sensitive-pattern scan 0 hits.
- `kav` fallback source confirms it is a Function5 coroutine wrapper around `vav.e`; it forwards an external Function1 callback and does not contain an HTTP endpoint.
- `xzb` is an internal coroutine channel, not the HTTP client. `kvu` is a serialized internal data object with a boolean, two strings, `b821`, and `j5u`; `vav.e` sends it through the channel, then invokes Function1 to obtain `lic` and calls `lic.B`. This identifies the next concrete missing layer: the callback/function implementation and `lic` type.
- `t651` is a configuration/context object. Its constructor carries `com.openai.chatgpt`, app version `1.2026.342`, Build.DEVICE and the string `android.chat.openai.com/ces/v1`. This is not proven to be the Conduit prepare endpoint; do not infer URL/method from it.
- `kow0.M` builds `mnw0`, which creates the `zbt` conversation-send lambda and uses `vav.b`; this is the normal conversation send path, not proof of the prepare endpoint. `fau` pairs `w9u`/`q9u`; `rau` contains a returned string used in downstream token/state handling.
- The first active-job log retrieval for Run #47 returned HTTP 404 Azure BlobNotFound; after the job completed, the same log endpoint became available and confirmed all fallback exports, redaction self-test and artifact upload succeeded. Record the transient failure; do not repeat it.
- Run #48 workflow added to `telefon-kanal`: commit `1b789e35fbd542e022235ac0352b18093487a365`; run `50074626077`, job `154378889918`, in progress at fallback export. Targets: `mav`, `lic`, `kpz0`, `b821`, `mk1`, `fwu`, `gcr`.
- Next: validate Run #48 artifact and inspect `mav`/`lic` callback implementation. The Conduit URL, HTTP method, request body and response DTO remain unresolved. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — New HTTP-dispatch branch identified; Run #49 queued

- Re-read Run #46 vav source around static method d: it constructs u9v and v9v, then dispatches them through p5k1.l. Unlike vav.e (coroutine/channel/callback orchestration), this is a direct HTTP-client execution branch candidate. The endpoint and purpose are not yet established; this is a hypothesis requiring u9v/v9v/p5k1 source inspection.
- Added read-only evidence workflow in telefon-kanal: .github/workflows/chatgpt-apk-conduit-http-dispatch-audit.yml; workflow commit 271eeb1c52ab00d73ac9cf2b0dcf8aa7dfda016b; Run #49 50075331488 is queued. Targets: u9v, v9v, p5k1, plc0, lnb, c20, xsu, n9a, uav.
- Run #48 50074626077 / job 154378889918 remains in fallback export for mav/lic/kpz0/b821/mk1/fwu/gcr. Run #49 is separate and read-only; no DSH source/build/runtime or device/account/settings changes.
- Next: validate Run #48 when complete; inspect mav/lic for the vav.e callback path. Then validate Run #49 and inspect u9v/v9v for the direct HTTP request path. Keep both endpoint hypotheses open until concrete URL, method, body and response types are proven.


## 2026-12-17 — Run #48 callback implementation validated

- Run #48 50074626077 / job 154378889918 SUCCESS; artifact 17126831747; GitHub digest and downloaded ZIP SHA-256 `5604d98d04dfb38562f6d66b7ff5f0aa451239725e4044188d193766f8e4ca7b`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 7/7 source-index hashes matched; all 7 fallback JADX exports exited 0; redaction self-test 6/6 passed; 18 text files redacted; independent sensitive-pattern scan 0 hits.
- `lic` is a stream/control interface (Throwable/cancel/error state, `czb`, suspend `g(int, ...)`, boolean state), not an HTTP endpoint. `pdd0.B(lic, b0x0, continuation)` delegates to `u9g0.e` with a `com.openai.feature.conversations.impl.conversation.stream.a` consumer; this is stream consumption, not the Conduit URL.
- `mav` is a coroutine wrapper that constructs `lav` and calls `vav.c`; it does not expose a URL/method/body. `kav` remains a wrapper around `vav.e`, and `vav.e` sends `kvu` to the internal `xzb` channel before calling the external callback. This callback branch is orchestration/stream handling, not yet the HTTP prepare request.
- Run #49 50075331488 / job 154381368606 remains in fallback export for `u9v`, `v9v`, `p5k1`, `plc0`, `lnb`, `c20`, `xsu`, `n9a`, `uav`. This is the more direct HTTP-client candidate because `vav.d` constructs `u9v`/`v9v` and calls `p5k1.l`; still only a hypothesis pending source.
- Next: validate Run #49 artifact and trace its concrete URL/method/body/response. No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #49 slow; isolated request-builder fallback Run #50 queued

- Run #49 50075331488 / job 154381368606 remains in fallback JADX step 6 with no artifact. A single attempt to fetch its active job log returned HTTP 404 Azure BlobNotFound at 2026-12-17T14:29:51.2745486Z. As with Run #47, this is log availability, not workflow failure. Do not retry the active log endpoint; poll job/artifact.
- To avoid waiting on unrelated large helper classes, created a smaller read-only isolation workflow targeting only u9v and v9v: workflow commit daa394c3bad417e46d2b81dfb7f27f0e5c417a6f; Run #50 50076524657 / job 154385575442 queued. This is a reduced-scope fallback, not a replacement for the broader Run #49 evidence.
- No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.
- Next: collect Run #50 request-builder sources first if it finishes earlier; continue Run #49 independently and validate whichever artifacts arrive. Do not claim a Conduit endpoint until source proves URL, method, body and response.


## 2026-12-17 — Run #49 conversation-create branch excluded; Run #51 stream trace active

- Run #49 50075331488 / job 154381368606 SUCCESS; artifact 17127806606; GitHub digest and downloaded ZIP SHA-256 `7c6c2ea680d614d1d89d647dc3c09fcaa014e87ea22ce052ac5438a4de26cd52`; ZIP integrity passed; original APK SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 9/9 source-index hashes matched; all 9 fallback JADX exports exited 0; redaction self-test 6/6 passed; 22 text files redacted; independent secret-pattern scan 0 hits.
- `u9v` constructs a Ktor request whose relative route is `conversations`; it adds `Chatgpt-Project-ID` and `Chatgpt-Conv-Owner-ID` headers. `v9v` executes the request through the `qx9`/`p5k1` Ktor client wrapper and records timing/response details. This is conversation creation, not the Conduit token mint/prepare endpoint; the host/base path is not proven by this export.
- `uav` is a continuation that calls `vav.m`; `vav.m` delegates to `vav.g` and handles the `persisted_final_available` error. `xsu` is an internal stream loop. No Conduit token-minting route was found in these classes.
- Run #50 50076524657 / job 154385575442 SUCCESS; artifact 17127571162; downloaded ZIP SHA-256 `3af5ce533b073f86525e9cc732aec571ef796f924c70649e3c6e97bf869b6a76`; ZIP integrity passed; original APK hash matched; 2/2 source-index hashes matched; both fallback exports exited 0; independent secret-pattern scan 0 hits. It duplicates Run #49's u9v/v9v sources and adds no new findings; no repeated analysis needed.
- Re-downloaded prior Run #44 artifact 17120396721: ZIP digest `b4a8710ad66cc58724772d12c9ad6b78b269645f57f8b656da6f8a51de383a0a` verified; 18/18 source hashes, APK hash and ZIP integrity matched; independent sensitive-pattern scan 0 hits. Three auto JADX classes had exit 3 as already recorded; Run #45 fallback restored u4t and f5n0 successfully.
- Re-downloaded prior Run #45 artifact 17124087417: ZIP digest `a3db5ea97142aa0ee537e596feea4ef40bdd89f82629ca9f4a714644b037e75f` verified; 8/8 source hashes, APK hash and ZIP integrity matched; all 8 fallback exports exited 0; independent sensitive-pattern scan 0 hits.
- Run #51 stream preparation trace workflow commit `e270dbca8c7ea4f6bcb60adc11f294227aa43d99`; run `50077448660`, job `154388805889`, in progress at private evidence checkout. Targets: `lav`, `q9v`, `z7f`, `ta1`, `u93`, `qau`, `jvu`, `mod1`, `w031`. This traces vav.c's stream/callback path and response serializers, the next candidate for the token-bearing response.
- Run #49 active-log fetch had returned HTTP 404 Azure BlobNotFound at 14:29:51.2745486Z while running; after completion, log retrieval succeeded and confirmed all 9 exports, redaction self-test and artifact upload. No need to retry.
- Current open items: identify where the initial/rotated Conduit token is minted or emitted; confirm the exact request URL, method, body, response DTO/event and token rotation semantics. No DSH source/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #51 slow; smaller stream-callback isolation Run #52 queued

- Run #51 50077448660 / job 154388805889 has completed APK assembly/hash verification, DEX inventory, Java 17 and JADX 1.5.7 setup, but remains in fallback decompilation step 6 with no artifact yet. No failure conclusion; continue polling.
- Added reduced-scope read-only workflow to isolate the highest-value stream callback and token response classes: commit `09a2f392f6f6044c607a76e34bcbb7e8d0c9c268`; Run #52 `50077987974` queued. Targets: `lav`, `q9v`, `mod1`, `qau`. This is a focused alternative while Run #51 continues, not a replacement.
- Next: validate whichever artifact completes first; inspect `lav/q9v` callback path and `mod1/qau` response schema. Determine whether the token is returned as a stream event or minted by a separate request. Exact endpoint URL/method/body remains unresolved.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Run #53 token-response DTO isolation queued

- Run #51 `50077448660` / job `154388805889` and Run #52 `50077987974` / job `154390711585` both remain in fallback decompilation step 6 after APK/JADX setup; neither has uploaded an artifact yet. No failure conclusion; keep polling.
- Added a smaller DTO-only read-only workflow to bypass potentially large stream classes and identify the response field name: commit `2c4e500d3f16bdeec28e78bd3847a15661b534c4`; Run #53 `50078552519` queued; targets `mod1` and `qau` (the response wrapper and serializer for the one-string `rau` value handled by mnw0).
- This is a focused isolation while Runs #51/#52 continue. It is intended to determine whether the returned string is explicitly named as a Conduit token in the response schema; it does not by itself prove a separate prepare endpoint.
- Next: validate Run #53 artifact first if it finishes earlier; inspect serializer descriptors. Continue Runs #51/#52 and inspect lav/q9v for the callback path. Keep token issuance/rotation semantics unresolved until source confirms them.


## 2026-12-17 — Stream retry/callback path mapped; factory callers queued for export

- Run #51 `50077448660` / job `154388805889` SUCCESS; artifact `17126979199`, digest/ZIP SHA-256 `e955a39ae6bbe5461550f0f8e71498737dd98db24f980ba6ea514a8a9206f38d`; ZIP integrity, APK SHA-256, 9/9 source-index hashes and all 9 fallback exports verified; redaction self-test 6/6; 22 text files redacted; independent secret-pattern scan 0 hits.
- Run #52 `50077987974` / job `154390711585` SUCCESS; artifact `17127464941`, digest/ZIP SHA-256 `1f2b7723e0825dc979f0b6c23650d59de4046b468036619557f552739d37c22c`; ZIP integrity, APK SHA-256, 4/4 source-index hashes and all 4 fallback exports verified; redaction self-test 6/6; 12 text files redacted; independent secret-pattern scan 0 hits. It duplicates Run #51's lav/q9v/mod1/qau sources; no second analysis required.
- `lav` creates `kav` and invokes an externally supplied Function5 callback. `q9v` is retry orchestration: increments attempt count, invokes `l0u` and `lav`, and on exceptions sends a `kyu` retry/error event through the internal `xzb` channel. Neither is the HTTP request itself.
- `mod1` is a generic success wrapper containing an Object; `qau.serializer()` returns `pau`, so the actual serialized field names for `rau` are not in qau. `jvu.serializer()` returns `ivu`, so the kvu field names are likewise not in jvu. Run #53 isolated mod1/qau but did not expose the serializer descriptor.
- DEX callgraph from Run #44 resolves the two callers of `vav.h`: `b3t.invokeSuspend` and `l9c.invoke`. These are the next factory callers to inspect because vav.h accepts the Function5 callback that lav invokes. Run #55 targets these classes.
- Run #53 `50078552519` / job `154392704714` SUCCESS; artifact `17127584538`, digest/ZIP SHA-256 `fcfe75f572299530846e8772060482eacb0a5ba1bd51c8bbad42e1786a3fb926`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits. It confirmed mod1 is generic and qau is only the serializer provider.
- Run #54 serializer isolation commit `ec76fc761aeb4167177d809f35114b9b8c60b41f`; run `50078847105`, job `154393752149`, in progress at fallback export; targets `pau` and `ivu` to expose actual serialized field names.
- Run #55 callback factory audit commit `3686499348d11c263ce25078d2f1369fca5ba54c`; run `50079177664` queued; targets `b3t` and `l9c` to identify the Function5 callback implementations supplied to vav.h.
- Current conclusion: no confirmed Conduit token mint endpoint yet. vav.d is conversation creation (`conversations`); vav.b/zbt is conversation send with optional x-conduit-token; vav.c/e/lav/q9v are stream/callback/retry orchestration. The exact Function5 callback and token response serializer remain open.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Token response schema confirmed; stream-resume path distinguished

- Run #54 `50078847105` / job `154393752149` SUCCESS; artifact `17127929501`, GitHub digest/ZIP SHA-256 `9a5063677ffefcd14b312e1b9fd1c03a161ef3f7e2d747f8968221990edf1f84`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- `pau` serializer definitively maps the `rau` string to JSON property `conduitToken`. `mnw0` extracts `rau.a` from the successful result wrapper and passes it to `lau.a`; `zbt` attaches the stored value as `x-conduit-token` on the next conversation send. This strongly supports a response-token rotation flow; the exact route/method still needs confirmation.
- `ivu` serializer definitively maps `kvu` to fields `isResume`, `modelSlug`, `requestId`, `resumeTransport`, and `networkTimings`; `resumeTransport` uses the `b821` enum values WebSocket/Sse. Therefore the earlier vav.e/kvu branch is stream-resume metadata, not a Conduit prepare request body. `jvu`/`qau` are only serializer providers; `ivu`/`pau` contain the actual descriptors.
- Run #55 `50079177664` / job `154394919816` SUCCESS; artifact `17129335757`, GitHub digest/ZIP SHA-256 `ca918f4685e43139a5d6d787610106044ccacddd1f52d39615feb77f7cd58aea`; ZIP integrity, APK SHA-256, 2/2 source-index hashes and both fallback exports verified; redaction self-test 6/6; 8 text files redacted; independent secret-pattern scan 0 hits.
- Run #55 shows `b3t` constructs `gav` and calls `vav.h`; `l9c` variant 4 constructs `fav` and calls `vav.h`. These are the two callback factories supplying the Function5 callback. Run #57 exports `gav`/`fav` plus their helper closures.
- Run #56 HTTP method/route audit commit `7705fef6bea03b03c17805da130b3826e932522e`; run `50079711174`, job `154396805086`, in progress at fallback export. Targets `wrr`, `sf9`, `vjc0`, `aq91`, `rjc0`; intended to prove method and route builder for vav.b's `f` request.
- Run #57 callback implementation audit commit `29976328cf36777592c7ef47f03c43ecf22bf2e4`; run `50079919024`, job `154397550605`, in progress/checkout. Targets `gav`, `fav`, `e510`, `whu`, `hos`.
- Strong working model (not yet final): the conversation-send response contains `conduitToken`, which is stored and reused in the next request's `x-conduit-token` header. No separate token-mint endpoint is currently evidenced. Need confirm vav.b's HTTP method, full base URL/path, request/response semantics, and how the first response issues the token.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — Conversation prepare route path decoded; scheme/method still under verification

- Run #56 `50079711174` / job `154396805086` SUCCESS; artifact `17128283640`, GitHub digest/ZIP SHA-256 `d1655b4f71c329d97a428aab4e7b30091f6bfbbf275f1dba1aa1e528231027e2`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 10 text files redacted; independent secret-pattern scan 0 hits.
- `wrr.f` is the `MixedAuth` request feature flag, not an HTTP method. `rjc0.b` is a `zic0` method field; `vav.b` sets it to `zic0.c`. Method value remains pending Run #59.
- `zbt` calls `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends the `f` path segment; because mask `7` omits the optional scheme override, it leaves the existing request-builder scheme unchanged. `sf9.g` appends path segments `conversation` and `prepare`. Confirmed relative route: `/f/conversation/prepare`.
- The full base prefix/host is not yet fixed by this callsite. `vav.j` checks requests for host `android.chat.openai.com`, port 443, and base path `/backend-api` or `/backend-anon`; this establishes the accepted base prefixes but not which one the active client selects. Do not yet write a definitive `wss://` URL or assume a WebSocket handshake.
- Run #57 `50079919024` / job `154397550605` SUCCESS; artifact `17129020971`, GitHub digest/ZIP SHA-256 `9c742115b3243fcfdddb35886b590e51b8614b5ea852ab7ea4311b640ff0b41d`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- Run #57 shows `fav` invokes `vav.b` (the send/prepare route with the `x-conduit-token` header), while `gav` invokes `vav.f` (the separate resume path). This aligns `kvu`'s `isResume`/`resumeTransport` metadata with stream resume, not token issuance.
- Run #58 WebSocket scheme/base URL audit commit `7c8ce4a192a96ffc0c5d9f3236b013bb44f60ed4`; run `50080685882`, job `154400301514`, in progress at fallback export. Targets `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`.
- Run #59 request method enum audit commit `dddc5b8ca185743cd7eb18e236c597430c93c565`; run `50081004557`, job `154401431633`, in progress at checkout. Target `zic0` to decode `zic0.c`.
- Current strongest model: request path `/f/conversation/prepare`; request builder sets `x-conduit-token` from stored state; successful response carries JSON field `conduitToken`, which `mnw0` stores for the next send. The path is confirmed, but scheme, HTTP method/upgrade semantics, selected base prefix and exact response event framing remain pending.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — POST method confirmed for conversation prepare route

- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits.
- `zic0` is the HTTP method value class; static field `zic0.c` is explicitly `POST`. `vav.b` assigns `rjc0.b = zic0.c`, confirming POST for the `vav.b` request.
- `zbt` invokes `vjc0.b(rjc0, "f", sf9.g, 7)`. `vjc0.b` appends `f`; `sf9.g` appends `conversation` then `prepare`. Combined with `zic0.c=POST`, the source-confirmed request is **POST `/f/conversation/prepare`**. The body is the `fxu` conversation request; the optional `x-conduit-token` header is attached by `zbt`.
- The response path yields `rau` whose serializer field is `conduitToken`; `mnw0` extracts it from the successful result and stores it in `lau`, and `f5n0` retrieves that stored value for the next send. This is a source-confirmed token return/store/reuse cycle. No separate token-mint endpoint is evidenced.
- `vjc0.b` call mask 7 leaves the request-builder scheme unchanged; `wrr.f` is MixedAuth, not a method. Therefore scheme and selected base prefix still require Run #58. `vav.j` checks `android.chat.openai.com:443` with base prefixes `/backend-api` or `/backend-anon`; do not claim a definitive full URL until the base client is inspected.
- Run #58 `50080685882` / job `154400301514` remains in fallback export for `ywd1`, `py61`, `wwd1`, `xwd1`, `rgc0`; it should resolve scheme/base URL selection.
- Validation note: one local optional secret-regex scan command had a Python quoting SyntaxError; it was rerun with simpler patterns. ZIP integrity, APK hash, source-index hash and the corrected JWT/Bearer/OpenAI-key scan all passed (0 matches). No source-analysis result was affected.
- Current protocol model: POST `/f/conversation/prepare` (full base URL pending), `fxu` body, optional `x-conduit-token` header; streamed/structured response contains `conduitToken`; persist per conversation and send it on the next request. Exact base URL scheme/prefix and first-request/no-token behavior remain to be verified.
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17 — HTTPS POST confirmed; WebSocket interpretation rejected

- Run #58 `50080685882` / job `154400301514` SUCCESS; artifact `17127749883`, GitHub digest/ZIP SHA-256 `02d204bbe3ff3a6109aa69a78bdcf1d393154bc60ea6cc17e16aa2eaa3af690c`; ZIP integrity, APK SHA-256, 5/5 source-index hashes and all 5 fallback exports verified; redaction self-test 6/6; 14 text files redacted; independent secret-pattern scan 0 hits.
- `ywd1` explicitly maps `http`→80, `https`→443, `ws`→80, `wss`→443. `vav.j` compares the request scheme with `ywd1.d` (HTTPS), requires port 443 and host `android.chat.openai.com`, and accepts base paths `/backend-api` or `/backend-anon`.
- This rejects the earlier WebSocket interpretation for the prepare call: `vjc0.b` is invoked with mask 7, so it leaves the existing scheme unchanged; `vav.j`'s matching scheme is HTTPS. Combined with `zic0.c=POST`, the supported protocol is HTTPS POST, not a WebSocket handshake. The stream response is consumed by the Ktor HTTP client path.
- `wwd1` is the Ktor URL builder and defaults to `http://localhost` when unconfigured; `rgc0` is the Ktor client wrapper. These files do not themselves hardcode the final service base URL. The exact selected base prefix remains pending the DefaultRequest/client configuration audit in Run #60.
- Run #59 `50081004557` / job `154401431633` SUCCESS; artifact `17128289572`, GitHub digest/ZIP SHA-256 `c7c843b5d8165733e21c7438c425de1d00968871d120c18d03c22a9d40d5729a`; ZIP integrity, APK SHA-256, 1/1 source-index hash and fallback export verified; redaction self-test 6/6; 6 text files redacted; independent secret-pattern scan 0 hits. `zic0.c` is explicitly `POST`.
- Confirmed route/method at this stage: HTTPS POST `/f/conversation/prepare`, host filter `android.chat.openai.com:443`, base prefix accepted as `/backend-api` or `/backend-anon`. The authenticated consumer route is expected to use `/backend-api`, but the actual selected prefix has not yet been confirmed from the client default URL config.
- Run #60 default client base URL audit `a1933f3acf9ddb77fa20447d45048aa0a7312617`; run `50081785211`, job `154404217355`, in progress at private evidence checkout. Targets `xgc0`, `yjc0`, `qkc0`, `flc0`, `kjc0`, `cke1` to identify the base URL and prefix selection.
- Correction: earlier partial wording described the route as WebSocket. That was premature; source now supports HTTPS POST with streamed response. Keep SSE/stream framing distinct from WebSocket resume metadata (`kvu.resumeTransport`).
- No DSH implementation/build/runtime or device/account/settings changes; no live ChatGPT login/inference.


## 2026-12-17T15:11:14Z — Run #60 closed; local stream-cancellation evidence revalidated

- Full append-only checkpoint: `docs/session-log/2026-12-17-chatgpt-continuation-151114Z.md`.
- DSH branch HEAD before this documentation update: `f33678a29815c5a143ba8c923959ee6f289dd78f`; compare from source checkpoint `c5540fa4c9ed07911be6707217d38888d3383ec9` shows documentation/progress-only changes and no DSH source/test/build/runtime modifications.
- Run #60 `50081785211` / job `154404217355` SUCCESS; artifact `17129077260`, SHA-256 `b1bbe65bcd172fe17e573307e7d2b26307399f32843c9ed2aec0320260d2ce4f`; APK identity, ZIP, 6/6 source hashes, redaction and independent strict secret scan passed. Its targets were tracing spans/registry and a Ktor URL value class, not the client DefaultRequest configuration; it did not resolve URL selection. Do not repeat this target set. Native host and `/backend-api` prefix were already established by separate source evidence.
- Run #23 `49892544896` / job `153757087883` artifact `17046997135`, SHA-256 `e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8`; ZIP/APK identity and 46/46 source hashes passed; independent strict scan 0 hits. `u4t.I0` cancels/replaces the existing stream coroutine job locally; `ConversationStreamingService` uses a 20-minute keepalive timeout and is stopped on stream completion. No remote cancel endpoint was identified in the inspected exports; do not generalize this to the whole app.
- The `POST /f/conversation/prepare` + `conduitToken` mechanism is short-lived per-conversation preparation, distinct from account OAuth refresh and from the main `POST /backend-api/f/conversation` generation route.
- No DSH source or device/account/settings changes; no live ChatGPT auth/inference. No DSH source CI run because only documentation was added.
- Next: trace cancellation through `h1t` → `pdd0.B` / `lic` → Ktor request/task and distinguish local HTTP/SSE abort from a separate remote cancel API; map stream resume/terminal events.


## 2026-12-17T15:23:30Z — SSE reader and Ktor cancellation boundary

- Full evidence and exact hashes: `docs/session-log/2026-12-17-chatgpt-stream-cancel-152330Z.md`.
- Run #61 `50085819548` / job `154418455987` FAILURE is a workflow-script defect: target `f0t` is marked DONT_GENERATE; the script then ran `find` on a nonexistent auto-output directory under `set -euo pipefail` and exited before remaining targets/source-index. Artifact `17130904299` still uploaded and contains valid `pdd0`, `u9g0`, `h1t` sources. APK hash, ZIP integrity, redaction and strict secret scan passed; 3 source hashes independently computed. Do not treat this as APK/DSH failure.
- `pdd0.B` delegates to `u9g0.e`; `u9g0.g`'s bytecode-oriented decompilation shows a line-based SSE reader: `event:`, `data:`, `data: [DONE]`, JSON/delta decoding, EOF/error check through `lic.h()`/`lic.c()`. JADX's method body is partially unrecoverable due RegionMakerVisitor StackOverflowError; mark as partially recovered, not a clean decompile.
- Run #49 `plc0` source: HTTP request executes through `rgc0.c` inside coroutine; cancellation exceptions propagate; completion cleanup cancels the Job, obtains `lic` from `ikc0.b()` and invokes `jcr.l(lic)`. Callgraph shows `jcr.l` invokes `lic.b(Throwable)`; exact implementation pending Run #62. Strong evidence for local coroutine/stream cleanup, not a remote cancel endpoint.
- Run #62 `50087018628` / job `154423233413` is in progress at `jcr/ikc0/czb/tgc0/rgc0` export. Run #63 `50087457395` is queued for corrected `z7f/k1t` export; workflow fix commit `0565dc26e75ab7fa953976c4e8f48c3a8e86a307`.
- No DSH source/build/runtime or device/account/settings changes; no live ChatGPT auth/inference. Next: validate Runs #62/#63 and close local HTTP/SSE abort semantics; remote cancellation remains unproven.


## 2026-12-17T15:26:56Z — Ktor cancellation proof confirmed

- Full hashes and source evidence: `docs/session-log/2026-12-17-chatgpt-ktor-cancel-152656Z.md`.
- Run #62 `50087018628` / job `154423233413` SUCCESS; artifact `17133321134`, ZIP SHA-256 `de0ae8d9ae11e1ebc6bc1fbcc734ea01ed77200fffc094a0b568970bdc5aa5c1`; APK identity, ZIP integrity, 5/5 source hashes, redaction 6/6 and strict secret scan all passed.
- `ikc0` = Ktor HttpResponse abstraction; `tgc0` = HttpClientCall wrapper; `rgc0` = Ktor HttpClient pipeline. `plc0` executes the HTTP request in a coroutine and cancels its Job on cancellation/exception; it then calls `jcr.l(lic)`. Exact implementation: `jcr.l` invokes `lic.b(new IOException("Channel was cancelled"))`. The SSE reader observes this through `lic.h()`/`lic.c()`.
- Confirmed local chain: coordinator Job cancellation → request coroutine/Ktor context cancellation → stream channel gets IOException. No separate remote/server cancel endpoint was found in the traced path; server-side stop remains unproven.
- Run #63 `50087457395` / job `154426558450` is in progress at `z7f/k1t` export. No DSH source/build/runtime or live ChatGPT requests.


## 2026-12-17T15:46Z — Conduit prepare caller-chain continuation

Full source and artifact verification: `docs/session-log/2026-12-17-chatgpt-conduit-prepare-callsite-1546Z.md`.

- Re-read the approved provider roadmap, ChatGPT execution plan, active task, integration decision, gap matrix, continuation ledger and provider progress. Continued only the ChatGPT token/auth source audit; did not inspect the pending cancellation auxiliary artifact or switch provider.
- Revalidated source artifacts #38/#41/#45/#46/#47/#55. ZIP integrity and pinned APK identity passed. Selected source-index hashes for `h1t`, `lau`, `f5n0`, `mnw0`, and `zbt` independently match their indexes.
- Confirmed `kow0.Q` calls `lau.p(fxu,...)` to reserve a local prepare attempt; when a `fau` reservation is returned it calls `kow0.M`, which constructs and executes `mnw0`.
- `mnw0` builds `zbt`; `zbt` is the request builder for HTTPS POST `/f/conversation/prepare` with `fxu` body and optional existing `x-conduit-token`. Successful response `rau` serializes its string as `conduitToken`; `mnw0` passes that string to `lau.a` to complete the reservation.
- `h1t` registers pending `eau/p9u` state for the main submission. `f5n0` consumes it through `lau.l`; context and reservation are checked, and `lau.m` extracts `conduit_uuid` from the returned JWT. Single-use duplicate use is rejected. The header value is the extracted UUID, not the complete JWT. If no tracked prepare is available, the main callsite uses its explicit fallback string.
- The prepare endpoint is separate from main generation `POST /backend-api/f/conversation`. Conduit state is not OAuth access/refresh state and is not DPoP.
- New evidence workflow in `webmany1985-a11y/telefon-kanal`: file `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml`; commits `4b5e8b11135b3d185cc82d3ca5b12f52bf223d6b` and `e24a52ba56f9a1e1c9005ca14d079993012462bb`. Run `50092613515` / job `154442562345` has passed APK verification, DEX inventory, Python and Androguard setup; xref analysis is still in progress. Duplicate run `50092689063` is pending; do not repeat analysis.
- Next exact step: validate the DEX xrefs for `kow0.Q/M` and `lau.p/e/j/l/m/k/q` to identify the actual prepare trigger and its order relative to main submission. Then proceed to the separate account OAuth/DPoP token chain. No DSH implementation/build/runtime, device/account/settings, or live ChatGPT requests changed.


| 2026-12-17T19:40Z | Completed focused OAuth/DPoP refresh audit; corrected invalid_grant retry interpretation | Evidence run #25 50137938608/job 154602405863 SUCCESS; artifact 17154789520, ZIP SHA-256 89577fceaf080925cb9934a6482aa270fbf6058e0560296730897d13cd53ffc1. ZIP/APK hash/11 DEX/16 of 16 source-index hashes passed; redaction self-test 6/6, 40 text files redacted, independent JWT/Bearer/OpenAI-key/PEM scan 0 hits; callgraph exit 0. iy2 is DPoP signing coroutine; p171 carries KeyPair/signing bytes/context; jan1.n signs; l171 builds compact signed value; qby0 header defaults typ=dpop+jwt and alg=ES256. zvz0/xvz0 confirm refresh request fields clientId/refreshToken/grantType=refresh_token; p68.g posts to auth.openai.com/oauth/token. p68.i allows a 400 invalid_grant to enter bounded HTTP-Date skew correction retry when server/client skew exceeds 30s/300s; this is not proof of root cause for any observed invalid_grant and corrects earlier categorical wording. z5j1 confirms DPoP key-provider failure mapping, not complete persistence/logout lifecycle. Next targets py2/gax/oy2/jan1/jy2/k68/oby0/rby0/yhc1/sn8/hg81/zp/ob8/vnw. Follow-up workflow definition prepared in evidence repo but no run was started/observed because connected GitHub tools expose no workflow-dispatch action. DSH source/build/runtime/device/account/settings unchanged; no live ChatGPT login/inference. Details: docs/session-log/2026-12-17-chatgpt-oauth-dpop-followup-1940Z.md. |