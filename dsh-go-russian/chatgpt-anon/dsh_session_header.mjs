export const CHATGPT_ANON_SESSION_HEADER = 'x-deepseek-harness-session-id';
export const CHATGPT_ANON_REQUEST_PURPOSE_HEADER = 'x-dsh-request-purpose';
export const CHATGPT_ANON_PROVIDER_ID = 'custom-chatgpt-anonymous-dsh';

export function contributeChatGptAnonSessionHeader(request, headers, next) {
  // This hook sees every pi-ai provider. Never leak DSH session metadata to
  // another local OpenAI-compatible provider that happens to use loopback.
  if (request?.provider !== CHATGPT_ANON_PROVIDER_ID) return next();
  if (request?.purpose !== undefined && request.purpose !== 'compaction') return next();

  let endpoint;
  try {
    endpoint = new URL(request?.baseURL);
  } catch {
    return next();
  }
  const isAnonymousLoopback = endpoint.protocol === 'http:' &&
    endpoint.hostname === '127.0.0.1' &&
    endpoint.pathname.replace(/\/+$/, '') === '/v1';
  if (!isAnonymousLoopback) return next();

  const sessionId = request?.sessionId;
  if (typeof sessionId === 'string' && sessionId.length > 0 && sessionId.length <= 128 &&
      !/[\r\n\0]/.test(sessionId) && !headers.has(CHATGPT_ANON_SESSION_HEADER)) {
    headers.set(CHATGPT_ANON_SESSION_HEADER, sessionId);
  }
  if (request?.purpose === 'compaction') {
    headers.set(CHATGPT_ANON_REQUEST_PURPOSE_HEADER, 'compaction');
  } else {
    headers.delete(CHATGPT_ANON_REQUEST_PURPOSE_HEADER);
  }
  return next();
}
