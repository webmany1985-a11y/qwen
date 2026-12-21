# 2026-12-21 — Per-DEX credential serializer and storage findings

Repositories: `webmany1985-a11y/telefon-kanal` (read-only APK evidence mailbox), `webmany1985-a11y/qwen` branch `dsh-go-russian-integration` (project log updates only).

## Artifact
- Artifact ID: `17039468587`
- Workflow run: `49880064056`
- Name: `chatgpt-per-dex-audit-134e892aaee475087cbefd6c588802ea4fc9181a`
- Size: 14,812,479 bytes
- Local SHA-256: `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`
- Local ZIP: `/mnt/data/chatgpt-per-dex-audit-134e892aaee475087cbefd6c588802ea4fc9181a.zip`
- Extracted: `/mnt/data/perdex_latest`

## Exact DTO contract
`mb8` serializes `ob8` with 12 descriptor fields in order:
1. `accessToken` required
2. `expires_at` optional
3. `idToken` optional
4. `refreshToken` optional
5. `scope` optional
6. `type` optional (JsonNames aliases: `tokenType`, `token_type`)
7. `cachedErrorCode` optional
8. `cachedErrorDescription` optional
9. `cachedRefreshFlowId` optional
10. `cachedRefreshAttemptId` optional
11. `lastSuccessfulRefreshTimestamp` optional
12. `earliestRefreshAtMs` optional

Deserializer indices 0–11 map to the 13-argument synthetic `ob8` constructor; the extra bitmask argument accounts for optional fields. The model's remaining runtime fields (including derived user ID parsed from JWT) are not serializer elements.

## Actual Android storage
- `bg8(Context)` creates `zf8(context, "com.auth0.authentication.storage", 0)`.
- `zf8` case 0 calls `Context.getSharedPreferences(name, mode)`.
- `bg8` reads ordinary SharedPreferences typed values and writes through Editor.putString/putLong/putInt/putStringSet; it calls synchronous `commit()`.
- This specific path is standard SharedPreferences, not EncryptedSharedPreferences or a single encrypted blob. Scope is this original APK's Auth0 credential store only.
- Session key prefix: `sessions.<length>:<session-id>.`
- User key prefix: `users.<length>:<user-id>.`
- Workspace credential prefix: session prefix + `workspace_credentials.<length>:<workspace-id>.`
- Per-session keys include `com.auth0.access_token`, `com.auth0.id_token`, `com.auth0.expires_at`, `com.auth0.refresh_token`, `com.auth0.scope`, `com.auth0.token_type`, `user_id`, `auth_session_logging_id`, refresh error/flow/attempt/timestamps, `key_pair_alias`, `client_id`, `enforced_constraint`, and `workspace_tokens`.

## Call-path confirmation
- `di8.i/j` map SharedPreferences values into `yt91`.
- `yt91.b()` reconstructs `ob8` and verifies derived user ID against saved user ID.
- `ci8` owns storage, migration, and cleanup.
- `bg8` commit failure returns `AuthError.SaveCredentialsFailed`.
- `com.openai.feature.auth.impl.b` is workspace token exchange: calls `p68.c(zp, clientId, workspaceId)`, then validates returned account identity. This is not sufficient to infer primary refresh endpoint.

## Remaining unknowns
Exact refresh HTTP endpoint/method/body/headers, refresh response and rotation, revoke/logout remote semantics, complete DPoP lifecycle. Do not implement auth coordinator from guessed contracts. No live auth or account requests were made.

## Repository updates
Appended this evidence to `providers/chatgpt/PROGRESS.md` and `DSH-SESSION-LEDGER.md` on `dsh-go-russian-integration`.
