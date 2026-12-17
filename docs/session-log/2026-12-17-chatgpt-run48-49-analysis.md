# DSH ChatGPT — Run #48/#49 callback and HTTP dispatch checkpoint

Date: 2026-12-17
DSH repo: webmany1985-a11y/qwen, branch dsh-go-russian-integration

## Run #48 — callback implementation export
- Evidence repo: webmany1985-a11y/telefon-kanal
- Workflow commit: 1b789e35fbd542e022235ac0352b18093487a365
- Run: 50074626077; job: 154378889918; status: in_progress at fallback JADX export.
- Targets: mav, lic, kpz0, b821, mk1, fwu, gcr.

## Run #49 — direct HTTP dispatch candidate
- Workflow commit: 271eeb1c52ab00d73ac9cf2b0dcf8aa7dfda016b
- Run: 50075331488; status: queued.
- Targets: u9v, v9v, p5k1, plc0, lnb, c20, xsu, n9a, uav.
- Hypothesis: vav.d constructs u9v/v9v and passes them through p5k1.l, which appears to be a direct HTTP-client execution branch. This does not yet prove the route is Conduit prepare or identify its endpoint.

## Current source facts
- Run #47 confirmed xzb is an internal coroutine channel, kvu is a serialized internal data object, and vav.e sends kvu to that channel before invoking a Function1 that returns lic and calling lic.B.
- Run #37 confirmed kav is a wrapper around vav.e, not the HTTP endpoint.
- Run #46 confirmed vav.b/zbt is the normal conversation send path and adds x-conduit-token when a prepared token is available.
- Exact Conduit URL, HTTP method, request body and response DTO remain unresolved.

## Next
Validate Run #48 artifact and inspect mav/lic. Then validate Run #49 and inspect u9v/v9v/p5k1. Preserve all findings as hypotheses until URL/method/body/response are source-confirmed. No DSH source/build/runtime/device/account/settings changes and no live login/inference.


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
