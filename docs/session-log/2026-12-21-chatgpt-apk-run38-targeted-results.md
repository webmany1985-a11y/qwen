# 2026-12-21 — APK Run #38 targeted auth/quota/model audit

## Artifact integrity

- Repository: `webmany1985-a11y/telefon-kanal`
- Workflow run: `50815672049` (Run #38), completed SUCCESS.
- Artifact: `17445772105`, `chatgpt-targeted-analysis-e45d729d76d0ad1a46939f1d4dc035e87233778a`
- Artifact SHA-256: `61aa2d0e16fdf0b835ab97d2d01d4f5ab3696e0450ee247d06f6a21b7c680f60`
- Base APK expected and actual SHA-256 matched: `99dd40bbf3f0f30f9ac0d40a4e8870c70c2599e0dcdd837cb48e67d3e15c6ac0`.
- All 11 DEX files were enumerated. The DEX call graph completed with exit code 0.
- 31 classes targeted; single-class fallback decompilation was used for 14 difficult classes. Redaction and artifact upload succeeded.

## Confirmed structures

### DEVICE_KEY onboarding data

- `eaz` is an onboarding wrapper with three fields: type, purpose and `daz` challenge data.
- Its challenge accessor accepts only type `DEVICE_KEY`, rejects blank challenge ID/signature, rejects an expired or inverted time window, and validates the challenge string through the first-party Base64URL validator.
- `axk0` is an `AuthStepData` subtype containing a public JWK (`g150`), a `daz` challenge and a signature string. The corresponding serializer previously recovered in Run #30 names the wire fields `publicKey`, `challenge`, `deviceSignature`.
- `fg8` is the polymorphic `AuthStepData` serializer, but its `deserialize` method explicitly throws `UnsupportedOperationException("AuthStepData cannot be deserialized")`. It must not be mistaken for the server response decoder.

### DPoP

- `oby0` is the DPoP JWK header serializer: `typ`, `alg`, `jwk`; serialization defaults `typ=dpop+jwt` and `alg=ES256`.
- `rby0` is the proof-claims serializer: required `htm`, `htu`, `iat`, `jti`, optional `ath`.
- This confirms DTO shapes, not which individual consumer endpoints require DPoP or `ath`.

### Usage DTO

- `qoe1` confirms the usage root fields: `rateLimit`, `codeReviewRateLimit`, `additionalRateLimits`, `credits`, `rateLimitUpsell`, `premiumExhaustedAt`, `premiumExhaustionStateKnown`, `showUnifiedUsageInSettings`.
- `zme1` confirms a rate-limit window with nullable `usedPercent` (Double) and required integer `limitWindowSeconds` and `resetAfterSeconds`.
- `lle1` confirms credits fields `unlimited` and `balance`.
- `bne1` is UI upsell metadata (banner/title/description/CTAs/reset/model slug/request URL), not a usage quota policy.
- `ine1` contains only a required `scope` string; its semantics remain unknown.

## What this run did not establish

- `y3u` is model-picker UI/analytics state; `d2o0` is an internal ModelsRepository for local/internal model data. Neither establishes the public ChatGPT consumer model-catalog endpoint, which remains confirmed by the Valdi bundle.
- Generic coroutine and conversation helpers in `np`, `dw`, `wt11`, `txq`, `fav`, `jav`, `qav` do not expose a complete first-party login/token-exchange state machine. The strings `conversation` and `resume` alone are not protocol evidence.
- No new OAuth authorize/continue/OTP request body, refresh-token exchange or server acceptance rule was recovered.
- Run #39 was narrowed to the actual onboarding repository and its state/data classes (`com.openai.feature.onboarding.impl.next.repository.a`, `rg8`, `td8`, `rcp0`, `ylp0`, `wwk0`, `tn8`, etc.) to close that gap.

## Safety boundary

This was a static audit of the pinned public APK only. No account login, challenge solving, live API request, APK build/install or device modification occurred.
