import test from 'node:test';
import assert from 'node:assert/strict';
import {
  CHATGPT_ANON_PROVIDER_ID,
  CHATGPT_ANON_REQUEST_PURPOSE_HEADER,
  CHATGPT_ANON_SESSION_HEADER,
  contributeChatGptAnonSessionHeader,
} from './dsh_session_header.mjs';

const request = (baseURL, sessionId, purpose, provider = CHATGPT_ANON_PROVIDER_ID) => ({
  provider, model: 'auto', baseURL, sessionId, purpose,
});

test('forwards the durable DSH session id only to the local Anonymous OpenAI route', () => {
  const headers = new Headers();
  let continued = false;
  const result = contributeChatGptAnonSessionHeader(
    request('http://127.0.0.1:43123/v1', 'dsh-session-1'),
    headers,
    () => { continued = true; return headers; },
  );
  assert.equal(continued, true);
  assert.equal(result.get(CHATGPT_ANON_SESSION_HEADER), 'dsh-session-1');
});

test('forwards the compaction purpose only to the local Anonymous route', () => {
  const headers = new Headers();
  contributeChatGptAnonSessionHeader(
    request('http://127.0.0.1:43123/v1', 'dsh-session-2', 'compaction'),
    headers,
    () => headers,
  );
  assert.equal(headers.get(CHATGPT_ANON_SESSION_HEADER), 'dsh-session-2');
  assert.equal(headers.get(CHATGPT_ANON_REQUEST_PURPOSE_HEADER), 'compaction');

  const ordinary = new Headers({ [CHATGPT_ANON_REQUEST_PURPOSE_HEADER]: 'stale' });
  contributeChatGptAnonSessionHeader(
    request('http://127.0.0.1:43123/v1', 'dsh-session-2'),
    ordinary,
    () => ordinary,
  );
  assert.equal(ordinary.has(CHATGPT_ANON_REQUEST_PURPOSE_HEADER), false);
});

test('does not forward session or purpose metadata to remote, unrelated or different-provider routes', () => {
  const cases = [
    request('https://api.openai.com/v1', 'session-1', 'compaction'),
    request('http://127.0.0.1:43123/v2', 'session-1', 'compaction'),
    request('http://localhost:43123/v1', 'session-1', 'compaction'),
    request('http://127.0.0.1:43123/v1', 'session-1', 'compaction', 'other-local-provider'),
    request('http://127.0.0.1:43123/v1', 'session-1', 'other-auxiliary-purpose'),
  ];
  for (const candidate of cases) {
    const headers = new Headers();
    contributeChatGptAnonSessionHeader(candidate, headers, () => headers);
    assert.equal(headers.has(CHATGPT_ANON_SESSION_HEADER), false);
    assert.equal(headers.has(CHATGPT_ANON_REQUEST_PURPOSE_HEADER), false);
  }
});

test('preserves an explicitly supplied session header and ignores invalid session ids', () => {
  const existing = new Headers({ [CHATGPT_ANON_SESSION_HEADER]: 'explicit' });
  contributeChatGptAnonSessionHeader(
    request('http://127.0.0.1:43123/v1', 'dsh-session'),
    existing,
    () => existing,
  );
  assert.equal(existing.get(CHATGPT_ANON_SESSION_HEADER), 'explicit');
  for (const sessionId of ['', 'x'.repeat(129), 'bad\\nvalue']) {
    const headers = new Headers();
    contributeChatGptAnonSessionHeader(
      request('http://127.0.0.1:43123/v1', sessionId),
      headers,
      () => headers,
    );
    assert.equal(headers.has(CHATGPT_ANON_SESSION_HEADER), false);
  }
});
