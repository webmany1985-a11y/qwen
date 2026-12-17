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
