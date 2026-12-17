# DSH ChatGPT — Sentinel and Play Integrity chain recovered from Run #15 — 2026-12-17T21:08Z

## Artifact verification

- Retrieved the already-completed evidence artifact `17039468587` from `webmany1985-a11y/telefon-kanal`, run `49880064056`.
- Artifact size 14,812,479 bytes; GitHub digest and local ZIP SHA-256 both `55dec62cd534bfda52d70055eeed52e1f41634b271c5339ecae729eaaea216bf`.
- `unzip -t` passed. `auth-source-index.txt` contains 6,260 lines; 6,247 source rows parse and all 6,247 SHA-256 hashes match extracted Java sources. 13 non-source/index lines are not hash rows.
- This is an older existing artifact, newly re-opened to avoid repeating a new DEX export. It does not change the pinned APK identity or create live provider traffic.

## Confirmed Sentinel header injection

- `classes6/defpackage/lnb.java`, switch case 3, is the header callback used by `vav.b`. It sets:
  - `Cache-Control: no-cache`
  - `Connection: keep-alive`
  - `X-Sentinel-Payload` from its first supplied string
  - `x-conduit-token` from its second supplied string
  - session/conversation/trace headers through `vav.a`
  - `OAI-Echo-Logs` from a bounded echo-log collection.
- This corrects the scope of the Run #26 note: no Sentinel literal appeared in that 31-class targeted subset, but the broader Run #15 source artifact does contain the literal and the header-injection implementation.
- Callgraph confirms `vav.b` is called from `fav`, `jav`, and `qav`. `fav` and `jav` pass `txq(vav, whu)` as the additional request callback; `lnb` is the internal header builder. The values passed into `vav.b` are still supplied by higher-level callers. `l9c` constructs `fav`; `wt11` constructs `jav`; neither source was in the old full export. Their exact argument-to-integrity mapping remains the next target.

## Confirmed standard Play Integrity chain (public app path)

- `com.openai.integrity.impl.g` implements `tyu0` (PlayIntegrityTokenGenerator). It returns `hhc1` containing app package name, the caller-provided requestHash string, the Google Play Integrity token and an additional string.
- The generator's prepare-provider lambda `see0` case 15 calls `asa0.a(4906872596L, ...)`; the OpenAI cloud project number is hardcoded in the official APK. Do not copy/use this project number for DSH.
- `tyu0.a` passes the caller's string unchanged as requestHash and records pre_auth, request_count, source, installer_package_name, auth_action_type and integrity_operation_id. It does not invent the requestHash.
- `cnf0` is the PlayIntegrityService. It obtains `_playintegrity` / `_preauth_playintegrity` cookies, sends the `qyu0` serializer through the `playintegrity` or `preauth_playintegrity` routes, and maps the returned `hhc1` object. The cookie is separately attached as `Cookie: _playintegrity=<value>` in related requests.
- `p8e` and `zxl` demonstrate other call paths attaching `X-Sentinel-Payload` from `hhc1.c`; on a Play Integrity failure, `p8e` uses the explicit sentinel value `oai-android-play-integrity-token-failed`. This proves a token-to-header path exists, but does not yet prove that the main conversation's `lnb` string is always the same raw token.
- `ptg1.c` constructs a serialized `vdi1` requestHash from caller strings, a device/app-derived value, current time, an enum, a generated value and another string before calling `tyu0.a`. The `vdi1` serializer and callsite are not in the old export; do not generalize this operation to conversation without its caller evidence.
- `vmd` declares allowed paths `/backend-api/conversation`, `/backend-api/f/conversation`, and `/backend-api/sentinel/chat-requirements`, with OpenAI/ChatGPT production and staging domains.

## Separate internal-only Valdi integrity module — not the consumer route

- `com.openai.valdi.integrity.DeviceIntegrityRequest` fields are accountId, accessToken, baseUrl, optional conversationId and parentMessageId. `DeviceIntegrityResponse` carries bodyPatchJson, headerNames and headerValues.
- Its native `DeviceIntegrityService` implementation performs POSTs to `/backend-api/playintegrity` and `/backend-api/sentinel/chat-requirements`, and returns headers including `OpenAI-Sentinel-Chat-Requirements-Token` and `X-Sentinel-Payload`.
- This implementation explicitly rejects any package other than `com.openai.chatgpt.internal` and requests Play Integrity with project number `4906872596`. It is an internal-debug-specific module and must not be copied as the DSH consumer flow or confused with the standard public-app `com.openai.integrity.impl.g` path.
- The standard public-app generator also uses OpenAI's hardcoded Play Integrity project number. DSH's own package/project acceptance by the ChatGPT backend is unknown; do not spoof OpenAI's package, signer or project. Treat this as a real platform dependency to validate only after a lawful DSH-owned integrity configuration and an approved live test.

## Next targeted source export

After Run #27 is terminal, add `l9c`, `wt11`, `txq`, `whu`, `uhu`, and only dependencies their callsites prove necessary. Goal: map main conversation arguments to the Integrity token, requestHash, Sentinel payload, Conduit token and session IDs. Also include `vdi1` and its caller only if needed to close the requestHash path.

No DSH source/provider implementation, build, APK, device, account, network or live ChatGPT requests changed.
