#!/usr/bin/env python3
"""Patch the pinned DSH compaction engine to summarize model switches with the destination model."""
from pathlib import Path
import json
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch-context-compaction-runtime.py /opt/dsh/node_modules/@deepseek-ai/dsh-compaction-basic/lib/index.js")

target = Path(sys.argv[1]).resolve()
package_json = target.parent.parent / "package.json"
if not target.is_file() or not package_json.is_file():
    raise SystemExit(f"compaction package files are missing: {target}")
version = json.loads(package_json.read_text(encoding="utf-8")).get("version")
if version != "0.2.2-rc.1":
    raise SystemExit(f"refusing to patch unexpected dsh-compaction-basic version: {version!r}")

source = target.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one marker in {target}, found {count}")
    source = source.replace(old, new, 1)

if "compactRegionWithTarget(" in source:
    raise SystemExit(f"destination-aware compaction patch already present in {target}")

replace_once(
    "result = await this.compactRegion(range.start, range.end, agent, signal);",
    "result = await this.compactRegionWithTarget(range.start, range.end, agent, signal, requireBelowThreshold ? { provider: header.config.provider, model: header.config.model } : undefined);",
    "route model-switch compaction through destination target",
)
replace_once(
    "async compactRegion(start, end, agent, signal) {\n\t\treturn compactSurfaceRegion(this.regionDependencies(), agent.session, start, end, agent, {",
    "async compactRegion(start, end, agent, signal) {\n\t\treturn this.compactRegionWithTarget(start, end, agent, signal);\n\t}\n\tasync compactRegionWithTarget(start, end, agent, signal, summaryTarget) {\n\t\treturn compactSurfaceRegion(this.regionDependencies(summaryTarget), agent.session, start, end, agent, {",
    "add destination-aware region helper",
)
replace_once(
    "regionDependencies() {\n\t\treturn {\n\t\t\tmeter: this.ctx.tokenMeter,\n\t\t\tsummarize: (input, owner, abort) => this.summarize(input, owner, abort),",
    "regionDependencies(summaryTarget) {\n\t\treturn {\n\t\t\tmeter: this.ctx.tokenMeter,\n\t\t\tsummarize: (input, owner, abort) => this.summarize(input, owner, abort, summaryTarget),",
    "pass summary target through region dependencies",
)
replace_once(
    "async summarize(input, agent, signal) {\n\t\tconst target = conversationTarget(agent);",
    "async summarize(input, agent, signal, summaryTarget) {\n\t\tconst target = summaryTarget ?? conversationTarget(agent);",
    "prefer destination target for model-switch summaries",
)

replace_once(
    "return summarizeWithLlm(this.ctx, config, input, agent, signal);",
    "return summarizeWithLlm(this.ctx, config, input, agent, signal, summaryTarget);",
    "forward destination target into bundled summarizer",
)
replace_once(
    "async function summarizeWithLlm(ctx, config, input, agent, signal) {",
    "async function summarizeWithLlm(ctx, config, input, agent, signal, targetOverride) {",
    "accept destination target in bundled summarizer",
)
replace_once(
    "const target = configured ?? latest ?? agentTarget;",
    "const target = configured ?? targetOverride ?? latest ?? agentTarget;",
    "prefer destination target over previous request header",
)

target.write_text(source, encoding="utf-8")
print("COMPACTION_DESTINATION_TARGET_PATCH_OK")
