# AARE JARVIS ChatGPT Voice CI in qwen

The AARE source remains in the private repository `webmany1985-a11y/android-team`. Tests and debug APK assembly run on GitHub Actions from the public repository `webmany1985-a11y/qwen`; no AARE source is copied into qwen.

## One-time access setup

The public qwen workflow cannot read a private repository with its own `GITHUB_TOKEN`. Add a fine-grained personal access token as the qwen repository Actions secret:

- Secret name: `ANDROID_TEAM_READ_TOKEN`
- Repository access: only `webmany1985-a11y/android-team`
- Repository permission: `Contents: Read-only`
- No write, Actions, or administration permissions are needed.

Do not paste the token into chat or commit it to either repository. The workflow checks out the selected AARE branch into a temporary runner workspace and never uploads source files as artifacts.

## Run

In qwen → Actions → “AARE JARVIS ChatGPT Voice — tests and debug build” → Run workflow. The default source ref is `feature/chatgpt-voice-webview-poc`; a branch or commit SHA can be selected.

The workflow runs:

```sh
./gradlew --no-daemon :aap:test :app:testDebugUnitTest :app:assembleDebug
```

It uploads only the unsigned debug APK as a short-lived artifact (7 days). It does not increment `nomer-sborki.txt`, sign a release APK, install anything on a phone, or modify the AARE source repository.

The previous workflow in android-team was removed so future validation runs are routed through qwen.
