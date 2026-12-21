# ChatGPT Consumer — APK Run #41 partial onboarding DTO audit

## Provenance

- Repository: `webmany1985-a11y/telefon-kanal`
- Workflow Run #41: `50826297913`, conclusion CANCELLED.
- Source commit: `2915405ada670ca269a8189dfcdcafe5b8c4ebdf`.
- Artifact: `17449281233`, `chatgpt-targeted-analysis-2915405ada670ca269a8189dfcdcafe5b8c4ebdf`.
- Artifact SHA-256: `cf8ee91bc6afb17aee5e9d30aae9403fe6eb92d9d7f314a1a569d7c4713d85ad`.
- The artifact is partial. APK/base verification, DEX inventory, redaction and upload completed; targeted decompilation was cancelled and callgraph generation skipped.

## Findings supported by the partial artifact

- `ui8` is an OTP action enum with wire values `validate` and `resend`.
- `dpr0.a(rg8, ui8, String, ...)` supports the email and phone OTP verification steps only. It selects distinct body DTO constructors `rm50` and `qeu0`, calls the common onboarding repository runner, and on a successful response reads returned validation metadata.
- The response path emits analytics with type `email` or `phone_number` and sends field-validation metadata through `xep0.m`.
- `xep0` is an access-flow telemetry/navigation helper. It tracks step transitions, username type, validation metadata and durations; it is not the serialized auth request DTO.

## Explicit limits

- The artifact does not contain usable decompilation for most requested targets. The auth request DTO/executor, serialized request body for `api/first_party_authorize/next`, token-response DTO, refresh semantics and accepted transition graph remain unknown.
- Do not infer request schemas from class names or telemetry. No login, challenge solving, live API request, device operation or APK installation occurred.

## Next evidence step

Re-run the targeted read-only audit with a smaller, focused target set for the onboarding repository's request helper, request-body DTO and token-response DTO. Preserve exact APK provenance and report only successfully decompiled serializer fields and callsites.
