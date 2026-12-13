import { randomUUID } from 'node:crypto';
import { DeltaApplier, extractReplyText, readJsonFrames } from './protocol.mjs';
import { buildConversationBody } from './request.mjs';
import { parseLimits, parseModels } from './api.mjs';

const PUA_STRUCTURED = /\uE200([^\uE202]*)\uE202([\s\S]*?)\uE201/g;
const PUA_STRAY = /[\uE000-\uF8FF]/g;
const stripPua = value => value.replace(PUA_STRUCTURED, '').replace(PUA_STRAY, '');

export class SessionBusyError extends Error {
  constructor() { super('a turn is already active in this ChatGPT anonymous session'); this.name = 'SessionBusyError'; }
}

/** One anonymous conversation. Transport is injected so unit tests never call OpenAI. */
export class ChatGptAnonSession {
  constructor({ transport, deviceId = randomUUID(), systemPrompt = '', idFactory = randomUUID, store } = {}) {
    if (!transport || typeof transport.stream !== 'function') throw new TypeError('transport.stream is required');
    if (typeof deviceId !== 'string' || deviceId.length < 16 || deviceId.length > 128) throw new TypeError('invalid DSH deviceId');
    this.transport = transport;
    this.deviceId = deviceId;
    this.systemPrompt = systemPrompt;
    this.idFactory = idFactory;
    this.store = store;
    this.conversationId = null;
    this.parentMessageId = null;
    this.title = null;
    this.firstTurn = true;
    this.jsonModeUsed = false;
    this.history = [];
    this.busy = false;
  }

  async listModels({ signal } = {}) {
    if (typeof this.transport.get !== 'function') throw new TypeError('transport.get is required for model discovery');
    return parseModels(await this.transport.get('/models', { deviceId: this.deviceId, signal }));
  }

  async limits({ signal } = {}) {
    if (typeof this.transport.post !== 'function') throw new TypeError('transport.post is required for quota discovery');
    return parseLimits(await this.transport.post('/conversation/init', { conversation_mode_kind: 'primary_assistant' }, {
      deviceId: this.deviceId, signal,
    }));
  }

  async *send(message, { model = 'auto', options = {}, fileTexts = [], signal } = {}) {
    if (this.busy) throw new SessionBusyError();
    this.busy = true;
    const before = {
      conversationId: this.conversationId, parentMessageId: this.parentMessageId, title: this.title,
      firstTurn: this.firstTurn, jsonModeUsed: this.jsonModeUsed, historyLength: this.history.length,
    };
    const prompt = this.conversationId == null && this.history.length > 0
      ? '[Prior conversation — use this as context:\n' +
        this.history.map(turn => (turn.role === 'user' ? 'User' : 'Assistant') + ': ' + turn.text).join('\n') +
        '\n]\n\n' + message
      : message;
    let staged = false;
    try {
      const body = buildConversationBody({
        message: prompt, model, options, conversationId: this.conversationId, parentMessageId: this.parentMessageId,
        fileTexts, systemPrompt: this.firstTurn ? this.systemPrompt : undefined,
        retractJsonMode: this.jsonModeUsed && options.jsonMode !== true, idFactory: this.idFactory,
      });
      const chunks = await this.transport.stream('/conversation', body, { deviceId: this.deviceId, signal });
      this.firstTurn = false;
      if (options.jsonMode === true) this.jsonModeUsed = true;
      const userTurn = { role: 'user', text: message };
      const assistantTurn = { role: 'assistant', text: '', streaming: true };
      this.history.push(userTurn, assistantTurn);
      staged = true;

      const applier = new DeltaApplier();
      let emittedText = '', actualModel = null, finishReason = null;
      for await (const frame of readJsonFrames(chunks)) {
        const value = frame.value;
        if (typeof value.type === 'string') {
          if (value.type === 'resume_conversation_token' && typeof value.conversation_id === 'string') {
            this.conversationId = value.conversation_id;
          } else if (value.type === 'title_generation' && typeof value.title === 'string') {
            this.title = value.title;
            yield { type: 'title', title: value.title };
          } else if (value.type === 'conversation_detail_metadata') {
            yield { type: 'limits', snapshot: value };
          }
          continue;
        }
        applier.apply(value);
        const messageNode = applier.document?.message;
        const author = messageNode?.author;
        const role = author && typeof author === 'object' ? author.role : null;
        if (role === 'assistant' && typeof messageNode?.id === 'string') {
          this.parentMessageId = messageNode.id;
        }
        if (role === 'assistant' && messageNode?.metadata && typeof messageNode.metadata === 'object') {
          const slug = messageNode.metadata.model_slug ?? messageNode.metadata.resolved_model_slug;
          if (typeof slug === 'string' && slug.length > 0) actualModel = slug;
          const finish = messageNode.metadata.finish_details?.type;
          if (typeof finish === 'string') finishReason = finish;
        }
        const clean = stripPua(extractReplyText(applier.document));
        if (clean !== emittedText) {
          const reset = !clean.startsWith(emittedText);
          const text = reset ? clean : clean.slice(emittedText.length);
          emittedText = clean;
          assistantTurn.text = clean;
          if (text.length > 0 || reset) yield { type: 'text', text, isReset: reset };
        }
      }
      assistantTurn.streaming = false;
      yield { type: 'reply_completed' };
      yield { type: 'turn_completed', actualModel, finishReason, conversationId: this.conversationId };
      if (this.conversationId && this.store?.write) {
        await this.store.write('conversation_id:' + this.deviceId, this.conversationId);
      }
    } catch (error) {
      if (staged) this.history.length = before.historyLength;
      this.conversationId = before.conversationId;
      this.parentMessageId = before.parentMessageId;
      this.title = before.title;
      this.firstTurn = before.firstTurn;
      this.jsonModeUsed = before.jsonModeUsed;
      throw error;
    } finally {
      this.busy = false;
    }
  }
}
