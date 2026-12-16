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