# 2026-12-21 — Response serializer export runner failure and DSH tree recheck

- Export allowlist commit in `telefon-kanal/main`: `5fb65346c671ef6e648988aab5ec8571401b241b` (added `mtq0`, `ntq0`).
- Workflow run `50887126250`; first job `157073566210` failed with no steps/log_url and logs endpoint 404 BlobNotFound.
- Official rerun job `157074702751` also failed with no steps/log_url. No third retry.
- Three older per-DEX artifacts `17038290516`, `17024489686`, `17013078248` were downloaded and checked; none contains `mtq0`/`ntq0` source.
- Therefore response serializer remains unknown. Exact refresh request URL, POST method, DTO fields and explicit DPoP/account headers are already documented separately.
- Active qwen branch HEAD at recheck: `4aa36fde68b3501dec98df3e09c4ef47894ad00b`. Consumer directory still contains only adapter-core/conversation/SSE/store/transport/usage modules; no production provider/auth coordinator/registration.
- No implementation or APK build performed.
