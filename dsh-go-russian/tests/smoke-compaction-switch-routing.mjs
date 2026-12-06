import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const prefix = path.resolve(process.argv[2] ?? '');
if (!process.argv[2]) throw new Error('usage: node smoke-compaction-switch-routing.mjs <dsh-prefix>');
const require = createRequire(path.join(prefix, 'package.json'));
const load = async (name) => import(pathToFileURL(require.resolve(name)).href);

const [{ Context }, llm, sessionModule, { default: SessionProjectionRegistry }, { default: TokenMeter },
  { default: BasicCompactionEngine }, { agentEvents }] = await Promise.all([
  load('@deepseek-ai/cordis'),
  load('@deepseek-ai/dsh-llm'),
  load('@deepseek-ai/dsh-session'),
  load('@deepseek-ai/dsh-session-projection'),
  load('@deepseek-ai/dsh-token-meter'),
  load('@deepseek-ai/dsh-compaction-basic'),
  load('@deepseek-ai/dsh-agent'),
]);

const { default: LlmRuntime, LlmAdapter, LlmError, createUserMessage, createMessage } = llm;
const { Session, SessionId } = sessionModule;
const signal = new AbortController().signal;

class ScriptedAdapter extends LlmAdapter {
  constructor(contextWindow, failure = undefined) {
    super();
    this.contextWindow = contextWindow;
    this.failure = failure;
    this.calls = [];
  }
  async resolveModel(provider, model) {
    return { provider, id: model, name: model, context: { contextWindow: this.contextWindow } };
  }
  async *stream(options) {
    this.calls.push(options);
    if (this.failure) throw this.failure;
    yield { type: 'block-start', index: 0, blockType: 'text' };
    yield { type: 'text-delta', index: 0, text: 'compact checkpoint' };
    yield { type: 'finish', reason: { kind: 'stop' } };
  }
}

function makeSession(provider, model) {
  const session = Session.create(SessionId('gemini-switch-route-regression'));
  const text = 'fixture '.repeat(80);
  for (let turn = 1; turn <= 4; turn++) {
    session.append('turn/start', { turn });
    session.append('user/message', createUserMessage({
      content: [{ type: 'text', text: text + ' user ' + turn }],
      source: { kind: 'user' },
    }), { surfaceOp: 'append' });
    session.append('step/start', { turn, step: 1 });
    if (turn === 1) {
      session.append('request/header', {
        header: { config: { provider, model } },
        reason: 'initial',
      });
    }
    session.append('assistant/message', {
      stream: [],
      turn,
      step: 1,
      message: createMessage({
        role: 'assistant',
        content: [{ type: 'text', text: text + ' assistant ' + turn }],
        source: { kind: 'model', provider, model },
      }),
    }, { surfaceOp: 'append' });
    session.append('step/end', { turn, step: 1 });
    session.append('turn/end', { turn, reason: { kind: 'completed' } });
  }
  session.append('turn/start', { turn: 5 });
  return session;
}

function makeHarness({ destinationFailure, explicitSummary = false } = {}) {
  const ctx = new Context();
  void new LlmRuntime(ctx);
  new SessionProjectionRegistry(ctx);
  void new TokenMeter(ctx);

  const oldAdapter = new ScriptedAdapter(1_000, new LlmError('old provider must not be called', 'RATE_LIMIT'));
  const destinationAdapter = new ScriptedAdapter(1_000, destinationFailure);
  const fixedSummaryAdapter = new ScriptedAdapter(1_000);
  ctx.llm.registerAdapter(['old-unavailable'], oldAdapter);
  ctx.llm.registerAdapter(['antigravity-acp'], destinationAdapter);
  ctx.llm.registerAdapter(['fixed-summary'], fixedSummaryAdapter);

  const config = {
    headroomTokens: 0,
    maxTokens: 32,
    thresholdRatio: 0.5,
    retainTokens: 100,
    ...(explicitSummary ? {
      summarizationProvider: 'fixed-summary',
      summarizationModel: 'fixed-model',
    } : {}),
  };
  new BasicCompactionEngine(ctx, config);
  return { ctx, oldAdapter, destinationAdapter, fixedSummaryAdapter };
}

async function preStep(ctx, owner, selection) {
  return agentEvents(ctx, owner).waterfall(
    'agent/pre-step',
    { messages: [], turn: 5, step: 1, signal, modelSelection: selection },
    () => Promise.resolve({ kind: 'enter', messages: [] }),
  );
}

async function request(ctx, owner, selection) {
  return agentEvents(ctx, owner).waterfall(
    'agent/request',
    { turn: 5, step: 1, signal },
    () => Promise.resolve(selection),
  );
}

const destination = { provider: 'antigravity-acp', model: 'gemini-model' };

// 1. Switching to Gemini must not trigger pressure summarization on the old route.
//    The switch summary must be sent to Gemini, and the old provider must not be touched.
{
  const { ctx, oldAdapter, destinationAdapter } = makeHarness();
  try {
    const session = makeSession('old-unavailable', 'old-model');
    const owner = { session, options: { provider: 'old-unavailable', model: 'old-model' } };
    const previous = session.requestHeader();
    await preStep(ctx, owner, destination);
    const resolved = await request(ctx, owner, destination);
    assert.deepEqual(resolved, destination);
    assert.equal(oldAdapter.calls.length, 0, 'old provider was called during Gemini switch');
    assert.equal(destinationAdapter.calls.length, 1, 'Gemini did not write the switch checkpoint');
    assert.deepEqual(
      { provider: destinationAdapter.calls[0].provider, model: destinationAdapter.calls[0].model, purpose: destinationAdapter.calls[0].purpose },
      { provider: 'antigravity-acp', model: 'gemini-model', purpose: 'compaction' },
    );
    assert.deepEqual(session.requestHeader(), previous, 'switch compaction must not commit the new request header');
    assert.equal(ctx.tokenMeter.measure(session, { config: destination }).totalTokens < 500, true);
    assert.equal(session.snapshotEvents().filter((event) => event.type === 'compaction/summary').length, 1);
    console.log('GEMINI_SWITCH_SUMMARY_USES_DESTINATION_OK');
  } finally {
    await ctx.fiber.dispose();
  }
}

// 2. A failed Gemini auxiliary summary must not block the actual Gemini request.
//    The bounded ACP prompt projection is the fallback; recall-guard errors are excluded.
{
  const failure = new LlmError('simulated Google permission denial', 'PERMISSION_DENIED');
  const { ctx, oldAdapter, destinationAdapter } = makeHarness({ destinationFailure: failure });
  try {
    const session = makeSession('old-unavailable', 'old-model');
    const owner = { session, options: { provider: 'old-unavailable', model: 'old-model' } };
    await preStep(ctx, owner, destination);
    const resolved = await request(ctx, owner, destination);
    assert.deepEqual(resolved, destination, 'summary failure blocked the Gemini request');
    assert.equal(oldAdapter.calls.length, 0, 'old provider was touched in fallback');
    assert.equal(destinationAdapter.calls.length, 1, 'Gemini summary attempt was not made');
    assert.equal(session.snapshotEvents().filter((event) => event.type === 'compaction/summary').length, 0);
    const beforeUserMessages = session.snapshotEvents().filter((event) => event.type === 'user/message').length;
    session.append('user/message', createUserMessage({
      content: [{ type: 'text', text: 'user input survives failed switch summary' }],
      source: { kind: 'user' },
    }), { surfaceOp: 'append' });
    const afterUserMessages = session.snapshotEvents().filter((event) => event.type === 'user/message').length;
    assert.equal(afterUserMessages, beforeUserMessages + 1, 'accepted user input was not retained');
    console.log('GEMINI_SWITCH_SUMMARY_FAILURE_FALLS_BACK_WITHOUT_OLD_PROVIDER_OK');
  } finally {
    await ctx.fiber.dispose();
  }
}

// 3. An explicit global summarization target remains authoritative.
{
  const { ctx, oldAdapter, destinationAdapter, fixedSummaryAdapter } = makeHarness({ explicitSummary: true });
  try {
    const session = makeSession('old-unavailable', 'old-model');
    const owner = { session, options: { provider: 'old-unavailable', model: 'old-model' } };
    await preStep(ctx, owner, destination);
    await request(ctx, owner, destination);
    assert.equal(oldAdapter.calls.length, 0);
    assert.equal(destinationAdapter.calls.length, 0, 'explicit summary target was overridden');
    assert.equal(fixedSummaryAdapter.calls.length, 1);
    assert.equal(fixedSummaryAdapter.calls[0].provider, 'fixed-summary');
    assert.equal(fixedSummaryAdapter.calls[0].model, 'fixed-model');
    console.log('EXPLICIT_SUMMARY_TARGET_REMAINS_AUTHORITATIVE_OK');
  } finally {
    await ctx.fiber.dispose();
  }
}

// 4. Same-provider Gemini pressure compaction still uses the normal current route.
{
  const { ctx, oldAdapter, destinationAdapter } = makeHarness();
  try {
    const session = makeSession('antigravity-acp', 'gemini-model');
    const owner = { session, options: { provider: 'antigravity-acp', model: 'gemini-model' } };
    await preStep(ctx, owner, destination);
    assert.equal(oldAdapter.calls.length, 0);
    assert.equal(destinationAdapter.calls.length, 1);
    assert.equal(destinationAdapter.calls[0].provider, 'antigravity-acp');
    console.log('NORMAL_GEMINI_PRESSURE_COMPACTION_UNCHANGED_OK');
  } finally {
    await ctx.fiber.dispose();
  }
}

console.log('COMPACTION_SWITCH_ROUTING_REGRESSION_OK');
