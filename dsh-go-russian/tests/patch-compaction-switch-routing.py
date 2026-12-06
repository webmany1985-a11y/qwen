#!/usr/bin/env python3
"""Patch pinned DSH compaction routing for Gemini without touching other providers."""
from pathlib import Path
import re
import sys

prefix = Path(sys.argv[1]).resolve()
target = prefix / "node_modules/@deepseek-ai/dsh-compaction-basic/lib/index.js"
if not target.is_file():
    raise SystemExit(f"missing pinned compaction bundle: {target}")
source = target.read_text(encoding="utf-8")

required_recall_guard = "dshGoRecall.denyAuxiliary(ctx, agent.session)"
if required_recall_guard not in source:
    raise SystemExit("DSH-Go companion recall guard is missing; refusing to patch an unreviewed runtime")

if "const switchSummaryTargets = new WeakMap();" in source:
    for marker in (
        "const switchSummaryFailures = new WeakSet();",
        "continuing with bounded ACP prompt projection",
        'modelSelection?.provider === "antigravity-acp"',
    ):
        if marker not in source:
            raise SystemExit(f"partially applied compaction routing patch: missing {marker}")
    print("COMPACTION_SWITCH_ROUTING_ALREADY_PATCHED")
    raise SystemExit(0)

def replace_pattern(pattern: str, replacement: str, label: str) -> None:
    global source
    updated, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one compiled source block, found {count}")
    source = updated

replace_pattern(
    r"async function summarizeWithLlm\(ctx, config, input, agent, signal\) \{",
    "const switchSummaryTargets = new WeakMap();\nconst switchSummaryFailures = new WeakSet();\n\nasync function summarizeWithLlm(ctx, config, input, agent, signal) {",
    "add scoped model-switch summarization state",
)

replace_pattern(
    r'ctx\.on\("agent/pre-step", async \(\{ agent, signal \}, next\) => \{\s*'
    r'if \(!signal\.aborted\) try \{\s*'
    r'const result = await this\.compactIfNeeded\(agent, "pressure", signal\);\s*'
    r'if \(result !== null\) logResult\(result, "step pressure"\);\s*'
    r'\} catch \(error\) \{\s*'
    r'if \(error instanceof TargetPressureConfigError\) \{\s*'
    r'if \(this\.warnedPressureConfigTargets\.has\(error\.targetKey\)\) return next\(\);\s*'
    r'this\.warnedPressureConfigTargets\.add\(error\.targetKey\);\s*'
    r'\}\s*'
    r'const message = error instanceof Error \? error\.message : String\(error\);\s*'
    r'ctx\.logger\.warn\(.*?\);\s*'
    r'\}\s*return next\(\);\s*\}\);',
    '''ctx.on("agent/pre-step", async ({ agent, signal, modelSelection }, next) => {
            if (!signal.aborted) try {
                const previous = agent.session.requestHeader();
                const switchingToAntigravity = previous !== void 0 &&
                    modelSelection?.provider === "antigravity-acp" &&
                    modelSelection.model !== "" &&
                    (previous.config.provider !== modelSelection.provider || previous.config.model !== modelSelection.model);
                if (!switchingToAntigravity) {
                    const result = await this.compactIfNeeded(agent, "pressure", signal);
                    if (result !== null) logResult(result, "step pressure");
                }
            } catch (error) {
                if (error instanceof TargetPressureConfigError) {
                    if (this.warnedPressureConfigTargets.has(error.targetKey)) return next();
                    this.warnedPressureConfigTargets.add(error.targetKey);
                }
                const message = error instanceof Error ? error.message : String(error);
                ctx.logger.warn("step compaction failed: " + message + "; continuing the turn");
            }
            return next();
        });''',
    "skip old-provider pressure compaction before Gemini switch",
)

replace_pattern(
    r'async summarize\(input, agent, signal\) \{\s*'
    r'const target = conversationTarget\(agent\);\s*'
    r'const config = target === void 0 \? this\.config : resolveTargetPolicy\(this\.config, target\);\s*'
    r'return summarizeWithLlm\(this\.ctx, config, input, agent, signal\);\s*\}',
    '''async summarize(input, agent, signal) {
        const switchTarget = switchSummaryTargets.get(agent);
        const target = switchTarget ?? conversationTarget(agent);
        const resolved = target === void 0 ? this.config : resolveTargetPolicy(this.config, target);
        const config = switchTarget !== void 0 && resolved.summarizationProvider.length === 0
            ? { ...resolved, summarizationProvider: switchTarget.provider, summarizationModel: switchTarget.model }
            : resolved;
        try {
            return await summarizeWithLlm(this.ctx, config, input, agent, signal);
        } catch (error) {
            if (switchTarget !== void 0 && error !== null &&
                (typeof error === "object" || typeof error === "function") &&
                !String(error.code ?? "").startsWith("COMPANION_RECALL_")) {
                switchSummaryFailures.add(error);
            }
            throw error;
        }
    }''',
    "route switch summary to destination unless explicitly configured",
)

replace_pattern(
    r'try \{\s*'
    r'const header = \{\s*\.\.\.previous,\s*config\s*\};\s*'
    r'const result = await this\.compactPressure\(agent, header, signal, true\);\s*'
    r'if \(result !== null\) logResult\(result, "model switch"\);\s*'
    r'\} catch \(error\) \{\s*'
    r'signal\.throwIfAborted\(\);\s*'
    r'const message = error instanceof Error \? error\.message : String\(error\);\s*'
    r'throw new LlmError\(.*?\);\s*'
    r'\}',
    '''const previousSummaryTarget = switchSummaryTargets.get(agent);
            switchSummaryTargets.set(agent, config);
            try {
                const header = {
                    ...previous,
                    config
                };
                const result = await this.compactPressure(agent, header, signal, true);
                if (result !== null) logResult(result, "model switch");
            } catch (error) {
                signal.throwIfAborted();
                const message = error instanceof Error ? error.message : String(error);
                if (config.provider === "antigravity-acp" && switchSummaryFailures.has(error)) {
                    ctx.logger.warn("model-switch summary failed for " + config.provider + "/" + config.model + ": " + message + "; continuing with bounded ACP prompt projection");
                    return config;
                }
                throw new LlmError("Cannot switch to " + config.provider + "/" + config.model + ": context compaction failed: " + message + ". The previous request model is preserved; retry or select a model with a larger context window.", "MODEL_SWITCH_COMPACTION_FAILED", { cause: error });
            } finally {
                if (previousSummaryTarget === void 0) switchSummaryTargets.delete(agent);
                else switchSummaryTargets.set(agent, previousSummaryTarget);
            }''',
    "preserve Gemini switch on auxiliary summary provider failure",
)

if required_recall_guard not in source:
    raise SystemExit("companion recall guard was unexpectedly removed")
for marker in (
    "const switchSummaryTargets = new WeakMap();",
    "const switchSummaryFailures = new WeakSet();",
    'modelSelection?.provider === "antigravity-acp"',
    "summarizationProvider: switchTarget.provider",
    "continuing with bounded ACP prompt projection",
):
    if marker not in source:
        raise SystemExit(f"patched bundle is missing required marker: {marker}")

target.write_text(source, encoding="utf-8")
print("COMPACTION_SWITCH_ROUTING_PATCH_OK")
