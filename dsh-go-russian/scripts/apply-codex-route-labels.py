#!/usr/bin/env python3
"""Apply the three verified Codex display-label corrections to the live smoke script.

The pinned source has earlier Claude patches that insert lines into this file.
Keep the preimage check exact and line-numbered so an upstream change fails closed.
The route and catalog assertions use two leading source spaces after patches 0001–0117.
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
        8,
        "callback description",
        "//     callback server listening (ChatGPT 1455, Claude 53692), then cancel;",
        "//     callback server listening (Codex 1455, Claude 53692), then cancel;",
    ),
    (
        172,
        "Codex route displayName assertion",
        """  check(JSON.stringify((await piAi()).user?.providers?.['openai-codex']) === '{"displayName":"ChatGPT"}', 'route llm-pi-ai.providers.openai-codex = {displayName: ChatGPT}')""",
        """  check(JSON.stringify((await piAi()).user?.providers?.['openai-codex']) === '{"displayName":"Codex"}', 'route llm-pi-ai.providers.openai-codex = {displayName: Codex}')""",
    ),
    (
        175,
        "Codex catalog assertion",
        """  check((group?.models?.length ?? 0) > 0, `ChatGPT models in the catalog: ${(group?.models ?? []).map((m) => m.model ?? m.id).join(', ')}`)""",
        """  check((group?.models?.length ?? 0) > 0, `Codex models in the catalog: ${(group?.models ?? []).map((m) => m.model ?? m.id).join(', ')}`)""",
    ),
)

for line_number, label, old, new in replacements:
    if line_number > len(lines):
        raise SystemExit(f"SMOKE_LABEL_PREIMAGE_MISMATCH {label}: file has only {len(lines)} lines")
    actual = lines[line_number - 1]
    if actual != old:
        raise SystemExit(
            f"SMOKE_LABEL_PREIMAGE_MISMATCH {label} at line {line_number}: "
            f"expected {old!r}, got {actual!r}"
        )
    if lines.count(old) != 1:
        raise SystemExit(f"SMOKE_LABEL_PREIMAGE_NOT_UNIQUE {label}: count={lines.count(old)}")
    lines[line_number - 1] = new

target.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("CODEX_SMOKE_LABELS_APPLIED: 3 exact line replacements")
