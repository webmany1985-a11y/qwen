import test from 'node:test';
import assert from 'node:assert/strict';
import { buildConversationBody } from './request.mjs';
import { parseLimits, parseModels } from './api.mjs';
import { FetchTransport, ChatGptAnonHttpError } from './transport.mjs';
import { ChatGptAnonSession, SessionBusyError } from './session.mjs';

const DEVICE = 'dsh-device-00000001';
const ids = (() => { let n = 0; return () => '00000000-0000-4000-8000-' + String(++n).padStart(12, '0'); })();
const sse = (...frames) => new TextEncoder().encode(frames.map(frame => 'data: ' + JSON.stringify(frame) + '\r\n\r\n').join('') + 'data: [DONE]\r\n\r\n');
const delta = (path, value, operation = 'replace') => ({ o: operation, p: path, v: value });

test('request body follows the verified anonymous DTO without app identity fields', () => {
  const body = buildConversationBody({
    message: 'hello', model: 'gpt-test', systemPrompt: 'be concise', fileTexts: ['notes'],
    options: { jsonMode: true, webSearch: false, tools: true, canvas: false, thinkingEffort: 'extended', serviceTier: 'priority' },
    conversationId: 'conversation-1', parentMessageId: 'parent-1', idFactory: ids, timezoneOffsetMin: -180,
  });
  assert.equal(body.action, 'next');
  assert.equal(body.model, 'gpt-test');
  assert.equal(body.conversation_id, 'conversation-1');
  assert.equal(body.parent_message_id, 'parent-1');
  assert.equal(body.messages[0].author.role, 'user');
  assert.match(body.messages[0].content.parts[0], /System instructions: be concise/);
  assert.match(body.messages[0].content.parts[0], /Attached file 1/);
  assert.match(body.messages[0].content.parts[0], /valid JSON only/);
  assert.equal(body.force_use_search, false);
  assert.equal(body.force_use_tools, true);
  assert.equal(body.force_use_canvas, false);
  assert.equal(body.thinking_effort, 'extended');
  assert.equal(body.service_tier, 'priority');
  assert.equal(body.stream, true);
  assert.equal(body.timezone_offset_min, -180);
  assert.equal('Authorization' in body, false);
  assert.equal('X-Sentinel-Payload' in body, false);
});

test('request body retracts JSON mode and rejects unsupported protocol options', () => {
  const body = buildConversationBody({ message: 'normal', retractJsonMode: true, idFactory: ids });
  assert.match(body.messages[0].content.parts[0], /Stop answering in JSON/);
  assert.throws(() => buildConversationBody({ message: 'x', options: { thinkingEffort: 'turbo' } }), /unsupported thinkingEffort/);
  assert.throws(() => buildConversationBody({ message: '' }), /non-empty/);
});

test('model and limits parsers preserve missing values instead of inventing zeros', () => {
  assert.deepEqual(parseModels({ models: [
    { slug: 'm1', title: 'Model One', max_tokens: 123, enabled_tools: ['web'] }, { title: 'invalid' },
  ] }), [{ id: 'm1', title: 'Model One', contextWindow: 123, reasoningType: null, enabledTools: ['web'] }]);
  assert.deepEqual(parseLimits({
    limits_progress: [{ feature_name: 'chat', remaining: 3, reset_after: '2026-12-13T00:00:00Z' }],
    model_limits: [{ model_slug: 'm2' }], blocked_features: [{ name: 'image' }],
  }), { remaining: { chat: 3 }, resetAfter: { chat: '2026-12-13T00:00:00.000Z' }, cappedModels: ['m2'], blockedFeatures: ['image'] });
  assert.deepEqual(parseLimits({}), { remaining: {}, resetAfter: {}, cappedModels: [], blockedFeatures: [] });
  assert.throws(() => parseModels([]), /JSON object/);
});

test('fetch transport sends only DSH-owned identity and protocol headers', async () => {
  let captured;
  const transport = new FetchTransport({ fetchImpl: async (url, init) => {
    captured = { url: String(url), init };
    return new Response('ok', { status: 200 });
  } });
  await transport.post('/conversation', { action: 'next' }, { deviceId: DEVICE });
  assert.equal(captured.url, 'https://android.chat.openai.com/backend-anon/conversation');
  assert.equal(captured.init.headers['OAI-Device-Id'], DEVICE);
  assert.equal(captured.init.headers['Content-Type'], 'application/json');
  for (const header of ['User-Agent', 'OAI-Package-Name', 'OAI-Client-Type', 'X-Sentinel-Payload', 'X-Device-Tier']) {
    assert.equal(header in captured.init.headers, false, header);
  }
});

test('fetch transport refuses endpoint escape and non-HTTPS hosts', async () => {
  assert.throws(() => new FetchTransport({ baseUrl: 'http://android.chat.openai.com/backend-anon' }), /HTTPS/);
  assert.throws(() => new FetchTransport({ baseUrl: 'https://example.com/backend-anon' }), /android.chat.openai.com/);
  const transport = new FetchTransport({ fetchImpl: async () => new Response('ok') });
  await assert.rejects(transport.get('//evil.example/path', { deviceId: DEVICE }), /absolute path/);
});

test('HTTP 403 and 429 remain distinct and are not conflated with quota', async () => {
  for (const [status, code] of [[403, 'forbidden_or_ineligible'], [429, 'rate_limited']]) {
    const transport = new FetchTransport({ fetchImpl: async () => new Response('bounded detail', { status }) });
    await assert.rejects(transport.get('/models', { deviceId: DEVICE }), error => {
      assert.ok(error instanceof ChatGptAnonHttpError);
      assert.equal(error.status, status);
      assert.equal(error.code, code);
      return true;
    });
  }
});

test('stream transport yields bytes', async () => {
  const bytes = new TextEncoder().encode('data: ok\n\n');
  const transport = new FetchTransport({ fetchImpl: async () => new Response(new ReadableStream({
    start(controller) { controller.enqueue(bytes); controller.close(); },
  })) });
  const chunks = [];
  for await (const chunk of await transport.stream('/conversation', {}, { deviceId: DEVICE })) chunks.push(...chunk);
  assert.equal(new TextDecoder().decode(new Uint8Array(chunks)), 'data: ok\n\n');
});

test('stream transport propagates caller cancellation', async () => {
  const transport = new FetchTransport({ fetchImpl: (_url, init) => new Promise((_, reject) => {
    init.signal.addEventListener('abort', () => reject(init.signal.reason), { once: true });
  }) });
  const controller = new AbortController();
  const pending = transport.stream('/conversation', {}, { deviceId: DEVICE, signal: controller.signal });
  controller.abort(new Error('cancelled by caller'));
  await assert.rejects(pending, /cancelled by caller/);
});

test('session sends the system prompt once and carries conversation id to next turn', async () => {
  const calls = [];
  const transport = { async stream(path, body, options) {
    calls.push({ path, body, options });
    const frames = calls.length === 1 ? [
      { type: 'resume_conversation_token', conversation_id: 'conv-1' },
      delta('/message/author', { role: 'user' }),
      delta('/message/content/parts/0', 'echoed prompt'),
      delta('/message', { id: 'assistant-message-1', author: { role: 'assistant' }, metadata: { model_slug: 'gpt-live' }, content: { content_type: 'text', parts: ['Hello'] } }),
      { type: 'title_generation', title: 'A title' },
    ] : [delta('/message', { author: { role: 'assistant' }, content: { parts: ['Again'] } })];
    return (async function* () { yield sse(...frames); })();
  } };
  const session = new ChatGptAnonSession({ transport, deviceId: DEVICE, systemPrompt: 'system rules', idFactory: ids });
  const firstEvents = [];
  for await (const event of session.send('question')) firstEvents.push(event);
  assert.equal(calls[0].path, '/conversation');
  assert.match(calls[0].body.messages[0].content.parts[0], /system rules/);
  assert.deepEqual(firstEvents.filter(e => e.type === 'text').map(e => e.text), ['Hello']);
  assert.equal(firstEvents.some(e => e.type === 'title' && e.title === 'A title'), true);
  assert.equal(session.conversationId, 'conv-1');
  assert.equal(session.history[1].text, 'Hello');
  await Array.fromAsync(session.send('follow up'));
  assert.equal(calls[1].body.conversation_id, 'conv-1');
  assert.equal(calls[1].body.parent_message_id, 'assistant-message-1');
  assert.doesNotMatch(calls[1].body.messages[0].content.parts[0], /system rules/);
  assert.equal(session.history.length, 4);
});

test('JSON frame reader rejects malformed and non-object SSE payloads', async () => {
  const { readJsonFrames } = await import('./protocol.mjs');
  const malformed = new TextEncoder().encode('data: not-json\\n\\ndata: [DONE]\\n\\n');
  await assert.rejects(Array.fromAsync(readJsonFrames([malformed])), /invalid JSON in ChatGPT anonymous SSE frame/);
  const scalar = new TextEncoder().encode('data: 42\\n\\ndata: [DONE]\\n\\n');
  await assert.rejects(Array.fromAsync(readJsonFrames([scalar])), /must contain a JSON object/);
});

test('session supports text reset when a streamed answer is replaced', async () => {
  const transport = { async stream() { return (async function* () {
    yield sse(delta('/message', { author: { role: 'assistant' }, content: { parts: ['old'] } }),
      delta('/message/content/parts/0', 'new', 'replace'));
  })(); } };
  const session = new ChatGptAnonSession({ transport, deviceId: DEVICE, idFactory: ids });
  const events = await Array.fromAsync(session.send('x'));
  assert.deepEqual(events.filter(e => e.type === 'text'), [
    { type: 'text', text: 'old', isReset: false }, { type: 'text', text: 'new', isReset: true },
  ]);
});

test('session leaves first-turn state intact when transport rejects before streaming', async () => {
  const session = new ChatGptAnonSession({ transport: { async stream() { throw new Error('preflight failed'); } },
    deviceId: DEVICE, systemPrompt: 'system', idFactory: ids });
  await assert.rejects(Array.fromAsync(session.send('x')), /preflight failed/);
  assert.equal(session.firstTurn, true);
  assert.equal(session.history.length, 0);
});

test('session rolls back staged history after a mid-stream transport failure', async () => {
  const session = new ChatGptAnonSession({ transport: { async stream() { return (async function* () {
    yield new TextEncoder().encode('data: {"o":"replace","p":"/message/author","v":{"role":"assistant"}}\n\n');
    throw new Error('socket reset');
  })(); } }, deviceId: DEVICE, systemPrompt: 'system', idFactory: ids });
  await assert.rejects(Array.fromAsync(session.send('x')), /socket reset/);
  assert.equal(session.firstTurn, true);
  assert.equal(session.history.length, 0);
});

test('session rejects overlapping turns rather than corrupting conversation state', async () => {
  let release;
  const transport = { async stream() {
    await new Promise(resolve => { release = resolve; });
    return (async function* () { yield sse(delta('/message', { author: { role: 'assistant' }, content: { parts: ['ok'] } })); })();
  } };
  const session = new ChatGptAnonSession({ transport, deviceId: DEVICE, idFactory: ids });
  const pending = Array.fromAsync(session.send('first'));
  await new Promise(resolve => setImmediate(resolve));
  await assert.rejects(Array.fromAsync(session.send('second')), SessionBusyError);
  release();
  await pending;
});

test('session reads model catalogue and its own quota with the same DSH device id', async () => {
  const calls = [];
  const transport = {
    async get(path, options) { calls.push({ method: 'GET', path, options }); return JSON.stringify({ models: [{ slug: 'm1' }] }); },
    async post(path, body, options) { calls.push({ method: 'POST', path, body, options }); return JSON.stringify({ limits_progress: [{ feature_name: 'chat', remaining: 5 }] }); },
    async stream() { throw new Error('not used'); },
  };
  const session = new ChatGptAnonSession({ transport, deviceId: DEVICE });
  assert.equal((await session.listModels())[0].id, 'm1');
  assert.equal((await session.limits()).remaining.chat, 5);
  assert.equal(calls[0].options.deviceId, DEVICE);
  assert.equal(calls[1].body.conversation_mode_kind, 'primary_assistant');
  assert.equal(calls[1].options.deviceId, DEVICE);
});
