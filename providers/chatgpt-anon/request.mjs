import { randomUUID } from 'node:crypto';

const THINKING_EFFORTS = new Set(['standard', 'extended', 'max']);
const SERVICE_TIERS = new Set(['standard', 'priority']);

/** Build the verified subset of the anonymous conversation request DTO. */
export function buildConversationBody({
  message, model = 'auto', options = {}, conversationId, parentMessageId,
  fileTexts = [], systemPrompt, retractJsonMode = false, idFactory = randomUUID,
  timezoneOffsetMin = -new Date().getTimezoneOffset(),
} = {}) {
  if (typeof message !== 'string' || message.trim().length === 0) throw new TypeError('message must be a non-empty string');
  if (typeof model !== 'string' || model.trim().length === 0) throw new TypeError('model must be a non-empty string');
  if (!Array.isArray(fileTexts) || fileTexts.some(value => typeof value !== 'string')) throw new TypeError('fileTexts must be an array of strings');
  for (const key of ['webSearch', 'tools', 'canvas']) {
    if (options[key] != null && typeof options[key] !== 'boolean') throw new TypeError(key + ' must be boolean or null');
  }
  if (options.thinkingEffort != null && !THINKING_EFFORTS.has(options.thinkingEffort)) throw new TypeError('unsupported thinkingEffort: ' + options.thinkingEffort);
  if (options.serviceTier != null && !SERVICE_TIERS.has(options.serviceTier)) throw new TypeError('unsupported serviceTier: ' + options.serviceTier);

  const parts = [
    ...(typeof systemPrompt === 'string' && systemPrompt.length ? ['[System instructions: ' + systemPrompt + ']'] : []),
    ...(options.jsonMode === true ? ['You must respond with valid JSON only. No markdown, no explanations — just the raw JSON object or array.'] : []),
    ...(retractJsonMode ? ['Stop answering in JSON. Reply in ordinary prose from now on, unless I ask for JSON again.'] : []),
    ...fileTexts.map((text, index) => '[Attached file ' + (index + 1) + ']:\n' + text),
    message,
  ];
  const body = {
    action: 'next',
    parent_message_id: parentMessageId ?? idFactory(),
    messages: [{
      id: idFactory(),
      author: { role: 'user' },
      content: { content_type: 'text', parts: [parts.join('\n\n')] },
      status: 'finished_successfully',
      recipient: 'all',
      metadata: { model_slug: model, default_model_slug: model },
    }],
    model,
    history_and_training_disabled: false,
    fork_from_shared_post: false,
    enable_message_followups: true,
    force_use_sse: true,
    force_paragen: false,
    supported_encodings: ['v1'],
    supports_buffering: true,
    timezone_offset_min: timezoneOffsetMin,
    system_hints: [],
    is_onboarding_conversation: false,
    client_prepare_state: 'none',
    stream: true,
  };
  if (options.webSearch != null) body.force_use_search = options.webSearch;
  if (options.tools != null) body.force_use_tools = options.tools;
  if (options.canvas != null) body.force_use_canvas = options.canvas;
  if (options.thinkingEffort != null) body.thinking_effort = options.thinkingEffort;
  if (options.serviceTier != null) body.service_tier = options.serviceTier;
  if (conversationId != null) body.conversation_id = conversationId;
  return body;
}
