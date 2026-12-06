from pathlib import Path

# Deprecated on 2026-12-06.
# SIWC retry is owned by ordered patch 0107-0109: it keeps the original
# loopback callback listener and returns a single HTTP 303 to the fresh
# authorization URL in the same Custom Tab. Reopening a second browser tab
# caused the phone flow to stop after the retry notification and is not used.
oauth = Path("upstream/app/assets/engine/auth/siwc/oauth.mjs")
source = oauth.read_text(encoding="utf-8")
required = [
    "function redirectReply(res, url)",
    "reply(res, 303, 'Continuing ChatGPT authorization.', { Location: url })",
    "callback_retry_redirect",
]
missing = [marker for marker in required if marker not in source]
if missing:
    raise SystemExit(
        "SIWC retry must remain the single-tab HTTP 303 flow from patches 0107-0109; "
        f"missing markers: {missing}"
    )
print("SIWC_RETRY_SINGLE_TAB_303_VERIFIED; legacy reopen transformation skipped.")
