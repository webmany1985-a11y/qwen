# 2026-12-16 — Official ChatGPT Android APK audit checkpoint

## Provenance
- DSH repository webmany1985-a11y/qwen, branch dsh-go-russian-integration.
- Parent HEAD before this documentation commit: 06248a060fda0f3d91a06b6b62576a94a02236c2.
- Workflow #1536 / run 49670323912 on that exact SHA: SUCCESS; this is source/CI evidence only.
- Audit bundle /mnt/data/chatgpt-original-apk-audit.zip: 41 files, 561607 bytes; extracted reports in /tmp/chatgpt_audit. Raw base.apk and DEX are not currently present in this workspace.
- Package com.openai.chatgpt, version 1.2026.342, versionCode 2634224, minSdk 32, targetSdk 37.
- Signature report: v3 verified, one signer, certificate SHA-256 b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c. Do not confuse this with the App Links fingerprint.
- Previously recorded base.apk size 106037336 bytes and SHA-256 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; revalidate after reassembly in the current analysis workspace.

## Manifest
- Application class com.openai.chatgpt.app.MainApplication; launcher com.openai.chatgpt.MainActivity, exported=true, launchMode=1.
- networkSecurityConfig declared.
- Deep links include chatgpt:, com.openai.chat://auth with /logout, /ext_callback, /email_verification, separate Codex links and verified HTTPS chatgpt.com links. Callback dispatch not yet traced end-to-end.

## Auth/client structures
- ib8.java: authorization URLs auth.openai.com/api/accounts/authorize and auth.api.openai.org/api/accounts/authorize; scopes openid/email/profile/offline_access/model.request/model.read/organization.read/organization.write.
- Serializers expose clientId, redirectUri, authSessionLoggingId, subjectToken, subjectTokenType, audience, grantType, oauthClientId, postAuthUrl, oauthStateId and token. Exact app OAuth client ID and its callsite are unresolved.
- t651.java includes package/version/device metadata and android.chat.openai.com/ces/v1; endpoint purpose is not classified.
- Play Integrity Standard API references exist; payload categories include body_integrity, codex_remote_attestation, play_integrity_cookie, conversation_message, user_verification_enrollment and voice_status. Enforcement/binding is not proven.
- String scan hits: OAuth/redirect 175; OpenAI endpoints 96; integrity/challenge 54; client identity 267; request headers 165. These are hits, not unique endpoint counts.
- JADX processed 21856 / 60940 classes (~35%) then ended with 110 errors. Full multidex decompilation is incomplete.

## Unresolved
DEX count/content; exact client ID; complete OAuth/PKCE/callback/token exchange; secure credential storage; refresh/expiry/revoke/logout; inference endpoints and payloads; streaming/cancellation; quota attribution; exact Play Integrity enforcement; DSH reusable architecture.

## Next
Reassemble/retrieve base.apk and splits read-only; verify SHA/signature; enumerate every DEX; disassemble/decompile per DEX; map auth/token/session and chat network callsites. Then build DSH gap matrix. No provider source changes until that audit and comparison are complete.

## Superseding per-DEX source review — run #6 completed, expanded run #7 pending

Evidence repository: webmany1985-a11y/telefon-kanal, main.

### Run #6 artifact provenance and validation

- Workflow run 49795475164 (#6), job 153413661334, source commit cc5203cdb06ca398b9d1c39512acd166dd3befb6: SUCCESS.
- Artifact ID 17000352607, name chatgpt-per-dex-audit-cc5203cdb06ca398b9d1c39512acd166dd3befb6.
- Downloaded artifact: 4,250,846 bytes; SHA-256 1752bfbd28450507e48ca6ac865a5f65057c283bab427983161fc93f8983b267.
- Base APK SHA-256 revalidated as 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; ZIP integrity passed; 11 DEX extracted.
- JADX 1.5.7 generated 89,554 Java files across 11 DEX. Per-DEX counts: classes 8,726; classes2 8,598; classes3 7,968; classes4 8,619; classes5 11,938; classes6 10,548; classes7 10,906; classes8 11,185; classes9 8,570; classes10 2,345; classes11 151. First nine DEX returned nonzero exit codes (classes3 exit 1, the other eight exit 3) while still emitting source; classes10/11 exited 0. Treat the result as broad but imperfect decompilation, not complete method recovery.
- Priority export contains 2,760 Java sources: 109 high-priority matches plus 2,651 selected medium-priority matches (up to 250 per DEX). This is a bounded source subset, not the complete 89,554-file tree.
- Every one of the 2,760 source hashes in auth-source-index.txt matched the extracted file; zero mismatches.
- Redaction self-test passed all six cases. The workflow redacted 92,330 text files before artifact upload. The artifact contains 2,776 files. A separate scan of the exported artifact found zero JWT-like values, long Bearer values, or obvious access/refresh-token assignments; this is a pattern scan, not a proof that every possible secret form is absent.
- The previous checkpoint statement that run #6 was still in progress is superseded by this result.

### Confirmed source findings from the corrected priority export

1. OAuth authorization configuration and request construction:
   - ib8.java contains the primary authorize URL https://auth.openai.com/api/accounts/authorize, a second auth.api.openai.org URL string, and scopes openid, email, profile, offline_access, model.request, model.read, organization.read and organization.write.
   - z68.java constructs ib8 using t9h.e as the client_id source and creates a package-derived callback URI in the form {packageName}://auth.openai.com/android/{packageName}/callback. The t9h class itself was not in the run #6 export, so the exact client ID remains unresolved.
   - zsq0.java builds an authorization-code request with client_id, redirect_uri, response_type=code, S256 code challenge, random state and nonce, audience https://api.openai.com/v1, scopes, app-version/locale/device metadata and optional workspace/reauth fields. When its app-hash option is enabled, app_hash is derived from the installed package name and signing certificate. This proves the client sends package/signing-derived identity metadata conditionally; it does not prove server enforcement.
   - WebAuthenticationActivity and WebRedirectActivity implement browser/custom-tab launch and redirect handling. WebAuthenticationActivity checks returned state and the configured redirect URI and maps cancellation/authentication errors. The manifest checkpoint separately records com.openai.chat://auth paths; the relationship between that manifest route and the package-derived callback above still needs reconciliation.

2. Token exchange and ID-token validation:
   - vdp0.java sends a TokenExchange request to oauth/token through a request serializer and then validates the returned account/session.
   - The flow checks ID-token nonce and requires the account ID to match the initiating/current account before storing the login.
   - v6j1.java validates issuer https://auth.openai.com, subject, audience, authorized party when applicable, expiration and issued-at.
   - The exact token request serializer/body and the underlying network client were not included in the run #6 subset; these are targeted for run #7.

3. Credential and DPoP handling:
   - ci8.java identifies itself as AuthStorage and coordinates per-account credential records.
   - di8.java names the stored Auth0 fields: access token, ID token, refresh token, token type, scope, expiry/cache timestamps, user ID, key-pair alias, auth-session logging ID and client ID. It also tracks pending credential deletion and workspace tokens.
   - ci8.java recognizes DPoP token type/key aliases and resolves a stored signing-key alias through a separate key provider. This establishes DPoP-aware credential handling, but not the complete encrypted-storage implementation or refresh/revoke/logout state machine.
   - z5j1.java is an Auth0WebLogin coordinator and maps Play Integrity failures, missing credentials and DPoP signing-key failures into auth errors.

4. Distinct integrity mechanisms:
   - com.openai.integrity.impl.g is a Play Integrity Standard API token generator.
   - dgt.java is ConversationIntegrityTokenGenerator. It serializes a kk11 parameter object, hashes the serialized representation, asks the Play Integrity generator for a token, and caches/validates/refreshes the result. The exact inference request or endpoint that consumes this token is not yet proven.
   - com.openai.valdi.integrity.b implements DeviceIntegrityService. It obtains a genuine Standard Integrity token, POSTs it to /backend-api/playintegrity, then requests /backend-api/sentinel/chat-requirements, and processes the returned _playintegrity cookie. The requests include bearer/account/device/client metadata and the app's internal package identifier. This is a concrete client callsite; it is not permission or evidence to fabricate an integrity token.
   - vmd.java restricts device-integrity requests to trusted first-party HTTPS origins and constrains _playintegrity cookie domain/path. It also hashes account ID, device ID, optional conversation ID and parent-message ID into a request-context digest. These are client-side binding rules; server-side enforcement still needs independent evidence.

5. Redirect and streaming behavior:
   - x9e.java removes OAI-client-session before redirect processing and only re-adds it for selected internal redirects. It marks internally managed redirects and strips ChatGPT-Account-ID / ChatGPT-Residency-Region on redirects not accepted by the internal redirect policy.
   - com.openai.feature.conversations.impl.conversation.stream.a parses handoff metadata including resume_sse_endpoint and subscribe_ws_topic and raises StreamHandoffException to signal a handoff away from the initial SSE stream. The actual resume URL, WebSocket protocol, event schema, cancellation and reconnection behavior are not yet traced.
   - vmd.java and w4k0.java contain conversation/sentinel path allowlists, not proof of the main message-send callsite. DEX strings alone do not establish an inference route or request schema.

### Key source hashes (redacted source text)

- classes/defpackage/ib8.java — cc6f92077df0c507b2203946019860ced44fe98a0748a7ad0659a0743d932151
- classes4/defpackage/z68.java — 705a6a3f35e6268d8013841d30835bc096e0e84c204ca760c7e513866e5f3244
- classes/defpackage/zsq0.java — 7a97d275d5607c99b8da531b68f224c2047fc722f278acbe903424ad4f19a30f
- classes7/defpackage/vdp0.java — 45e6cf3f72493a52fbec7d7850d3921789bd3cc684fbc6be6b3fa21a9160c41d
- classes/defpackage/v6j1.java — 98ae93033c76b4dec546e11875d8426001e24c64201d5f2de077390993f188cd
- classes/defpackage/ci8.java — becde106072ba46bb101eefe94cbfaf78328682f73cba021db9c63a1791b0e46
- classes/defpackage/di8.java — ae7ac1a9490ad3ef64119e61d75d9aa3b461f72d71adc4ea5a3177706a2e7da6
- classes2/com/openai/integrity/impl/g.java — 7308cbdda0a2868518c4fe5ddcf8e54909bb851e659e70992a606f50c1834367
- classes/defpackage/dgt.java — f904bee53c91a0c975bdadc4c39cb4ecead578dc633594f63ac2c9a28f88b701
- classes8/com/openai/valdi/integrity/b.java — c5afe95699196f0e999c476ee1f1047dbb7d6f33316a76fb662c12dcaab6e5aa
- classes4/defpackage/vmd.java — 85e289037e70a552f7b77325ddcd65f5f423c59476b6aaa176fe6adabebf300b
- classes/defpackage/x9e.java — d34268cbba8532392b17e6d15f489c6d22affea9511d98f01803ea315e58c3d3
- classes5/com/openai/feature/conversations/impl/conversation/stream/a.java — ab3e8ddf74a1c684a0b2f1cb819ceaa59329bf4bd102af9c6071838977535365

### DSH comparison and next work

- DSH remains at the same provider seam previously audited: one DSH-owned conversation, session-scoped model switching, shared Tool Gateway and provider/account boundaries. No official ChatGPT consumer adapter exists in providers/chatgpt yet; the folder is documentation only.
- Existing Codex subscription route is not ChatGPT Free. Existing Anonymous and SIWC code remains historical and excluded from this task.
- No DSH application/provider source was changed in this audit. DSH branch at the start of this review was 6a1f4e8d322bc0e570e7a2ab56ba8af0be3263fb. The two commits since the prior source-seam checkpoint changed only DSH-SESSION-LEDGER.md and providers/chatgpt/PROGRESS.md. The latest DSH CI success is run 49670323912 on older SHA 06248a060fda0f3d91a06b6b62576a94a02236c2; it does not validate current HEAD. Current HEAD has no combined status checks.
- Next export run #7 was started with a dependency-aware exporter. Evidence-repo commits: exporter script fddbc0b1beee6d684e695e177dff4a4e624cebca; workflow update 29ae22bcb0faf557d2dcfa33cf263e40bb3a88c1. Run 49803958202 / job 153443036248 was in progress at last poll, still on per-DEX JADX. It is intended to include t9h, bg8, xep0, md8, py2, t651, pdd0, kk11 and relevant com.openai auth/network/conversation packages.
- The legacy full-APK export workflow had a malformed DEX inventory block with an upload step spliced into a shell block. Its automatic push trigger was disabled and the DEX inventory command repaired in evidence-repo commits 724f2bf6ad58f1ac68f279c43b044caa35d9f2ba, b1b369f89804edc9c6ecfcfbeedf1662f78e6100 and 1579b31199d23dfc4a4397cc9263c5326b15b288. It is now manual-only; the per-DEX workflow is the active audit.
- Two legacy export workflow push runs (#30 and #31) failed with no job records exposed. The malformed workflow was confirmed by read-back; do not claim a more specific runner failure cause without logs.
- Next: inspect run #7 artifact and trace the missing client-ID config, token request serializer/network client, credential backend/DPoP key provider, conversation request construction, integrity-token transport, stream handoff/cancel, account entitlement/model catalog and quota. Build the evidence-backed Official App → DSH gap matrix before implementing the provider adapter.


### Supplemental usage-route observations from the same run #6 export

- classes3/defpackage/yrp.java contains a concrete request construction for wham/usage and sets OAI-App-Brand: chatgpt. This is a real usage-related request callsite, not merely a DEX string. The response schema, caller, fields, reset semantics and mapping to the account's Free quota have not yet been traced; do not claim quota attribution from this alone.
- classes7/defpackage/u7y.java contains a separate request to wham/rate-limit-reset-credits/consume with a typed request body. This appears to be a rate-limit-reset-credit action, not proof of the normal message usage endpoint or remaining quota.
- classes2/defpackage/w4k0.java and classes4/defpackage/vmd.java contain conversation/prepare and conversation path allowlists for cookie/route handling. They do not establish the main inference request callsite.
- Source hashes: yrp.java 19c2b59b48dc600c85ea1966d22576af5716b773c56364ed28f6b525c3e45bf7; u7y.java 0bf70bff50f51c2cb7d3d94d851f46d49da1c1058053438ce83be1d5f308b0a6.


## 2026-12-16 — Manifest/signing artifact independently inspected; run #7 exporter failure diagnosed

### Manifest and signer evidence (run #2)

Downloaded and inspected evidence artifact from manifest workflow run 49806690548, artifact ID 17003318679 (chatgpt-manifest-audit.zip, 47,604 bytes).

- base-verification.txt confirms expected and actual base APK SHA-256 both equal 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0.
- badging.txt: package com.openai.chatgpt, version 1.2026.342, versionCode 2634224, minSdk 32, targetSdk 37.
- WebRedirectActivity is exported and has a VIEW/DEFAULT/BROWSABLE intent filter with scheme com.openai.chatgpt, hosts auth0.openai.com, auth0-dev.openai.com, auth.openai.com, auth.api.openai.org, and pathPrefix /android/com.openai.chatgpt/callback. Combined URI form for the primary host is com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback. This exactly matches the package-derived callback pattern found in z68.java.
- A distinct app-link filter registers scheme com.openai.chat, host auth, paths /logout, /ext_callback, /email_verification; separate Codex deep link is com.openai.chat://codex/open. Do not conflate this with the OAuth callback.
- Base APK and all three supplied splits (arm64_v8a, ru, xhdpi) pass apksigner verify with v3 signature. All four report the same signer certificate SHA-256 b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c. SourceStamp also verifies. The cert fingerprint is not the Android App Links fingerprint.
- The previous message's callback summary is supported by the actual manifest artifact. It is now reconciled with the OAuth constructor rather than merely inferred from DEX strings.

### Run #7 exact exporter failure and repair

- Expanded per-DEX run #7 49803958202, job 153443036248, completed FAILURE. APK assembly/hash/ZIP validation, extraction of all 11 DEX, Java/JADX setup and per-DEX JADX completed. Export step failed at .github/scripts/chatgpt_apk_source_export.py:147:
  ValueError: not enough values to unpack (expected 3, got 2).
- Root cause: dependency keys were stored as (dex_name, relative_path) pairs but unpacked as three values. This is a confirmed Python logic defect, not APK corruption, authentication, entitlement or JADX setup.
- Fixed in evidence repository webmany1985-a11y/telefon-kanal commit 1674c0b6db0f46fd54ee0371167adf9020e688da, blob 9b8c7cbf3e5f78026d8eff35f07c7971f050c980. The exporter now retains a key→source-path mapping and retrieves the path using the two-part key.
- Run #7 uploaded only a 13,126-byte partial artifact (ID 17005483591, digest 12849766555bafafd56bb6e282fe3274eef4677e1d75fa157dc36b565ae6a421) containing DEX inventory, decompilation summary and JADX logs. It did not contain auth-source-index.txt or exported source files. Do not treat run #7 as a successful dependency export.
- Active rerun #8: 49811473424, job 153469376972, head 1674c0b6db0f46fd54ee0371167adf9020e688da. APK verification, DEX extraction, Java and JADX setup passed; per-DEX decompilation is in progress. A live log fetch at 13:49:07Z returned 404 BlobNotFound; this is only a log retrieval failure, not a workflow failure. Poll job status; do not infer a hang.
- Legacy full-APK workflow .github/workflows/chatgpt-apk-export.yml is now removed from active workflows and preserved byte-for-byte as archive/workflows/chatgpt-apk-export.yml.disabled (same blob SHA 5f49689f016a398252adcd9ff64e0a7e7c063cd5). Active read-only audits are the per-DEX workflow and manifest/signing workflow. Archive rationale is in archive/workflows/README.md.

### DSH status

No DSH app/provider source was changed. No live ChatGPT Free inference, device installation, account login or phone setting change was performed. DSH provider adapter remains absent; the official-app-to-DSH gap matrix is still pending completion of the expanded source export and targeted callsite review.


## Superseding run #7 / run #8 checkpoint — 2026-12-16T13:56Z

Run #7 49803958202 / job 153443036248 completed FAILURE on SHA 29ae22bcb0faf557d2dcfa33cf263e40bb3a88c1. It decompiled all 11 DEX and emitted 89,554 Java files, but source export failed at line 147 of chatgpt_apk_source_export.py: the code unpacked a 2-tuple into three variables. Exact exception: ValueError: not enough values to unpack (expected 3, got 2). The uploaded artifact ID 17005483591 is only 13,126 bytes / 14 diagnostic files; SHA-256 12849766555bafafd56bb6e282fe3274eef4677e1d75fa157dc36b565ae6a421. It contains no priority source bundle. Redaction self-test passed 6/6; 89,568 text files were redacted after the export step failed.

Correction was committed to the evidence repository as 1674c0b6db0f46fd54ee0371167adf9020e688da, script blob 9b8c7cbf3e5f78026d8eff35f07c7971f050c980. Dependency source paths are now retained in dependency_sources[(dex_name, rel)]; selected keys are two-tuples and source lookup uses the map. The corrected lines 128-151 were reread.

Run #8 49811473424 / job 153469376972 is IN_PROGRESS on that exact SHA. APK assembly/hash/ZIP, Java 17 and JADX 1.5.7 setup passed. Per-DEX decompilation is running; exporter, redaction and artifact upload have not started. No run #8 artifact exists yet. The workflow started 2026-12-16T13:46:55Z.

No DSH provider source was changed and no live inference was tested. Do not begin the ChatGPT adapter until the corrected source bundle is validated and the Official App → DSH gap matrix is complete.


## Independent artifact revalidation — run #2 manifest and run #6 source bundle (2026-12-16)

Downloaded conversation artifacts were independently unpacked and checked in the working container:

- Run #2 manifest audit: evidence workflow run 49806690548 / job 153452555331 completed SUCCESS on SHA aba1723bb1ce75e99980275cf318f7a1626de5ac. Artifact ID 17003318679, 47,604 bytes, SHA-256 7a45d80d0d8aaa27dbc381ebf6269ecc1aea08ee2527823ac995a95159491a8d. Base APK expected and actual SHA-256 both equal 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. apksigner verifies the base and all three supplied split APKs with v3; all four signer certificate SHA-256 digests match b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c.
- Manifest confirms WebRedirectActivity is exported and accepts the package-derived scheme com.openai.chatgpt with hosts auth0.openai.com, auth0-dev.openai.com, auth.openai.com and auth.api.openai.org, plus path prefix /android/com.openai.chatgpt/callback. This matches the callback constructor observed in classes4/defpackage/z68.java. A distinct com.openai.chat://auth intent filter handles /logout, /ext_callback and /email_verification; it is not the main OAuth callback. Earlier summary was directionally correct; this is the exact manifest evidence.
- Run #6 source bundle: local ZIP SHA-256 independently matches 1752bfbd28450507e48ca6ac865a5f65057c283bab427983161fc93f8983b267. Exactly 2,760 .java source files exist under auth-sources; index contains 2,760 rows (109 priority 100, 2,651 priority 50). Recomputed SHA-256 for every indexed source file: 0 missing and 0 mismatches. Target classes t9h.java, bg8.java, xep0.java, md8.java, py2.java and t651.java are absent from run #6 export, while z68.java, ib8.java, zsq0.java, di8.java, x9e.java, yrp.java and vdp0.java are present. This independently justifies the dependency-aware run #8 export.
- The manifest and run #6 artifacts are separate evidence layers: manifest/signature/callback verified; client OAuth builder/token/storage/network mechanisms partially verified; no DSH live inference or entitlement/quota result is implied.


## Additional run #6 source-level trace — OAuth builder, token exchange and device integrity

Review of the locally verified run #6 source bundle adds these concrete callsite details:

- classes/defpackage/zsq0.java builds the authorization request. It generates 32-byte random URL-safe state, nonce and PKCE verifier material; hashes the verifier with SHA-256 for S256; sets response_type=code, client_id from the missing t9h config object, redirect_uri from ib8, audience https://api.openai.com/v1, scope, requester_metadata_app_version, ui_locales, android_device_id and optional workspace/reauth fields. In its app/issuer branch it sets issuer https://auth.openai.com, screen_hint=login_or_signup, hydra_flow=condense and conditionally app_hash. The app_hash is derived from the installed package name plus a digest of the installed signing certificate; it is not a free-form static app identifier.
- classes4/defpackage/z68.java composes t9h client config with package-derived callback: packageName + "://auth.openai.com/android/" + packageName + "/callback". Manifest run #2 independently registers that exact scheme/host/path on exported WebRedirectActivity for auth.openai.com, auth.api.openai.org, auth0.openai.com and auth0-dev.openai.com.
- classes/defpackage/ib8.java holds authorize endpoints https://auth.openai.com/api/accounts/authorize and https://auth.api.openai.org/api/accounts/authorize, with default scopes openid, email, profile, offline_access, model.request, model.read, organization.read and organization.write. This is a separate observed native-app scope set; do not conflate it with SIWC plan-use scopes.
- classes7/defpackage/vdp0.java is a concrete token-exchange coordinator: after the authorization-code response, it calls xep0.d.g("oauth/token", rg8.TokenExchange, ..., md8 request object). It validates the returned ID-token nonce and checks the account lookup key before persisting the Auth0 credentials through its account/session repository. Exact md8 serialization and xep0 transport remain unexported in run #6 and are targets for run #8.
- classes/defpackage/di8.java identifies credential fields: Auth0 access/refresh/ID tokens, expiry/cache-expiry, token type, scope, session logging ID, refresh attempt/status metadata, workspace tokens, user ID, key_pair_alias and pending_credential_deletion. The actual bg8 secure-store implementation and py2 DPoP key provider are not present in run #6.
- classes8/com/openai/valdi/integrity/b.java is a separate Android device-integrity path. It obtains requirements from /backend-api/sentinel/chat-requirements, requests a genuine Play Integrity Standard API token with a random nonce, then posts to /backend-api/playintegrity with package_name com.openai.chatgpt.internal, nonce, integrity_token and device_id. The request includes bearer account token, ChatGPT account ID, OAI-Client-Type android, OAI-Device-Id, OAI-Package-Name and User-Agent. This is client-side evidence of a device-verification mechanism; server-side enforcement/necessity and exact conversation-path coupling remain unproven. Do not treat this as the separate conversation-integrity token generator.
- classes2/defpackage/w051.java shows telemetry redaction of authorization/token/DPoP fields and suppresses request/response body capture for authorize endpoints; token/revoke bodies are selectively redacted. This is diagnostic hygiene, not the token serializer.
- classes/defpackage/x9e.java removes OAI-client-session on cross-origin redirects and strips ChatGPT-Account-ID / ChatGPT-Residency-Region unless an internal managed-redirect condition is met. Preserve redirect-scoped header semantics; do not forward account/session headers indiscriminately.


## Run #8 artifact: independently validated priority-source export (2026-12-16)

Evidence workflow run #8 49811473424 ran on evidence-repo SHA 1674c0b6db0f46fd54ee0371167adf9020e688da. GitHub reports the run/job conclusion as cancelled and the export step as cancelled, but the same run has an uploaded artifact 17008486344 containing a completed 5,810-file source export and completed redaction/upload steps. Do not equate the run-level cancelled status with an absent artifact; treat this artifact as usable static evidence, while retaining the cancellation discrepancy.

Artifact chatgpt-per-dex-audit-1674c0b6db0f46fd54ee0371167adf9020e688da: 12,812,703 bytes; GitHub digest and independently computed local ZIP SHA-256 both 82976a1bd28833ccf5c8a74dcfb95ad8dbd275364b8f46651b59533b49122700. Base APK expected and actual SHA-256 both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0. The archive contains 11 DEX decompilation logs and reports 89,554 emitted Java sources total. JADX exits nonzero for nine DEX but still emits thousands of source files; classes10 and classes11 exit zero. The exporter selected 5,810 Java files: priority 100=168, 80=133, 70=2,919, 50=2,590. Independently recomputed SHA-256 for every exported source against the index: 5,810/5,810 match, zero missing, zero mismatches. Required target sources are now present: t9h, bg8, xep0, md8, py2, t651, zsq0, vdp0, di8, x9e, w051 and Android integrity b.java. A limited local scan for common literal bearer/token/secret/private-key patterns found zero hits; this is a sanity scan, not proof that all sensitive material is absent.

Additional verified findings:
- t9h.java contains the official Android app's OAuth client configuration and app-version User-Agent construction. Treat client identifiers as app configuration, not as DSH credentials; no values are copied into DSH.
- bg8.java stores Auth0 credentials through SharedPreferences storage named com.auth0.authentication.storage; its factory zf8 case 0 calls Context.getSharedPreferences(name, 0). This is evidence of this specific store path, not proof that all other credentials use the same storage.
- py2.java coordinates DPoP key lifecycle through a g73 key-store abstraction (f, d, e operations) and wraps the resulting KeyPair in oy2; oy2 signs/proves through jy2. jy2 contains a security-backed signing path and timeout/error handling. The concrete gax KeyPair store implementation is not in this selected export and remains a target.
- vdp0.java is the authorization-code token-exchange coordinator. It calls a network wrapper xep0.d.g("oauth/token", rg8.TokenExchange, ..., md8 request coroutine), then parses the token response, checks account lookup-key identity, validates the ID-token nonce and persists the resulting Auth0 credentials. aar0 is the request descriptor for TokenExchange. The concrete network wrapper dng and request/response serialization chain are not in the current export and remain targets; md8 is a coroutine continuation, not a standalone JSON DTO.
- ib8.java contains the native app authorize endpoint and default scope set. ob8.java parses ID-token claims, requires user_id, and derives expiry from exp.
- t651.java records app/device config including app version/build and Android API host metadata. x9e.java contains origin-aware header stripping. w051.java handles telemetry redaction.
- The artifact's index reports dependency_truncated=False for every DEX; this only means the configured one-hop dependency cap was not exceeded, not that transitive dependencies are complete.

Run #9 49815168926 on evidence-repo SHA 9b8f78448ae9463efe196642fcc0263ba0e0e2bd is currently in progress, re-running decompilation/export with the memory-bounded exporter. It has passed checkout, APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX setup; per-DEX decompilation was still in progress at last poll. No run #9 artifact exists yet.


## Auth0 credential refresh and persistence trace — run #8 (2026-12-16)

Further review of the validated run #8 export:

- di8 defines the credential-store schema: Auth0 access/refresh/ID tokens, expiry/cache-expiry, token type, scope, auth-session logging ID, refresh-flow and refresh-attempt IDs, refresh failure timestamp, last successful refresh timestamp, earliest refresh time, workspace tokens, user ID, DPoP key-pair alias and pending-credential-deletion marker.
- xg8 writes this schema into the Auth0 preference namespace. It stores access token, refresh token, ID token, token type, expiry, scope, key_pair_alias and refresh bookkeeping. The code also manages workspace credential namespaces and pending-deletion markers. bg8 commits the SharedPreferences editor synchronously and records a failed write as SaveCredentialsFailed.
- xh8 serializes credential deletion/update under a lock, checks the account/user ID and auth-session logging ID, removes or marks credentials pending deletion, and retries cleanup through the account repository when necessary.
- com/openai/feature/auth/impl/a.java builds a zp credential/request object and passes a DPoP signer only when the stored token type equals DPoP. This confirms DPoP is conditional on the actual token type; it must not be blindly added to all requests.
- Refresh telemetry models pq/sq and n8m1 establish that refresh triggers, execution context, success/failure and refresh-attempt metadata are tracked. They do not by themselves establish the refresh endpoint or body schema.
- The concrete zp class, dng network wrapper, and gax DPoP key-store implementation are still absent from the current selected export. Add these exact obfuscated class names to the next targeted export; do not infer their internals from callsites.


## Authenticated API service and conversation stream handoff — 2026-12-16T14:33Z

Additional review of the locally validated run #8 export:

- classes2/com/openai/valdi/oai/platform/OAIAPIService.java defines an authenticated account-scoped API service with unary send(request, completion) and chunked stream(request, onChunk, completion). Both return OAIAPIRequestTask; OAIAPIRequestTask.cancel() is part of the exposed contract.
- OAIAPIRequest.java models method, path, optional JSON body, optional Sheep Gateway selection, optional headers and optional automatic-retry disable flag. OAIAPIResponse.java returns status, optional text/bytes and content type. These are platform-level interfaces; the request path and exact conversation payload are not established by these interface declarations.
- OAIAuthenticatedAccountService.java exposes OAIAuthenticatedAccountIdentity (accountUserId, workspaceId, apiOrigin), account scope/lifetime, the API service, authenticated WebSocket connect and account revalidation. OAIAuthenticatedWebSocketRequest.java carries path, additional headers, subprotocols and health policy. This proves an authenticated account-scoped API/WebSocket abstraction exists in the app, but does not yet prove which conversation request/callsite uses it or that a third-party DSH client can obtain an authorized instance.
- classes5/com/openai/feature/conversations/impl/conversation/stream/a.java processes SSE events. It recognizes resume_sse_endpoint and subscribe_ws_topic; when the resume endpoint and either a handoff signal or WS topic are available, it records the resume endpoint/topic and raises StreamHandoffException to switch stream handling. It can fall back to the event's identifier as the parent message identifier. This establishes the SSE→WebSocket handoff trigger logic, not the complete resume request, auth headers, message framing or cancellation behavior.
- The API/WebSocket contracts and conversation SSE handoff class are distinct evidence items. Their precise binding to the same authenticated consumer conversation execution path still needs a direct callsite trace.

DSH-side source review against pinned upstream ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442:
- app/lib/state/provider_backend.dart is a generic llm-pi-ai custom-provider settings/route/credential-key seam; it is not itself a ChatGPT consumer-account login service.
- app/lib/state/providers_state.dart models keyless subscription routes separately from key-based custom providers. The existing OpenAI subscription route is openai-codex, which remains Codex and is not accepted as ChatGPT consumer access.
- app/lib/state/account_state.dart and account_api.dart describe the DeepSeek account flow; they are not a provider-neutral ChatGPT account implementation.
- app/lib/secrets/secure_storage.dart wraps Flutter Secure Storage (and the platform-specific OHOS channel); provider_keys.dart stores custom provider API keys by provider id. This is a reusable secure-storage foundation, but it does not yet implement ChatGPT account token/session semantics.
- models_state.dart already reads the active host model catalog; chat_state.dart already owns ordinary-chat streaming/cancellation orchestration. These are reusable UI/runtime seams, not evidence that a ChatGPT provider is registered.

Run #12 status at 2026-12-16T14:33:35Z: evidence repository webmany1985-a11y/telefon-kanal, exact SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25, workflow run 49819133967, job 153497665365, remains in_progress. Checkout, base APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX 1.5.7 verification passed; per-DEX decompilation is in progress; source export/redaction/upload are pending; no artifact exists yet. A job-log retrieval attempt returned GitHub Azure 404 BlobNotFound at 14:32:12Z; this is a log retrieval failure, not a workflow conclusion. Do not infer the run is failed or hung from that response.

No DSH provider source was changed, no live ChatGPT account request was made, and no device/account/settings were changed. The authenticated ChatGPT consumer route remains unimplemented and live Free inference untested.


## Native authentication and renewable-session bridge contracts — 2026-12-16T14:37Z

Further inspection of run #8's exported OAI platform service interfaces:

- OAIAuthenticationMethod.java contains exactly Browser and Codex; OAIAuthenticationCapabilities.java exposes separate browser/codex booleans. This is the native bridge's declared method surface, not proof that Browser maps to a DSH-usable ChatGPT consumer grant.
- OAIAuthenticationService.java exposes getCapabilities() and signIn(method, completion); OAIAuthenticationCompletion returns onAuthenticated(accessToken) or onFailure(kind). Failure kinds are Cancelled, Network, Rejected, Unavailable and Unknown. OAIAuthenticationTask exposes cancel().
- OAIRenewableAuthentication.java exposes signIn, restore(sessionId), accessToken(sessionId, rejectedAccessToken), and clear(sessionId, rejectedAccessToken, revokeRefreshToken). Its completion returns sessionId/accessToken, cleared, or a typed failure. This proves a renewable-session callback contract, not the underlying refresh endpoint, credential type or implementation.
- OAIScopedAuthorizationRequest.java carries scope, reauthentication and workspaceId; OAIScopedAuthorization exposes an authorize(request, completion) operation. The service result/callsite and actual scopes remain to be traced.
- OAIPlatformServices.java aggregates API, authenticated-account, authentication, renewable-authentication, scoped-authorization, account-scope and device-integrity services among others. The generated DEX adapters arq0 and hsq0 merely delegate to supplied Kotlin/Valdi function callbacks; they are bridge wrappers, not the concrete authentication or token-refresh implementation.
- Consequently the next source gap is now more specific: locate the concrete callbacks/Valdi module implementation behind these service contracts. The current evidence workflow exports DEX Java only; it does not yet extract the APK's embedded assets/Valdi JS bundles. After run #12 completes, extend the read-only evidence workflow to inventory APK entries and export bounded, textual JS/JSON/config assets with the same redaction and hash-index checks. Do not copy any access token or app secret into DSH.

No inference is made that the Browser method is the consumer ChatGPT route, or that a native callback contract can be invoked independently from DSH. The account bootstrap and entitlement remain unresolved.



## 2026-12-16T16:44Z — Valdi embedded-module audit: authenticated account/session/network contracts

Evidence repository: webmany1985-a11y/telefon-kanal, main HEAD at successful run #12: 7df39c2e2e8c91a817d5bc1ff75c674394a11f14. GitHub Actions run 49848248026, job 153600111018, completed successfully. Artifact ID 17021274825, 11,750,713 bytes, SHA-256 54e0140990d1195271203f2d75f453f462c6e3b98678c863728705a1d56df0a1. Reconstructed base APK SHA-256 expected and actual both 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; ZIP integrity passed.

### Confirmed Valdi module findings
- APK contains 119 .valdimodule entries; scanner successfully decompressed all 119 using Zstandard. Key modules include oai_authentication, oai_authentication_session, oai_conversation, oai_core, oai_crypto, oai_platform_services, oai_websocket and valdi_http.
- oai_authentication_session includes ChatGPTAuthenticationApiClient.checkAccounts(), issuing GET /backend-api/accounts/check/v4-2023-04-27. Its response decoder validates account records and exposes account_id, account_user_id, plan_type, can_access_with_session, account list and ordering. This is a real account-check contract, but not proof of DSH access or Free entitlement for a given account.
- The same module contains SessionAuthenticatedAccountService: it validates bearer-token syntax and encoded origin-relative paths before session requests. Its failure mapping distinguishes cancellation/network/other authentication errors.
- OAIRequestCredential.recoverRejectedCredential recognizes token_revoked, token_invalidated, require_sso_login and token_expired, mapping them to Revoked, RequiresSSO and Renew recovery paths. Revoked/SSO cases report credential revocation; renewal calls the credential service accessToken path. Exact refresh endpoint and token-rotation payload remain unproven.
- OAINativeCredential delegates to host-provided renewableAuthenticationService and exposes signIn, restore and accessToken callback paths. This confirms the Valdi consumer bridge to native auth, not an independently callable DSH login route.
- oai_platform_services contains OAINetworkClient. Unary requests go through native apiService.send; chunked streaming goes through apiService.stream. The client validates origin-relative paths, HTTP method, JSON body and optional headers/gateway/retry controls; it classifies unavailable, invalid request, network, timeout, cancelled, host-rejected, service and serialization errors. A request lifecycle retains native references, delivers stream chunks and propagates cancellation to the native task.
- valdi_http contains a generic cancellable streaming HTTP client and SSE parser/client. SSE checks HTTP 200 and text/event-stream, processes retry and Last-Event-ID, reconnects when configured, and cancels in-flight requests on close/reconnect. This is transport infrastructure, not proof that the consumer conversation route uses this generic SSE client.
- oai_websocket contains a stateful WebSocket session with CONNECTING/OPEN/CLOSING/CLOSED states, bounded message/pending-send limits, health checks, cancellation/abort and native close/error propagation. oai_platform_services creates an authenticated-account WebSocket factory through the host native module.
- oai_crypto is a small protected-key contract declaring hardware Secure Enclave and OS-protected non-extractable protection modes, plus typed failures. It does not expose private key material.
- oai_conversation is predominantly UI/presentation code in this artifact. It is not the missing authoritative conversation inference service implementation; network execution is abstracted through platform/native services elsewhere.

### Evidence limitations and scanner follow-up
- Run #12 scanner logged VALDI_MODULES=119, EXTRACTED_STRINGS=500000, TEXT_EXPORT_BYTES=0, RAW_MODULES_EXPORTED=0. The 500,000-string ceiling was reached; priority auth/conversation/platform modules were processed first, but the complete string inventory for all modules was truncated. Decompressed payloads are binary Valdi module containers, not directly UTF-8 JS source files; printable source fragments were extracted, not full source files.
- Run #13 49849596927, exact SHA 0238f50238ffccd8dbf50c92291b453e00749171, failed at the Valdi scanner with UnboundLocalError: variants (job 153604907199, line 108). Base APK hash/ZIP validation and textual asset export passed; scanner failed before redaction/upload, so no artifact was produced. Failure was caused by the decompressed-only refactor using variants before initialization.
- Fixed by assigning decoded_data = decoded if decoded is not None else raw. Fix commit in evidence repo: a9d38a77c3c41785393ed065f1688441fb39d2c5; file SHA 945fb06cfdcb3e920b6e46429d930b9dd626c372. The scanner now scans the decompressed payload only (avoids random binary noise from original compressed bytes). Syntax and workflow outcome still need confirmation from the new run.
- Run #14 49849716513, exact SHA a9d38a77c3c41785393ed065f1688441fb39d2c5, was in_progress at 16:43:29Z; job 153605358209 was checking out the evidence repository. No run #14 artifact/result was yet available at checkpoint creation.

### DSH status / next steps
No ChatGPT provider runtime source was changed and no live ChatGPT account request or inference was made. DSH's ChatGPT consumer adapter remains absent. Do not equate the official app's native bridge with a DSH-authorized route. Next: poll run #14 and inspect its scanner logs/artifact; expand source-like string extraction with explicit completeness accounting; inspect exact native classes/callsites for account bootstrap, authenticated account construction, consumer inference request, model catalog, quota and stream handoff; then update the gap matrix. Keep Codex separate and do not switch providers.



## 2026-12-16T16:47Z — Per-DEX source audit: actual authenticated API host and SSE handoff

### DEX workflow evidence
- GitHub Actions workflow: ChatGPT APK per-DEX decompilation (read-only), run 49819133967, workflow 456422471, overall conclusion success, exact source SHA 0c7e8314dbe7e77e5ce90dd2cbc9a7ebd0fb3d25. Job 153497665365 completed. Artifact ID 17013078248, 12,927,680 bytes, SHA-256 eaa2b0c44e45ecd7d9f079de0659d95b3b59426586751555d0007871cc1fc916.
- APK base hash matched expected and all 11 DEX files were separated. JADX 1.5.7 / Java 17 were verified by workflow. The overall workflow tolerates per-DEX partial errors: classes3.dex decompilation exited 3 after Java heap OutOfMemoryError at 72% during save, but had already emitted 7,968 Java source files. This is not a complete successful decompilation of classes3.dex.
- Despite the classes3 OOM, priority source classes needed for this trace were present. In particular dng.java was exported; inspection proves it is a synthetic multi-interface dispatcher used for multiple unrelated code paths (including onboarding analytics and UI helpers), not the authenticated API network wrapper. Earlier association of dng with the network wrapper is corrected. The actual wrapper is qdx.

### Confirmed native authenticated API implementation
- defpackage.qdx (classes2) implements com.openai.feature.valdiapphost.AuthenticatedValdiApiService. It is the native host implementation behind the Valdi API bridge, not merely an interface declaration.
- qdx validates requests before execution. Its helper com.openai.feature.valdiapphost.impl.a.f accepts safe origin-relative /backend-api/ paths and rejects malformed/unsafe forms; qdx.b reports OAIAPIFailureKind.HOST_REJECTED for invalid paths. A separate conditional policy can reject certain POST routes when the host capability flag is enabled. This is not a general authorization grant and does not mean every backend route is available to DSH.
- qdx copies request headers, maps OAIAPIRequestMethod to native HTTP methods, serializes bodyJson, supports optional Sheep Gateway use (conditional x-openai-use-sheep: 1), tags certain requests, and sets special timeout policies for selected paths. The source shows 180-second handling for POST /backend-api/explore_experimental/generate, 120 seconds for a flagged class of requests, and 60 seconds for /backend-api/explore/feed/dil and POST /backend-api/widget_server_action. These are app-specific transport policies, not recommended DSH defaults.
- qdx.send creates a completion bridge and a pdx coroutine; qdx.stream is delegated through a per-request ndx OAIAPIService wrapper and mdx streaming coroutine. The wrapper converts native responses to OAIAPIResponse and maps failures to typed OAIAPIFailureKind. Underlying p5k1 extends qx9 (HttpRequester) and supplies the configured HTTP client; qx9 records request outcome, status, path/method, transport and timing metadata and preserves cancellation behavior.
- OAIAPIRequest's Valdi schema is explicit: method, path, optional bodyJson, optional useSheepGateway, optional headers and optional disableAutomaticRetries. OAIAPIResponse carries statusCode, optional bodyText/bodyBytes/contentType. OAIAPIService exposes send(request, completion) and stream(request, onChunk, completion).
- AuthenticatedValdiApiService.o(boolean, boolean, qe3) creates an OAIAPIService instance for a request/account scope. OAIAuthenticatedAccountService exposes identity, scope, apiService, maxWebSocketMessageBytes, connect(authenticated WebSocket request, listener) and revalidate(completion). OAIAuthenticatedAccountIdentity carries accountUserId, workspaceId and apiOrigin; OAIAccountScope carries identifier and lifetime. yqq0 is the adapter delegating these account service operations to supplied native callbacks.

### Conversation stream handoff evidence
- com.openai.feature.conversations.impl.conversation.stream.a (classes5) examines server event metadata. It recognizes event name resume_sse_endpoint and extracts subscribe_ws_topic when present. When handoff metadata and the required endpoint are available, it throws StreamHandoffException("SSE stream requested handoff to resume endpoint") and routes control to the downstream handoff handler. This confirms a real SSE handoff contract and WS topic metadata path, not merely generic SSE/WebSocket libraries.
- The extracted source does not disclose a fixed resume URL or the complete WebSocket frame protocol. Those values are supplied dynamically in event metadata; exact runtime exchange still needs a permitted live trace or further callsite analysis.
- vmd (classes4) contains first-party origin validation (HTTPS, trusted OpenAI/ChatGPT production and staging domains) and an endpoint path array containing /backend-api/conversation, /backend-api/f/conversation and /backend-api/sentinel/chat-requirements. Treat this as a helper's configured path list, not proof by itself that each path is the live generation callsite.

### DPoP / protected key evidence
- zp is an AccessToken value object carrying token string, a wgf0 wrapper, an optional string and an optional nve1 DPoP signer. Its toString deliberately reports only whether a DPoP signer is present; it does not print the token.
- gax implements the AndroidKeyStore bridge: alias listing/deletion, AES/GCM decryption, AES/GCM key generation with user authentication required and invalidation on biometric enrollment, and P-256 EC key-pair generation/retrieval. This confirms local protected-key support. No private key or token material was exported.
- A local post-download audit of the redacted DEX artifact found 11 DEX entries, 119/119 module source coverage in the Valdi artifact, and no matches for common API-key, bearer-value, JWT or refresh/access-token assignment patterns in the Valdi string inventory. This is a bounded pattern check, not a proof that no secrets exist. Redaction marked 5,127 sensitive-looking string fragments for review.

### Run #14 Valdi scanner verification
- Evidence workflow run 49849716513 completed successfully against exact SHA a9d38a77c3c41785393ed065f1688441fb39d2c5; job 153605358209 passed all steps, including APK hash, 11.75 MB artifact upload and redaction validation.
- Artifact ID 17023104036, 11,552,671 bytes, SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c. Reconstructed APK hash matched expected: 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0.
- Scanner result: VALDI_MODULES=119, INPUT_BYTES=8197800, EXTRACTED_STRINGS=477542, TEXT_EXPORT_BYTES=0, RAW_MODULES_EXPORTED=0. All 119 modules have string rows; the 500,000-row cap was not reached after scanning decompressed payloads only. Module containers remain binary; this is a complete bounded printable-string inventory, not complete source reconstruction.
- Post-download checks: all 119 module entries represented in the string TSV; 477,542 extracted rows; 5,127 REVIEW-SENSITIVE-KEY markers; zero matches for the tested common OpenAI key, bearer-value, JWT and refresh/access-token assignment patterns. These checks are bounded and do not replace manual review.

### Updated conclusions and next steps
The real native host API wrapper is qdx, with per-request OAIAPIService adapters ndx/pdx/mdx, and a configured authenticated-account boundary. The DEX trace establishes request object shape, safe backend-api path validation, host-side execution, typed errors, streaming callback, account identity/scope and SSE-to-resume handoff. It still does not establish that DSH can obtain a consumer ChatGPT session, what exact conversation request body/model is used, or whether the app's Free account entitlement is sufficient for the target route. No DSH provider runtime was changed and no live inference was executed.

Next: inspect qdx helper/policy and the concrete account-service callback construction; trace conversation request construction and response-event mapping; inspect exact chat-requirements and integrity token producers at the callsites; then map each contract to the existing DSH adapter without copying credentials or inventing a route. Do not conflate native Browser/Codex login with consumer ChatGPT authorization.


## 2026-12-16T16:53Z — Native auth bridge and credential lifecycle contracts

### Browser vs Codex authentication is explicitly separated
- OAIAuthenticationMethod is an enum with distinct Browser and Codex values; OAIAuthenticationCapabilities reports browser and codex support independently.
- OAIAuthenticationService exposes getCapabilities() and signIn(method, completion). OAIAuthenticationCompletion returns onAuthenticated(String) or typed OAIAuthenticationServiceFailure.
- OAIRenewableAuthentication is a separate interface: signIn(completion), restore(sessionId, completion), accessToken(sessionId, rejectedAccessToken, completion), clear(sessionId, rejectedAccessToken, revokeRefreshToken, completion). OAIRenewableAuthenticationCompletion returns onCredential(sessionId, accessToken), onCleared(), or typed failure.
- arq0 and hsq0 are thin Valdi-to-native callback adapters. Their presence does not identify the concrete callback implementations or grant DSH access. OAIPlatformServices carries separate authenticationService and renewableAuthenticationService fields alongside authenticatedAccountService and apiService.

### Native credential and workspace-token lifecycle
- com.openai.feature.auth.impl.a is the native AuthRepository implementation; it depends on ci8 credential storage and nve1 DPoP signing-key support. It returns zp access-token values with an optional DPoP signer and contains token-refresh/recovery orchestration.
- com.openai.feature.auth.impl.b is a WorkspaceTokenExchanger. It calls AuthApiImpl.p68.c with a zp token and workspace/account context, then checks the returned token's chatgpt_account_id against the expected account; mismatch becomes WorkspaceTokenAccountMismatchException. This confirms workspace-scoped token exchange and account binding.
- p68 is AuthApiImpl and accepts the zp access-token/DPoP structure. Its refresh logic includes invalid_dpop_proof, refresh_token_reused and token_expired response codes (HTTP 400/401/403 classes), and retries after correcting the DPoP proof timestamp using server time. The exact API interface and route declarations are delegated through ytp0 and are not yet exported in the current artifact.
- ob8 is the native credential record. It requires a JWT user_id claim and derives expiry from exp. com.openai.auth.b extracts chatgpt_account_id and profile/auth claims from token namespaces. These claims are native identity/account binding evidence, not a Free entitlement response.
- ci8 (AuthStorage) manages credential persistence, per-user ownership metadata, session logging IDs, DPoP credential detection and migration/cleanup. It does not expose a plaintext export path in the reviewed source. gax/nve1 provide protected signing-key operations; no key material was exported.

### Do not overinterpret auth endpoint strings
- w051 is a Sentry/telemetry sanitizer. It redacts /api/accounts/authorize, /api/accounts/authorize/native and /api/first_party_authorize/next from recorded request/response data. It also sanitizes /oauth/token and /oauth/revoke payloads and redacts keys such as access_token, refresh_token, client_secret, code_verifier, DPoP and token.
- These strings prove the logging layer treats those routes and fields as sensitive. They do NOT prove that a particular route is called in the current Browser sign-in flow, nor reveal its payload. The exact auth API declaration/callsite remains pending.

### Targeted export follow-up
- Evidence repo commit 78acdbffd6f3abf97f9430b8ae78c44933af2597 adds ytp0 and p68 to the exact source-export set. DEX run 49851588371 was still in progress at 16:53Z, job 153612022679; no artifact or completion result was available at checkpoint time.
- Next: inspect the run's source index for ytp0, g68 and related auth request/serializer types. If the interface is present, trace method annotations, request DTOs and DPoP proof assembly. If absent, use targeted JADX single-class export for the missing descriptor rather than repeating the entire 11-DEX decompilation.

No DSH provider runtime was changed; no account credential was extracted or transmitted; no live ChatGPT generation was attempted. Browser and Codex remain distinct; DSH must not substitute Codex for consumer ChatGPT.


## 2026-12-16T17:02Z — Full ChatGPT consumer conversation client and internal/public APK distinction

### ChatGPT consumer conversation request (Valdi module evidence)
- chatgpt_services contains ChatGPTDirectResponseClient, ChatGPTConversationApiClient, AuthenticatedChatGPTConversationHistoryClient and ChatGPTConversationEventDecoder.
- Model catalog: GET /backend-api/models. The client sends supports_model_picker_upgrade_presets=true and decodes default_model_slug, models[].slug and versions[].intelligence_presets[].model_slug. Model selection is checked against this account's returned catalog; unavailable selections are rejected rather than assumed valid.
- Chat requirements: POST /backend-api/sentinel/chat-requirements with an empty JSON object. The response decoder reads token and optional turnstile, proofofwork and so challenge objects, each with a required flag. The basic integrity provider sends OpenAI-Sentinel-Chat-Requirements-Token. If the response says requiresDeviceIntegrity, the basic provider fails closed and the first-party DeviceIntegrityService provider is required.
- New conversation: parentMessageId is generated as a UUID if no conversation exists. For an existing conversation with no explicit parent, the client loads GET /backend-api/conversation/{conversationId} and validates current_node to obtain the parent message.
- Generation: POST /backend-api/f/conversation. The request headers include Authorization: Bearer <session.accessToken>, ChatGPT-Account-Id: <session.activeAccount.id> and Content-Type: application/json. The body builder includes action=next; conversation_mode.kind=primary_assistant; history_and_training_disabled=false; messages[] with author.role=user, generated message id and text or multimodal_text content; optional conversation_id; model; parent_message_id; stream=true; timezone_offset_min; optional attachments metadata; optional skills_settings_overrides with model_written_dil and model_written_dil_v2. Image content uses file-service:// asset_pointer values plus image dimensions/size. Device integrity bodyPatchJson is merged into this body before sending.
- Streaming: foreground uses ServerSentEventClient over StreamingHTTPClient. Event decoder recognizes resume_conversation_token, stream_handoff and message_stream_complete; a handoff requires a valid resume token and matching conversation ID. The direct response client follows resume_sse_endpoint handoffs and caps the chain at three. It emits text deltas, conversation state, reasoning, DIL result and entity references.
- History: GET /backend-api/conversations, GET /backend-api/conversation/{id}, pins endpoint /backend-api/pins, and authenticated file download path are present in ChatGPTConversationHistoryClient. The history client validates returned conversation IDs, mapping/current_node and message shape.
- Error mapping distinguishes expired session (401), first-party integrity rejection (403) and temporary rate limiting (429). This is client-side error interpretation, not proof of actual plan quotas.

### Device-integrity requirements and package mismatch
- Valdi ChatGPTDeviceIntegrityProvider calls DeviceIntegrityService.prepare with accountId, accessToken, baseUrl, optional conversationId and parentMessageId. The native response schema contains bodyPatchJson plus headerNames/headerValues. The provider validates header names and values before merging them into the generation request.
- Native Android implementation com.openai.valdi.integrity.b first checks context.getPackageName() == com.openai.chatgpt.internal; otherwise it fails with the message that the official-debug-signed internal Android application must be installed. This is a confirmed internal-build guard, not a generic consumer-app flow.
- That native implementation uses Google Play Standard Integrity, sends POST /backend-api/playintegrity with package_name, nonce, integrity_token and device_id, obtains scoped cookies, then obtains chat-requirements token and builds bodyPatchJson containing bot_token.play_integrity_token and bot_token.chat_requirement_token. It returns device/integrity headers. The code uses the internal app package identity; DSH must not copy the internal package name, signing identity or internal Play Integrity project configuration.
- Public Google Play listing uses package com.openai.chatgpt: https://play.google.com/store/apps/details?id=com.openai.chatgpt (checked 2026-12-16). APKMirror's public package listing for ChatGPT 1.2026.328 reports package com.openai.chatgpt and OpenAI signing certificate SHA-256 fingerprint b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c; listing: https://www.apkmirror.com/apk/openai/chatgpt/chatgpt-1-2026-328-release/chatgpt-1-2026-328-2-android-apk-download/ . This is third-party distribution metadata, not a substitute for Google Play verification.
- The inspected internal APK identifies itself in the device-integrity User-Agent as ChatGPT/1.2026.209 build 2620909 and is guarded by com.openai.chatgpt.internal. Public listing metadata reports a later 1.2026.328 build 2632814/2632815. Therefore code and attestation details must be rechecked against the public package before DSH adopts them.
- Public APK retrieval was attempted from the model container but failed at DNS resolution (Temporary failure in name resolution); no public APK bytes were downloaded. Do not claim the public build was audited.

### Current evidence and next step
- Valdi scanner run #14 49849716513 succeeded against evidence repo SHA a9d38a77c3c41785393ed065f1688441fb39d2c5; artifact 17023104036, SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c; 119 modules, 477,542 extracted printable strings, all modules represented, no raw module export.
- DEX targeted source export run #13 49851588371, commit SHA 78acdbffd6f3abf97f9430b8ae78c44933af2597, remained in progress at 16:52Z during per-DEX decompilation; no artifact available at that check. It adds ytp0/p68 to the exact export list to expose AuthApiImpl endpoint declarations.
- Next: obtain public package com.openai.chatgpt APK bundle through an accessible trusted source, verify its signing certificate and package ID, then run the same bounded DEX/Valdi audit and compare its auth/device-integrity/conversation modules. Continue static analysis of current internal app in parallel, but keep internal-only attestation findings explicitly separate.

No DSH provider runtime was changed; no live ChatGPT account request or generation was made. Do not switch to Codex or other providers.


## 2026-12-16T18:35Z — Targeted AuthApiImpl / DPoP source export reviewed (run 49851588371)

### Evidence integrity
- Evidence repository: webmany1985-a11y/telefon-kanal, main commit `78acdbffd6f3abf97f9430b8ae78c44933af2597`.
- GitHub Actions run `49851588371`, job `153612022679`, conclusion SUCCESS. All steps passed, including APK reconstruction/hash/ZIP validation, per-DEX JADX, priority/dependency export, redaction validation and artifact upload.
- Artifact `17024489686`, 12,952,738 bytes; GitHub digest and downloaded ZIP SHA-256 both `cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270`. ZIP extraction succeeded; 5,863 files total. Source index reports 5,847 Java sources copied. This is a bounded priority/dependency export, not a full APK source dump.

### New source facts
- `defpackage.p68` is AuthApiImpl. It calls a typed request layer `ytp0` and wraps responses in typed success/failure results. It distinguishes interactive auth errors including MFA and several account/policy cases.
- Request DTO `sn8` carries an authorization-code grant (default `authorization_code`) and five string fields, with an optional field. `p68.a` constructs this DTO and submits it through the shared request layer. The exact route declaration and complete field mapping are still not proven by this export.
- Request DTO `zvz0` defaults to `refresh_token`; `p68.g` constructs and submits it. This confirms a refresh-token request DTO and call path, but the exact endpoint, serializer field names and refresh response/rotation semantics are still unresolved.
- Request DTO `hg81` defaults to the OAuth token-exchange grant `urn:ietf:params:oauth:grant-type:token-exchange`; its constructor sets Google ID-token subject type, Google issuer and audience `https://api.openai.com/v1`. This is a distinct Google identity/workspace token-exchange contract, not evidence that a Google token is the general ChatGPT consumer login credential.
- `p68.d` contains DPoP clock-skew recovery: it adjusts the local DPoP timestamp offset from server timing and retries the request after an invalid proof timestamp response. The code names retryable response codes `invalid_dpop_proof`, `refresh_token_reused` and `token_expired`, associated with HTTP 400/401/403 classes. The exact low-level request implementation `p68.f` did not decompile; JADX emitted a method stub with its diagnostic dump omitted. Do not invent its body or endpoint.
- `gax` is a concrete AndroidKeyStore helper. It lists/deletes aliases, decrypts AES/GCM values, creates AES/GCM keys requiring user authentication and invalidating on biometric enrollment, and creates/loads P-256 EC keypairs in AndroidKeyStore.
- `zp` is an AccessToken value object with a token, token-type metadata and optional DPoP signer. Its string representation deliberately exposes only whether a DPoP signer is present.
- Correction: the class named `dng` is not the missing network wrapper. It is a synthetic multi-interface dispatcher with unrelated onboarding/UI functions. Previous attribution of `dng` to the authenticated network layer is withdrawn; `qdx` remains the concrete AuthenticatedValdiApiService wrapper from the earlier run.

### Remaining gaps and next work
- The exact `ytp0` endpoint declaration/call mapping is not visible: the exported `ytp0` is a concrete qx9 subclass but delegates URL/request serialization to its superclass and descriptor classes not included. Need exact descriptor/serializer and callsite export, not string-only evidence.
- Exact ChatGPT Browser auth client ID, authorize URL parameters, PKCE verifier storage/callback, token response serializer, refresh endpoint and token rotation/revocation remain open.
- Public Google Play package `com.openai.chatgpt` APK has not been downloaded and audited. Internal-package integrity implementation remains explicitly separate and cannot be assumed to match public build.
- DSH provider runtime is unchanged; no account credential was imported, no device/account/settings were touched, and no live ChatGPT Free generation was attempted.
- Next: target the request descriptor/serializer classes used by `p68.a/b/c/g`, inspect `qx9` superclass and `av/ze1` request execution, recover the full body of `p68.f` with an alternate decompiler or smali-level analysis, then complete the Official App → DSH gap matrix. In parallel, obtain and verify public package APK bytes before relying on internal-build auth/integrity details.


## 2026-12-16T18:42Z — JADX debug-dump rerun requested

- Evidence repository `webmany1985-a11y/telefon-kanal` main HEAD advanced to `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913` by commit `audit: retain JADX debug dumps for failed auth methods`.
- Workflow `.github/workflows/chatgpt-apk-dex-decompile.yml` changed only to add `--comments-level debug` to both normal and classes3 retry JADX invocations. Reason: exported `p68.f` is currently a decompiler stub and the source explicitly recommends debug-level comments to expose the omitted method dump. No APK, DSH provider code, device or account was changed.
- Push triggered workflow run `49873947466`, job `153691332849`, against exact SHA `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913`. At last poll the job was in progress at checkout; all later steps were pending. No new artifact/result yet.
- If debug comments still do not expose the method body, next fallback is a bounded smali export of the exact p68 class/method from the verified DEX, rather than another broad source export.


## 2026-12-16T18:46Z — Credential persistence and DPoP binding trace

- `bg8` constructs Auth0 storage using Android `Context.getSharedPreferences("com.auth0.authentication.storage", 0)` via `zf8`; its editor writes typed values and commits them. This is a SharedPreferences-backed Auth0 namespace, not an EncryptedSharedPreferences API in the reviewed call path. Do not infer the complete device threat model from this single storage class, but do record the actual backing store accurately.
- `di8` enumerates the credential keys: `com.auth0.refresh_token`, `com.auth0.expires_at`, `com.auth0.cache_expires_at`, `com.auth0.access_token`, `com.auth0.id_token`, `com.auth0.token_type`, `com.auth0.scope`, session logging ID, refresh-flow/attempt/failure timestamps, last successful refresh, earliest refresh, workspace_tokens, plus `user_id`, `key_pair_alias` and pending-deletion metadata. Keys are namespaced per account/session and workspace.
- `ci8` reconstructs per-user credential records, validates ownership against the stored user_id and account/session identity, checks pending deletion and session logging IDs, and handles key-pair alias migration/cleanup. It stores no exported plaintext credential artifact in this audit; no token value was copied.
- `ob8` is the native credential record: it parses the JWT and requires `user_id`; it derives expiry from `exp`. `AuthRepository.a.G(ob8)` wraps the access token in `zp` and attaches the native DPoP signer only when the token type is DPoP.
- `nve1` is the DPoP signing-key orchestration layer; it delegates protected-key operations through `jy2` and returns a signer abstraction. `gax` provides AndroidKeyStore AES/GCM and P-256 EC key-pair operations. Private key material was not extracted.
- DSH design implication: do not copy Auth0 SharedPreferences storage as a security design shortcut. Preserve account/user binding, refresh/revocation lifecycle and DPoP semantics, but use DSH's own platform secure-storage boundary and never import/export app-private credentials or signing keys.

This extends the earlier auth audit; it does not prove a DSH-usable grant, exact public-build parity, Free entitlement or live inference.


## Superseding correction — public Play package confirmed from APK manifest/signature audit (2026-12-16T18:50Z)

The earlier statements in this file that the public `com.openai.chatgpt` APK had not been acquired/audited are superseded. The evidence repository contains six parts of the base APK and three configuration splits. GitHub Actions manifest/signing run `49806690548`, job success, exact evidence SHA `aba1723bb1ce75e99980275cf318f7a1626de5ac`, reconstructed and verified the base APK:

- Base APK SHA-256 expected = actual = `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- aapt2 confirms package `com.openai.chatgpt`, versionName `1.2026.342`, versionCode `2634224`, minSdk 32, targetSdk 37.
- apksigner verifies APK Signature Scheme v3, one signer. Certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`; SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. Source Stamp is verified (source-stamp cert SHA-256 `3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d`).
- Three supplied configuration splits (arm64-v8a, ru, xhdpi) each verify with v3 and the same signer certificate/source stamp.
- Manifest artifact `17003318679`, 47,604 bytes; downloaded ZIP SHA-256 matches GitHub digest `7a45d80d0d8aaa27dbc381ebf6269ecc1aea08ee2527823ac995a95159491a8d`. The same base APK SHA is used by DEX source-export run `49851588371`; therefore the DEX source audit is tied to this verified public package/version, not a separately identified internal APK.

### Important integrity-path correction
The APK is the public package, but its embedded `com.openai.valdi.integrity.b` implementation is explicitly internal-only: `prepare()` rejects any package other than `com.openai.chatgpt.internal`; its POST `/backend-api/playintegrity` body and `OAI-Package-Name` header hard-code that internal package. `DeviceIntegrityNativeModuleFactoryImpl` constructs this implementation through `w9z`. Thus this code is present in the public APK but cannot succeed when invoked under the public package name. The correct conclusion is **internal-only integrity implementation embedded in the verified public APK**, not that the analyzed APK itself is an internal package. Whether the public consumer flow ever requires this device-integrity branch is not established; the Valdi client calls it only when chat-requirements indicate `requiresDeviceIntegrity`. We have not observed that condition on a live public Free account. Do not copy the internal package name, project number, attestation configuration or headers to DSH.

### Current conclusion
Public APK manifest/package/signature identity is confirmed; public build DEX and embedded Valdi modules are now the active evidence set. Remaining work is to resolve the public package's actual auth/session callbacks and the conditional integrity branch, not to obtain a separate public APK. No live account request or generation was performed.


## 2026-12-16T18:55Z — Public chat-requirements integrity fallback traced in Valdi modules

The full exported text for `chatgpt_services.valdimodule` and `oai_platform_services.valdimodule` was searched in the downloaded run #14 artifact (artifact `17021274825`, 11.75 MB; downloaded ZIP SHA-256 `45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c`). The artifact contains the bounded module string export; the scanner's 500,000-string ceiling remains a completeness limitation.

- `ChatGPTDirectResponseClient` defaults to `ChatGPTRequirementsIntegrityProvider` when no `integrityProvider` is injected. That provider calls `GET? /backend-api/sentinel/chat-requirements` through the generated client (actual request is POST), and throws a `ChatGPTConversationError` before sending if decoded requirements report `requiresDeviceIntegrity`.
- `createChatGPTDirectResponseClient(session, platformServices, streamWorker)` calls `getDeviceIntegrityService(platformServices)`; if a service is present it injects `ChatGPTDeviceIntegrityProvider`, otherwise it retains the default requirements-only provider.
- `ChatGPTDeviceIntegrityProvider.prepare` calls the native `DeviceIntegrityService.prepare` with access token, active account ID, base URL and optional conversation/parent IDs; it propagates cancellation and maps native failures to a first-party integrity error.
- The Java default platform-services builder `fsq0.a` creates `new OAIPlatformServices()`, then sets API/auth/account/analytics/etc. services, but does not set `deviceIntegrityService`. The no-arg `OAIPlatformServices` constructor initializes `_deviceIntegrityService = null`. No Java setter for that field or alternate full-constructor callsite was found in the exported source set.
- Valdi helper `withDeviceIntegrityService` exists and would call `NativeDeviceIntegrity.createDeviceIntegrityService()`; however, no callsite to this helper was found in the scanned module string export. Because the scanner capped at 500,000 strings, absence is not proof of global absence.
- The native factory `DeviceIntegrityNativeModuleFactoryImpl → w9z → b` exists, but `b.prepare` rejects public package `com.openai.chatgpt` and hardcodes `com.openai.chatgpt.internal`. Therefore the native integrity provider is not a usable public-package implementation if injected.

### Revised conclusion
The verified public APK has a requirements-only default integrity path: it can proceed when the server's chat-requirements response does not require device integrity; it deliberately stops with a clear error if `requiresDeviceIntegrity` is true and no injected first-party provider exists. The internal-only native implementation is compiled in but cannot run under the public package. Whether production public Free accounts receive `requiresDeviceIntegrity=true` is unknown without an authorized live app observation. This is a concrete client-side capability boundary, not evidence that the official app universally bypasses or satisfies device integrity.


## 2026-12-16T19:02Z — Public OAuth authorization-code + PKCE flow traced end-to-end to token endpoint

The run #15 source export is from the verified public base APK SHA `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0` (package `com.openai.chatgpt`, v1.2026.342 / 2634224). New exact source chain:

1. `t9h` supplies the OpenAI OAuth public client ID `app_xwBKzt04752TTSfXnki17hmB` (client identifier, not a client secret), public-build user-agent version `ChatGPT/1.2026.342 ... build 2634224`, and app configuration. Do not copy adjacent Google OAuth/config/key values from this class; they are outside the DSH requirement and some are sensitive.
2. `z68` constructs `ib8` with that client ID, a package-derived redirect URI, and `ib8.i` = `https://auth.openai.com/api/accounts/authorize`. The redirect URI for this verified public package is `com.openai.chatgpt://auth.openai.com/android/com.openai.chatgpt/callback`. `ib8.j` scopes are `openid email profile offline_access model.request model.read organization.read organization.write`.
3. `zsq0.b` generates three independent 32-byte random values (base64url without padding) for PKCE verifier, state and nonce. It sets `response_type=code`, `audience=https://api.openai.com/v1`, `client_id`, `redirect_uri`, SHA-256/S256 code challenge, state, nonce, requester app version and UI locale. Interactive flow additionally sets issuer `https://auth.openai.com`, `screen_hint=login_or_signup`, `hydra_flow=condense`, and optional workspace/ccaps metadata. A package/signing-derived `app_hash` is conditional; it is not proof of a server-accepted attestation.
4. `m5j1` launches a browser/custom tab and holds the auth transaction. `WebRedirectActivity` forwards the incoming URI to `WebAuthenticationActivity`. The activity checks exact configured scheme/host/path, compares returned `state` to the stored state, handles OAuth error parameters and extracts the authorization `code`. The PKCE verifier/state/nonce remain associated with the in-memory auth transaction object.
5. `k5j1` receives the callback code and the stored PKCE verifier; `p68.a` builds `sn8` with client ID, authorization code, verifier, configured redirect URI and optional auth-session logging ID. The DTO defaults `grant_type=authorization_code`.
6. `vdp0` calls the Auth API through `xep0` at exact relative path `oauth/token` using the `TokenExchange` operation. This confirms the public app's authorization-code exchange endpoint path; exact JSON serializer property names and complete DPoP header/body behavior still await the companion serializer/debug export.
7. After exchange, `k5j1` checks the returned ID-token nonce against the original nonce. `v6j1` validates issuer `https://auth.openai.com`, nonempty subject, expected audience, `azp` when multiple audiences are present, `exp` and `iat`. Subsequent account lookup/session persistence is handled by the previously traced account/session services.

### Corrected status
- Exact OpenAI OAuth client ID and auth-code endpoint are now confirmed; earlier checkpoint wording that the client ID/route were unresolved is superseded.
- Public-build user-agent is v1.2026.342/build 2634224. The older v1.2026.209 value noted in a prior historical checkpoint is not the user-agent of this verified APK and must not be used for DSH.
- This confirms a real public consumer-account OAuth authorization-code + PKCE flow in the official app. It does not yet prove that a standalone DSH client is authorized to use the same public client ID/redirect URI; server-side client policy, enrollment and attestation remain to be tested through a legitimate path. Do not forge app identity or attestations.


## 2026-12-16T19:10Z — Public conversation request, model catalog, history and SSE resume traced

Evidence: `chatgpt_services.valdimodule` from public APK base SHA `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; bounded module strings artifact `17021274825` (downloaded ZIP SHA-256 `45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c`). The 500,000-string cap applies; this module's relevant sections were present.

### Endpoints and request contracts
- Generated `ChatGPTConversationApiClient.getModels`: GET `/backend-api/models`; response decoder reads `default_model_slug` and available model slugs.
- Generated `getChatRequirements`: POST `/backend-api/sentinel/chat-requirements`; response decoder determines whether first-party device integrity is required and yields the sentinel requirements token for the normal path.
- New message: POST `/backend-api/f/conversation` (not the legacy `/backend-api/conversation` path). Headers include bearer access token, `ChatGPT-Account-Id`, JSON content type, and validated headers from the selected integrity provider.
- Message JSON includes action `next`, optional conversation_id, conversation_mode.kind `primary_assistant`, history_and_training_disabled false, a user message with text or multimodal_text/image asset pointers, optional attachment metadata (id, mime_type, name, size, source local), selected model, parent_message_id, optional model-written-DIL skill overrides, stream true and timezone offset minutes.
- Upload service uses `/backend-api/files` and `/backend-api/files/process_upload_stream`; conversation history image resolution uses `/backend-api/files/download` with conversation_id.
- History: GET `/backend-api/conversations` with offset 0, limit 100, order updated, expand false, is_archived false; GET `/backend-api/conversation/{id}`; PATCH `/backend-api/conversation/{id}` for title/visibility; pins use `/backend-api/pins` and `/backend-api/pins/conversation/{id}`.

### Streaming and cancellation — important correction
- Foreground path uses `ServerSentEventClient` over `StreamingHTTPClient`; a background stream worker may be selected when injected. The client tracks and cancels request, upload, stream and connection handles on cancellation/error.
- Decoder recognizes `resume_conversation_token` and `stream_handoff`, requires a `resume_sse_endpoint` option, validates that the handoff conversation matches, and carries conversation ID, event offset and resume token.
- `resumeChatGPTDirectStream` appends `/resume` to the supplied SSE endpoint, sends conversation_id, optional model, offset and stream=true, and adds `x-conduit-token`. Handoff is an SSE resume request.
- Correction to earlier checkpoint wording: the inspected ChatGPT conversation path does **not** show an SSE→WebSocket handoff. The separate `oai_websocket` module and authenticated WebSocket factory exist as platform infrastructure, but no ChatGPT conversation transport callsite to them was found in the exported `chatgpt_services` module. Treat prior `subscribe_ws_topic` wording as unconfirmed/withdrawn.
- Error mapping distinguishes 401 session expiry, 403 integrity/account-device rejection and 429 rate limiting. Model selection is checked against the account's model catalog; unavailable models are rejected client-side.

### DSH relevance
This closes much of the public consumer chat wire-contract gap at the client-source level. It does not authorize DSH to call private consumer endpoints or prove server acceptance from a different client identity. No live request, credential use or generation was performed.


## 2026-12-16T19:15Z — Challenge classification and Play Integrity contract clarified

- The public `ChatGPTRequirementsIntegrityProvider` sends `POST /backend-api/sentinel/chat-requirements` with an empty JSON request. Its decoder requires a nonempty requirements token and reads optional `turnstile`, `proofofwork` and `so` challenge objects, each with a `required` boolean.
- The client-computed `requiresDeviceIntegrity` is true if **any** of those three challenge objects has `required === true`. It is not a literal server JSON field and is not synonymous with Google Play Integrity alone.
- If none are required, the default provider returns header `OpenAI-Sentinel-Chat-Requirements-Token: <requirements token>`. If any are required, it throws before the conversation request; it does not solve Turnstile, proof-of-work or `so` challenges itself.
- The optional `ChatGPTDeviceIntegrityProvider` is used only when `getDeviceIntegrityService(platformServices)` returns a native service. It calls native `prepare` with account/access-token/base-URL and optional conversation/parent IDs. It validates returned header names against a whitelist (including `openai-sentinel-*`, selected OAI metadata headers and Sentinel headers) and accepts only a one-field JSON body patch containing nonempty `app_attest_challenge`.
- The embedded native implementation uses Google Play Integrity Standard API and posts to `/backend-api/playintegrity`, but it hardcodes `com.openai.chatgpt.internal` and refuses the public package. No Google project number, integrity token, nonce or other attestation value is retained in project docs.
- Therefore the public package's normal no-native-service path can only continue when the requirements response has no required Turnstile/PoW/so challenge. The internal native Play Integrity branch is not a usable public-package fallback. This does not establish what challenge mix a given public Free account receives at runtime.


## 2026-12-16T19:22Z — Manifest confirms no exported credential/session bridge

- The verified public APK manifest declares `WebRedirectActivity` exported for the package-derived OAuth callback scheme/host/path. `WebAuthenticationActivity` is explicitly non-exported. The redirect activity's reviewed implementation forwards the callback intent into the internal activity and finishes; it does not return an access token or Auth0 credential to the calling app.
- The manifest audit found no exported OpenAI account/session `ContentProvider`, token-broker `Service`, or permission-protected API for external apps to read or renew ChatGPT consumer credentials. File providers for files/glyphs/persona/clipboard are non-exported. Other exported components are system/deep-link/widget/sticker/payment integrations, not account token sharing.
- Therefore the public app's OAuth callback is an internal app flow, not an external DSH authentication bridge. Reusing the callback URI from DSH would not create an official credential-sharing API. No package/identity spoofing or token extraction is planned.


## 2026-12-16T19:30Z — Newly documented OpenAI OSS SIWC plan-usage route assessed (not activated)

### Official documentation findings
- OpenAI's current Sign in with ChatGPT open-source plan-usage docs describe a dynamic OAuth registration flow for open-source/local clients. The DSH repository `webmany1985-a11y/qwen` is confirmed public (`private=false`), so project visibility is compatible with the open-source client category.
- First registration uses `client_id=dynamic_agent_client`, actual app name via `agent_name_hint`, stable opaque `ext_agent_host_id`, fresh state/nonce/PKCE, loopback callback on `127.0.0.1` (example port 1455, exact path `/auth/callback`), resource `https://api.openai.com/v1`, identity scopes `openid profile email`, and plan scopes `offline_access resource.invoke chatgpt.tokens.use.direct`. Successful callback issues a user/workspace-bound `oaiapp_...` client ID, which must be persisted and reused; no client secret or partner API key is required.
- Token exchange is POST form-encoded authorization_code to `https://auth.openai.com/api/accounts/oauth/token` with issued client ID, code, PKCE verifier, exact redirect URI and resource. ID token must be verified against OpenAI JWKS, issuer, issued client ID audience, expiry and nonce; granted scopes must explicitly include `chatgpt.tokens.use.direct` before inference.
- Inference is Responses API only, with `store:false` and `stream:true`. The docs say this does not grant ChatGPT conversations or other account context. Preview limitations exclude Image Generation, File Search, Code Interpreter, native computer use, hosted MCP/connectors, audio/video, Files upload API and transcription; HTTP conversation state must be supplied in each request.
- Crucially, OpenAI's Quickstart explicitly states that **eligible ChatGPT Plus and Pro users** can use ChatGPT plan usage; it does not list Free users. The open-source route is available to open-source partners, but that does not make Free accounts eligible for the plan-use scope.

### Reconciliation with DSH history and owner decision
- The 2026-12-11 screenshot shows the old DSH Go consent flow reporting the required ChatGPT plan permission unavailable and disabling Continue. This is consistent with the currently documented Plus/Pro eligibility boundary for a Free account; it is not evidence that the official Android auth code flow is broken.
- This is a newly documented dynamic-registration OSS route, distinct from the old static SIWC/DCR/browser attempt. However the owner-approved 2026-12-16 decision explicitly lists SIWC/DCR/browser OAuth as inactive, and the current target is a genuine ChatGPT Free account. Therefore this route is recorded as a verified alternative for a future eligible Plus/Pro account, but is **not activated or implemented** and does not change the active primary route.
- If the owner later changes the account/priority, this route is preferable to reverse-engineering the private Android consumer endpoints: it is documented, user-consented, uses an issued client ID and Responses API, and avoids package identity spoofing. It still would not reproduce the full ChatGPT UI/backend feature set because of the preview limitations above.

Sources: OpenAI Developers, Sign in with ChatGPT Quickstart (https://developers.openai.com/siwc/quickstart), OSS plan-usage Overview (https://developers.openai.com/siwc/token-sharing-open-source), Registration and sign-in (https://developers.openai.com/siwc/token-sharing-open-source/sign-in), Preview limitations (https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations). Read on 2026-12-16.


## 2026-12-16T19:33Z — SIWC OSS eligibility caveat

The qwen repository is public, but recursive Git tree inspection found no LICENSE/COPYING file in any path. Public visibility is not proof of an open-source license or OpenAI open-source-partner eligibility. The current Free account is also not listed as eligible for ChatGPT plan usage. Do not claim this route is available to DSH; keep it inactive unless the owner supplies licensing direction and OpenAI eligibility is established.



## 2026-12-16T21:54+03:00 — Account/session lifecycle, full conversation transport and usage endpoint inventory

Evidence:
- Public APK base SHA-256: 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0.
- Embedded-assets workflow run 49849716513, evidence-repo commit a9d38a77c3c41785393ed065f1688441fb39d2c5, artifact 17023104036; downloaded ZIP SHA-256 45c27cd0e83059afef1632881f9af0387b7a03fbcf70bbc4143b67844f32b53c. The bounded scan covered 119 Valdi modules and 477,542 printable strings; raw modules were not exported.
- Targeted DEX source artifact 17024489686; downloaded ZIP SHA-256 cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270.

### Account and session layer
- ChatGPTAuthenticationApiClient.checkAccounts performs GET /backend-api/accounts/check/v4-2023-04-27. Its decoder includes account/account_user_id, plan_type, is_deactivated, and can_access_with_session. The controller excludes deactivated accounts and accounts explicitly marked can_access_with_session=false; plan_type is metadata, not proof of remaining message quota or Free-plan inference entitlement.
- OAIAuthenticationController restores a saved native session through the native credential provider when a nativeSessionId exists; otherwise it can restore a saved access token. It validates the token and re-establishes the account session before admitting requests.
- OAICredentialStore uses the secure persistent-store namespace com.openai.valdi.authenticated_session, with bootstrap/credential records. The saved record can hold a native session ID or access token plus account/session metadata. No credential values or key material were copied.
- OAIBearerAPIService adds Authorization: Bearer ... and, when an active account is selected, ChatGPT-Account-Id. It obtains access tokens from OAIRequestCredential; on a 401 it parses the error envelope and may retry once for token_expired. token_revoked/token_invalidated and require_sso_login follow invalidation/reauth paths rather than being treated as an ordinary refresh failure.
- The JS session layer delegates restore/refresh/clear to the native credential interface (OAINativeCredential). This is not an exported external token broker: the manifest audit found no exported account/session provider or credential-broker service. SessionAuthenticatedService also distinguishes Session and CodexCloud service categories; do not conflate ChatGPT consumer session with Codex.

### OAuth package identity correction
- z68 constructs the redirect URI from the running package name: <package>://auth.openai.com/android/<package>/callback.
- zsq0 computes a package/signing-certificate-derived app_hash, but only in its z=true branch. The ordinary browser sign-in path in k5j1 calls the builder with z=false; it does not add app_hash, issuer, screen_hint, or hydra_flow. A separate first-party authorization flow (gcp0) calls with z=true.
- Therefore the package-specific redirect remains confirmed, but app_hash is not a mandatory parameter of the ordinary browser login request. Server redirect/client policy for a DSH-owned callback remains unknown; do not spoof the official package or signing identity.

### Conversation API and streaming — expanded source detail
- Model catalog: GET /backend-api/models with iim=false and supports_model_picker_upgrade_presets=true; the client validates selected model against default_model_slug, models[].slug, and versions[].intelligence_presets[].model_slug.
- Requirements: POST /backend-api/sentinel/chat-requirements with an empty JSON object. The response token is sent as OpenAI-Sentinel-Chat-Requirements-Token when no turnstile.required, proofofwork.required, or so.required challenge is set. Any required challenge causes the default provider to stop before sending a conversation request unless a native first-party integrity provider was injected.
- New message: POST /backend-api/f/conversation, with bearer token, ChatGPT-Account-Id, JSON content type, and optional validated integrity headers/body patch. Body includes action=next, conversation_mode.kind=primary_assistant, history_and_training_disabled=false, user text or multimodal image pointers, optional attachment metadata, selected model, parent_message_id, stream=true, and timezone offset. Existing conversation context obtains parent_message_id through GET /backend-api/conversation/{id} when not supplied.
- Streaming: foreground ServerSentEventClient over StreamingHTTPClient; cancellation propagates to pending request, uploads and stream. Decoder handles delta-encoded events, conversation state, reasoning, DIL results and entity references. Handoff requires resume_conversation_token and resume_sse_endpoint, validates the conversation ID, and resumes by POST to <endpoint>/resume with conversation_id, optional model, event offset, stream=true and x-conduit-token. Maximum three handoffs. No conversation SSE-to-WebSocket handoff callsite was found.
- Files/history: POST /backend-api/files; upload content to a validated returned URL; POST /backend-api/files/process_upload_stream; history GET /backend-api/conversations (offset 0, limit 100, updated order, expand=false, is_archived=false), GET /backend-api/conversation/{id}, PATCH conversation metadata, pins endpoints, and /backend-api/files/download for authenticated image resolution.

### Quota and entitlement — not yet established
- The DEX contains a wham/usage request that adds OAI-App-Brand: chatgpt; its response schema and owning UI/callsite were not established in the bounded source export.
- A separate wham/rate-limit-reset-credits/consume request with a two-string body DTO exists; its invocation semantics and relationship to ordinary message limits are not established.
- Account-check plan_type and a model catalog do not prove Free-plan quota, reset window, or remaining generations. Do not mark consumer entitlement as confirmed until the actual usage response/call path and a legitimate account-level test establish it.

### Remaining source gaps and next actions
- DEX debug run 49873947466/job 153691332849 is still processing the per-DEX JADX pass (steps 1–5 completed; step 6 in progress at the last poll). Its log-fetch action returned HTTP 404; this is a tooling/log retrieval failure, not evidence that the decompile failed. No artifact yet.
- After that run completes, inspect p68.f and the auth coroutine method dumps. If the DTO companion serializers remain absent, add exact classes qn8, rn8, xvz0, yvz0 and relevant auth request continuations to a bounded follow-up export; use exact DEX/smali only if JADX still omits method bodies.
- Trace the wham/usage caller and decoder, and the reset-credit endpoint caller/DTO serializer. Then inspect the DSH provider/runtime integration seam and ordinary-chat tool registry before implementing an adapter.
- No DSH runtime/provider source changed; no live ChatGPT account request or generation was made; no APK was installed and no device/account settings were changed.


## 2026-12-16T19:45Z — Workflow progress retrieval limitation

- Run `49873947466` / job `153691332849` remains `in_progress`; completed steps: checkout, APK reconstruction/hash/ZIP validation, Java 17 and pinned JADX setup; per-DEX decompilation is still in progress; export/redaction/upload pending.
- `fetch_workflow_job_logs` returned Azure `404 BlobNotFound` twice while the job was active. A direct `mcp__GitHub__fetch` attempt to `/actions/jobs/153691332849` was rejected by the connector with HTTP 400: “GitHub Fetch URL is not an allowed public GitHub repository or search endpoint.” These are observability/tool-access failures, not evidence that the workflow failed. Continue polling the supported run-jobs/artifacts endpoints; do not cancel the run.



## 2026-12-16T21:57+03:00 — DSH host/provider seam and tool-parity assessment

Evidence: pinned upstream ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442; providers_api.dart blob 2f45666295b46e535a910769e29896ef729bb7f7; models_state.dart blob f0f133afbf3d63aa1197b27a1729aac76c2b13d1; auth bridge blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163; auth service blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6. Current qwen patch 0118 is the Codex-label regression patch, not a ChatGPT adapter.

### Generic provider path is insufficient for the consumer protocol
- The pinned DSH client ProviderApi enum exposes only openai-completions, openai-responses and anthropic-messages for hand-declared custom providers.
- ProviderProfile contains route/display name, protocol, base URL, API-key reference, static model list, headers, model overrides and default context/input metadata. It has no consumer-session object, account ID, token-refresh callback, sentinel challenge provider or custom transport lifecycle.
- Therefore a settings-only custom provider cannot implement the official Android ChatGPT consumer route. That route uses /backend-api/models, /backend-api/sentinel/chat-requirements and /backend-api/f/conversation, not the generic OpenAI Responses/Completions wire protocols. A separate Host-side adapter is required if the route proves viable.

### Existing subscription bridge is Codex, not ChatGPT
- The pinned appAuth bridge registers the llm-pi-ai/openai-codex and anthropic subscription routes through ctx.authorization.begin and stores their grants through the DSH credentials service. The current qwen patch 0118 explicitly changes the visible openai-codex label and tests from ChatGPT to Codex.
- The bridge's /backend-api/wham/usage call is attached to the openai-codex route. Its usage tests are explicitly mock-only and do not contact the service. This is adjacent evidence for the Codex adapter, not proof of ChatGPT Free message quota or eligibility. Keep it separate from the official Android ChatGPT session route.
- Patch 0117 adds ModelCapabilities parsing on the Dart client side. The hand-declared ProviderModelSpec does not carry this capability contract, and the earlier Host audit found no matching capability emitter. Do not mark tool support from provider/model names.

### Tool gateway parity gap
- DSH already has a shared Host tool registry and agent-loop pipeline; do not build a parallel registry.
- The inspected public ChatGPT Android conversation request builder sends user messages, model, parent, primary_assistant mode, stream and optional DIL settings; it does not include a DSH tools/function schema. Its event decoder suppresses tool-role messages and internal recipient-directed assistant messages rather than emitting generic external tool-call events.
- No source evidence currently shows that the public consumer conversation route can receive DSH tool definitions or return tool-call events to DSH. A text-only adapter would not satisfy the DSH shared-tool requirement. This is a confirmed gap in the inspected client contract, not proof that no other undocumented server contract exists.

### Decision and next work
- Do not wire ChatGPT into the generic custom-provider form or relabel openai-codex as ChatGPT.
- Continue the bounded DEX debug run for p68.f and serializer companions; trace the official APK's wham/usage caller/decoder separately from Codex; search the public ChatGPT modules for any external tool/function request contract; then decide whether a first-party consumer adapter can preserve DSH tools. No DSH runtime/provider source changed and no live account request was made.


## 2026-12-16T19:58Z — Quota endpoint request methods and DTO shape verified

From the already verified public DEX export (artifact 17024489686, SHA-256 `cefb801544aad9c6e74336282bfccd2a37cae2cff9fe636520a50d8ae9e23270`):
- `defpackage.yrp` coroutine case 4 builds `GET wham/usage`, adds request header `OAI-App-Brand: chatgpt`, and executes the request through the generic network client. No request body is set in this branch.
- `defpackage.u7y` coroutine default case builds `POST wham/rate-limit-reset-credits/consume`, serializes a `yle1` DTO containing exactly two string properties, and executes the request. The serializer companion/property names are not in the bounded export; the two values are passed from the caller as `q/r` strings.
- Both classes are synthetic multi-case coroutine dispatchers used for unrelated endpoints as well (yrp also contains compliance and aip/ledger calls; u7y also contains image-gen delayed accept, favorite-conversation and websites calls). Therefore the endpoint-bearing lambda class alone does not identify the feature/UI caller.
- No callsite for `new yrp(...)` or `new u7y(...)` is present in the selected source export, and no response decoder/caller was included. It is not yet known whether the usage response contains remaining messages, model-specific counters, reset timestamps, or whether the credit-consume endpoint is tied to ordinary chat limits.

### Next exact export
Add a reverse-reference pass over the full decompiled source roots for classes that instantiate `yrp` or `u7y`, and include the DTO serializer companions `xle1/wle1` plus relevant caller dependencies. Then trace the response decoder and the feature that calls each endpoint. Do not infer quota semantics from endpoint names or subscription UI strings.


## 2026-12-16T20:00Z — app_hash branch clarification

Correction to the broader PKCE parameter summary: the normal browser login callsite `k5j1` invokes `zsq0.b` with `z=false`, so the standard browser login does not add `app_hash`. The parameter is added only in a separate `z=true` flow (e.g. another callsite in `gcp0`). The auth builder has conditional branches; do not generalize the app_hash behavior to the normal browser flow.



## 2026-12-16T21:59+03:00 — Confirmed DSH Host adapter extension point; SIWC code used as static architecture reference only

Pinned upstream evidence: app/assets/engine/auth/siwc/provider.mjs, blob 4bfc70c5177e73ac5b9246bb12463404b5d6f712; app/assets/engine/auth/index.mjs, blob 78c3e9db53ca2d3df40f07ad704864f1789a20e6; app/assets/engine/auth/bridge.mjs, blob 8ff4aeb7b099fbb2f06d222e95cdbf662a438163. These are source inspections only; SIWC remains inactive and no SIWC request or login was performed.

- The existing DSH custom Host adapter pattern is explicit: a provider module imports LlmAdapter from @deepseek-ai/dsh-llm, implements providerInfo/listModels/resolveModel/prepareCall/stream, and registers with llm.registerAdapter([providerId], adapter). It returns unregister/dispose/invalidate lifecycle hooks and uses AbortController/AbortSignal for request cancellation.
- The SIWC reference adapter maps the DSH message/tool model to the OpenAI Responses API: options.tools are converted to Responses tools; function_call output events become DSH tool-call blocks; tool results are replayed in the transcript. It also maps text/reasoning/usage events, image attachments, model catalog and typed errors.
- That reference is specifically tied to provider ID openai-siwc, API openai-responses, https://api.openai.com/v1/responses and the SIWC OAuth grant/plan-use permission. It is not the official Android ChatGPT consumer route and must not be activated for the current Free-account target.
- This confirms a reusable Host-side adapter seam and demonstrates how DSH's shared tool registry can be preserved when the upstream protocol has a real function-call contract. It does not solve the official consumer route: the inspected Android /backend-api/f/conversation builder has no external tools schema, and its decoder does not emit generic external function-call events. Therefore a ChatGPT-specific LlmAdapter can be designed, but complete DSH tool parity remains unproven.
- The ordinary custom-provider settings model remains a separate, insufficient path: only OpenAI Completions, OpenAI Responses and Anthropic Messages protocols are configurable, with static API-key references and headers; it has no consumer account/session lifecycle or custom streaming transport.

Next: recover the official DEX debug artifact and exact token exchange serializers; trace the official APK's usage endpoint caller; then determine whether any legitimate consumer endpoint exposes an external tool-call round-trip. Do not copy the SIWC adapter's OAuth scope or Responses endpoint into the Free consumer adapter.


## 2026-12-16T20:06Z — Debug-level DEX decompilation phase completed

Evidence repo workflow run `49873947466`, job `153691332849`, exact SHA `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913`: APK reconstruction/hash/ZIP, Java 17, pinned JADX 1.5.7 and **per-DEX decompilation with `--comments-level debug` all completed successfully**. The source export step is now in progress; redaction and artifact upload are pending. No new artifact is available yet. The earlier Azure 404 log retrieval remains a tool-observability limitation. Next inspect debug dumps for `p68.f` and `o68`, then reverse-reference export for `yrp/u7y` callers.



## 2026-12-16T22:01+03:00 — Controlled orchestration candidate and app-replacement delivery boundary

### Tool support status — refine the blocker classification
The public Android client source still shows no native external tool/function schema or generic function-call event. However the owner-approved DSH goal explicitly permits a controlled orchestration adaptation for providers without native tool calling. Therefore absence of native tool calling is not yet a hard blocker.

Candidate to test (hypothesis, not implemented or confirmed): a ChatGPT-specific LlmAdapter can add a bounded, explicit tool protocol to the user-content instruction, parse structured tool intents from assistant text/SSE, emit standard DSH tool-call events, and dispatch only through the existing shared tool registry with schema/permission validation. Tool results may need to be sent back as explicit follow-up user messages in the same server-side conversation because the inspected public request builder sends user messages and uses server-managed conversation history. This changes role semantics and may expose orchestration text in the server transcript; test before adopting and disclose any fidelity loss. Preserve original DSH canonical history and tool-result provenance. Never execute arbitrary model text or unregistered tool names.

The DSH SIWC adapter is only a static architectural reference: it proves the Host LlmAdapter can emit tool-call blocks and use llm.registerAdapter, but its OpenAI Responses function-call contract and plan-use permission are not the Free consumer route. SIWC remains inactive.

### App replacement boundary
The owner-approved product goal says DSH is intended to replace the official ChatGPT app in the user experience, not to become a parallel optional client. The current canonical decision does not specify a same-package install/upgrade/signing mechanism, and the active protocol audit does not establish one. Do not assume either a new independent package identity or the official ChatGPT package/signature. Keep delivery/package/installer work separate and unresolved; do not change the device, install/uninstall apps, or modify package/signing configuration until the exact owner-approved mechanism is recovered and technically verified.

### Next work
1. Finish DEX debug run 49873947466 and recover p68.f plus auth serializers.
2. Reverse-reference yrp/u7y and export xle1/wle1 callers/response DTOs to understand usage/quota.
3. Design a mock-only controlled-tool orchestration prototype against the existing DSH LlmAdapter event contract; no live ChatGPT account request until its protocol and user interaction requirements are established.
4. Keep the delivery/package mechanism as a separate unresolved requirement.



## 2026-12-16T22:02+03:00 — Bounded full-module search for external tool-call contract

The complete extracted module-strings.tsv for all 119 Valdi modules was searched for external function/tool contract markers including tool_choice, tool_calls, tool_call_id, function_call, function_call_output, tool schema/definitions and external tool executors. No matching contract strings were found. The 5,847-source targeted DEX archive was also searched for these markers; no matches were found. This is bounded negative evidence over the exported public APK content, not proof that no undocumented server capability exists. Combined with the inspected ChatGPTDirectResponseClient request builder (no external tools array) and event decoder (tool-role/internal-recipient messages are not emitted as generic calls), native DSH tool calling is not present in the inspected public-client contract. Controlled orchestration remains a candidate under the owner-approved DSH architecture and is not yet tested.


## 2026-12-16T20:12Z — Non-interactive OAuth redirect-policy probe blocked by web tooling

A read-only authorization URL was prepared using the verified public Android client ID, the standard authorization-code/PKCE parameters and a DSH-independent loopback callback `http://127.0.0.1:1455/auth/callback`. The web opener returned “URL is not accessible via this tool”; container.download then refused because the exact normalized URL was not accepted as a previously viewed URL. No OAuth response was obtained, no redirect URI acceptance/rejection was observed, no login UI was reached and no user credentials were entered. This is a tooling-access failure, not evidence that the auth server rejects the redirect. Do not retry by spoofing the official package callback; an authorized test path or supported HTTP client is required.


## 2026-12-16T20:18Z — Quota HTTP-method attribution corrected

The 19:58 note's GET/POST labels are withdrawn. Both `yrp` and `u7y` call `vjc0.b(..., 23)`, which installs `new hb0((byte)22)` as the request-builder callback. The underlying `rjc0` starts with GET, but `hb0` can override it and is absent from the bounded export. Therefore the final HTTP methods for both `wham/usage` and `wham/rate-limit-reset-credits/consume` are unresolved. The latter definitely attaches a `yle1` serialized two-string body; no method claim until hb0 is recovered.



## 2026-12-16T22:06+03:00 — DEX debug run 14 complete; expanded serializer and reverse-reference export queued

### Run 14 result
- Evidence repository: webmany1985-a11y/telefon-kanal, commit ba7d170ea9b1b8c2f12d0dc461adc3c72a038913.
- Workflow run 49873947466, job 153691332849: all 9 operational steps completed successfully, including APK verification, per-DEX JADX with --comments-level debug, source export, redaction/validation and artifact upload.
- Artifact 17038290516, 14,156,279 bytes, SHA-256 ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06. Extracted 6,005 ZIP entries.

### New auth findings from the debug method dumps
- AuthApiImpl method p68.f now has a recovered JADX debug method dump. It constructs the token endpoint https://auth.openai.com/oauth/token and executes through the ytp0 HTTP service using a request-builder lambda class tp and response continuation k68. The tp class itself was not selected in run 14, so exact request serialization/headers remain open.
- p68.d wraps the request and retries after invalid_dpop_proof by correcting the DPoP proof timestamp from the server Date header. This confirms DPoP clock correction/retry behavior in addition to the earlier error categories.
- p68.g constructs a refresh DTO zvz0 and calls the generic token request path. Exact serialized field names remain open because its generated serializer companion classes yvz0/xvz0 were not in the artifact.
- p68.h issues POST https://auth.openai.com/oauth/revoke using a two-string DTO aic1. Its serializer companion zhc1/yhc1 remains to be exported.
- p68.a constructs the authorization-code DTO sn8; its generated serializer companions rn8/qn8 remain to be exported.
- The o68 coroutine debug dump confirms the revoke request body is serialized through aic1 and sent to auth.openai.com/oauth/revoke. No credential values were copied.

### Expanded evidence export
- Updated evidence-repo .github/scripts/chatgpt_apk_source_export.py at commit 134e892aaee475087cbefd6c588802ea4fc9181a (blob ae24c476da3104c9ea16096d54863a6e726d5e1f).
- Added exact classes tp, k68, i68, o68, aic1, sn8, zvz0, rn8, qn8, yvz0, xvz0, zhc1, yhc1, xle1, wle1, yrp and u7y; added a reverse-reference scan to include classes that instantiate/reference yrp/u7y in the full decompiled source roots.
- This triggered evidence workflow run 49880064056 (run number 15), currently in progress. It will validate the modified exporter and upload the targeted caller/serializer evidence.
- A local container.download syntax-check attempt was blocked because the raw URL had not been opened in the conversation; no script error was observed. The workflow run is the validation path. This was a tool limitation, not a workflow failure.

### Next
1. Poll run 49880064056; inspect the exported tp and serializer classes, plus reverse-reference callers for yrp/u7y and DTO serializers xle1/wle1.
2. Trace the official APK usage endpoint caller and response schema; keep Codex bridge mock parser separate from ChatGPT Free evidence.
3. After the auth/quota source audit is complete, prototype controlled tool orchestration against DSH LlmAdapter with mock-only tests. No live ChatGPT account request or DSH runtime change yet.



## 2026-12-16T22:08+03:00 — Token request headers and DPoP clock-skew retry detail from p68/k68 debug dumps

Run-14 artifact 17038290516 was inspected beyond the top-level p68 method dump. The exported k68 request continuation shows the actual token HTTP request builder behavior:
- Method is POST to https://auth.openai.com/oauth/token.
- It adds ChatGPT-Account-ID when an account ID is supplied, adds DPoP when a proof is available, and adds oai-uit: True.
- The request body is serialized through the supplied ltq0 serializer; if absent, an empty body serializer is used. The request is executed through the shared ytp0 HTTP service.
- Additional standard header constants are referenced through wrr and the DPoP proof through tnw; those small classes were not included in run 14 and are queued for a later exact-class export. Do not guess their values.

The p68.i/p68.d path confirms a specific refresh-only clock correction:
- It applies only when the request DTO is zvz0 (refresh token), and only for HTTP 400/401/403 with a response Date header and a server/local DPoP timestamp difference greater than 30 seconds in one direction or 300 seconds in the other.
- For the refresh request, error codes invalid_dpop_proof, refresh_token_reused and token_expired are considered, and HTTP 400 invalid_grant is also allowed into this clock-correction branch.
- The implementation updates the DPoP time offset from the server Date and retries the refresh request once. This does not mean every invalid_grant is a clock error; it means an invalid_grant from this refresh path is not by itself enough to rule out DPoP clock skew. Compare the response Date and DPoP iat before diagnosing.

Run 15 exporter is already in progress and includes tp, k68, i68, the OAuth DTOs/serializers and yrp/u7y reverse references. A subsequent exact-class pass may be needed for wrr, tnw, vnw and the feature-flagged request interceptor r3f1. No DSH runtime changes or live account calls.


## Superseding checkpoint — 2026-12-16T20:25Z — DEX debug export #16 succeeded; OAuth token lifecycle endpoints recovered

### Evidence integrity
- Evidence repo `webmany1985-a11y/telefon-kanal`, main SHA `ba7d170ea9b1b8c2f12d0dc461adc3c72a038913`; workflow run `49873947466`, job `153691332849`, SUCCESS.
- Artifact `17038290516`, 14,156,279 bytes, SHA-256 `ecac14bcbab8890900c91706134e8600e91f11fc8dc844d3e39bf6f3063e3f06` (matches GitHub artifact digest).
- Base APK SHA remains `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 11 DEX processed; JADX emitted 89,554 Java files. Nine DEX exited nonzero with 2,536 aggregate decompilation errors; classes10/11 exited cleanly. This is broad, imperfect decompilation, not 100% clean output.
- Exported 5,988 priority/package/dependency source files. Local SHA verification: 5,988/5,988 match, zero missing, zero mismatches. Local conservative secret scan found zero JWT-shaped strings, bearer literals or refresh/access-token assignment literals; GitHub redaction/validation step succeeded.

### Token endpoint and request details recovered from debug dump
- `p68.f` now has a recoverable instruction-level debug dump. Both authorization-code exchange and refresh-token grant use **POST `https://auth.openai.com/oauth/token`**. This is distinct from the newer OSS SIWC endpoint `https://auth.openai.com/api/accounts/oauth/token`.
- Request body is a Kotlin-serialized `ltq0` DTO (JSON path via `nrt0.w`), not the OSS SIWC form-encoded request. Request builder `k68` sets POST, a DPoP proof header, optional `ChatGPT-Account-ID`, `oai-uit: True`, default header presets `wrr.h/d/i` (plus optional `wrr.a`) and a retry policy. The DPoP proof is generated by coroutine/helper `tp` (source still missing from export). No bearer Authorization header is added in the visible token-exchange builder.
- Authorization-code DTO `sn8` carries client ID, code, PKCE verifier, configured redirect URI, optional auth-session logging ID and default `grant_type=authorization_code`. Callsite mapping is confirmed; exact serialized JSON property names await companion `qn8/rn8`.
- Refresh DTO `zvz0` carries two string values and defaults `grant_type=refresh_token`; `p68.g` constructs it and passes the account ID separately for the optional `ChatGPT-Account-ID` header. Exact serialized property names await `xvz0/yvz0`.
- Refresh retry: `p68.d` applies only to `zvz0` refresh requests. For selected DPoP/refresh errors (`invalid_dpop_proof`, `refresh_token_reused`, `token_expired`) with a response Date header and skew beyond +30s or -300s, it adjusts the DPoP clock offset and retries once. It does not blindly retry all `invalid_grant` responses.
- Revocation: `p68.h` / `o68` confirms **POST `https://auth.openai.com/oauth/revoke`** with a two-string JSON DTO `aic1`; exact field names/order await serializer `yhc1`. No DPoP header is visible in that revocation builder.

### Still unresolved / next exact work
- Missing source classes/companions: `tp`, `wrr`, `hb0`, `qn8`, `rn8`, `xvz0`, `yvz0`, `yhc1`, `xle1`, `wle1`; export them with targeted `--single-class` passes where normal JADX output is absent.
- Quota endpoints: `wham/usage` and `wham/rate-limit-reset-credits/consume` request builders both pass through `vjc0.b(...,23)` / `hb0(22)`; final HTTP methods remain unresolved until `hb0` is recovered. Reverse-scan the full normal decompile output for instantiating callers of `yrp` and `u7y`, then export response DTOs and UI/service callsites. Do not infer quota semantics from endpoint names.
- Exact serializer property names for auth-code, refresh, revoke and reset-credit DTOs remain open. No live auth/token request, no account credentials, no live inference and no DSH provider source change.


## 2026-12-16T20:28Z — Targeted class/call-graph workflow #17 started

Evidence repo `webmany1985-a11y/telefon-kanal` commit `de2fb6831b04ad1057d7cc45a97fe609c530b9a5` adds `.github/workflows/chatgpt-apk-targeted-analysis.yml`. Run `49881258447` is `in_progress`. It verifies the original base APK and performs single-class JADX debug/fallback extraction for `tp/wrr/hb0/qn8/rn8/xvz0/yvz0/yhc1/xle1/wle1`, plus DEX call-graph generation for `yrp/u7y` caller mapping. No DSH provider source changed. Next poll and validate artifact hashes/redaction.



## 2026-12-16T22:13+03:00 — Corrected Android consumer API base host

The public APK's OAIAuthenticationController constructor defaults its baseUrl to https://android.chat.openai.com on native platforms and https://chatgpt.com on web platforms (unless an explicit baseUrl override is injected). It constructs the HTTPClient from that baseUrl. ChatGPTConversationApiClient/ChatGPTDirectResponseClient use the session apiService, so the inspected Android account-check, model catalog, sentinel requirements, conversation, history and file routes are relative to the native default host https://android.chat.openai.com. OAuth token exchange remains on https://auth.openai.com.

Do not copy the DSH openai-codex bridge's https://chatgpt.com host into the Android consumer adapter: that is the Codex/web route and is separate evidence. Also do not classify the separate android.chat.openai.com/ces/v1 string as an inference endpoint; its purpose remains unknown.



## 2026-12-16T22:13+03:00 — Capability contract needs native-versus-orchestrated tool distinction

Patch 0117 currently defines ModelCapabilities.toolCalling as supported/unsupported/unknown, alongside streaming, cancellation, imageInput, fileInput, reasoning and contextWindowTokens. It has no field describing whether tool execution is native model function-calling or DSH-controlled orchestration.

If the ChatGPT consumer adapter uses the approved prompt/parse/dispatch/follow-up orchestration candidate, do not report native toolCalling=supported. Keep native toolCalling unsupported (or unknown until verified) and extend the provider-neutral capability contract with an explicit mode/capability such as toolCallingMode=native|orchestrated|unsupported|unknown or toolOrchestration=CapabilitySupport. The UI can then truthfully distinguish model-native function calling from DSH-managed orchestration. This is a design requirement, not yet implemented.


## 2026-12-16T20:32Z — Credential storage layers reconciled

The source shows two distinct stores:
1. Auth0 SDK cache: Android SharedPreferences `com.auth0.authentication.storage` (mode 0), with access/refresh/ID token, token_type, expiry, scope, refresh bookkeeping and key_pair_alias entries.
2. Valdi `OAICredentialStore`: PersistentStore namespace `com.openai.valdi.authenticated_session`, configured with `enableEncryption: true`, `disableBatchWrites: true`, userId and foreground-only access policy when lifecycle is provided. It stores a bootstrap credential record with either nativeSessionId or accessToken and optional account/session metadata. Web uses memory-only store; Android fails closed if secure native storage is unavailable.
The DPoP private key is separately handled by the Android Keystore layer. Earlier mentions of Auth0 SharedPreferences and the Valdi secure store refer to different layers, not conflicting findings. No credentials or key material copied.



## 2026-12-16T22:16+03:00 — Verified Auth0 DPoP key alias and Android Keystore lifecycle

The run-14 DEX source confirms the DPoP signing key is not stored as plaintext in either token cache or Valdi session record:
- Auth0 SDK token cache is Android SharedPreferences named com.auth0.authentication.storage. Its records include access_token, refresh_token, id_token, token_type, expires_at, scope, auth_session_logging_id, refresh bookkeeping and key_pair_alias.
- ci8.E reads the key_pair_alias from the Auth0 cache and calls py2.c(alias). py2.c retrieves the existing key pair through gax.f(alias), which loads an AndroidKeyStore PrivateKeyEntry.
- If a key pair must be created, py2.b calls gax.d(alias), which generates an EC key pair in provider AndroidKeyStore using secp256r1 and SHA-256. The private key remains in Android Keystore; only the alias is stored in the Auth0 cache. The key can be deleted through gax.e(alias).
- Separately, Valdi OAICredentialStore uses PersistentStore namespace com.openai.valdi.authenticated_session with enableEncryption=true, disableBatchWrites=true, userId and ForegroundOnly access policy. It stores a bootstrap record with nativeSessionId OR accessToken plus account/session metadata; web uses memory storage and Android fails closed when secure storage is unavailable.

These are two different storage systems. Do not describe the Auth0 SharedPreferences cache as the Valdi encrypted store. DSH must create and persist its own DPoP key and its own secure session; no official token or private key was copied or reused.


## 2026-12-16T20:35Z — Existing reverse-reference export run discovered

The evidence repo already has commit `134e892aaee475087cbefd6c588802ea4fc9181a`, message `audit: export auth serializers and usage endpoint callers`. It extends EXACT_CLASSES with auth/serializer DTOs and adds a full-source reverse-reference scan for `new yrp`, `new u7y`, type references and method refs. Per-DEX workflow run `49880064056` is `in_progress`. This was already in flight; no duplicate exporter change made. It complements targeted single-class/callgraph run `49881258447`.



## 2026-12-16T22:17+03:00 — Keep historical SIWC invalid_grant separate from ChatGPT native refresh recovery

The historical HTTP 400 invalid_grant events in the DSH ledger belong to the earlier SIWC authorization-code exchange path, not to the new public Android ChatGPT consumer route. The newly recovered public Android AuthApiImpl clock-correction retry is explicitly limited to the refresh-token DTO zvz0 and depends on a server Date/DPoP timestamp skew; no equivalent automatic retry for the authorization-code DTO sn8 is confirmed.

Therefore this new source finding does not explain or reclassify the old SIWC invalid_grant events. Do not attribute them to DPoP clock skew or Free entitlement without matching request type, DPoP iat, server Date and error evidence. Keep SIWC inactive and keep its historical failure record unchanged.


## 2026-12-16T20:38Z — Non-interactive Android OAuth redirect probe result

Run `49882095050` succeeded. One GET to `https://auth.openai.com/api/accounts/authorize` used the public Android client ID, standard PKCE parameters and DSH-independent loopback callback `http://127.0.0.1:1455/auth/callback`. No cookies or credentials were sent; redirects were not followed; no login completed. Response: HTTP 400, application/json, 160 bytes, no Location. The workflow saved only body SHA-256 `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9` and deleted the body, so the error code/description is unknown. This is not evidence of redirect/client rejection. Revise the probe to record only sanitized JSON error fields and retry once.


## 2026-12-16T20:45Z — Targeted DEX analysis #17 recovered request attributes, serializers and callgraph callers

Run `49881258447` SUCCESS; artifact `17038352455`, 7,784,731 bytes, SHA-256 `bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f`. Base APK SHA matches. Ten targeted Java files emitted; 10/10 indexed hashes verified, zero missing/mismatches. Local conservative secret scan: zero JWT, bearer, token-assignment or API-key hits.

### Exact request behavior
- `hb0` case 22 is a no-op; `rjc0` initializes method to GET; `vjc0.b` sets path/attributes but does not change method. Thus `wham/usage` is GET/no body, and `wham/rate-limit-reset-credits/consume` is GET with JSON body. This GET-with-body behavior is verified from builder state, not inferred from path name.
- `wle1` serializer: `redeemRequestId`, `creditId` (nullable).
- `xvz0` serializer: `clientId`, `refreshToken`, optional/default `grantType=refresh_token`.
- `qn8` serializer: `clientId`, `code`, `codeVerifier`, `redirectUri`, optional `authSessionLoggingId`, optional/default `grantType=authorization_code`.
- `yhc1` serializer: `clientId`, `token` for `/oauth/revoke`.
- `wrr` defines Ktor request attributes, not headers. `k68` sets NoIntegrityCheck, ManualUnauthorizedHandling, NoHttpLogging and conditionally NoAuth. Visible actual token-request headers: DPoP, optional ChatGPT-Account-ID and `oai-uit: True`.
- `tp` case 5 builds DPoP via `oy2.a(url, j68(... nowEpochSeconds ...))` using the p68 clock provider.

### Call graph
`callgraph.dot` (46,262,012 bytes) and target edge report identify `yrp` constructor callers: `lsp.a`, `zne1.b`, `gq81.H`, `kaa.invokeSuspend`, `z880.a`; `u7y` callers: `nh71.p`, `q8y.L`, `ytj0.O`, `lhi0.v`. Their source is not in this targeted artifact. Inspect the in-flight full-source reverse-reference run `49880064056`; if absent, add these exact caller classes to the next targeted run.



## 2026-12-16T22:22+03:00 — Run 17 resolves quota HTTP methods and serializer fields; correct wrr interpretation

Evidence artifact: webmany1985-a11y/telefon-kanal workflow run 49881258447, artifact 17038352455, 7,784,731 bytes, SHA-256 bc9726413d3486e2af0d527fbc3c92718264479fedf9bf603b6f2c9886c0b52f. Targeted single-class JADX export and full DEX callgraph completed; callgraph exit code 0.

### Quota request methods and body
- yrp.invokeSuspend issues GET /backend-api/wham/usage and explicitly sets OAI-App-Brand: chatgpt. This is now confirmed from the caller method, not inferred from the request builder default.
- u7y.invokeSuspend issues POST /backend-api/wham/rate-limit-reset-credits/consume. It explicitly sets zic0.c (POST), serializes a yle1 DTO, and the wle1 serializer defines redeemRequestId (required string) and creditId (nullable string).
- The usage response decoder/caller semantics, reset-credit response meaning, and Free-plan eligibility remain unknown. The DSH Codex bridge's mock parser is not proof of the Android Free response.
- DEX callgraph identifies constructor callers: yrp from lsp.a, zne1.b, gq81.H, kaa.invokeSuspend and z880.a; u7y from nh71.p, q8y.L, ytj0.O and lhi0.v. Caller source export is pending from run 15's reverse-reference scan; no UI meaning inferred yet.

### Auth serializer details
- qn8 serializes the authorization-code request fields clientId, code, codeVerifier, redirectUri, optional authSessionLoggingId and optional grantType (default authorization_code).
- xvz0 serializes refresh fields clientId, refreshToken and optional grantType (default refresh_token).
- yhc1 serializes revoke fields clientId and token.
- The targeted exporter had partial JADX exits for tp/hb0/qn8/wle1 but produced Java files; callgraph succeeded. These are source artifacts, not runtime tests.

### Corrected wrr interpretation and DPoP path
- wrr is not an HTTP-header constants class. It defines typed Ktor request attributes: NoAuth, DisableDPoP, RequestAccessToken, ManualUnauthorizedHandling, RetryExpiredAccessToken, MixedAuth, NoAccountId, NoIntegrityCheck, NoHttpLogging, ConversationRequestId, ProjectRequestId, SensitiveFileRequestRoute, FailOnPlayIntegrity and BodyIntegrityCheck, plus host allowlists.
- The k68 request continuation sets several wrr attributes; the actual OAuth token headers separately confirmed are ChatGPT-Account-ID (when supplied), DPoP and oai-uit: True.
- tp.invokeSuspend case 5 creates a DPoP proof by calling oy2.a(endpoint, j68(nowEpochSeconds)) and returns tnw. The proof/key helper classes oy2, tnw and vnw still need exact export; do not infer their full JWT/nonce behavior from the callsite alone.

Next: inspect run 15 caller-source output; export oy2/tnw/vnw and request policy helpers; trace the wham/usage response decoder and UI caller; then prototype the DSH adapter with mock-only tests. No live account request or DSH runtime change.


## 2026-12-16T20:42Z — OAuth redirect probe #19 still inconclusive

Run `49882784039` SUCCESS. Same non-interactive request returned HTTP 400 application/json, 160 bytes, no Location; body SHA `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9` matches the first probe. Improved top-level JSON parser found no `error` or `error_description`. No credentials/cookies, no redirects, no login. Cause remains unknown; next capture only a sanitized 400-byte response excerpt to reveal nested/non-JSON error content.


## 2026-12-16T20:48Z — Concurrent nested OAuth error parser update discovered

The evidence repo main branch has subsequent commits `707e030f1df5501a318a4b6979fe7224bec2fcbe`, `2ff3a152711cfd5dd41e10292faff05b757ad054`, `e3f52253c28b1bcc7acb42e6da3cdb67e13d16bd` fixing nested OAuth error parsing and redaction. Run `49883819349` is queued. No duplicate workflow edit made; inspect its sanitized output after completion.


## 2026-12-16T20:50Z — OAuth redirect probe #20 reveals nested error code

Run `49883819349` SUCCESS. Response: HTTP 400 JSON, 160 bytes, no Location. Sanitized parser reports `error.code=invalid_authorize_request`, `error.message=Invalid authorize request`, nested keys `code,message,param,type`; body SHA remains `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9`. No credentials/cookies, no redirects, no login. The request is rejected, but param/type values were omitted, so exact cause remains unknown; do not label it redirect mismatch yet. Next capture only error.param and error.type.



## 2026-12-16T22:24+03:00 — DSH host credential file security posture verified

The DSH Host credential service used by AuthBridge is file-backed: credentials-local writes grant payloads to $DSH_HOME/.credentials.yaml as plaintext YAML. The Android app manifest explicitly documents this posture with the comment “The rootfs contains plaintext credentials; exclude it from Android backup” and sets android:allowBackup=false. This places the file inside the app-private rootfs and disables Android backup, but it is not application-level encrypted.

This is separate from AppSecureStorage/ProviderKeyVault, which uses flutter_secure_storage backed by Android Keystore on Android and keeps a secure copy of custom provider API keys before re-pushing them into the Host store. Do not describe the Host YAML as encrypted. For the ChatGPT consumer route, keep the DPoP private key inside Android Keystore and store only its alias in the Host credential record; refresh/access tokens would follow the existing app-private Host credential-store posture unless a dedicated encrypted credential provider is implemented. No secrets were copied into project docs.


## 2026-12-16T19:33Z — OAuth probe #21 and official authorize request comparison

The revised non-interactive probe (run `49884436796`, artifact `17039082526`, ZIP SHA-256 `84f1c21e01b0cdbce5d59bfd5e0bb8ca7469c743c5cbb584cba12ef0596634f4`) returned HTTP 400 JSON, 160 bytes, no Location. Sanitized nested error: `invalid_authorize_request`, `Invalid authorize request`, type `invalid_request_error`, param absent/null. Body SHA-256 `e8b4958221a59c00ecab1f7098306a9b0e3610a1a545502aac7bc84669ea68e9`; no credentials/cookies, redirects or login. The result does not identify a rejected parameter and cannot establish redirect URI mismatch or invalid client.

Compared the exact run #14 source builder. Indexed sources `ib8`, `t9h`, `z68`, `zsq0` hashes: `46efb61376a0a46cd65506f78b2ee3ceadc8738830dccdb6bc1d31e3d8083418`, `c5ee637443c7572f4184e3c12614afbc3367e69fe0c279d0bfedeea421077d5c`, `b0cbb29e2627dd1ed03b0d346aa53c5a1e8156e3d0be48add5cb2e41974513e5`, `26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b`. The app callback is built by direct concatenation as `packageName://auth.openai.com/android/packageName/callback`. Its authorize request adds app-version, locale, Android device ID, issuer, optional capabilities, screen hint, Hydra flow and an `app_hash` derived from package name plus signing certificate. PKCE verifier/state/nonce each use 32 random bytes encoded Base64URL. The probe instead used a loopback callback and 16-byte hex state/nonce, and omitted the app-bound fields. It matched the source scope set and audience but was not a faithful app request.

No further live authorize probes or attempt to reproduce the official package/signature/app_hash. Continue with static helper/caller exports; determine whether a supported external consumer-auth path exists before changing DSH runtime.


## 2026-12-16T19:46Z — Full caller export, quota endpoint semantics, DPoP and integrity layers

Run #15 `49880064056`, artifact `17039468587`, ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`, base APK SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. Eleven DEX files produced 89,554 Java sources; nine JADX runs exited 3 with 2,536 errors, two exited 0. The selected source index contains 6,247 entries and every hash matched; the redaction scan was clean. This is partial source recovery, not a clean complete decompile.

The caller sources resolve the quota methods. `zne1.b` refreshes `wham/usage` through `yrp(byte 4)`; `yrp` explicitly sets GET and assigns no body. Its `soe1` response is wrapped in timestamped `kqe1` state. The serializer `roe1` and nested DTOs are missing, so detailed response JSON fields/limits are not yet known. `ytj0.O` calls `u7y(byte 3)` for POST `wham/rate-limit-reset-credits/consume`, with `redeemRequestId=bvt0.b` and `creditId=bvt0.a`. Response statuses in `vle1`: `reset`, `nothing_to_reset`, `no_credit`, `already_redeemed`, `unknown`; `ytj0.L` handles distinct UI outcomes. Other `u7y` constructors map to websites, image-gen delayed accept, and favorites, not quota consume.

Run #21 `49884093134`, artifact `17041272137`, SHA-256 `308ede7d008c38ce18ddc8e62c143e7e890425a241491988a7f5661a3a367cdc`, verified same base APK; 17 sources hash-matched, callgraph exit 0. DPoP key generation uses AndroidKeyStore EC secp256r1; alias is stored under `openai.login.dpop.`/credential key `key_pair_alias`. Signer uses SHA256withECDSA. Proof construction includes method, normalized URL, random JTI, optional SHA-256 access-token hash, issue time and public EC JWK; compact proof is signed and attached as `DPoP` header. `tnw` stores proof/time; `vnw` provides clock offset; `p68` retries refresh after server-time correction for DPoP/refresh errors. A separate lookup-key nonce is required to decode as 32-byte Base64URL; `gaz` caller and standard DPoP-Nonce transport remain missing.

Three integrity mechanisms are distinct: conversation token generator `dgt` (feature-gated, conversation context/device ID, Play Integrity Standard API, cached); request-level `p8e` (generates token and attaches `X-Sentinel-Payload`, with explicit failure marker); and device integrity `com.openai.valdi.integrity.b` (sentinel chat requirements, Google Play Integrity token, POST `/backend-api/playintegrity` with package/device/nonce/token). `vmd` and `y33` show protected conversation/sentinel paths and Android package/device/sentinel headers. These are confirmed client-side behaviors; server enforcement for each route is still unknown.

Next targeted export should cover missing quota serializers (`roe1/bpe1/nle1/jne1/ame1/zle1`), first-party auth DTO (`jnb0`), DPoP lookup-key/JWK/claims classes (`gaz/eaz/qby0/tby0/p171`), and integrity payload/result/caller classes (`kk11/ik11/b5e/a5e/xft/fgt/hhc1/n4e/j2e/n8e/e7v/pfq/p3b/r3b`). No DSH source/runtime/device changes were made.


## 2026-12-16T19:58Z — Public ChatGPT package acquisition

The current integration decision says the public package `com.openai.chatgpt` must be audited before choosing the final auth path; the internal `com.openai.chatgpt.internal` build is not the implementation target. APKPure's public page lists version `1.2026.342`, versionCode `2634224`, XAPK 143.3 MB, reported file SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`, signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea`. APKMirror's older 1.2026.328 page reports the same SHA-1 signer and certificate SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`; only the public 1.2026.342 APK's own signature verification will settle this.

Created `.github/workflows/chatgpt-public-apk-acquisition.yml` in evidence repo, commit `4ded9af2b5aa93091e93c8a7c5ba199178eb14e1`, run `49888299556` in progress. Workflow is read-only: download XAPK, verify package/version, verify signatures for every split, enumerate DEX, upload evidence. No APK installation or DSH runtime modification.


## 2026-12-16T19:52Z — Public APK acquisition and DEX equivalence verified

Public package acquisition run `49888299556` succeeded. Artifact `17041219962`; outer artifact ZIP SHA-256 `080fc1e38cd3f5a3a3e4d2310940d3df25252d9330f21d12b9ffdd9f2bd69332`; XAPK SHA-256 `0454e50e254c666bfb2b4f64b926f5ac0154aba60f36cf692abb5f1b86188f11`. All 20 split APK signatures verify and match signer SHA-1 `51a2f260766c9c1a83b7dd5b4572040ac23e4aea` and SHA-256 `b24f4bfbb3cf293f938703b9d87027c1102cc36dc4fa206910e08927db40473c`. Public package/version: `com.openai.chatgpt`, `1.2026.342`, code `2634224`; 11 DEX. Public base SHA-256 `a1d022de0153d22cefc654ff1a4b1589f1bef60845f8e768fc58c3fea5285030`.

Prior source audit base SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0` differed at the APK-container level despite matching package/version/signer. Corrected comparison run `49889565637` / job `153746760353` SUCCESS, artifact `17043790330`, ZIP SHA-256 `0322825b827d0b13f134bc771cd6fe560150b41b918becdfda939856bf27afc0`. All 11 old/public DEX SHA-256 values match exactly: 11 identical, 0 different, 0 missing. The run #14/#15/#21 source audit is therefore applicable to the public APK.

Failed first comparison run `49889456961` / job `153746199197`: `actions/download-artifact` extracted the artifact into the target directory, but the first workflow version searched for a nested outer `*.zip`; `test -n "$OUTER_ZIP"` failed before XAPK verification and DEX extraction. The workflow was corrected to find the extracted `*.xapk` and normalize colon-separated apksigner digests; corrected run passed. The failed run's artifact contains only old-base verification and no DEX comparison.

Run #22 `49887375620` / job `153738834868` remains in the single-class targeted decompilation step at the latest poll; no artifact yet. It targets the still-missing first-party DTO, quota response serializers and DPoP/JWT crypto helpers. Do not duplicate it. No DSH app/provider source, runtime, device, account or settings changes.


## 2026-12-16T20:08Z — Run #22 closed; conversation protocol export started

Run #22 `49887375620` / job `153738834868` completed SUCCESS. Artifact `17042277095`, ZIP SHA-256 `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; original base SHA matched; 31/31 source hashes matched the targeted index; callgraph exit 0; secret scan zero hits. Fourteen classes exited JADX 3 but emitted source, seventeen exited 0.

Corrected interpretations: `jnb0` is a coroutine lambda (onboarding branch calls `gcp0` with `rg8/gg8/oy2` and constructs `np/dw` request work), not a DTO. `mte1` is not established as the first-party body. `gy2` is a clock/time helper, `iy2` signing coroutine, `j6w0` generic callback. `roe1` wraps `qoe1`, which is the still-missing usage serializer. `ki8` lists Email/Google/Phone/Apple/Microsoft; `gg8` is a sealed auth-method type. `gaz` validates 43-character Base64URL challenge and invokes `oy2.c`; `eaz/fxk0/axk0` remain missing. DPoP JWS header model `qby0` uses `typ=dpop+jwt`, `alg=ES256`, public JWK; payload model `tby0` callsite maps method/url/iat/jti/optional ath; `jan1.n` signs SHA256withECDSA and converts DER to JOSE raw R||S.

Run #23 `49892544896` / job `153757087883` started for conversation network/service and usage-response gaps. It adds `cpu/vav/f1t/lmc/m1t/l2b/u4t/k1t/soe1/qoe1/np/gcp0/rcp0/rg8/ConversationStreamingService`, while repeating the previous 31 targets; at last poll targeted decompilation remained in progress and no artifact existed. No DSH source/runtime/device changes.


## 2026-12-16T20:22:31.401Z — Independent validation of targeted DEX artifact #22

Downloaded completed evidence artifact `17042277095` from `webmany1985-a11y/telefon-kanal` run `49887375620` to `chatgpt-run22-targeted.zip`. Outer ZIP SHA-256: `d6a7f848722fe3910d6c6fcdba0d7336b6066990e29d19ea2fe2ba0c5ab6ff2a`; `unzip -t` passed. Base verification in artifact: expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX files listed. Callgraph exit code 0.

Extracted all 31 targeted Java files. Summary: 16 JADX invocations exited 0; 15 exited 3 but each still emitted one Java source file. The source index has 31 entries. An initial local hash-verification script incorrectly prepended the archived `audit/` directory, reporting all 31 as missing; this was a path-mapping error in the verifier, not an artifact defect. Corrected mapping strips the `audit/` prefix: 31/31 source SHA-256 values match, 0 missing, 0 mismatches. Independent conservative scan of the 31 Java files found 0 JWT-shaped literals, 0 bearer-token literals and 0 access/refresh-token assignment literals. Workflow redaction self-test/validation had also passed.

### Confirmed source details from the artifact
- `gaz` validates the lookup-key challenge against `[A-Za-z0-9_-]{43}`, calls `oy2.c`, and maps the returned proof/key data to `axk0`; `oy2.c` decodes a canonical 32-byte Base64URL nonce, builds a public EC JWK from the KeyPair, and invokes the DPoP signing-key service. `tp` case 5 invokes `oy2.a` with the request URL and the p68 clock's `nowEpochSeconds` callback. This is source-level behavior; exact missing helper serializers and full server challenge semantics remain open.
- `qby0` defaults DPoP header type to `dpop+jwt` and algorithm to `ES256`, with public JWK data. `tby0` is the payload DTO; exact serializer/property mapping remains to be read from its missing companion.
- `jnb0` is a synthetic coroutine dispatcher, not a DTO. Its relevant branch invokes `gcp0` through `ytp0`, constructing `np/dw` work with `rg8`, `gg8` and `oy2`; its precise request/response semantics remain pending run #23.
- `gg8` is a sealed auth-method type; `ki8` enumerates Email, Google, Phone, Apple and Microsoft. This is a native sign-in method list, not proof each method is enabled for every account.
- `wle1` serializes reset-credit fields `redeemRequestId` and nullable `creditId`. `roe1` delegates to `qoe1`; `qoe1` is not present in this artifact, so usage-response fields remain unresolved.

Run #23 remains the in-flight conversation/network and usage-response export. No DSH provider source, device, account or settings changes.


## 2026-12-16T20:24:08.537Z — Independent validation of full-source DEX artifact #15

Downloaded run `49880064056` artifact `17039468587`. ZIP SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`; `unzip -t` passed. Base APK expected=actual SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. The archive contains 6,247 Java sources across 11 DEX. Decompilation summary: classes.dex through classes9.dex exited 3; classes10.dex and classes11.dex exited 0 (JADX produced sources despite partial errors in the first nine DEX).

The first independent index-verification attempt treated every line of `auth-source-index.txt` as a hash record and looked up paths without the `auth-sources/` prefix, falsely reporting missing files. Inspection showed the first 13 lines are DEX-copy summary, followed by 6,247 SHA-256/path entries. Corrected verification selects 64-character hash rows and resolves them beneath `auth-sources/`: **6,247/6,247 matched, zero missing, zero mismatches**. Independent conservative scan of all 6,247 Java files found zero JWT-shaped literals, zero bearer-token literals and zero access/refresh-token assignment literals.

### Additional source cross-checks
- `p68.java` contains the exact native OAuth token URL `https://auth.openai.com/oauth/token`; refresh clock-correction retry is visible in the AuthApiImpl control flow. `t9h.java` contains the public app version/user-agent and OAuth public client identifier; adjacent unrelated config values were intentionally not copied into project notes. `z68.java` constructs the package-derived callback URI from the application package name and `auth.openai.com/android/.../callback`.
- `com.openai.feature.conversations.impl.conversation.stream.a` checks SSE event metadata for `resume_sse_endpoint` and `subscribe_ws_topic`, records the resume endpoint/topic and throws `StreamHandoffException` to trigger handoff. This confirms the SSE handoff marker and WS topic branch at the native DEX layer; it does not by itself prove a complete usable WebSocket reconnect/cancel contract.
- `OAIAuthenticatedAccountService` exposes account-scoped `apiService`, identity, scope, max WebSocket message bytes, `connect(request, listener)` and `revalidate(completion)`. These are native bridge contracts, not proof of a DSH adapter.

The per-file hash verification is now independently reproduced from the artifact; this supersedes the earlier local verifier's false missing-file result. No live account request or generation; no DSH source/device/account changes.


## Run #23 targeted DEX audit — 2026-12-16T20:51:43.561Z

Artifact `17046997135` from evidence run `49892544896` downloaded to `chatgpt-run23-targeted.zip`. ZIP SHA-256 `4a90b9cc2d76b0f83cdd25e18a145fdfc11211d8e13f1fcd604a46cfd1e1ce6b`; ZIP integrity passed. Base APK expected=actual SHA-256 `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. All 46 targeted classes emitted one Java file; 19 JADX exits 0 and 27 exits 3 with output. Corrected source-index mapping (strip `audit/`) verifies **46/46 SHA-256 matches**, zero missing/mismatch. Independent conservative secret scan: zero JWT-shaped literals, zero bearer-token literals, zero access/refresh assignment literals. Workflow redaction validation passed.

Callgraph step succeeded (exit 0). DOT graph is non-empty: 306,823 nodes and 1,075,859 edges; target-edge list 4,067 lines. `callgraph-jadx.log` reports progress 0/0, but the produced DOT is populated; treat the progress line as a logging anomaly, not an empty graph. The callgraph has useful qgu/u4t/ConversationStreamingService edges.

### New confirmed findings
- `ConversationStreamingService` is an Android keepalive/watchdog service. `onStartCommand` returns START_STICKY and schedules a local stop after 20 minutes. It is not a remote conversation-cancel endpoint.
- `u4t` is the large conversation coordinator. It handles submit/steer/queue/interrupt state, stream-status/resume checks and local `ConversationTerminatedException`; a `canceled` analytics event is visible. No remote cancel endpoint was surfaced in these sources. Remote server cancellation remains **unconfirmed**.
- `u4t.z0(conversationId, ...)` logs “Initial fetch stream status”, checks local streaming state and invokes the status/resume fallback. JADX failed to reconstruct this method due type-inference overflow (`updateSeq=11281`); debug bytecode is present, but its method body is not reliable source. This is a concrete remaining decompilation gap.
- `vav` is the generic native API transport. It restricts requests to HTTPS port 443 on `android.chat.openai.com` and paths under `/backend-api` or `/backend-anon`. It attaches `oai-session-id`, `x-oai-convo-session-id` and `x-oai-turn-trace-id` through its header helper. This is the app transport allowlist, not proof of any particular endpoint body.
- `gcp0` constructs the relative route `api/first_party_authorize/next`; `np` builds a `td8` body from the `rg8` auth stage and `gg8` method and attaches DPoP material via `oy2`. `rcp0` is part of the stage controller. `rg8` includes lookup_key_authentication, login_or_signup_start, create_account_password, email_otp_verification, contact_verification, about_you, workspace and push_auth_verification. `td8` itself and its serializer are still missing and must be exported.
- `qoe1` is the usage response serializer. Confirmed top-level keys: `rateLimit`, `codeReviewRateLimit`, `additionalRateLimits`, `credits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown`, `showUnifiedUsageInSettings`. Nested serializers/types are still incomplete; run #24 targets them. Do not infer the usage endpoint path from these DTO names.
- Callgraph maps `q1f.invokeSuspend` into `woe1.O(soe1, ...)`; the usage request/mapping classes `q1f` and `woe1` were not exported. The conversation coordinator `u4t` uses concrete repository `qgu`; its callgraph methods delegate into `gyw` network operations and `cpu`. These are still missing from the source export.

### Remaining export plan
Run #24 `49896080851` is now in progress, targeting 19 non-overlapping auth/DPoP/usage classes. After it completes, the next custom targeted export should include at least `qgu`, `gyw`, `hos`, `td8`, `woe1`, `q1f`, and the relevant serializer/request wrapper discovered from the callgraph; combine with the reserved integrity classes only if the total remains within the workflow budget. Keep `u4t.z0` on a separate debug/re-decompile target list because standard JADX output failed. No live auth/generation, DSH source/device/account changes.


## 2026-12-16T21:03Z — Independent source-level review of app-specific authorization identity

Downloaded and revalidated full-source DEX artifact #15 (17039468587, run 49880064056): ZIP SHA-256 55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf; unzip -t passed. The source index hashes for zsq0.java, x1c0.java, and gcp0.java match the extracted files exactly:
- classes/defpackage/zsq0.java: 26de18173f8a46e540b55992977509bd15eebdb5a49f1d22d4f0a9e75dc8295b.
- classes2/defpackage/x1c0.java: a1d80d9f7e0c7e4c361769496cb6c6fcda2046fbf9843e4c8ec0db22363ef812.
- classes7/defpackage/gcp0.java: 8fb328dea3fb45555f17c2e54888d5644fc0dfa5026c1892882a58856c729781.

Confirmed call path: gcp0 invokes the ysq0 authorize builder with its app-specific boolean set to true. In that mode zsq0 obtains the installed application's package name and signing certificate through PackageManager/SigningInfo; when certificate data is available it derives an app_hash value from those local identity inputs and includes it in the first-party authorize parameter map. The helper x1c0 supplies the certificate-byte formatting used by that derivation. This is stronger evidence than a copied User-Agent/package header: the request value is bound locally to the installed package/signing certificate. Do not copy or synthesize another package's value. This finding documents the official client behavior only; it does not prove which server endpoint enforces the value, whether it is mandatory for every account/flow, or whether DSH has an official enrollment path.

Separate mode distinction: the same builder has a non-app-specific call path (gcp0 uses true; a separate caller in k5j1 uses false). Therefore do not generalize this one first-party onboarding mode to every authorization route. The precise account/login stage and response behavior still require the pending DTO/serializer export.

Also independently inspected run #23 artifact 17046997135: downloaded ZIP SHA-256 e95243996548aab87005d1a47efb6b63ae81d940d1c7581d5d44cd7ba9dc71c8; ZIP integrity passed. Direct source review confirms u4t has local coroutine cancellation and stream-status reconciliation, but the exported source contains no proven remote-cancel endpoint. qoe1 maps the eight usage top-level fields to nested serializers, but the semantic nested fields remain dependent on run #24.

At 2026-12-16T21:03Z, evidence run #24 (49896080851), job 153787528530, remained in_progress at step 6 (single-class auth/quota decompilation); steps 1–5 passed, steps 7–9 pending, no artifact. Job-log retrieval returned Azure BlobNotFound (HTTP 404), so no class-level result or workflow failure can be inferred. No duplicate run started. No DSH source/runtime, device, account or settings changes; no live login or generation.


## 2026-12-16T21:06Z — Run #24 validated; Device Key, DPoP and usage DTO evidence expanded

Run #24 completed successfully: workflow run 49896080851, job 153787528530, artifact 17048827034 (7,845,185 bytes). Downloaded ZIP SHA-256 5a41b21503c99d039b1cb63cc099376c83623c677f2bef530b4e8c7468d6dbc3 matches GitHub's artifact digest; unzip integrity passed. Original APK SHA-256 expected=actual 99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0; all 11 DEX present. Targeted source index: 19 rows, 19 files, 19 SHA-256 matches, no missing/mismatched sources. JADX status: 14 exit 0; 5 exit 3 with one Java output each (dw: 11 reported errors; rby0, bne1, lle1, kte1: 1 each). Do not equate exit 3 with missing source; retain the warnings and treat affected reconstructions as requiring review. DEX callgraph exit 0: 306,823 nodes, 1,075,859 edges, 5,129 target-edge lines. Workflow redaction self-test passed (6 cases), 46 text files redacted; independent conservative scan found zero JWT-like literals, Bearer literals or access/refresh-token assignments. Job logs confirm these results and successful artifact upload.

New auth flow evidence (run #24 classes eaz, fxk0, axk0, fg8, eg8; cross-checked against run #23 gaz/oy2 and run #15 g150): eaz represents an auth step and recognizes the DEVICE_KEY method; its validity helper checks the associated daz challenge before exposing the lookup-key nonce. gaz rejects invalid challenges, delegates proof creation to oy2 and, on success, returns an axk0 auth-step subtype carrying the EC public JWK, challenge DTO and proof string. oy2 validates the lookup-key nonce's 32-byte Base64URL form, derives a P-256 public JWK and delegates signing; the DPoP header serializer qby0 has typ/alg/jwk fields (defaults dpop+jwt and ES256), and the payload serializer tby0 has htm/htu/iat/jti plus optional ath. p171 stores the KeyPair, signature bytes and signature result. fg8 is the polymorphic AuthStepData serializer over gg8; axk0 is a concrete subtype. This maps the client-side Device Key challenge/proof flow, but daz and its serializer baz were not in this artifact, and the server-side acceptance/transport stage remains unproven. Do not copy or synthesize another application's key or proof.

New usage mapping: qoe1/soe1 top-level response fields are rateLimit, codeReviewRateLimit, additionalRateLimits, credits, rateLimitUpsell, premiumExhaustedAt, premiumExhaustionStateKnown and showUnifiedUsageInSettings. bpe1 holds two optional zme1 window objects; zme1's field types are Double + two integers, but their semantics are still unknown pending xme1 serializer names. additionalRateLimits uses jne1. credits uses nle1 (unlimited boolean plus optional balance string). rateLimitUpsell uses jne1, whose serialized fields are bannerType, title, description, ctas, descriptionMarkdown, newChatLabel, resetAt, presentation, modelSlug, dismissalPolicy and requestUrl. premiumExhaustedAt is wgf0 (Instant). The two booleans are present as separate flags. kte1 is the serializer for account/provider connection metadata mte1 (loginHint, providerConnection, providerConnectionType, pictureUrl, givenName, isIncompleteSignup, userId, name, lookupKeyAlias); do not conflate this with quota data. Exact server values and Free-plan attribution remain unverified.

Run #24 included dw, whose exported coroutine wrapper remains only partially understood and is not yet classified as a ChatGPT-specific request path. The source for rby0/bne1/lle1/kte1 exists despite JADX exit 3; current field mappings above are directly readable but retain the decompiler warning.

Next focused export should cover only still-missing classes needed to close these callsites: qgu, gyw, hos (network/session repository and state models used by u4t); td8 (auth-step request wrapper); daz and baz (DEVICE_KEY challenge DTO/serializer); z9z (eaz serializer); xme1 and gne1 (zme1/ine1 serializers); woe1 and yoe1 (usage-to-UI mapper/result); cpm0 and bc8 (conversation/auth state dependencies identified in callgraph). q1f, o3e1, wgf0, rg8, gg8, g150, qby0, tby0, p171 and the main DPoP helpers are already available from prior validated exports; avoid redundant re-export unless a specific gap appears.

DSH repository check: branch dsh-go-russian-integration is identical to commit c5540fa4c9ed07911be6707217d38888d3383ec9 after the documentation commits; compare returned ahead=0/behind=0. The commit is documentation-only; no DSH source changes or DSH CI runs were produced. No live login/generation or device/account/settings changes.


## 2026-12-16T21:12Z — Separate official browser OAuth path distinguished from app-bound authorize mode

Independent review of run #15 source (artifact 17039468587; source-index hashes verified for ib8, m5j1, t9h, zsq0, k5j1, o5j1, xsq0, ysq0 and z68) confirms a second official-app authorization branch distinct from gcp0's app-specific first-party mode:

- k5j1 calls the shared ysq0 builder with app-specific=false, then passes the resulting xsq0 parameter map to m5j1.b.
- zsq0's false branch adds openid to the configured scope and builds authorization-code + PKCE S256 with state and nonce, public client_id, redirect_uri, app-version metadata, ui_locales, android_device_id and workspace-selection support. It does not add app_hash, issuer, ccaps, screen_hint or hydra_flow (those are only added in the true branch).
- m5j1 selects an installed browser, constructs the authorize URL from the configured auth endpoint plus the parameter map, launches the app's WebAuthenticationActivity and awaits its callback. k5j1 then passes the returned authorization code, state, PKCE verifier and scopes into p68 for token exchange.
- z68 constructs the redirect URI dynamically from the installed application package: packageName://auth.openai.com/android/packageName/callback. t9h supplies the official public Android OAuth client ID and public app config; the official build's package/version are separately source-confirmed as com.openai.chatgpt / 1.2026.342.

This is an official in-app browser OAuth-code flow, not SIWC, Anonymous or Codex, and it is not the app-bound first-party DEVICE_KEY flow. It is a legitimate separate candidate to evaluate for DSH, but the client ID's redirect allowlist/acceptance of a DSH package-derived callback is unknown. The previous loopback probe is not equivalent to this source-derived request and its invalid_authorize_request result does not resolve this candidate. No more live authorize probes are planned; do not forge package identity or redirect registration. Classify DSH callback acceptance as an unresolved server-side prerequisite requiring official support/registration or documented allowance.


## Precedence correction — 2026-12-16T21:16Z

The k5j1/m5j1 app-specific=false browser OAuth-code flow above is retained only as static evidence of official-app behavior under route-A research. It is not an approved DSH route. The canonical integration decision (2026-12-16), section 4, excludes generic browser OAuth as an active solution unless a future evidence-backed owner decision explicitly selects it. Do not implement this flow, restart its old live probes, or treat it as a replacement for the superseded SIWC route. The only confirmed facts are the official client's code+PKCE browser branch and its package-derived callback; DSH callback acceptance remains unknown. The 2026-12-10 SIWC roadmap instruction is historical and superseded by the 2026-12-16 owner-approved decision.


## 2026-12-16T21:20Z — Run #25 artifact validated and source review expanded

Run `49905613167`, job `153804461569`, SUCCESS; artifact `17049212866`, size 7,926,097 bytes, SHA-256 `aa4845f17e1487e94179b687cc0b3ace4b6cb02ca41c947a7147468f661bf835`. Downloaded archive SHA matched and ZIP integrity passed. Base APK hash expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; 11 DEX. 13/13 targeted Java source hashes matched. Callgraph exit0: 306,823 nodes, 1,075,859 edges. Redaction self-test 6/6; 34 text files processed; independent local scan for JWT-like values, Bearer literals and token/secret assignments found zero hits.

Class status: qgu/gyw/hos/xme1/woe1/cpm0 exited 3 but emitted one source each (JADX errors: 12/14/4/1/5/1 respectively); td8/daz/baz/z9z/gne1/yoe1/bc8 exited 0. Six partial classes are being retried with JADX fallback mode in evidence run `49908465279` / job `153814740353`.

New details: `daz` serializes challengeId, challenge, purpose, issuedAt, expiresAt and signature; `z9z` serializes type, purpose and data. Combined with Run #24's `eaz`/DEVICE_KEY source, challenge acceptance is conditioned on DEVICE_KEY type, nonempty ID/signature, issuedAt < expiresAt and challenge syntax validation. `xme1` serializes usedPercent (optional Double), limitWindowSeconds and resetAfterSeconds; `woe1` computes remaining percent and reset time and groups primary/secondary/additional/code-review windows. `gne1` is a one-string scope DTO.

Conversation data layer: `qgu` is ConversationRepository, `gyw` ConversationCache, `hos` Conversation model, `cpm0` Message model. qgu delegates remote operations to `cpu.c/m/n` and typed fetch via `v771`; these service/request classes are not in Run #25. New API export run `49908886244` / job `153816261412` targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0; in progress at last poll.

No live ChatGPT login/generation, DSH source/runtime, device or account changes. See `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md` for full validation record.

## 2026-12-16T21:28Z — fallback-mode decompilation validated

Run `49908465279`, job `153814740353`, SUCCESS. Artifact `17049014373`, 93,043 bytes, SHA-256 `8b4677d8ab4373dc1d940a0295d7dfc6e57295fa74ffb58f3ccde13eebe7051f`; downloaded SHA matched and ZIP integrity passed. Base APK expected/actual SHA-256 matched `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.

Fallback decompilation exit0 for all six partial Run #25 targets: qgu, gyw, hos, xme1, woe1, cpm0. All six source-index hashes match. Redaction self-test 6/6; 16 text files processed; independent local scan found 0 JWT-like/Bearer/token-literal hits. Output line counts: qgu 2,440; gyw 3,887; hos 2,619; xme1 127; woe1 520; cpm0 10,438. No literal decompiler stub markers were found. Fallback output is register-style pseudocode; static field initializers may be placeholders, so cross-check with auto output and callgraph.

The next unresolved source boundary is the Conversation remote API behind qgu's cpu.c/m/n and v771 calls. Export run `49908886244` / job `153816261412` remains active at class export and targets cpu/vav/qx9/gwa1/mou/uou/vou/v771/q771/p771/yes0/drt0/abb/p4c0. No live consumer login/generation or DSH source/runtime/device/account changes.


## 2026-12-16T21:35Z — serializer factories and repository actions traced

Run `49909960132`, job `153820157957`, SUCCESS; artifact `17051421396`, SHA-256 `464813b29e7639f1aa0f2a30a01f048eea5ab2143e38a2667de37cc951871f35`. ZIP/base hash verified; 5/5 source hashes match; redaction 6/6, 14 text files; independent token scan 0 hits.

`aos.serializer()` returns `zns.a` (Conversation serializer); `zom0.serializer()` returns `yom0.a` (Message serializer). The field descriptors are in zns/yom0, so a separate export was started. qgu.B is a generic request lifecycle wrapper (vrt0 creation, optional cached seed, active request tracking and cleanup) and not the HTTP route. qgu.f delete path uses kco case1 → xfu/j2b; qgu.h fetch path uses bo8 default → yfu and v771; qgu.y archive path uses kgu case0 → hrt0/jgu local state. Exact remote request builders and server endpoint effects remain pending.

Run #28 `49910948996` exports zns/yom0 and fallback variants for kco/kgu/bo8; in progress at last poll. Run #26 `49908886244` remains in CPU API class export. See append-only ledger continuation for exact commits and job IDs.


## 2026-12-16T21:39Z — Conversation API wrapper, native host filter and cancellation boundary

Run `49908886244`, job `153816261412`, SUCCESS; artifact `17050503324`, SHA-256 `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`. Downloaded ZIP SHA matched; ZIP/base APK checks passed; 14/14 source hashes matched; redaction 6/6, 32 files; independent token scan 0 hits.

`vav.j` accepts HTTPS/443 requests to `android.chat.openai.com` only when path prefix is `/backend-api` or `/backend-anon`. qgu.c/j/k delegate to `cpu.c/m/n`; CPU chains: c→abb/qao/m9v, m→we1/jw, n→dv90/h6/av. Exact request URL/method/body/response mapping is pending those builders.

`v771` tracks typed requests and locally cancels one or all; `qx9` is the HTTP request executor and handles coroutine cancellation/cleanup. Do not equate these local cancellation paths with a server cancellation endpoint. `p4c0` is HistoryRepository.

Run #29 `49911778723` / job `153826652670` is active for request builders and fallback versions of cpu/vav/qx9/v771/p4c0. Run #28 `49910948996` / job `153823703406` is active for serializer implementations and action fallbacks. No live consumer generation or DSH source/runtime/device/account changes.


## 2026-12-16T21:44Z — generated serializer descriptors and repository tree recovery

Run #28 `49910948996` / job `153823703406` SUCCESS; artifact `17052476481`, SHA-256 `06661180b878452c19f3bfd3808e86236cb5b92862f39d451cd726e0ab3b93eb`; ZIP/base APK verified. `zns.a` confirms 29-field Conversation serializer, `yom0.a` confirms 187-field Message serializer. Notable Conversation fields: remoteId, creationDate, modificationDate, currentLeafNodeId, title, defaultModelSlug, conversationOrigin, gizmoId/type, owner, isReadOnly, isStarred, isArchived, pinnedTime, isHiddenFromHistory. Notable Message fields: parentId, streamingParentId/revision, conversationId, groupId, role/realRole, content, model, channel, recipient, finishType, attachments, sendStatus, endTurn, responseMessageId, remoteMessageId, isStream, asyncCompletionId, turnId, turnExchangeId, conversationStreamIndex, workingTurnId, serviceTier. Full descriptors live in artifact. Fallback kco/kgu/bo8 is register-style pseudo-Java; remote operation semantics not proven.

Run #26 `49908886244` / job `153816261412` SUCCESS; artifact `17050503324`, SHA-256 `3962b92c3bcec4659271053b150d74e18e441bfbd009cb9703b5301289bd806f`; 14/14 source hashes, APK and ZIP verified. vav host/path filter and cpu request wrapper mapping are documented in the gap matrix. Run #29 `49911778723` / job `153826652670` still active for concrete request builders/executors.

Repository tree fetch succeeded: qwen branch prior SHA `ab0c27996a2a1b5497820ebab3fb5825ba42cced`, 389 entries, not truncated. This repository is a patch/evidence integration repo with minimal workflow fixture, not a full upstream DSH checkout; old guessed paths 404 because they are not stored here. Upstream pinned source is `ccch1mneyyy/dsh-go` commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` per dsh-go-russian README.


### 2026-12-17 — Corrected DEX descriptor and verified vav call sites

- Re-established qwen branch HEAD before documentation update: `0ae376771e70e4f639b6def4a4a924e58f09b0c6`. Evidence repository `webmany1985-a11y/telefon-kanal` is separate; no DSH source/runtime, device, account, app, network, region, time, VPN or settings changes were made.
- Debug DEX run `50016812407`, job `154179916884`, SUCCESS; artifact `17098970753`, SHA-256 `1709bd6265b8c2e00012212ed04a25861104cd98ed79dc02dee697c10b0e9f9b`. Its report enumerated all 11 DEX and established that the obfuscated class descriptor is `Lvav;`, not `Ldefpackage/vav;`. The previous zero-target report was caused by the incorrect descriptor; it was not evidence that the methods had no callers.
- Corrected the read-only workflow `.github/workflows/chatgpt-apk-dex-direct-callsite-audit.yml` to search `Lvav;->e(` and `Lvav;->b(`. Evidence-repository commit `99264f686fa652e38b5fc6a7403a37c72c9ee40b`; readback verified the exact target strings.
- Corrected DEX scan run `50017908434`, job `154183609278`, completed SUCCESS. Artifact `17098557218`, SHA-256 `efd3c8af39509843f6805f22d9b312acb4f7e5859cecad830a8a3e33f6dcdcb6`; downloaded ZIP SHA-256 matched; `unzip -t` passed. APK base SHA-256 expected=actual `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; all 11 DEX were scanned.
- Confirmed direct call sites: `Lvav;->e(` has 2 matches — `kav.invokeSuspend` in `classes8.dex` at code offset 186, and `z9v.invokeSuspend` at offset 46 (the coroutine continuation/resume path). The actionable caller is `kav.invokeSuspend`. `Lvav;->b(` has 3 matches — `fav.invokeSuspend` at offset 136, `jav.invokeSuspend` at offset 800, and `qav.invokeSuspend` at offset 434, all in `classes8.dex`.
- Source review of `vav.e` confirms it emits turn lifecycle metadata, invokes an injected `Function1` to obtain a `lic` stream/lifecycle object, passes it to `pdd0.B`, and performs cancellation/error cleanup. It does not itself establish the HTTP endpoint or request body. The next step is to inspect `kav` and identify the concrete callback supplied to `vav.e`.
- Existing JADX export run `50015718094`, job `154176248656`, was still in progress at export step 6 at the time of this entry; its target list includes `kav` and `jav` plus previously missing helper classes. No artifact yet. Inspect and validate it before queuing any further class export; then target only the callback/request classes revealed by `kav`.
- The older Analysis/xref run `50006290243` still uses the incorrect `Ldefpackage/vav;` descriptor and is not authoritative. Do not rely on its zero-target output. No live consumer login, generation, streaming, cancellation, Free entitlement or quota attribution has been tested.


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



### 2026-12-17T12:57Z — Play Integrity, Conduit handoff and content serializers completed; next focused export queued

**Run #41 — request/integrity/conduit helpers**
- Evidence repo `webmany1985-a11y/telefon-kanal`, workflow run `50040021133`, job `154259469253`: SUCCESS. Artifact `17109975565`, name `chatgpt-request-helpers-dd122c6ad7c235c4a132de579404330cf1f6570e`, GitHub digest and downloaded ZIP SHA-256 both `4625360bb0ac82035455b80574a05295694d18f7a43d2c97c6056f791fcf8909`.
- Downloaded ZIP integrity passed; original base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`. All 15 source-index hashes independently matched the corresponding Java source entries. Independent scan of 34 Java/text/log files found zero JWT-like, Bearer credential, OpenAI-key-like or access/refresh-token assignment pattern hits.
- JADX auto exit 3 with source output for `dgt`, `lau`, `t9u`; fallback mode exit 0 for all three. Other 11 targets exited 0 in auto mode.
- `dgt.a` constructs `kk11` from app/config identity, conversation ID, a device/app identifier and parent-message ID; serializes the DTO, Base64URL-encodes the JSON, then calls the Play Integrity Standard API provider `tyu0.a`. `dgt.c` validates/reuses a cached integrity token or refreshes it; `dgt.b` runs the refresh path. The earlier `dnd` callsite evidence establishes that conversation ID and parent-message ID are passed on the ordinary conversation submit path. This confirms client-side Play Integrity integration, not which server endpoints enforce it; no live integrity request was made.
- `lau` is the Conduit prepare/handoff state manager, constructed with a `ldc1` service. It parses the middle JWT segment as JSON, reads `conduit_uuid`, `iat` and `exp`, computes bounded token lifetime and tracks token/context/prepare-attempt state. A `bau` record contains the token, associated `fxu` context, attempt identifier and expiry bounds. `lau.l` selects completion versus fallback only after context matching and reservation checks; token consumption is single-use and duplicate consumption is rejected. `cau` is the returned dispatch result (token/status/context/source/omission reason), not the token itself.
- `s9u` and `p9u` primarily track preparation state, counts and latency/diagnostic metadata; telemetry includes `fast_conversation_prepare_round_trip_client`, `fast_conversation_prepare_to_prepare_client`, and `fast_conversation_convo_request_client`. `t9u` records handoff diagnostics such as `conversation_session_id`, `turn_trace_id`, `prepare_attempt_id`, `conduit_token_source`, omission reason and context mismatch fields.
- Still unknown after this export: exact `ldc1` request path/body/response DTO and the serializer/schema of `kk11`. Do not infer the Conduit prepare endpoint from the state manager.

**Run #43 — message content serializers and alternate send path**
- Evidence repo workflow run `50041315370`, job `154263913555`: SUCCESS. Artifact `17109518387`, name `chatgpt-request-helpers-b1e873351d4ac42f0bf599d4966c0f75622d647c`, GitHub digest and downloaded ZIP SHA-256 both `a231cf08ad12e746285e2d0d917e0af3d88cf00fd3f5433de58cf0c8e046ef1f`.
- Downloaded ZIP integrity passed; original APK expected and actual SHA-256 matched the pinned base hash above. All 25 source-index hashes independently matched. Independent scan of 54 Java/text/log files found zero sensitive-pattern hits. JADX auto exit 3 with source output for `u66`, `hp4`, `w2t`; fallback exit 0 for all three. Other 22 targets exited 0 in auto mode.
- Confirmed serializer JSON fields: text `m46` → `parts`, `contentType`; code/tether-browsing `im4` → `text`, `contentType`; execution output `z05` → `text`, `contentType`; multimodal text `wg5` → `parts`, `contentType`; user context `w66` → `userProfile`, `userInstructions`, `userSetContext`, `contentType`; thoughts `s46` → `thoughts`, `contentType`; reasoning recap `zv5` → `content`, `contentType`; computer output `wp4` → `screenshot`, `state`, `contentType`; structured error `t05` → `name`, `value`, `traceback`, `contentType`; developer content `px4` → `instructions`, `contentType`. The polymorphic discriminator is `content_type`; do not confuse it with the nested serializer's camel-case `contentType` field.
- `w2t` is a distinct coroutine path that awaits `qft.e` and then calls `u4t.Z0`; it is not proven to be a normal user submit path. Its constructor carries multiple String arguments; mapping the exact upstream origin of the turn-trace String still requires the pending caller trace. `agt` is another wrapper around the integrity token cache/generation path; do not treat it as the main send path without its caller context.

**DSH source seam audit (pinned upstream source `ccch1mneyyy/dsh-go`, commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`)**
- `providers_api.dart` and `provider_backend.dart` expose the existing hand-declared `llm-pi-ai` custom-route UI/backend. Supported wire protocols are OpenAI Completions, OpenAI Responses and Anthropic Messages; these are API-compatible route profiles, not a ChatGPT consumer-account adapter.
- The existing `appAuth` bridge registers `openai-codex` and Anthropic sign-in via SIWC/pi-ai; this is explicitly not the selected ChatGPT consumer route. Do not reuse the Codex provider or Codex quota.
- `provider_keys.dart` stores custom API keys in the provider-key vault; this is separate from generic provider OAuth grants. `AppSecureStorage` delegates Android storage to `flutter_secure_storage`. The previously verified Host `credentials-local` grant path writes generic OAuth grants to app-private `$DSH_HOME/.credentials.yaml` mode 0600 without application-level encryption; this remains a concrete gap for any new ChatGPT refresh-token storage. No DSH source code was changed.
- Branch comparison against the previously recorded source checkpoint showed only documentation/progress files changed; no DSH implementation files changed in this audit increment.

**Next focused evidence run**
- Updated only `telefon-kanal/.github/workflows/chatgpt-apk-targeted-analysis.yml` to target `u4t`, `kk11`, `ldc1`, Conduit state/DTO classes (`w9u`, `r9u`, `q9u`, `x9u`, `y9u`, `fau`, `eau`, `gau`, `iau`, `jau`, `kau`), `fxu`, `cpm0`, `qft`, `dn11`. Evidence-repo commit `340029bb685068ab1455e239d72c85831744b870`.
- Push workflow run `50058962564`, job `154324434103`, was observed `in_progress` at checkout. This is the next focused run; do not start an overlapping export.
- No DSH source/build/runtime, device, account, app, network, region, time or VPN changes. No live ChatGPT login or generation.

### 2026-12-17T13:18Z — independent DEX artifact revalidation and pinned Host adapter seam

**Completed evidence re-check**
- Re-downloaded completed DEX run #18 artifact `17108982391` from workflow `50040044143`. Local ZIP SHA-256 `a57b206a2686747dc40ad02d61901c6a7b5b3a6f64bfe65fab4a11dfcfb255dd` exactly matches GitHub artifact digest. `unzip -t` passed. Embedded base APK expected and actual SHA-256 both `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`; DEX inventory contains 11 files.
- Re-read direct DEX callsite evidence: `u4t.Y0` calls `u4t.Z0`; `w2t.invokeSuspend` is the second callsite into `u4t.Z0`. This is consistent with the earlier classification of `Y0` as the normal coordinator submit path and `w2t` as a separate path. It does not expose the body of `Y0` or the origin of its turn-trace argument; run #44 remains needed.
- The artifact's direct scan is limited to the requested `vav` references and should not be represented as a full DEX call graph or as a new export of `u4t`.

**Pinned DSH host seam source review**
- Read `ccch1mneyyy/dsh-go@app/assets/engine/auth/siwc/provider.mjs` at pinned upstream commit `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` (blob `4bfc70c5177e73ac5b9246bb12463404b5d6f712`). This confirms the Host adapter extension contract shape: adapter class extends `LlmAdapter`; implements `providerInfo`, optional retry policy, `listModels`, `resolveModel`, `prepareCall(provider,id,signal)` returning `{model, stream(options)}`, and/or `stream(options)`; registration uses `llm.registerAdapter([providerId], adapter)`. This is a static Host API contract reference only. The file is the historical SIWC adapter and is not approved to activate or reuse its OAuth, endpoints, token handling, or consumer route.
- Rechecked `app/assets/engine/auth/bridge.mjs` at the same pinned commit: its comments explicitly identify the existing ChatGPT login route as `openai-codex` under `llm-pi-ai`, with grants stored through `ctx.credentials` / `credentials-local` in `$DSH_HOME/.credentials.yaml`. This is not the selected ChatGPT consumer route and must not be used for it.
- Rechecked `app/lib/state/provider_keys.dart` and `app/lib/secrets/secure_storage.dart`: Android Keystore-backed `provider_key_<id>` vault is a duplicate/recovery store for custom-provider API keys; it is not the Host generic OAuth grant store. Do not write a consumer refresh token to the current YAML grant file. A provider-specific encrypted/Keystore-backed grant backend remains a prerequisite.
- No DSH source/build/runtime, device/account/app/settings/network/region/time/VPN changes. No live login or generation.

**Run #44** `50058962564` / job `154324434103` was re-polled after this review: still `in_progress` at step 6 (single-class JADX export), no artifact; callgraph/redaction/upload steps pending. Do not start a parallel export.