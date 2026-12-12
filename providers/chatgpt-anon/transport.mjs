import { randomUUID } from 'node:crypto';

export class ChatGptAnonHttpError extends Error {
  constructor(status, detail = '') {
    const code = status === 401 ? 'unauthorized' : status === 403 ? 'forbidden_or_ineligible'
      : status === 429 ? 'rate_limited' : status === 422 ? 'invalid_request'
      : status >= 500 ? 'server_error' : 'http_error';
    super('ChatGPT anonymous HTTP ' + status + (detail ? ': ' + detail.slice(0, 300) : ''));
    this.name = 'ChatGptAnonHttpError';
    this.status = status;
    this.code = code;
  }
}

/**
 * Minimal honest transport: a DSH-generated device id only. It never claims
 * the official Android package/device and never fabricates Sentinel or
 * Play Integrity data. A server rejection remains a visible blocker.
 */
export class FetchTransport {
  constructor({ baseUrl = 'https://android.chat.openai.com/backend-anon', fetchImpl = globalThis.fetch,
    connectTimeoutMs = 10000, idleTimeoutMs = 60000 } = {}) {
    const url = new URL(baseUrl);
    if (url.protocol !== 'https:' || url.hostname !== 'android.chat.openai.com') {
      throw new TypeError('baseUrl must use HTTPS on android.chat.openai.com');
    }
    if (typeof fetchImpl !== 'function') throw new TypeError('fetch implementation is required');
    this.baseUrl = url.href.replace(/\/$/, '');
    this.fetchImpl = fetchImpl;
    this.connectTimeoutMs = connectTimeoutMs;
    this.idleTimeoutMs = idleTimeoutMs;
  }

  async get(path, { deviceId = randomUUID(), signal } = {}) {
    const response = await this.#request(path, { method: 'GET', deviceId, signal });
    return this.#readText(response);
  }

  async post(path, body, { deviceId = randomUUID(), signal } = {}) {
    const response = await this.#request(path, {
      method: 'POST', deviceId, signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    });
    return this.#readText(response);
  }

  async stream(path, body, { deviceId, signal } = {}) {
    if (typeof deviceId !== 'string' || deviceId.length < 16 || deviceId.length > 128) {
      throw new TypeError('a DSH-generated deviceId is required');
    }
    const controller = new AbortController();
    const forwardAbort = () => controller.abort(signal?.reason);
    if (signal?.aborted) forwardAbort();
    else signal?.addEventListener('abort', forwardAbort, { once: true });
    let response;
    try {
      response = await this.#request(path, {
        method: 'POST', deviceId, signal: controller.signal, controller,
        headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream, application/json', 'Cache-Control': 'no-cache' },
        body: JSON.stringify(body),
      });
    } catch (error) {
      signal?.removeEventListener('abort', forwardAbort);
      throw error;
    }
    if (!response.body) {
      signal?.removeEventListener('abort', forwardAbort);
      throw new Error('ChatGPT anonymous response has no body');
    }
    return this.#readChunks(response.body, controller, signal, forwardAbort);
  }

  async #request(path, { method, deviceId, signal, controller, headers = {}, body } = {}) {
    if (typeof path !== 'string' || !path.startsWith('/') || path.startsWith('//')) {
      throw new TypeError('path must be an absolute path within the configured endpoint');
    }
    const base = new URL(this.baseUrl);
    const url = new URL(path.slice(1), this.baseUrl + '/');
    if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname + '/')) {
      throw new TypeError('request path escaped the configured endpoint');
    }
    const ownController = controller ?? new AbortController();
    const forwardAbort = () => ownController.abort(signal?.reason);
    if (!controller) {
      if (signal?.aborted) forwardAbort();
      else signal?.addEventListener('abort', forwardAbort, { once: true });
    }
    const timeout = setTimeout(() => ownController.abort(new Error('connect_timeout')), this.connectTimeoutMs);
    try {
      const response = await this.fetchImpl(url, {
        method,
        headers: { Accept: 'application/json', 'OAI-Device-Id': deviceId, ...headers },
        ...(body === undefined ? {} : { body }),
        signal: ownController.signal,
      });
      clearTimeout(timeout);
      if (!response.ok) {
        let detail = '';
        try { detail = (await this.#readText(response, 300)).slice(0, 300); } catch { /* HTTP status remains authoritative */ }
        throw new ChatGptAnonHttpError(response.status, detail);
      }
      return response;
    } catch (error) {
      clearTimeout(timeout);
      if (ownController.signal.aborted && ownController.signal.reason?.message === 'connect_timeout') {
        throw new Error('ChatGPT anonymous connection timed out after ' + this.connectTimeoutMs + 'ms');
      }
      throw error;
    } finally {
      if (!controller) signal?.removeEventListener('abort', forwardAbort);
    }
  }

  async #readText(response, maxBytes = 2 * 1024 * 1024) {
    if (!response.body) return '';
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let size = 0, output = '';
    try {
      while (true) {
        let timer;
        let result;
        try {
          result = await Promise.race([
            reader.read(),
            new Promise((_, reject) => {
              timer = setTimeout(() => reject(new Error('ChatGPT anonymous response body idle timeout')), this.idleTimeoutMs);
            }),
          ]);
        } finally { clearTimeout(timer); }
        if (result.done) break;
        size += result.value.byteLength;
        if (size > maxBytes) throw new Error('ChatGPT anonymous response exceeded the size limit');
        output += decoder.decode(result.value, { stream: true });
      }
      output += decoder.decode();
      return output;
    } finally {
      try { reader.releaseLock(); } catch { /* already released */ }
    }
  }

  async *#readChunks(body, controller, signal, forwardAbort) {
    const reader = body.getReader();
    try {
      while (true) {
        let timer, result;
        try {
          result = await Promise.race([
            reader.read(),
            new Promise((_, reject) => {
              timer = setTimeout(() => reject(new Error('ChatGPT anonymous stream idle for ' + this.idleTimeoutMs + 'ms')), this.idleTimeoutMs);
            }),
          ]);
        } finally { clearTimeout(timer); }
        if (result.done) break;
        yield result.value;
      }
    } catch (error) {
      controller.abort(error);
      try { await reader.cancel(error); } catch { /* preserve original failure */ }
      throw error;
    } finally {
      try { reader.releaseLock(); } catch { /* already released */ }
      signal?.removeEventListener('abort', forwardAbort);
    }
  }
}
