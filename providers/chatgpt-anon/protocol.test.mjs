import test from 'node:test';
import assert from 'node:assert/strict';
import { DeltaApplier, extractReplyText, readJsonFrames, readSse } from './protocol.mjs';

const delta = (applier, p, v, o) => applier.apply({ p, v, ...(o ? { o } : {}) });

test('implicit append extends a string rather than replacing it', () => {
  const a = new DeltaApplier();
  delta(a, '/message/content/parts/0', 'Hello');
  delta(a, '/message/content/parts/0', ' World');
  assert.equal(a.document.message.content.parts[0], 'Hello World');
});

test('append supports arrays and object merge', () => {
  const a = new DeltaApplier();
  delta(a, '/items', [1, 2], 'replace');
  delta(a, '/items', [3]);
  assert.deepEqual(a.document.items, [1, 2, 3]);
  delta(a, '/meta', { a: 1 }, 'replace');
  delta(a, '/meta', { b: 2 });
  assert.deepEqual(a.document.meta, { a: 1, b: 2 });
});

test('replace and truncate edit existing strings and arrays', () => {
  const a = new DeltaApplier();
  delta(a, '/text', 'abcdef', 'replace');
  a.apply({ o: 'truncate', p: '/text', v: 3 });
  assert.equal(a.document.text, 'abc');
  delta(a, '/items', [1, 2, 3], 'replace');
  a.apply({ o: 'truncate', p: '/items', v: 2 });
  assert.deepEqual(a.document.items, [1, 2]);
});

test('remove deletes map members and array entries', () => {
  const a = new DeltaApplier();
  delta(a, '/obj/a', 1, 'replace');
  delta(a, '/arr', ['a', 'b', 'c'], 'replace');
  a.apply({ o: 'remove', p: '/obj/a' });
  a.apply({ o: 'remove', p: '/arr/1' });
  assert.deepEqual(a.document.obj, {});
  assert.deepEqual(a.document.arr, ['a', 'c']);
});

test('patch restores the previous implicit path', () => {
  const a = new DeltaApplier();
  delta(a, '/left', 'A', 'replace');
  a.apply({ o: 'patch', v: [{ p: '/right', v: 'B', o: 'replace' }] });
  a.apply({ v: '!' });
  assert.equal(a.document.left, 'A!');
  assert.equal(a.document.right, 'B');
});

test('root replace replaces the whole document', () => {
  const a = new DeltaApplier();
  delta(a, '/old', true, 'replace');
  a.apply({ o: 'replace', p: '', v: { fresh: true } });
  assert.deepEqual(a.document, { fresh: true });
});

test('unknown operations and unsafe object paths are ignored', () => {
  const a = new DeltaApplier();
  a.apply({ o: 'future-op', p: '/safe', v: 1 });
  a.apply({ o: 'replace', p: '/__proto__/polluted', v: true });
  assert.deepEqual(a.document, {});
  assert.equal({}.polluted, undefined);
});

test('reply extraction accepts assistant or absent author and rejects other roles', () => {
  assert.equal(extractReplyText({ message: { author: { role: 'assistant' }, content: { parts: ['answer'] } } }), 'answer');
  assert.equal(extractReplyText({ message: { content: { parts: ['legacy answer'] } } }), 'legacy answer');
  assert.equal(extractReplyText({ message: { author: { role: 'user' }, content: { parts: ['prompt'] } } }), '');
  assert.equal(extractReplyText({ message: { author: { role: 'tool' }, content: { parts: ['tool'] } } }), '');
});

test('SSE reader handles split UTF-8, CRLF, event labels and [DONE]', async () => {
  const bytes = new TextEncoder().encode('event: delta\r\ndata: {"text":"café"}\r\n\r\ndata: [DONE]\n\ndata: {"ignored":true}\n');
  const chunks = [bytes.slice(0, 39), bytes.slice(39, 43), bytes.slice(43)];
  const frames = [];
  for await (const frame of readSse(chunks)) frames.push(frame);
  assert.deepEqual(frames, [{ event: 'delta', data: '{"text":"café"}' }]);
});

test('SSE reader accepts bare CR and CRLF split across chunks', async () => {
  const chunks = ['event: bare\rdata: one\r\r', 'event: split\r', '\ndata: two\r\n\r\n'];
  const frames = [];
  for await (const frame of readSse(chunks)) frames.push(frame);
  assert.deepEqual(frames, [
    { event: 'bare', data: 'one' },
    { event: 'split', data: 'two' },
  ]);
});

test('JSON frame reader rejects malformed and non-object frames', async () => {
  const malformed = ['data: nope\\n\\ndata: [DONE]\\n\\n'];
  await assert.rejects(Array.fromAsync(readJsonFrames(malformed)), /invalid JSON in ChatGPT anonymous SSE frame/);
  const scalar = ['data: 42\\n\\ndata: [DONE]\\n\\n'];
  await assert.rejects(Array.fromAsync(readJsonFrames(scalar)), /must contain a JSON object/);
});
