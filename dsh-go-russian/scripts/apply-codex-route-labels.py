#!/usr/bin/env python3
"""Apply the three verified Codex display-label corrections to the live smoke script.

Earlier Claude patches insert lines into this file, so locate each exact preimage
by content rather than a brittle absolute line number. Exact uniqueness keeps the
post-processing fail-closed if the pinned upstream source changes unexpectedly.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: apply-codex-route-labels.py <upstream-root>")

root = Path(sys.argv[1])
target = root / "app/tool/engine_auth/smoke-real-dsh.mjs"
if not target.is_file():
    raise SystemExit(f"missing smoke test: {target}")

lines = target.read_text(encoding="utf-8").splitlines()
replacements = (
    (
        "callback description",
        "//     callback server listening (ChatGPT 1455, Claude 53692), then cancel;",
        "//     callback server listening (Codex 1455, Claude 53692), then cancel;",
    ),
    (
        "Codex route displayName assertion",
        """  check(JSON.stringify((await piAi()).user?.providers?.['openai-codex']) === '{"displayName":"ChatGPT"}', 'route llm-pi-ai.providers.openai-codex = {displayName: ChatGPT}')""",
        """  check(JSON.stringify((await piAi()).user?.providers?.['openai-codex']) === '{"displayName":"Codex"}', 'route llm-pi-ai.providers.openai-codex = {displayName: Codex}')""",
    ),
    (
        "Codex catalog assertion",
        """  check((group?.models?.length ?? 0) > 0, `ChatGPT models in the catalog: ${(group?.models ?? []).map((m) => m.model ?? m.id).join(', ')}`)""",
        """  check((group?.models?.length ?? 0) > 0, `Codex models in the catalog: ${(group?.models ?? []).map((m) => m.model ?? m.id).join(', ')}`)""",
    ),
)

for label, old, new in replacements:
    matches = [index for index, line in enumerate(lines) if line == old]
    if len(matches) != 1:
        raise SystemExit(f"SMOKE_LABEL_PREIMAGE_MISMATCH {label}: exact match count={len(matches)}")
    lines[matches[0]] = new

target.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("CODEX_SMOKE_LABELS_APPLIED: 3 unique exact-content replacements")
