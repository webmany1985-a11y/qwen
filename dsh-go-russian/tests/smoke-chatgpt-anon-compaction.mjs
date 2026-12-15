import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const prefix = path.resolve(process.argv[2] ?? '');
if (!process.argv[2]) throw new Error('usage: node smoke-chatgpt-anon-compaction.mjs <dsh-prefix>');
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
  constructor(contextWindow, defaultMaxTokens) {
    super();
    this.contextWindow = contextWindow;
    this.defaultMaxTokens = defaultMaxTokens;
    this.calls = [];
  }
  async resolveModel(provider, model) {
    return {
      provider,
      id: model,
      name: model,
      context: { contextWindow: this.contextWindow },
      defaultMaxTokens: this.defaultMaxTokens,
    };
  }
  async *stream(options) {
    this.calls.push(options);
    yield { type: 'block-start', index: 0, blockType: 'text' };
    yield { type: 'text-delta', index: 0, text: 'compaction checkpoint' };
    yield { type: 'finish', reason: { kind: 'stop' } };
  }
}

function makeSession(provider, model) {
  const session = Session.create(SessionId('chatgpt-anon-compaction-budget'));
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

function makeLargeSession(provider, model) {
  const session = Session.create(SessionId('chatgpt-anon-large-compaction'));
  const text = 'word '.repeat(5000);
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
        content: [{ type: 'text', text: 'previous answer ' + turn }],
        source: { kind: 'model', provider, model },
      }),
    }, { surfaceOp: 'append' });
    session.append('step/end', { turn, step: 1 });
    session.append('turn/end', { turn, reason: { kind: 'completed' } });
  }
  session.append('turn/start', { turn: 5 });
  return session;
}

function makeHarness({
  destinationProvider = 'custom-chatgpt-anonymous-dsh',
  destinationMaxTokens = 8192,
  config = {},
} = {}) {
  const ctx = new Context();
  void new LlmRuntime(ctx);
  new SessionProjectionRegistry(ctx);
  void new TokenMeter(ctx);

  const anonymousAdapter = new ScriptedAdapter(
    34834,
    destinationProvider === 'custom-chatgpt-anonymous-dsh' ? destinationMaxTokens : 8192,
  );
  ctx.llm.registerAdapter(['custom-chatgpt-anonymous-dsh'], anonymousAdapter);

  let destinationAdapter = anonymousAdapter;
  if (destinationProvider !== 'custom-chatgpt-anonymous-dsh') {
    destinationAdapter = new ScriptedAdapter(34834, destinationMaxTokens);
    ctx.llm.registerAdapter([destinationProvider], destinationAdapter);
  }
  new BasicCompactionEngine(ctx, config);
  return { ctx, anonymousAdapter, destinationAdapter };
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

async function attemptSwitch(harness, model) {
  const previousModel = model === 'gpt-6' ? 'auto' : 'gpt-6';
  const session = makeSession('custom-chatgpt-anonymous-dsh', previousModel);
  const owner = {
    session,
    options: { provider: 'custom-chatgpt-anonymous-dsh', model: previousModel },
  };
  const selection = { provider: 'custom-chatgpt-anonymous-dsh', model };
  await preStep(harness.ctx, owner, selection);
  const resolved = await request(harness.ctx, owner, selection);
  assert.deepEqual(resolved, selection);
  assert.equal(session.requestHeader().config.provider, 'custom-chatgpt-anonymous-dsh');
  assert.equal(session.requestHeader().config.model, previousModel);
  assert.equal(harness.destinationAdapter.calls.length, 0, 'short history should not call the summarizer');
}

for (const model of ['gpt-6', 'auto']) {
  const harness = makeHarness();
  try {
    await attemptSwitch(harness, model);
    console.log(`ANON_COMPACTION_SWITCH_OK:${model}`);
  } finally {
    await harness.ctx.fiber.dispose();
  }
}

// The route-scoped headroom cannot mask an omitted provider-model maxTokens cap.
{
  const harness = makeHarness({ destinationMaxTokens: 65536 });
  try {
    const session = makeSession('custom-chatgpt-anonymous-dsh', 'gpt-6');
    const owner = {
      session,
      options: { provider: 'custom-chatgpt-anonymous-dsh', model: 'gpt-6' },
    };
    const selection = { provider: 'custom-chatgpt-anonymous-dsh', model: 'auto' };
    await preStep(harness.ctx, owner, selection);
    await assert.rejects(
      request(harness.ctx, owner, selection),
      (error) => {
        assert.ok(error instanceof LlmError);
        assert.equal(error.code, 'MODEL_SWITCH_COMPACTION_FAILED');
        assert.match(error.message, /reserves 65536 completion tokens/);
        return true;
      },
    );
    console.log('ANON_COMPLETION_RESERVATION_CAP_REQUIRED_OK');
  } finally {
    await harness.ctx.fiber.dispose();
  }
}

// The route-specific policy must not lower the budget for unrelated providers.
{
  const harness = makeHarness({ destinationProvider: 'unrelated-provider' });
  try {
    const session = makeSession('custom-chatgpt-anonymous-dsh', 'gpt-6');
    const owner = {
      session,
      options: { provider: 'custom-chatgpt-anonymous-dsh', model: 'gpt-6' },
    };
    const selection = { provider: 'unrelated-provider', model: 'gpt-6' };
    await preStep(harness.ctx, owner, selection);
    await assert.rejects(
      request(harness.ctx, owner, selection),
      (error) => {
        assert.ok(error instanceof LlmError);
        assert.equal(error.code, 'MODEL_SWITCH_COMPACTION_FAILED');
        assert.match(error.message, /65536 headroom tokens/);
        return true;
      },
    );
    console.log('UNRELATED_PROVIDER_BUDGET_UNCHANGED_OK');
  } finally {
    await harness.ctx.fiber.dispose();
  }
}

// The DSH summarizer requests a 4096-token target for either Anonymous model. The bridge does not forward max_tokens upstream; the post-compaction token-meter convergence check is the authoritative acceptance gate.
for (const previousModel of ['gpt-6', 'auto']) {
  const harness = makeHarness();
  try {
    const session = makeLargeSession('custom-chatgpt-anonymous-dsh', previousModel);
    const owner = {
      session,
      options: { provider: 'custom-chatgpt-anonymous-dsh', model: previousModel },
    };
    await preStep(harness.ctx, owner, {
      provider: 'custom-chatgpt-anonymous-dsh',
      model: previousModel,
    });
    const targetModel = previousModel === 'gpt-6' ? 'auto' : 'gpt-6';
    const selection = { provider: 'custom-chatgpt-anonymous-dsh', model: targetModel };
    const resolved = await request(harness.ctx, owner, selection);
    assert.deepEqual(resolved, selection);
    assert.ok(harness.destinationAdapter.calls.length > 0, 'large history should invoke the summarizer');
    assert.ok(harness.destinationAdapter.calls.every((call) => call.maxTokens === 4096));
    assert.ok(session.snapshotEvents().some((event) => event.type === 'compaction/summary'));
  } finally {
    await harness.ctx.fiber.dispose();
  }
}
console.log('ANON_SUMMARY_REQUEST_USES_4096_TOKEN_TARGET_OK');

// A user-supplied exact model policy remains authoritative over the scoped fallback.
{
  const harness = makeHarness({
    config: {
      modelPolicies: [{
        provider: 'custom-chatgpt-anonymous-dsh',
        model: 'gpt-6',
        headroomTokens: 2048,
        maxTokens: 1024,
      }],
    },
  });
  try {
    const session = makeLargeSession('custom-chatgpt-anonymous-dsh', 'gpt-6');
    const owner = { session, options: { provider: 'custom-chatgpt-anonymous-dsh', model: 'gpt-6' } };
    await preStep(harness.ctx, owner, { provider: 'custom-chatgpt-anonymous-dsh', model: 'gpt-6' });
    const selection = { provider: 'custom-chatgpt-anonymous-dsh', model: 'auto' };
    const resolved = await request(harness.ctx, owner, selection);
    assert.deepEqual(resolved, selection);
    assert.ok(harness.destinationAdapter.calls.length > 0, 'explicit policy should invoke the summarizer');
    assert.ok(harness.destinationAdapter.calls.every((call) => call.maxTokens === 1024));
    console.log('EXPLICIT_ANON_MODEL_POLICY_REMAINS_AUTHORITATIVE_OK');
  } finally {
    await harness.ctx.fiber.dispose();
  }
}

console.log('CHATGPT_ANON_COMPACTION_BUDGET_REGRESSION_OK');
