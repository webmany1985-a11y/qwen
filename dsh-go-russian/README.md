# DSH Go — Russian localization integration package

This directory contains the ordered Russian localization patch series for the public DSH Go 1.4.1 upstream source.

- Upstream repository: https://github.com/ccch1mneyyy/dsh-go
- Pinned upstream commit: `3b9fbbbb5953ad1afc383ddec16bd63bc02c3442`
- Patches: `patches/0001-*.patch` through `patches/0117-*.patch` (117 active ordered patches)
- Patches 0001–0009 are restored from `inbox/dsh-go-russian-patches.tar.gz`.
- Integration workflow: `.github/workflows/dsh-go-russian-apply.yml`

The workflow applies patches in numerical order, runs `git diff --check`, parses all ARB files and Russian Android XML resources, and builds the side-by-side test APK. APK artifacts and GitHub releases are uploaded only for a manual run with `publish_apk=true`.

The original working copy and project notes remain in the private `android-team` repository; this public copy contains only the localization integration inputs needed by GitHub Actions.


The provider-neutral model capability contract is introduced by patch 0117. The client
keeps each capability explicitly `unknown` unless the Host supplies a validated
declaration; it does not infer tool, streaming, cancellation, image, file, or
reasoning support from provider/model names. The runtime workflow runs the
corresponding `dsh_client` model parsing regression.


Patch 0118 adds a distinct ChatGPT subscription OAuth route through Pi AI's native `openai` provider and the `chatgpt.tokens.use.direct` scope. Codex remains `openai-codex`; the routes use separate labels and model-catalog groups. The OAuth grant is stored in DSH's existing `llm-pi-ai/openai` credential record with a stable DSH-home installation UUID. Existing OpenAI API-key credentials and `apiKeyEnv` profiles are not overwritten or attributed to a ChatGPT subscription. Runtime tests mock the token exchange and do not access a real account or consume provider quota.


ChatGPT subscription OAuth patches 0118/0119 are preserved under `deferred/` and are not applied by the active workflow. They are a separate SIWC/plan-use route, not the current Android-client replacement implementation; see `deferred/README.md`.
