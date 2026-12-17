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
