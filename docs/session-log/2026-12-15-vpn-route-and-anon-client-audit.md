# DSH ChatGPT Anonymous — VPN route and client audit

Timestamp: 2026-12-15 UTC
Repository: webmany1985-a11y/qwen
Branch: dsh-go-russian-integration
Code SHA under audit: 4e775f409a93917c3f05fedb2b2d7b1ad0ca6860
Documentation HEAD previously verified: 72861f9193f2323abc52b344df00e224ed08fc8c

## Confirmed device state

Phone-channel repository: webmany1985-a11y/telefon-kanal.

Read-only deep probe task dsh-current-vpn-chatgpt-runtime-deep-readonly-20261215t1336z completed at 2026-12-15T13:36:21Z, result ok; result commit 351adebb10527e97a23f484e0faac31257418950.

DSH package io.github.ccch1mneyyy.dsh_app.test, version 1.4.1+12152002, Android 13 / arm64. Latest archived ZIP summary identifies r17 / Node 24.22.1, TAWC root active, bridge listening, runtime error null.

Narrow VPN task dsh-vpn-uid-route-egress-anon-requirements-20261215t1340z completed at 2026-12-15T13:38:27Z, result ok; result commit e8ba8e3c5a28548414f235b3b64c8d7ddc44a410.

Android package UID for DSH is 10406; VPN app UID is 10393. Android policy rule uidrange 10338-20336 lookup tun0 includes DSH UID 10406. The tun0 routing table has default dev tun0. Egress country probe returned DE; https://chatgpt.com/ returned HTTP 200. This confirms DSH UID is covered by the active tunnel routing policy; it does not alone prove every socket's packet path, but the prior claim that DSH was plainly bypassing the VPN is not supported.

The narrow task's requirements request output was incomplete because its temporary output-file path failed (curl: (23) / no /tmp/db). No conclusion was drawn from that failed subcheck.

## Latest installed APK / diagnostic archive

The latest archived diagnostic ZIP was dsh-go-diagnostics-20261215-153806.zip, generated 2026-12-15T12:38:06Z, SHA-256 091147b5659e51ebbac831028cf8fbb15c8584098153309395c5d4500837d33e; ZIP integrity check passed.

The archive summary reports DSH 1.4.1+12152002, runtime phase running, tawcroot active, bridge listening and no runtime error. app-errors.json contains two generic Connection error records at 12:37:02Z and 12:37:32Z (empty stacks; route/cause unattributed), then an Anonymous upstream HTTP 403 at 12:37:47Z: Unusual activity has been detected from your device. Try again later., correlation ID 04fbc88e-31b5-4930-9411-efa14fe60d49. The previous local HTTP 400 is absent. Thus the local request guard correction is confirmed on the installed APK; live inference remains unconfirmed and blocked by the upstream response.

## Source audit

At code SHA 4e775f409a93917c3f05fedb2b2d7b1ad0ca6860, file dsh-go-russian/chatgpt-anon/chatgpt_anon_client.dart has probeAndroidHostRequirements() at lines 125–185, diagnostic-only and explicitly not submitting a conversation/challenge.

send() at lines 328 onward still POSTs to https://android.chat.openai.com/backend-anon/conversation (around line 353). It does not call the requirements probe, nor use the newer chatgpt.com/backend-anon/f/conversation/prepare and /f/conversation chain.

Current README records the newer route chain, but also records that requirements returns force_login=true with PoW, Turnstile and so required; no-message prepare returns a conduit token, but the guarded generation probe skips before sending a prompt. MWeb requirements similarly require challenges; MWeb no-prompt updates returned HTTP 409. No challenge-solving, identity spoofing, synthetic attestation, or proxy rotation is part of the accepted execution plan.

## CI / code validation

Runtime-only workflow run 49526587120 completed SUCCESS on exact code SHA 4e775f409a93917c3f05fedb2b2d7b1ad0ca6860. Recorded checks include 83 ChatGPT Anonymous runtime tests, Dart analysis, Android Kotlin source compilation, ARM64 runtime build, runtime upgrade contract, Antigravity exclusion, host DSH install, and AuthBridge smoke. This is mock/runtime CI, not live inference. APK packaging and live generation were skipped.

## New pending probe

A focused read-only phone task was queued: dsh-current-anon-requirements-and-engine-errors-20261215t1345z, queue commit 098cb664b382f81ed18e65a4c9aeebdc4f46e68f. It requests targeted current ZIP log extraction and one requirements-only HTTP preflight, without challenge, conversation prepare, prompt, or generation. At the time of this log entry no completion result had been observed.

## Current conclusion and next step

Confirmed: DSH app/runtime are running; DSH UID is covered by the active tun0 policy; egress is Germany; ChatGPT landing is reachable; the old local 400 is gone; the legacy inference endpoint returns upstream 403 Unusual activity.

Not confirmed: successful real generation, streaming, cancellation, second-turn/session history, and attribution of the two generic connection errors.

Next: retrieve the queued focused probe result. Keep the Anonymous requirements/legacy-route refusal separate from the two generic connection errors. Do not retry the unchanged legacy generation POST. Continue source research for a route that accepts the truthful DSH client without challenge bypass; the approved execution plan explicitly requires stopping for manual challenge/login rather than bypassing it.
