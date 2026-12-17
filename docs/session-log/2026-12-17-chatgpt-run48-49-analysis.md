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
