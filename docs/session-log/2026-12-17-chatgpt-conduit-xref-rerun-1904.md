# ChatGPT Conduit DEX xref rerun

UTC: 2026-12-17T19:04:55Z

## Scope
Continue the ChatGPT-only source audit. The preceding Conduit source review already established the prepare chain and the separate main conversation POST; this step targets only the missing DEX-level caller/trigger evidence. No DSH application source, tests, build, runtime, device, account, app, network, region, timezone, VPN, or settings were changed. No live ChatGPT login or generation request was made.

## Verified baseline and prior failure
- DSH repository: `webmany1985-a11y/qwen`; branch: `dsh-go-russian-integration`.
- Last verified branch commit in the preceding handoff: `039638af0cf75ee47a9f34de048f384eb4fd1c52` (documentation-only ledger correction; its parent was recorded as `532dacd119c93f06c9c79143f212e67c3e20d726`).
- Evidence repository: `webmany1985-a11y/telefon-kanal`, branch `main`.
- Prior corrected xref run `50113335284`, job `154515840377`, ended with conclusion `failure`; the DEX scan step was `cancelled`, redaction and artifact upload were `skipped`. APK assembly, pinned SHA-256 verification, 11-DEX inventory, Python setup, and pinned Androguard install had passed.
- Attempt to retrieve the full job log failed because the decoded log was 822,913,601 bytes, exceeding the connector's 67,108,864-byte limit. No artifact was present for that run. Therefore the exact cancellation cause remains unknown; do not treat it as a negative xref result.

## Change made
- Inspected the actual helper workflow at `.github/workflows/chatgpt-apk-conduit-prepare-callsite-audit.yml` and the preceding optimization commit `ce0f757deaf56f130ba677ef511e0bac3c832208`.
- Replaced the expensive repeated full-instruction/operand extraction and per-instruction target comparisons with a direct DEX scan that decodes instruction text once and checks only `invoke-*` instructions for the 12 target methods. Added per-DEX progress counters. The scan remains read-only and uses the same pinned APK and target list.
- Helper workflow commit: `aa7f16ec9b95b2dff8cc5cee6e20e3e31402bbf2`.
- Re-fetched the workflow after the write; the optimized block is present and the file blob SHA is `8db36762475c71b4bb74ab83b59c73cd2517ad58`.

## Verification in progress
- New workflow run: `50133534884`, run number `6`, workflow ID `458130568`.
- Job: `154586917866`, `dex_xrefs`.
- Latest poll: job `in_progress`; checkout is in progress; APK verification, Python/Androguard setup, DEX scan, redaction, and artifact upload are pending.
- No DEX caller conclusions yet. Await completion, validate artifact contents and APK identity, then identify the actual coordinator/UI trigger and its order relative to the main conversation POST.

## Next step
Poll run `50133534884`. If it completes, inspect the artifact and validate exact DEX descriptors and callsites. If it again stalls/cancels, inspect step-level timings and revise the scanner based on evidence rather than assuming a descriptor mismatch. After closing the Conduit caller-trigger gap, continue the separate account OAuth/DPoP credential lifecycle audit. Do not switch providers or start implementation based on incomplete evidence.
