# DSH ChatGPT — Run #46 validation and Run #47 caller audit checkpoint

Date: 2026-12-17
DSH repository: `webmany1985-a11y/qwen`
Working branch: `dsh-go-russian-integration`
Evidence repository: `webmany1985-a11y/telefon-kanal`

## Run #46 — Conduit prepare boundary

- Workflow run: `50069310758`; job: `154360303154`; conclusion: SUCCESS.
- Evidence workflow commit: `a96803419b01811fef907dde24e44c894acca30b`.
- Artifact: `17123303631`; GitHub digest: `sha256:7f2364ee31f4278ee8519ffdf8e82c9a0a84b99115df8c65b440540760a56b06`.
- Downloaded artifact SHA-256 independently matched the GitHub digest. ZIP integrity test passed.
- Original APK expected/actual SHA-256 both: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- 11 DEX files present; all 10/10 source-index hashes matched; all 10 fallback JADX exports exited 0.
- Independent scan of Java/text/log output found zero JWT-like strings, Bearer credential values, OpenAI-key-like literals, or access/refresh-token assignment literals.

### Source-confirmed findings

- `vav.j` is a host/scheme/port/path filter for HTTPS/443 requests to `android.chat.openai.com` under `/backend-api` or `/backend-anon`. It is not an endpoint list.
- `vav.b` and the `zbt` conversation request lambda attach `x-conduit-token` when a prepared token is present; session/trace headers are added separately.
- `dxu` is the serializer descriptor for `fxu`, the conversation request payload. It includes `clientPrepareState`, `clientPrepareDispatch`, and `clientPrepareSource`.
- `mnw0` handles a prepare result and passes the returned string to `lau.a` for token/state tracking. This proves downstream handling, not the minting endpoint.
- `vav.e` is coroutine orchestration/callback dispatch. It does not by itself establish the Conduit prepare URL, method, request body, or response schema.

## Run #47 — caller and request-dispatch export

- Added read-only evidence workflow `.github/workflows/chatgpt-apk-conduit-caller-audit.yml` to `telefon-kanal`.
- Evidence workflow commit: `a243e698e68b6c74c3d50e32bc03bcf08f7cf834`.
- Run: `50073002686`; job: `154373195880`; status at checkpoint: `in_progress` at checkout.
- Targets: `kav`, `t651`, `kvu`, `xzb`, `fau`, `rau`, `kow0`, `i8x`, `j5u`, `rnb1`.
- Active job logs were not requested while checkout was running. Poll run/job/artifact status; after completion validate artifact digest, ZIP integrity, APK hash, every source-index entry and redaction before inspecting output.

## DSH integrity and documentation

- Before this checkpoint, DSH branch HEAD was `e680fbf2c26018d8b51b02bdc48d5160ea646758`; it contained only the Run #45 progress documentation append.
- Appended Run #46/47 checkpoint information to:
  - `DSH-SESSION-LEDGER-CONTINUATION-2026-12-17.md`
  - `DSH-CHATGPT-ACTIVE-TASK.md`
  - `providers/chatgpt/PROGRESS.md`
  - `docs/DSH-CHATGPT-GAP-MATRIX-2026-12-16.md`
- No DSH implementation source, tests, build files or runtime files were changed. No DSH APK was built or installed. No device, app, account, network, region, timezone, VPN or settings changes. No live ChatGPT account login or inference was performed.

## Next step

Poll Run #47 `50073002686` / job `154373195880`; independently validate the artifact and inspect the concrete `kav` callback/request dispatch types. Keep the Conduit endpoint unresolved until the URL, method, body and response DTO are source-confirmed.
