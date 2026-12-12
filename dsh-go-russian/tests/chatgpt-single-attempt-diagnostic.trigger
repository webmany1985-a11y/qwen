Purpose: build a side-by-side ARM64 APK containing the tested SIWC single-attempt callback/token-exchange flow.
Source behavior: exactly one initial authorization attempt; immediate HTTP 200 callback acknowledgement; one token exchange; surface the first invalid_grant without starting another authorization.
Expected validation: source/package guards reject retry lifecycle markers; APK hash and SIWC diagnostics are verified before artifact upload.
Evidence baseline: tests-only workflow #886, run 48928882686, source SHA 10cc4f5291fd5f264efdeb6c27605b04c75aa00d.
No device installation, OAuth attempt, account change, or settings change is authorized by this trigger.
