# DSH ChatGPT — Conversation Integrity requestHash and header-value chain — 2026-12-17T21:15Z

## Evidence basis

- Reused verified Run #15 source artifact `17039468587` (SHA-256 `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`; 6,247/6,247 source hashes) plus Run #26 source for `ik11`, `fgt`, `xft`, `oby0`, `rby0`, `lnb`, `vav`.
- No new APK download, no live request and no DSH source/build/runtime/device changes.

## Conversation-specific requestHash — now source-confirmed

- `dgt` is explicitly named `ConversationIntegrityTokenGenerator`.
- `dgt.a(conversationId, parentMessageId, ...)` constructs `kk11(accountId, conversationId, deviceId, parentMessageId)` using account ID from `c30.c` and device ID from `qaz.a()`.
- `ik11` serializer descriptor confirms JSON field names and order: `accountId`, `conversationId`, `deviceId`, `parentMessageId`. AccountId/conversationId/parentMessageId are nullable; deviceId is non-null.
- It serializes with `l7g0.a.d(kk11.Companion.serializer(), kk11)`, then `pnb1.Q(json)` computes SHA-256 over UTF-8 JSON bytes and formats the digest using `a2c0.d` HexFormat. This is a SHA-256 hex requestHash, not base64-encoded JSON.
- `dgt.a` passes that hash unchanged to `tyu0.a(..., source=4, ...)`. The `fof0` operation enum includes ConversationOpen, ComposerActivity, AfterSubmission and Submission.
- `u4t.U0` invokes `dgt.f(conversationId, parentMessageId, fof0.AfterSubmission)`, confirming the conversation runtime uses this generator after a submitted turn. Other stages are represented by the same `fof0` enum.

## Sentinel and Conduit values — matching interface shape

- `fgt` and `xft` both implement `uft`. Their `a()` returns `hhc1.c`, the generated Play Integrity token. `fgt.b()` returns null.
- `xft.b()` returns the optional string taken from `qdh.a`. `dgt.d` includes that value only when the cached `qdh.b` expiry is still valid. `dgt.e` refreshes the cached `qdh` through the `wft.a` / `p5k1.l` service.
- `lnb` case 3 writes its first string to `X-Sentinel-Payload` and its second string to `x-conduit-token`. Thus the `uft` two-value contract matches the two main request headers: integrity token and optional cached Conduit token.
- `vav.b` is the main HTTP/SSE transport; its direct callers include `fav`, `jav`, and `qav`. `fav` passes four strings to `vav.b`, mapped by `lnb` to Sentinel, Conduit, conversation session and turn trace values. The direct caller classes `l9c` and `wt11` still need source export to prove the exact `uft.a()/b()` forwarding at each send site.

## Separate unresolved integrity path

The auth/first-party requestHash path traced through `z5j1` / `pf91` / `o7j1` / `lnk0` is separate from the conversation-specific `dgt` generator above. Run #27 still targets those classes. Do not mark the auth requestHash gap closed from this conversation finding.

## Platform dependency

The standard Integrity generator still prepares with OpenAI's hardcoded cloud project number `4906872596`. The requestHash and header structure are now known, but DSH's own package/project acceptance by the ChatGPT backend is unknown. Do not reuse the OpenAI project number or spoof OpenAI package/signing identity.

## Next step

After Run #27 is terminal, target `l9c`, `wt11`, `txq`, `whu`, `uhu`, `qdh`, `wft`, and only dependencies needed to verify the exact main-send forwarding and Conduit response expiry. Then reconcile the auth/first-party requestHash classes from Run #27.
