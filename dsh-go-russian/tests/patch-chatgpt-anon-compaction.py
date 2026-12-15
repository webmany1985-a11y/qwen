#!/usr/bin/env python3
"""Apply a route-scoped compaction budget for ChatGPT Anonymous in the pinned DSH runtime."""
from pathlib import Path
import json
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: chatgpt_anon_compaction_policy.py <dsh-runtime-prefix>")

prefix = Path(sys.argv[1]).resolve()
package_json = prefix / "node_modules/@deepseek-ai/dsh-compaction-basic/package.json"
config_js = prefix / "node_modules/@deepseek-ai/dsh-compaction-basic/lib/config.js"
if not package_json.is_file() or not config_js.is_file():
    raise SystemExit("pinned @deepseek-ai/dsh-compaction-basic package/config.js is missing")

package = json.loads(package_json.read_text(encoding="utf-8"))
if package.get("version") != "0.2.2-rc.1":
    raise SystemExit(
        "refusing to patch unreviewed dsh-compaction-basic version: "
        + str(package.get("version"))
    )

source = config_js.read_text(encoding="utf-8")
target_marker = (
    "const isChatGptAnonTarget = /^custom-chatgpt-anonymous-dsh(?:-\\d+)?$/.test(target.provider)"
)
headroom_marker = (
    "headroomTokens: override?.headroomTokens ?? "
    "(isChatGptAnonTarget ? 4096 : config.headroomTokens),"
)
max_tokens_marker = (
    "maxTokens: override?.maxTokens ?? "
    "(isChatGptAnonTarget ? 4096 : config.maxTokens),"
)

if all(marker in source for marker in (target_marker, headroom_marker, max_tokens_marker)):
    print("CHATGPT_ANON_COMPACTION_POLICY_ALREADY_PATCHED")
    raise SystemExit(0)
if any(marker in source for marker in (target_marker, headroom_marker, max_tokens_marker)):
    raise SystemExit("partial ChatGPT Anonymous compaction policy patch; refusing to continue")

start = source.find("function resolveTargetPolicy(")
if start < 0:
    raise SystemExit("resolveTargetPolicy() anchor changed in pinned compaction config.js")
end = source.find("\n}", start)
if end < 0:
    raise SystemExit("resolveTargetPolicy() closing anchor missing in pinned compaction config.js")
block = source[start:end + 2]

retention_anchor = "const inheritedRetention ="
if block.count(retention_anchor) != 1:
    raise SystemExit("resolveTargetPolicy() retention anchor changed; refusing partial patch")
block = block.replace(
    retention_anchor,
    "const isChatGptAnonTarget = /^custom-chatgpt-anonymous-dsh(?:-\\d+)?$/.test(target.provider) "
    "&& (target.model === 'gpt-6' || target.model === 'auto');\n  " + retention_anchor,
    1,
)

old_headroom = "headroomTokens: override?.headroomTokens ?? config.headroomTokens,"
old_max_tokens = "maxTokens: override?.maxTokens ?? config.maxTokens,"
if block.count(old_headroom) != 1 or block.count(old_max_tokens) != 1:
    raise SystemExit("resolveTargetPolicy() budget fields changed; refusing partial patch")
block = block.replace(old_headroom, headroom_marker, 1)
block = block.replace(old_max_tokens, max_tokens_marker, 1)

source = source[:start] + block + source[end + 2:]
if any(marker not in source for marker in (target_marker, headroom_marker, max_tokens_marker)):
    raise SystemExit("ChatGPT Anonymous compaction policy post-write verification failed")
config_js.write_text(source, encoding="utf-8")
print("CHATGPT_ANON_COMPACTION_POLICY_PATCH_OK")
