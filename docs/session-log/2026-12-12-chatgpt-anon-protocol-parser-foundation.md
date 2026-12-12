# ChatGPT anonymous protocol parser foundation — 2026-12-12

## Scope and controlling evidence

This is a research-only parser foundation for the reverse-engineered Dart reference `lordmacu/chatgpt_free`, pinned at `ad21eea487783c56574202aa4140d2ae5b782c2f`. Reference files reviewed:

- `lib/src/core/sse/delta.dart`
- `lib/src/core/sse/reader.dart`
- `lib/src/core/sse/turn_parser.dart`
- `lib/src/core/session.dart`

The controlling DSH decision remains the 2026-12-12 session-ledger finding: the reference transport hard-codes a Play Integrity failure blob and impersonates the official Android ChatGPT package. Neither behavior is ported. No request was sent to `android.chat.openai.com`.

## Changes committed

- `providers/chatgpt-anon/README.md` — states research-only scope and explicitly lists excluded spoofing/transport behavior.
- `providers/chatgpt-anon/protocol.mjs` — isolated JSON-patch delta application, reply text selection, incremental SSE framing and JSON frame parsing.
- `providers/chatgpt-anon/protocol.test.mjs` — ten deterministic regression tests.
- `.github/workflows/chatgpt-anon-protocol-tests.yml` — Node 22 and 24 syntax/test workflow; does not build or install an APK and does not contact the anonymous endpoint.

The delta implementation covers root replacement, nested paths, add/replace/append/truncate/remove, array/object append, patch path-cursor restoration and ignores unknown operations. Unsafe prototype path segments are rejected as a JavaScript hardening measure. Reply text extraction follows the Dart reference rule: explicit non-assistant roles are ignored; assistant role or absent author metadata can supply text. SSE framing supports split UTF-8 bytes, CRLF, event labels and early `[DONE]` termination.

## Verification

- Local runtime: Node.js v22.16.0.
- Command: `node --test /tmp/dsh-chatgpt-anon/providers/chatgpt-anon/protocol.test.mjs`.
- Result: 10 tests passed, 0 failed.
- Remote GitHub workflow run: `49019988416`, workflow `ChatGPT anonymous protocol parser tests`, source SHA `d302ded7ad05b4ef0454ee004683f1a95dcba3b6`; status was `in_progress` at the time of this record.
- Remote read-back verified the parser blob `39043bba42244d631e4daf51520f8cb03f7eee39`, test blob `9ffea05d38dc45a08529462a44c7c514d6dd7eed`, and workflow blob `f7530e9d47b38c1d9bfb80c83730145b59dd93d8`.

## Failed attempt / correction

A first automated text-normalization attempt expected four consecutive backslashes and made no repository change because that sequence was absent. The subsequent exact two-to-one backslash correction succeeded and was committed as `d468cd00061f46268d4685464689e2743d1281b1`. The corrected remote source was read back and confirmed to contain the intended digit-path regex and CR/LF delimiters.

## Explicitly not done

- No live endpoint request, account inference, model catalog request, quota query or real response.
- No HTTP adapter, endpoint registration, official-app identity headers, Sentinel payload, fabricated attestation or Play Integrity bypass.
- No DSH runtime/Flutter source changes, APK build/install, or device/account/network/region/timezone changes.
- No claim that this parser foundation is a working ChatGPT provider.

## Next step

Inspect the result of workflow run `49019988416`. If green, retain this as a parser-only research milestone. Before any live transport can be implemented, establish a documented server contract accepting DSH's own client identity and genuine attestation (or another server-supported authentication path). Then map a dedicated DSH engine adapter and its cancellation/session/model interfaces. Do not register a provider until the transport and entitlement evidence exist.


## 2026-12-12T20:08:49.983Z — SSE line-ending differential fix and CI result

- Исходный HEAD: `774b10b18a349ebaa4025c3ebc797a19695a52dc`.
- Differential comparison with pinned Dart `lordmacu/chatgpt_free@ad21eea487783c56574202aa4140d2ae5b782c2f`: `DeltaApplier` operation/path handling and root replacement align for tested JSON values; `extractReplyText` matches the reference rule (assistant or absent author accepted, explicit other role rejected). JavaScript additionally rejects prototype-pollution path segments as a deliberate hardening difference. Dart `LineSplitter` accepts LF, CRLF and bare CR; previous JS SSE reader only split on LF, so bare-CR streams were not equivalent.
- Changed `providers/chatgpt-anon/protocol.mjs`: incremental SSE framing now accepts LF, CRLF and bare CR, including CRLF split between chunks. It holds a terminal CR until the next chunk resolves whether it begins CRLF.
- Changed `providers/chatgpt-anon/protocol.test.mjs`: added regression test for bare CR and CRLF split across chunks. Total suite is now 11 tests.
- Failed attempts retained: workflow runs `49020297125`, `49020302011`, and `49020337086` failed in parser tests while the new fixture's escape sequences were being corrected. The failure output showed the test input contained literal backslash sequences rather than line terminators; the fixture was rewritten using exact JavaScript escape literals. No failure was hidden or removed.
- Final workflow run `49020340694` on exact HEAD `774b10b18a349ebaa4025c3ebc797a19695a52dc` completed SUCCESS. Node 22 job `150780202035`: 11 passed, 0 failed, 0 skipped. Node 24 job `150780202370`: 11 passed, 0 failed, 0 skipped. Syntax-check and parser regression steps both passed.
- This remains parser-only research work: no HTTP transport, no endpoint request, no account-plan inference, no quota attribution, no DSH registration, no Android build/install, and no live generation.
- Следующий шаг: inspect DSH's actual engine/provider integration seam and continue the controlling ChatGPT execution plan. The anonymous endpoint is not registered without an established non-impersonating server contract.
