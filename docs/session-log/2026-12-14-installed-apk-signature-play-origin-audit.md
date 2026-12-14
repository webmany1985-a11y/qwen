# DSH installed APK signature and installation-origin audit — 2026-12-14

## Scope
Read-only verification of the installed DSH package using the documented `telefon-kanal` JARVIS queue. No app, device settings, account, network, or user data was changed.

## Phone task
- Task ID: `dsh-installed-signature-play-origin-audit-20261214`
- Queue path: `telefon-kanal/ochered/20261214T062213756Z-dsh-installed-signature-play-origin-audit-20261214.json`
- Queue commit: `452131847bbae9c7e5f1c9285af74e0d825ae645`
- Result: `telefon-kanal/gotovo/dsh-installed-signature-play-origin-audit-20261214.json`
- Result blob: `efc9b1d710bc7ef8f2098d57be476a3a8a387844`
- Completed: `2026-12-14T06:22:48.990970Z`, status `ok`.

## Installed package facts
- Package: `io.github.ccch1mneyyy.dsh_app.test`
- Version: `1.4.1`, versionCode `12121926`, minSdk 26, targetSdk 28.
- Last update: `2026-12-12 17:51:36` device local.
- Android Package Manager reports installerPackageName `com.android.vending`.
- APK signing scheme reported by Package Manager: v3.
- Package Manager signature digest is truncated to `32be38d3`; it is not a full certificate fingerprint.
- Device-side `apksigner` and `keytool` are unavailable.
- Installed base.apk size: 229,320,309 bytes.
- Installed base.apk SHA-256: `69523ae8e175a8d3b9e7472747c034926a11597460594c5f07d766d7fe68a6fe`.

## Independent artifact comparison
- Downloaded GitHub Actions artifact ID `16615221289` from repository `webmany1985-a11y/qwen`.
- Artifact ZIP SHA-256: `9e735cd0bf37db0ba55f9c07b4a13812fc86930078fcd2e651f34b86f9c74ba3`; ZIP integrity test passed.
- Extracted APK size: 229,320,309 bytes.
- Extracted APK SHA-256 exactly matches the installed phone base.apk: `69523ae8e175a8d3b9e7472747c034926a11597460594c5f07d766d7fe68a6fe`.
- Artifact is associated with workflow run `48952902988`, source SHA `d4b9e34e9ce977ff59e0` (see existing ledger entry); build release flow was recorded as GitHub Release, side-by-side test package `io.github.ccch1mneyyy.dsh_app.test`, not an official package replacement.

## APK signer inspection
- Local `jarsigner -verify -verbose -certs` result: `jar verified.`
- Java also reports the certificate chain is not trusted by the local default trust store (PKIX path building failed). The signer certificate is self-issued; this is not by itself a failed APK content signature.
- Signer subject and issuer: `CN=DSH Go Release, OU=Android, O=DSH Go, C=NL`.
- Certificate SHA-256 fingerprint: `9E:26:C3:C1:57:96:0F:E9:04:A0:36:63:61:4B:47:8A:F7:29:C4:19:CA:43:89:20:AE:1D:B8:62:79:BF:74:43`.
- Signature algorithm: SHA384withRSA; public key RSA 3072-bit.
- This local inspection confirms the APK JAR/v1 signature and identifies the signer. Android reports APK signing scheme v3, but local Android `apksigner` verification of v2/v3 could not be run.

## Assessment
- Confirmed: installed APK bytes are identical to the GitHub Actions artifact, and that artifact is signed by the DSH Go Release certificate above.
- Confirmed: Android reports `com.android.vending` as installer package.
- Not confirmed: whether the certificate fingerprint above is registered in Google Play Console as this app's Play App Signing certificate. No Play Console app-signing certificate or fingerprint was available in the repository evidence inspected.
- Therefore do not state that the installed APK is Google Play App Signing-signed solely because `installerPackageName=com.android.vending`. The current evidence identifies the DSH Go Release signer and Play Store installer metadata, but does not establish that Google Play re-signed this artifact or that this certificate is the Play App Signing key.
- The package is explicitly the side-by-side `.test` build in the existing workflow/release notes; do not conflate it with an official production package.

## Next verification
Obtain the Play Console App signing key certificate fingerprint for package `io.github.ccch1mneyyy.dsh_app.test` (or its exact Play Console app record) and compare it byte-for-byte with the SHA-256 fingerprint above. If the Play Console certificate matches, the DSH Go Release certificate is the registered Play App Signing certificate. If it differs, the installed APK is not signed with that Play App Signing certificate.
