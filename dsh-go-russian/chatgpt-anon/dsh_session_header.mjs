export const CHATGPT_ANON_SESSION_HEADER = 'x-deepseek-harness-session-id';

export function contributeChatGptAnonSessionHeader(request, headers, next) {
  const sessionId = request?.sessionId;
  if (typeof sessionId === 'string' && sessionId.length > 0 && sessionId.length <= 128 &&
      !/[\\r\\n\\0]/.test(sessionId) && !headers.has(CHATGPT_ANON_SESSION_HEADER)) {
    let endpoint;
    try {
      endpoint = new URL(request.baseURL);
    } catch {
      return next();
    }
    if (endpoint.protocol === 'http:' && endpoint.hostname === '127.0.0.1' &&
        endpoint.pathname.replace(/\\/+$/, '') === '/v1') {
      headers.set(CHATGPT_ANON_SESSION_HEADER, sessionId);
    }
  }
  return next();
}
