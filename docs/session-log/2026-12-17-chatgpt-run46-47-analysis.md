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


## Addendum — existing Android secure OAuth-grant vault found in pinned Host source (2026-12-17)

- Read-only audit of pinned Host source `ccch1mneyyy/dsh-go@3b9fbbbb5953ad1afc383ddec16bd63bc02c3442` found a native AndroidKeyStore-backed grant vault that was not represented in the earlier “secure grant backend missing” summary.
- `SiwcStoreBridge.kt` (blob `f08ef37ae536e481248d8c3b302acd6a4afccf28`) uses a same-UID abstract local socket, per-launch random endpoint secret, HMAC-SHA256 challenge-response, bounded 64 KiB grant payloads, and native AES-256-GCM encryption with a key in AndroidKeyStore. Ciphertext is stored with `AtomicFile` under `context.noBackupFilesDir`; clear deletes both ciphertext and the key alias. The Node side (`store.mjs`, blob `c7275b74b5dd146395a90052a9cb24f0483c24bb`) validates the launch endpoint, removes the secret from its environment, and exposes load/save/clear with bounded data and acknowledgement-loss readback.
- `RuntimeController.kt` (blob `1df1a0e50f1bf790111946ab5aaaea51893f98a5`) starts this bridge only when the normal-mode `appAuth` overlay and SIWC guest files are successfully written; it publishes the endpoint only for that engine launch and closes the bridge on process exit/start failure. `AppAuthGuest.kt` (blob `9fc751c2068f87368b491e066847eaf99a43df8c`) confirms the SIWC modules are optional and separately installed.
- **Correction / precise status:** DSH does have an AndroidKeyStore-backed secure OAuth-grant storage implementation, but it is hard-coded to one SIWC grant (`openai-siwc.grant`, alias `dsh-app.openai-siwc.v1`, endpoint namespace `dsh-app.siwc.*`) and is mounted only with the SIWC route. It is not currently a generic ChatGPT consumer grant store and must not silently activate SIWC OAuth as the inference route.
- **Promising reuse candidate:** extract/generalize the native vault and socket protocol into a provider-scoped grant store (atomic per-provider records, independent namespaces, explicit logout/rotation, bounded payload, lifecycle/readback tests), then let the separate ChatGPT consumer adapter use that store. This is a design option, not implemented or tested for the target route. Do not write a ChatGPT refresh token into the plaintext `$DSH_HOME/.credentials.yaml` generic grant store.
- No DSH source/runtime changes or live account operations were made during this audit.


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
