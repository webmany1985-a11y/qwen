#!/usr/bin/env python3
"""Guard exact DSH model identity for current and legacy Gemini selections without building an APK."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
patch = root / "scripts" / "apply-antigravity-acp.py"
source = patch.read_text(encoding="utf-8")

match = re.search(r'resolve_new = """(.*?)"""', source, re.S)
if not match:
    raise SystemExit("Antigravity resolveModel replacement block is missing")
resolver = match.group(1)

if not re.search(r"^\s*id: model,\s*$", resolver, re.M):
    raise SystemExit("resolveModel must preserve the exact model ID requested by DSH")
if re.search(r"^\s*id: resolvedModel,\s*$", resolver, re.M):
    raise SystemExit("resolveModel must not return SERVER_DEFAULT as a replacement model ID")
if "const resolvedModel = this.serviceAccessVerified ? model : SERVER_DEFAULT;" not in resolver:
    raise SystemExit("unverified requests must still resolve internally to the safe server-default route")
if "const target = resolvedModel === SERVER_DEFAULT ? this.config.defaultModel : resolvedModel;" not in resolver:
    raise SystemExit("context-window lookup must follow the actual internal target model")
if "const selectedModel = this.serviceAccessVerified ? options.model : SERVER_DEFAULT;" not in source:
    raise SystemExit("stream must continue routing unverified requests to SERVER_DEFAULT")
if '"        toolPolicy: text-only\\n"' not in source:
    raise SystemExit("Cordis integration must disable unsupported HTTP MCP bridge mode")
for model_id in ("gemini-4-hydrogen", "gemini-4-hydrogen-high"):
    if f"unresolved{'Base' if model_id == 'gemini-4-hydrogen' else ''}.id !== '{model_id}'" not in source:
        raise SystemExit(f"embedded ACP smoke test does not guard exact model ID {model_id}")

print("ANTIGRAVITY_EXACT_MODEL_METADATA_CONTRACT_OK")
