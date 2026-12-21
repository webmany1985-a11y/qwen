# Run #1640 smoke follow-up — dynamic Claude loopback port

Run #1640 failed only in the real DSH host smoke step after the Node and Kotlin gates passed. Inspection of the log showed that Claude's OAuth authorization URL used `http://localhost:40407/callback`, while the smoke test compared it to the preferred port 53692 and probed only 53692.

The DSH bridge explicitly documents that pi-ai prefers Claude port 53692 but falls back to any free port, and the redirect URI names the port actually selected. Therefore 40407 is valid if the callback listener is bound there. The smoke test was incorrectly treating the preferred port as mandatory.

Updated the active historical patch `0096-claude-browser-callback-login.patch` so the smoke test parses the actual `redirect_uri`, validates scheme/host/path and port range, checks the callback listener on the advertised port, and checks release of that same port after cancellation. Codex remains required to use its fixed port 1455. This preserves the real listener check rather than suppressing it.

The generic `OpenAI channel initialization failed` log remains separately unresolved; it also appeared in Run #1639 when the smoke step passed. The host smoke does not currently exercise the Consumer provider, whose production host registration/auth coordinator remain unimplemented.

No runtime, provider source, Android manifest, account, device, or APK was changed. A tests-only follow-up run is required to validate the corrected smoke patch.
