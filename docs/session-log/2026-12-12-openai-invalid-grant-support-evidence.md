# OpenAI SIWC authorization-code exchange — support correlation evidence

Prepared: 2026-12-12T04:10:00Z  
Repository: `webmany1985-a11y/qwen`  
Affected integration: DSH Go / Sign in with ChatGPT  
Installed evidence build: DSH Go 1.4.1, diagnostic build #862 (device archive)

## Request

Please correlate the following request IDs in OpenAI authentication service logs and identify why the authorization-code token exchange returned HTTP 400 `invalid_grant`. The client-side diagnostic response had no usable error description, so the exact cause cannot be determined from the response body.

Endpoint:
`POST https://auth.openai.com/api/accounts/oauth/token`

## Request IDs and attempt IDs

| Attempt ID | Request ID | Result |
|---|---|---|
| `0f1c679e-fe51-4d11-919d-7dabe3223cdc` | `ba4d585a-f8c9-4c80-ac49-876a9ab3389c` | HTTP 400, string error body, `invalid_grant`, reason unclassified |
| `99e1f350-f19c-4c47-b3ed-3bf3fafb33c4` | `d7864518-c2e9-4c52-94f4-ed92cd9e5123` | HTTP 400, string error body, `invalid_grant`, reason unclassified |

The diagnostics recorded the request IDs but did not record which response header supplied them. They should be treated as opaque correlation IDs.

## What the client log proves

For both attempts the recorded sequence is:

1. Loopback callback listener started and became ready.
2. Browser authorization notification was delivered.
3. Callback `state` was accepted.
4. Callback `code` was accepted.
5. Browser callback was received by DSH.
6. Token exchange started.
7. OpenAI token endpoint returned HTTP 400 with body shape `string`, code `invalid_grant`, no classifiable reason, and the request ID above.

After each initial exchange failure, the old build started the retry flow, sent a redirect response and finished that response. No second callback was recorded after either retry redirect.

There were also seven later browser authorization starts in the same archive with no accepted callback and no token exchange. They are not token-exchange failures and are not included in the two request IDs above.

## Client-side contract audit

The pinned SIWC implementation was checked against the public SIWC sign-in contract. The source constructs a form-encoded authorization-code exchange with the issued client ID from the callback, the callback code, the original PKCE verifier, the same loopback redirect URI used in the authorize request, and the documented resource `https://api.openai.com/v1`. No definite source-level mismatch was identified in these fields.

This is a source audit, not a capture of raw request values from the device. Raw authorization codes, PKCE verifiers, tokens, cookies and account identifiers were not retained.

## Archive provenance

- Archive: `dsh-go-diagnostics-20261211-211746.zip`
- Archive SHA-256: `0b629700979912afeaa1af8ea364199b419c00d7bad801a486d36e521053b471`
- Archive mtime: `2026-12-11 21:17:47.859 +0300`
- The archive event lines include attempt IDs but no per-event timestamps. The archive mtime is not a substitute for exact request timestamps.

## Questions for server-side correlation

Please determine whether either authorization code was rejected because it was expired or already consumed, because the PKCE verifier did not match, because the issued client ID or redirect URI did not match the authorization record, because the authorization context was invalidated, or for another server-side reason. These are investigation questions, not conclusions about the cause.

## Related public protocol references

- SIWC sign-in and token exchange: https://developers.openai.com/siwc/quickstart
- SIWC errors and recovery: https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery

The errors/recovery guide says to preserve HTTP status, response-body shape, error code and request ID. This evidence packet contains those fields without exposing OAuth secrets.


## Copy/paste support request draft (not sent)

Hello OpenAI Support,

We are integrating Sign in with ChatGPT in the open-source Android application DSH Go. Two authorization-code token exchange requests returned HTTP 400 `invalid_grant`, with no useful error description in the response body. Could you correlate these request IDs in the authentication service logs and identify the server-side rejection reason?

- `ba4d585a-f8c9-4c80-ac49-876a9ab3389c` — attempt `0f1c679e-fe51-4d11-919d-7dabe3223cdc`
- `d7864518-c2e9-4c52-94f4-ed92cd9e5123` — attempt `99e1f350-f19c-4c47-b3ed-3bf3fafb33c4`

Endpoint: `POST https://auth.openai.com/api/accounts/oauth/token`  
Archive date/time reference: 2026-12-11 around 18:17:47 UTC (the archive records no per-request timestamps).  
Observed response: HTTP 400; response body shape was a string; error code `invalid_grant`; no classifiable reason was present.

The local diagnostic log confirms that each browser callback was accepted and the token exchange began. The source-level implementation uses the issued client ID returned by the callback, the authorization code, the original PKCE verifier, the same loopback redirect URI, and the documented resource. We have not retained raw authorization codes, PKCE verifiers, access/refresh tokens, cookies, or account identifiers.

Please confirm whether the authorization code was expired or already consumed, whether the PKCE verifier, issued client ID, or redirect URI failed validation, or whether another server-side condition caused the rejection.

Thank you.

*This draft has not been submitted. The exact server-side cause remains unknown.*
