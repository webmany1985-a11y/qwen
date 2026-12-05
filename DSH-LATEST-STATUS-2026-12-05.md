# DSH latest status — 2026-12-05

## Build #437 — published successfully
- Repository: webmany1985-a11y/qwen
- Branch: dsh-go-russian-integration
- Commit: 2e26040f3fa8d6204a6f8376238e4c2055f81c42
- GitHub Actions run: https://github.com/webmany1985-a11y/qwen/actions/runs/47555211680
- Run ID: 47555211680; job ID: 145783848521
- Workflow conclusion: success. ARM64 release build, Android runtime regression tests, packaged ACP browser-handoff verification, APK SHA-256 verification, SIWC diagnostics packaging, upload and release publication all succeeded.
- Real ESM import smoke of packaged ACP dist/index.js and transitive dependencies passed (ANTIGRAVITY_ACP_MODULE_IMPORT_OK), along with rootfs verification, official ACP initialize smoke and DSH auth bridge smoke.
- Release: https://github.com/webmany1985-a11y/qwen/releases/tag/dsh-go-1.4.1-russian-47555211680
- APK: https://github.com/webmany1985-a11y/qwen/releases/download/dsh-go-1.4.1-russian-47555211680/app-arm64-release.apk
- Asset size: 306,944,158 bytes
- SHA-256: cf4eb8e1ed019f28c1068365e84f2bb1bcdcdc9e00746015f7d05767a433e004
- Workflow artifact dsh-go-1.4.1-russian-arm64-apk exists, size 305,708,855 bytes, not expired.

## Device status / next step
- A read-only phone-channel command dsh-check-diagnostics-437-20261205-191417 completed successfully at 2026-12-05T19:14:28Z.
- It found newest existing ZIP: /storage/emulated/0/Download/DSH-Go/dsh-go-diagnostics-20261205-212650.zip; this is the previously analyzed archive from before #437 was installed. Other ZIPs are older.
- Therefore #437 is built and published but NOT installed on the phone; no post-#437 device diagnostics exist yet.
- Do not install without explicit user consent. Once explicitly approved, install #437, then export one fresh diagnostics ZIP and inspect summary.json, engine.log and providers.json (never settings.json). Validate whether Gemini ACP import error is gone and examine Claude, SIWC and Qwen separately.
- A successful CI ESM import does not prove the installed Android runtime imports the same files or that live OAuth/generation works.
- No OAuth/browser flow or model prompt has been initiated by this checkpoint.
