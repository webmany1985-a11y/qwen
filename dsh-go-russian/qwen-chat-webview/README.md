# Qwen Chat WebView bridge (prototype)

This directory contains source files copied into the pinned DSH Go checkout by
scripts/apply-qwen-chat-webview.py.

## Design

- Uses the ordinary visible https://chat.qwen.ai page inside Android WebView.
- The user signs in manually. The WebView owns its normal cookie jar; DSH never
  reads or exports cookies, access tokens, localStorage or sessionStorage.
- A Dart HTTP server binds only to 127.0.0.1 on an ephemeral port. A random
  local bearer key is stored through DSH's existing provider credential vault.
- The local route uses OpenAI Chat Completions and emits SSE deltas from visible
  DOM mutations. Cancellation attempts to press the page's visible Stop control.
- Login and browser challenges are surfaced to the user. There is no CAPTCHA
  solving, stealth mode, fingerprint spoofing, private inference endpoint or
  WAF bypass.

## Deliberate first-stage limits

- The DSH model is one explicit alias: qwen-chat-web-current. It means the
  model currently selected in the Qwen WebView, not a verified live catalog.
- The initial adapter is text-only. Image, audio and video message parts are
  rejected rather than silently discarded.
- DSH external function/tool calls are not implemented. The prompt tells Qwen
  to answer directly; no fabricated tool_calls are returned.
- Plan, credit balance, quota reset and usage attribution are not exposed.
- Complete DSH history is replayed into a fresh Qwen Chat thread per request.
  This is simple but may be slow and consume more of the account allowance.
- UI selectors are heuristic and based partly on a third-party MIT reference
  last updated 2026-06-02. Current December 2026 Qwen UI behavior must be
  verified manually before calling this production-ready.

## Tests

The protocol test is copied to app/test/providers and run with:

    flutter test test/providers/qwen_chat_web_runtime_test.dart

A push commit containing [qwen-chat-tests] runs the source transforms and
regression tests while skipping unrelated Claude/Antigravity transforms and
Android APK packaging. A successful CI test run is not proof of live Qwen
account access or a working Android WebView session.


## CI checkpoint

The first focused run, 48655473877, stopped in the source transform before Flutter
tests: the generic localization variable anchor occurred five times in the
provider page. The transform now targets the exact ProvidersPage.build method.
The next [qwen-chat-tests] run will validate the corrected insertion and compile
the prototype; no APK was built and no account/device was touched.


The second focused run, 48655688570, confirmed the provider page has three
generic ConsumerWidget build anchors. The transform now targets the unique
ProvidersPage sequence including its readListLiveConnectionProvider line.


## Project-order status

ChatGPT and Gemini have now been closed to documented blockers, so Qwen Chat
is next in the approved provider sequence. This is still a prototype, not a
verified provider. The workflow applies these source files and runs their
Flutter test only when the commit message contains [qwen-chat-tests]. Normal
builds do not copy or integrate this prototype.

Focused CI checkpoints:
- 48655473877: transform failed because a generic provider-page anchor was not unique.
- 48655688570: transform failed because three ConsumerWidget build methods shared the partial anchor.
- 48655821445: transform reached the static boundary guard and failed on the word localStorage in a source comment, not on any access. The comment was corrected; the workflow was additionally gated so this prototype cannot leak into normal builds.


## Resume checkpoint

The approved sequence has now reached Qwen Chat. The next focused run will
validate the corrected static boundary check and compile the copied Flutter
sources. It remains test-only: no APK packaging, no device installation, and no
live Qwen account request.


Latest focused run #48656967335 successfully applied all 113 patches, passed
the SIWC Node 22/24 suites, and passed Flutter dependency setup. Flutter then
caught a nullable message-role compile error in the protocol; missing roles now
normalize to an invalid empty role and have a regression test. The focused test
also imports the runtime, WebView host, session page, provider page, and app
entry point so those integration files are compiled on the next run.


The session status is deliberately named **page ready**, not "signed in": it
only detects a visible composer and absence of a visible sign-in control. It
does not verify account identity, subscription tier, or remaining quota. The
UI now says this explicitly.


## Reference attribution

UI selector and browser-flow research referenced
[yuga-hashimoto/qwen-chat-gateway](https://github.com/yuga-hashimoto/qwen-chat-gateway),
an MIT-licensed project last updated 2026-06-02. This DSH bridge is a separate
visible-WebView implementation; it does not import that gateway's runtime or
use its private/network inference path.


## Latest focused CI result — 2026-12-10

**PASS** Run #48658056270 on commit
\`17dd2c265ffaa1b6f56826ce2a3939dc126bbfef\` completed successfully:
- all 113 ordered patches and Qwen source transform applied;
- Node 22 OAuth/SIWC regressions passed;
- Node 24.22.1 parity tests passed;
- unified provider diagnostics regressions passed;
- Qwen protocol test passed, compiling the runtime, WebView host, session page,
  provider page, and app entry point;
- Russian localization regressions passed.

All Android runtime, APK packaging, APK verification, and upload steps were
skipped. This is a source/Flutter test pass only; live Qwen sign-in, actual
model response, streaming behavior on Android, and cancellation remain
unverified.


## Candidate packaging

- [qwen-chat-tests] runs source transforms and tests only; APK packaging is
  skipped.
- [qwen-integration] applies the same Qwen transform, runs the Qwen test, builds
  the side-by-side ARM64 integration candidate, and uploads an Actions artifact
  named with \`qwen-candidate\`. It does not publish a GitHub Release.
- The candidate is for manual real-device validation. It is not a production
  claim: Qwen sign-in, a real answer, streaming and cancellation still need
  confirmation in the visible WebView. No agent-side installation is performed.


## Superseded candidate warning

Candidate run #48659035777 was launched before the full-viewport WebView fix
(commit \`0af35bd\`). Do not install that artifact. A new
\`[qwen-integration]\` build must include the viewport fix; the WebView now
retains a stable full-screen DOM viewport while hidden or streaming.
