/**
 * Research-only parser primitives for the reverse-engineered ChatGPT Android
 * anonymous protocol. This module deliberately contains no HTTP transport,
 * app-identity spoofing, Sentinel payload, or attestation implementation.
 */

const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const unsafePathSegments = new Set(['__proto__', 'prototype', 'constructor']);

export class DeltaApplier {
  constructor() {
    this.document = {};
    this.lastPath = '';
  }

  apply(delta) {
    if (!isRecord(delta)) return;
    const op = String(delta.o ?? delta.operation ?? '').toLowerCase();
    const rawPath = delta.p ?? delta.path;
    const value = Object.hasOwn(delta, 'v') ? delta.v : delta.value;

    if (op === 'patch' || (op === '' && Array.isArray(value) && rawPath == null)) {
      const savedPath = this.lastPath;
      try {
        for (const sub of value) if (isRecord(sub)) this.apply(sub);
      } finally {
        this.lastPath = savedPath;
      }
      return;
    }

    const path = rawPath == null ? this.lastPath : String(rawPath);
    if (rawPath != null) this.lastPath = path;
    const segments = path.split('/').filter(Boolean);
    if (segments.some(segment => unsafePathSegments.has(segment))) return;

    const effectiveOp = op || 'append';
    switch (effectiveOp) {
      case 'add':
      case 'replace':
        this.#write(segments, value);
        break;
      case 'append':
        this.#append(segments, value);
        break;
      case 'truncate': {
        if (!Number.isInteger(value) || value < 0) break;
        const current = this.#read(segments);
        if (typeof current === 'string' && value <= current.length) {
          this.#write(segments, current.slice(0, value));
        } else if (Array.isArray(current) && value <= current.length) {
          this.#write(segments, current.slice(0, value));
        }
        break;
      }
      case 'remove':
        this.#remove(segments);
        break;
      default:
        // Forward compatibility: unknown operations are ignored, not fatal.
        break;
    }
  }

  #read(segments) {
    let node = this.document;
    for (const segment of segments) {
      if (Array.isArray(node)) {
        const index = Number(segment);
        if (!Number.isInteger(index) || index < 0 || index >= node.length) return undefined;
        node = node[index];
      } else if (isRecord(node) && Object.hasOwn(node, segment)) {
        node = node[segment];
      } else {
        return undefined;
      }
    }
    return node;
  }

  #parent(segments) {
    let node = this.document;
    for (let i = 0; i < segments.length - 1; i++) {
      const segment = segments[i];
      const nextIsIndex = /^\d+$/.test(segments[i + 1]);
      if (Array.isArray(node)) {
        const index = Number(segment);
        if (!Number.isSafeInteger(index) || index < 0) return undefined;
        while (node.length <= index) node.push(nextIsIndex ? [] : {});
        node = node[index];
      } else if (isRecord(node)) {
        if (node[segment] == null) node[segment] = nextIsIndex ? [] : {};
        node = node[segment];
      } else {
        return undefined;
      }
    }
    return node;
  }

  #write(segments, value) {
    if (segments.length === 0) {
      if (isRecord(value)) {
        for (const key of Object.keys(this.document)) delete this.document[key];
        Object.assign(this.document, value);
      }
      return;
    }
    const parent = this.#parent(segments);
    const key = segments.at(-1);
    if (Array.isArray(parent)) {
      const index = Number(key);
      if (!Number.isSafeInteger(index) || index < 0) return;
      while (parent.length <= index) parent.push(null);
      parent[index] = value;
    } else if (isRecord(parent)) {
      parent[key] = value;
    }
  }

  #append(segments, value) {
    const current = this.#read(segments);
    if (typeof current === 'string' && typeof value === 'string') {
      this.#write(segments, current + value);
    } else if (Array.isArray(current) && Array.isArray(value)) {
      this.#write(segments, [...current, ...value]);
    } else if (Array.isArray(current)) {
      this.#write(segments, [...current, value]);
    } else if (isRecord(current) && isRecord(value)) {
      this.#write(segments, { ...current, ...value });
    } else {
      this.#write(segments, value);
    }
  }

  #remove(segments) {
    if (segments.length === 0) return;
    const parent = this.#parent(segments);
    const key = segments.at(-1);
    if (Array.isArray(parent)) {
      const index = Number(key);
      if (Number.isSafeInteger(index) && index >= 0 && index < parent.length) parent.splice(index, 1);
    } else if (isRecord(parent)) {
      delete parent[key];
    }
  }
}

/** Match the Dart reference's reply selection rule exactly. */
export function extractReplyText(document) {
  const message = document?.message;
  if (!isRecord(message)) return '';
  const author = message.author;
  const role = isRecord(author) ? author.role : null;
  if (typeof role === 'string' && role !== 'assistant') return '';
  const parts = message.content?.parts;
  return Array.isArray(parts) && typeof parts[0] === 'string' ? parts[0] : '';
}

/**
 * Decode a byte/text iterable as SSE frames. Emits each data line separately,
 * matching the Dart reference reader; stops immediately at the [DONE] marker.
 */
export async function* readSse(chunks) {
  const decoder = new TextDecoder('utf-8', { fatal: true });
  let buffer = '';
  let event;
  let ended = false;

  const consumeLine = function* (line) {
    if (line === '') {
      event = undefined;
      return;
    }
    if (line.startsWith('event:')) {
      event = line.slice(6).trim();
      return;
    }
    if (!line.startsWith('data:')) return;
    const data = line.slice(5).trim();
    if (data === '[DONE]') {
      ended = true;
      return;
    }
    yield { event: event ?? null, data };
    event = undefined;
  };

  // Dart's LineSplitter accepts LF, CRLF and bare CR. Hold a CR at the end
  // of a chunk until the next chunk tells us whether it begins CRLF.
  const drainLines = function* (final = false) {
    while (!ended) {
      let boundary = -1;
      for (let i = 0; i < buffer.length; i++) {
        if (buffer[i] === '\n' || buffer[i] === '\r') {
          if (buffer[i] === '\r' && i === buffer.length - 1 && !final) return;
          boundary = i;
          break;
        }
      }
      if (boundary === -1) break;
      const line = buffer.slice(0, boundary);
      const separatorLength = buffer[boundary] === '\r' && buffer[boundary + 1] === '\n' ? 2 : 1;
      buffer = buffer.slice(boundary + separatorLength);
      yield* consumeLine(line);
    }
    if (final && !ended && buffer.length > 0) {
      const line = buffer;
      buffer = '';
      yield* consumeLine(line);
    }
  };

  for await (const chunk of chunks) {
    if (ended) break;
    buffer += typeof chunk === 'string'
      ? chunk
      : decoder.decode(chunk, { stream: true });
    yield* drainLines(false);
  }
  if (!ended) {
    buffer += decoder.decode();
    yield* drainLines(true);
  }
}

/** Parse protocol data frames; malformed or non-object frames fail closed. */
export async function* readJsonFrames(chunks) {
  for await (const frame of readSse(chunks)) {
    let value;
    try {
      value = JSON.parse(frame.data);
    } catch (error) {
      throw new SyntaxError('invalid JSON in ChatGPT anonymous SSE frame: ' + error.message);
    }
    if (!isRecord(value)) throw new TypeError('ChatGPT anonymous SSE frame must contain a JSON object');
    yield { event: frame.event, value };
  }
}
