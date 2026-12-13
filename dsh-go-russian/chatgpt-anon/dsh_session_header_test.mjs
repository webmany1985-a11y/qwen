import test from 'node:test';
import assert from 'node:assert/strict';
import { CHATGPT_ANON_SESSION_HEADER, contributeChatGptAnonSessionHeader } from './dsh_session_header.mjs';

const request = (baseURL, sessionId) => ({ baseURL, sessionId });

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

test('does not affect remote or unrelated local provider routes', () => {
  for (const baseURL of ['https://api.openai.com/v1', 'http://127.0.0.1:43123/v2', 'http://localhost:43123/v1']) {
    const headers = new Headers();
    contributeChatGptAnonSessionHeader(request(baseURL, 'session-1'), headers, () => headers);
    assert.equal(headers.has(CHATGPT_ANON_SESSION_HEADER), false);
  }
});

test('preserves an explicitly supplied session header and ignores invalid session ids', () => {
  const existing = new Headers({ [CHATGPT_ANON_SESSION_HEADER]: 'explicit' });
  contributeChatGptAnonSessionHeader(request('http://127.0.0.1:43123/v1', 'dsh-session'), existing, () => existing);
  assert.equal(existing.get(CHATGPT_ANON_SESSION_HEADER), 'explicit');
  for (const sessionId of ['', 'x'.repeat(129), 'bad\nvalue']) {
    const headers = new Headers();
    contributeChatGptAnonSessionHeader(request('http://127.0.0.1:43123/v1', sessionId), headers, () => headers);
    assert.equal(headers.has(CHATGPT_ANON_SESSION_HEADER), false);
  }
});
