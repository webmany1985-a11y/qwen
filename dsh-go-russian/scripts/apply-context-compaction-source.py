#!/usr/bin/env python3
"""Apply the destination-aware model-switch compaction change to the pinned DSH source for tests."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: apply-context-compaction-source.py /path/to/deepseek-harness")

root = Path(sys.argv[1]).resolve()
source_path = root / "packages/compaction/compaction-basic/src/index.ts"
test_path = root / "packages/compaction/compaction-basic/tests/compaction-basic.spec.ts"

def replace_once(path: Path, source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one marker in {path}, found {count}")
    return source.replace(old, new, 1)

source = source_path.read_text(encoding="utf-8")
source = replace_once(
    source_path, source,
    "result = await this.compactRegion(range.start, range.end, agent, signal)",
    """result = await this.compactRegionWithTarget(
        range.start,
        range.end,
        agent,
        signal,
        requireBelowThreshold ? { provider: target.provider, model: target.model } : undefined,
      )""",
    "route model-switch compaction through the destination model",
)
old_region = """  override async compactRegion(
    start: SessionSeq,
    end: SessionSeq,
    agent: Agent,
    signal?: AbortSignal,
  ): Promise<CompactionResult> {
    return compactSurfaceRegion(
      this.regionDependencies(),
      agent.session,
      start,
      end,
      agent,
      { owner: 'current-turn', stability: 'whole-surface' },
      signal,
    )
  }"""
new_region = """  override async compactRegion(
    start: SessionSeq,
    end: SessionSeq,
    agent: Agent,
    signal?: AbortSignal,
  ): Promise<CompactionResult> {
    return this.compactRegionWithTarget(start, end, agent, signal)
  }

  private async compactRegionWithTarget(
    start: SessionSeq,
    end: SessionSeq,
    agent: Agent,
    signal?: AbortSignal,
    summaryTarget?: Pick<EpochHeader['config'], 'provider' | 'model'>,
  ): Promise<CompactionResult> {
    return compactSurfaceRegion(
      this.regionDependencies(summaryTarget),
      agent.session,
      start,
      end,
      agent,
      { owner: 'current-turn', stability: 'whole-surface' },
      signal,
    )
  }"""
source = replace_once(source_path, source, old_region, new_region, "add target-aware compaction helper")
source = replace_once(
    source_path, source,
    "  protected async summarize(\n    input: SummarizationInput,\n    agent: Agent,\n    signal?: AbortSignal,\n  ): Promise<SummaryResult> {\n    const target = conversationTarget(agent)",
    "  protected async summarize(\n    input: SummarizationInput,\n    agent: Agent,\n    signal?: AbortSignal,\n    summaryTarget?: Pick<EpochHeader['config'], 'provider' | 'model'>,\n  ): Promise<SummaryResult> {\n    const target = summaryTarget ?? conversationTarget(agent)",
    "select explicit summary target when supplied",
)
source = replace_once(
    source_path, source,
    "  private regionDependencies(): Parameters<typeof compactSurfaceRegion>[0] {\n    return {\n      meter: this.ctx.tokenMeter,\n      summarize: (input, owner, abort) => this.summarize(input, owner, abort),",
    "  private regionDependencies(\n    summaryTarget?: Pick<EpochHeader['config'], 'provider' | 'model'>,\n  ): Parameters<typeof compactSurfaceRegion>[0] {\n    return {\n      meter: this.ctx.tokenMeter,\n      summarize: (input, owner, abort) => this.summarize(input, owner, abort, summaryTarget),",
    "pass destination target through region dependencies",
)
source = replace_once(
    source_path, source,
    "    return summarizeWithLlm(this.ctx, config, input, agent, signal)",
    "    return summarizeWithLlm(this.ctx, config, input, agent, signal, summaryTarget)",
    "forward explicit target into summarizer",
)
source_path.write_text(source, encoding="utf-8")

summarizer_path = root / "packages/compaction/compaction-basic/src/summarizer.ts"
summarizer = summarizer_path.read_text(encoding="utf-8")
summarizer = replace_once(
    summarizer_path, summarizer,
    "  signal?: AbortSignal,\n): Promise<SummaryResult> {",
    "  signal?: AbortSignal,\n  targetOverride?: Pick<GenerateOptions, 'provider' | 'model'>,\n): Promise<SummaryResult> {",
    "accept explicit summary target in LLM summarizer",
)
summarizer = replace_once(
    summarizer_path, summarizer,
    "  const target = configured ?? latest ?? agentTarget",
    "  const target = configured ?? targetOverride ?? latest ?? agentTarget",
    "prefer destination target over previous conversation route",
)
summarizer_path.write_text(summarizer, encoding="utf-8")

tests = test_path.read_text(encoding="utf-8")
old_context_adapter = """class ContextAdapter extends LlmAdapter {
  constructor(private readonly contextWindow: number) {
    super()
  }

  override resolveModel(provider: string, model: string): Promise<LlmResolvedModelInfo> {
    return Promise.resolve({
      provider,
      id: model,
      name: model,
      context: { contextWindow: this.contextWindow },
    })
  }

  override async * stream(): AsyncIterable<StreamChunk> {
    yield { type: 'finish', reason: { kind: 'stop' } }
  }
}"""
new_context_adapter = """class ContextAdapter extends LlmAdapter {
  lastOptions: GenerateOptions | undefined

  constructor(
    private readonly contextWindow: number,
    private readonly finish: Extract<StreamChunk, { type: 'finish' }>['reason'] = { kind: 'stop' },
    private readonly text?: string,
  ) {
    super()
  }

  override resolveModel(provider: string, model: string): Promise<LlmResolvedModelInfo> {
    return Promise.resolve({
      provider,
      id: model,
      name: model,
      context: { contextWindow: this.contextWindow },
    })
  }

  override async * stream(options: GenerateOptions): AsyncIterable<StreamChunk> {
    this.lastOptions = options
    if (this.text !== undefined) {
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text: this.text }
      yield { type: 'block-end', index: 0, block: { type: 'text', text: this.text } }
    }
    yield { type: 'finish', reason: this.finish }
  }
}"""
tests = replace_once(test_path, tests, old_context_adapter, new_context_adapter, "record destination adapter stream calls")
old_harness = """    const adapter = new ScriptedAdapter([{ type: 'text', text: 'checkpoint' }], finish)
    ctx.llm.registerAdapter(['small'], new ContextAdapter(1_000))
    ctx.llm.registerAdapter([MODEL], adapter)
    const compact = new BasicCompactionEngine(ctx, {
      headroomTokens: 0, maxTokens: 32, thresholdRatio: 0.5, retainTokens: 100, ...config,
    })
    return { ctx, adapter, compact }"""
new_harness = """    const adapter = new ScriptedAdapter([{ type: 'text', text: 'checkpoint' }])
    const smallAdapter = new ContextAdapter(1_000, finish, 'checkpoint')
    ctx.llm.registerAdapter(['small'], smallAdapter)
    ctx.llm.registerAdapter([MODEL], adapter)
    const compact = new BasicCompactionEngine(ctx, {
      headroomTokens: 0, maxTokens: 32, thresholdRatio: 0.5, retainTokens: 100, ...config,
    })
    return { ctx, adapter, smallAdapter, compact }"""
tests = replace_once(test_path, tests, old_harness, new_harness, "record both previous and destination provider calls")

tests = replace_once(
    test_path, tests,
    "it('checks the newly routed window and summarizes with the previous model before returning it', async () => {\n    const { ctx, adapter } = harness()",
    "it('checks the newly routed window and summarizes with the destination model before returning it', async () => {\n    const { ctx, adapter, smallAdapter } = harness()",
    "rename model-switch regression to destination model",
)
tests = replace_once(
    test_path, tests,
    "    expect(adapter.lastOptions).toMatchObject({ provider: MODEL, model: MODEL, purpose: 'compaction' })",
    "    expect(smallAdapter.lastOptions).toMatchObject({ provider: 'small', model: 'small', purpose: 'compaction' })\n    expect(adapter.lastOptions).toBeUndefined()",
    "assert destination model handles first switch summary",
)
tests = replace_once(
    test_path, tests,
    "    const { ctx, adapter } = harness({\n      modelPolicies: [{ provider: 'small', model: 'small', retainTokens: 0 }],",
    "    const { ctx, adapter, smallAdapter } = harness({\n      modelPolicies: [{ provider: 'small', model: 'small', retainTokens: 0 }],",
    "capture destination adapter in output reservation test",
)
tests = replace_once(
    test_path, tests,
    "    expect(adapter.lastOptions).toBeDefined()\n    expect(ctx.tokenMeter.measure(session).totalTokens).toBeLessThan(300)",
    "    expect(smallAdapter.lastOptions).toBeDefined()\n    expect(adapter.lastOptions).toBeUndefined()\n    expect(ctx.tokenMeter.measure(session).totalTokens).toBeLessThan(300)",
    "assert destination adapter receives output-reservation summary",
)
tests = replace_once(
    test_path, tests,
    "it('repeatedly summarizes on the previous route until destination pressure is below threshold', async () => {\n    const { ctx, adapter } = harness()",
    "it('repeatedly summarizes on the destination route until destination pressure is below threshold', async () => {\n    const { ctx, adapter, smallAdapter } = harness()",
    "rename repeated model-switch summary test",
)
tests = replace_once(
    test_path, tests,
    "    const calls = vi.spyOn(adapter, 'stream').mockImplementationOnce(options => first.stream(options))",
    "    const calls = vi.spyOn(smallAdapter, 'stream').mockImplementationOnce(options => first.stream(options))",
    "spy on destination adapter for repeated summaries",
)
tests = replace_once(
    test_path, tests,
    "    for (const [options] of calls.mock.calls) expect(options).toMatchObject({ provider: MODEL, model: MODEL })",
    "    for (const [options] of calls.mock.calls) expect(options).toMatchObject({ provider: 'small', model: 'small' })\n    expect(adapter.lastOptions).toBeUndefined()",
    "assert repeated summaries stay on destination route",
)
tests = replace_once(
    test_path, tests,
    "      const { ctx, adapter } = harness()",
    "      const { ctx, adapter, smallAdapter } = harness()",
    "capture destination adapter in checkpoint retry test",
)
tests = replace_once(
    test_path, tests,
    "      vi.spyOn(adapter, 'stream')\n        .mockImplementationOnce(options => first.stream(options))",
    "      vi.spyOn(smallAdapter, 'stream')\n        .mockImplementationOnce(options => first.stream(options))",
    "spy on destination adapter for checkpoint retry test",
)
tests = replace_once(
    test_path, tests,
    "    const { ctx, adapter } = harness({ compactionRetries: 2 })\n    const calls = vi.spyOn(adapter, 'stream')",
    "    const { ctx, adapter, smallAdapter } = harness({ compactionRetries: 2 })\n    const calls = vi.spyOn(smallAdapter, 'stream')",
    "spy on destination adapter for retry budget test",
)
tests = replace_once(
    test_path, tests,
    "    const { ctx, adapter } = harness()\n    const selected = { provider: 'small', model: 'small' }",
    "    const { ctx, adapter, smallAdapter } = harness()\n    const selected = { provider: 'small', model: 'small' }",
    "capture destination adapter in no-op switch test",
)
tests = replace_once(
    test_path, tests,
    "    expect(adapter.lastOptions).toBeUndefined()\n    const disabled = harness({ auto: false })\n    await request(disabled.ctx, conversation(4), selected)\n    expect(disabled.adapter.lastOptions).toBeUndefined()",
    "    expect(adapter.lastOptions).toBeUndefined()\n    expect(smallAdapter.lastOptions).toBeUndefined()\n    const disabled = harness({ auto: false })\n    await request(disabled.ctx, conversation(4), selected)\n    expect(disabled.adapter.lastOptions).toBeUndefined()\n    expect(disabled.smallAdapter.lastOptions).toBeUndefined()",
    "assert no-op model switches make no summary calls",
)
tests = replace_once(
    test_path, tests,
    "    const { ctx, adapter } = harness()\n    const session = Session.create(SessionId('indivisible-switch'))",
    "    const { ctx, adapter, smallAdapter } = harness()\n    const session = Session.create(SessionId('indivisible-switch'))",
    "capture destination adapter in indivisible-tail test",
)
tests = replace_once(
    test_path, tests,
    "    expect(adapter.lastOptions).toBeUndefined()\n  })\n\n  it('reports a non-Error capacity failure",
    "    expect(adapter.lastOptions).toBeUndefined()\n    expect(smallAdapter.lastOptions).toBeUndefined()\n  })\n\n  it('reports a non-Error capacity failure",
    "assert no summary call for indivisible tail",
)
tests = replace_once(
    test_path, tests,
    "    const { ctx, adapter } = harness()\n    const controller = new AbortController()",
    "    const { ctx, adapter, smallAdapter } = harness()\n    const controller = new AbortController()",
    "capture destination adapter in cancellation test",
)
tests = replace_once(
    test_path, tests,
    "    expect(adapter.lastOptions).toBeUndefined()\n  })\n\n  it('removes the switch check",
    "    expect(adapter.lastOptions).toBeUndefined()\n    expect(smallAdapter.lastOptions).toBeUndefined()\n  })\n\n  it('removes the switch check",
    "assert no summary call after capacity cancellation",
)
tests = replace_once(
    test_path, tests,
    "  it('retains an explicit summary target when switching models', async () => {",
    """  it('keeps ordinary pressure compaction on the last answered route', async () => {
    const { ctx, adapter, smallAdapter, compact } = harness()
    const session = conversation(4, 'fixture '.repeat(80))
    session.append('request/header', {
      header: { config: { provider: 'small', model: 'small' } },
      reason: 'resume',
    })

    await expect(compactIfNeeded(compact, session)).resolves.not.toBeNull()

    expect(smallAdapter.lastOptions).toMatchObject({ provider: 'small', model: 'small', purpose: 'compaction' })
    expect(adapter.lastOptions).toBeUndefined()
  })

  it('retains an explicit summary target when switching models', async () => {""",
    "add regression for ordinary compaction route",
)
test_path.write_text(tests, encoding="utf-8")
print("COMPACTION_SOURCE_AND_TEST_PATCH_OK")
