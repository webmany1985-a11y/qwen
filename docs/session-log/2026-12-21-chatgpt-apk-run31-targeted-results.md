# 2026-12-21 — ChatGPT public APK targeted audit Run #31

## Provenance

- Repository: `webmany1985-a11y/telefon-kanal`
- Workflow run: #31, ID `50787922911`, conclusion `success`
- Job: `targeted`, ID `156730572385`
- Source commit: `f69c0897e6da479c1e46eab379c6b791795fef14`
- Artifact: `chatgpt-targeted-analysis-f69c0897e6da479c1e46eab379c6b791795fef14`, ID `17433820941`
- Downloaded ZIP SHA-256: `97e40b43471dd4784bc6f183bcd01150695ca4b86234e0cbbc6b1969cc33c983`
- Base APK SHA-256 in artifact matches expected `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 15 target classes were emitted. JADX auto-decompilation exited 0 for 10 targets; fallback emitted source for the five targets whose auto pass exited 3. Call graph generation and upload completed successfully.

## New verified serializer shapes

### DEVICE_KEY nested challenge

The serializer `baz` defines six required fields, in order:

- `challengeId`: string
- `challenge`: string
- `purpose`: string
- `issuedAt`: long
- `expiresAt`: long
- `signature`: string

The wrapper serializer `z9z` defines required `type`, `purpose`, and `data`, with `data` decoded using the `baz` challenge serializer. This confirms the nested challenge DTO shape; it does not prove a server-accepted DEVICE_KEY exchange or authorize fabricating a signature.

### Rate-limit windows

The serializer `xme1` defines:

- `usedPercent`: nullable Double (optional)
- `limitWindowSeconds`: required integer
- `resetAfterSeconds`: required integer

The serializer `zoe1` defines optional nullable `primaryWindow` and `secondaryWindow`, each decoded as `xme1`.

This is a wire/schema finding only. It does not establish actual Free values, whether percentages are normalized or rounded, reset semantics, or which window gates requests. Do not infer Free limits or reset timing from these fields.

### Additional targeted classes

- `gne1` serializes a required string field named `scope`; this alone does not establish the owning protocol stage.
- `kvu` is a serializable model with required boolean and two strings plus optional nested fields `b821` and `j5u`; semantics are not assigned from obfuscated class names.
- `mwu`, `jwu`, and `ciu` are small conversation-related serializable models; names/fields alone are insufficient to claim request or event semantics.
- `j5n0` is a conversation coordinator helper. Its `a(...)` method calls `vav.d(...)`, searches returned message nodes by ID, and follows a returned candidate ID while avoiding loops. Its `b(...)` method delegates through the conversation repository/stream machinery. It is not, by itself, the HTTP network executor.
- `pdd0` is an obfuscated multi-purpose class with several unrelated constructors/interfaces. One conversation-stream path delegates through a coroutine runner with `com.openai.feature.conversations.impl.conversation.stream.a`; this decompilation does not reveal the full SSE/WebSocket wire protocol or remote cancellation semantics.
- `b0x0` is a coroutine/channel cancellation bridge, not evidence of remote server cancellation.

## What this run does not prove

No live ChatGPT login, token exchange, Free entitlement, model discovery, inference, stream handoff, remote cancellation, quota attribution, or device operation was performed. No APK was installed or modified. Static DTO shapes do not authorize protocol spoofing, forged attestation, or bypass of first-party challenges.

## Implementation boundary / next step

The source branch still has no `app/assets/engine/auth/chatgpt-consumer/provider.mjs`. Patches 0125 and 0126 provide secure-store/DPoP and DEVICE_KEY proof primitives, not a working provider. The next code work remains a separate direct `LlmAdapter` plus dedicated consumer auth flow, with mock-injected transport/store tests first. The exact live auth progression and challenge behavior must be grounded in the completed static evidence and legitimate server responses; do not reuse SIWC/Codex login, credentials, endpoints, or entitlements.
