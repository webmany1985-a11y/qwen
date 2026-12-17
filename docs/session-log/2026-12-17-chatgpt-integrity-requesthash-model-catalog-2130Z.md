# DSH ChatGPT Play Integrity requestHash and model catalog follow-up — 2026-12-17

## RequestHash dataflow

Further source/callgraph tracing:
- tyu0.a receives a String requestHash from its caller and passes it unchanged into com.openai.integrity.impl.g.d; tyu0 does not hash or normalize the value.
- csa0.a(String) passes that value into StandardIntegrityTokenRequest.setRequestHash through the generated builder.
- cnf0.d receives a String and calls tyu0.a with it. cnf0.c then packages the returned hhc1 token into qyu0 and sends the cookie exchange.
- z5j1.c receives a String and passes it to ryu0.a/b; z5j1.i/k call z5j1.c with a String supplied by the upstream login flow.
- Callgraph shows skg.r -> z5j1.i. skg.r's callers include pf91.c and o7j1.b; o7j1.b obtains a String from lnk0.c(). These classes (pf91, o7j1, lnk0, and related coroutine/request models) are absent from the current source export. Therefore the exact origin/transform of the string supplied as Play Integrity requestHash is not yet known.
- Do not pass an email, password, account identifier or arbitrary constant as requestHash. Google recommends hashing relevant request data and avoiding sensitive plaintext in requestHash. Reproduce the exact official caller transformation only after its source is exported.
- Official cloud project number remains 4906872596, from see0 case 15 -> asa0.a. The actual Play Integrity provider and cookie flow are now source-confirmed; exact endpoint base URL and requestHash origin remain open.

## Model picker

- aqf0 is ModelPickerViewModel and consumes y3u/e3u data to build gof0 model picker state.
- y3u/e3u and d2o0/n3u-related classes are absent from the source export. x2u is a conversation/model coordinator and does not reveal the catalog endpoint.
- No /backend-api/models string was found in the full 6,247-class source export. The catalog route and response schema remain unknown; do not assume that route.
- The current run-26 workflow does not target these model-picker classes. After run 50148131423 completes, prepare a separate smaller follow-up target set including y3u, e3u, d2o0, n3u, pf91, o7j1, lnk0 and other missing request/coroutine classes. Do not edit the active workflow while its run is in progress.

## Failed local lookup

- Attempted to extract wrr.java from the wrong DEX source path; the archive has no such path. No source was changed.
- Attempted to list lnk0/o7j1/pf91/nf91/of91/lf91/si8/ri8 from the full-source ZIP; none are present in that export. This confirms a targeted export is needed; no repository changes occurred.

## Workflow

Run 50148131423, job 154638197361, still has five setup steps complete and step 6 single-class debug decompilation in progress. Job timeout is 60 minutes; no artifacts yet. Log retrieval returned Azure BlobNotFound. Do not launch an overlapping run.
