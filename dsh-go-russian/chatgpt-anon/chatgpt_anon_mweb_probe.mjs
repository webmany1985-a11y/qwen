#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android; Anonymous HTTP diagnostic)';
const deviceId = randomUUID();
const expectedReply = 'forty-two';
// Keep the expected answer out of the prompt so an echoed user message
// cannot be mistaken for an assistant response.
const prompt = 'What is six times seven? Answer in English words only.';
const timezone = 'Europe/Minsk';
const timezoneOffsetMinutes = '-180';

function safeShape(value) {
  if (!value || typeof value !== 'object') return {};
  const result = {};
  for (const key of ['proofofwork', 'turnstile', 'so', 'arkose']) {
    const item = value[key];
    if (item && typeof item === 'object') {
      result[key] = {
        present: true,
        required: typeof item.required === 'boolean' ? item.required : null,
        keys: Object.keys(item).sort(),
      };
    }
  }
  return result;
}

function safeError(body) {
  const value = body.trim();
  return value.length <= 120 && /^[A-Za-z0-9 _:-]+$/.test(value) ? value : null;
}

async function main() {
  const landing = await fetch(base + '/', {
    method: 'GET',
    headers: { accept: 'text/html', 'user-agent': userAgent },
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const html = await landing.text();
  const buildId = html.match(/data-build=["']([^"']+)["']/i)?.[1] ?? null;
  console.log(JSON.stringify({
    stage: 'landing',
    status: landing.status,
    build_id_present: Boolean(buildId),
  }));
  if (!landing.ok || !buildId) {
    console.log('stage=mweb_generation result=skipped reason=landing_unavailable');
    return;
  }

  const headers = {
    accept: 'application/json',
    'content-type': 'application/json',
    'user-agent': userAgent,
    'oai-device-id': deviceId,
    'oai-client-version': buildId,
    'oai-language': 'ru-RU',
  };

  // Obtain server-issued MWeb prepare token. Do not solve or synthesize
  // proof-of-work, Turnstile, so, Arkose, browser fingerprints, or cookies.
  const prepare = await fetch(base + '/unauth-mweb/sentinel/chat-requirements/prepare', {
    method: 'POST',
    headers,
    body: JSON.stringify({ p: null }),
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const prepareText = await prepare.text();
  let prepareData = null;
  try { prepareData = JSON.parse(prepareText); } catch {}
  console.log(JSON.stringify({
    stage: 'mweb_requirements_prepare',
    status: prepare.status,
    prepare_token_present: typeof prepareData?.prepare_token === 'string' && prepareData.prepare_token.length > 0,
    challenge_shape: safeShape(prepareData),
    response_keys: prepareData && typeof prepareData === 'object' ? Object.keys(prepareData).sort() : [],
  }));
  if (!prepare.ok || typeof prepareData?.prepare_token !== 'string' || !prepareData.prepare_token) {
    console.log('stage=mweb_generation result=skipped reason=requirements_prepare_failed');
    return;
  }

  const finalize = await fetch(base + '/unauth-mweb/sentinel/chat-requirements/finalize', {
    method: 'POST',
    headers,
    body: JSON.stringify({ prepare_token: prepareData.prepare_token }),
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const finalizeText = await finalize.text();
  let finalizeData = null;
  try { finalizeData = JSON.parse(finalizeText); } catch {}
  console.log(JSON.stringify({
    stage: 'mweb_requirements_finalize',
    status: finalize.status,
    requirements_token_present: typeof finalizeData?.token === 'string' && finalizeData.token.length > 0,
    persona: typeof finalizeData?.persona === 'string' ? finalizeData.persona : null,
    force_login: finalizeData?.force_login === true,
    response_keys: finalizeData && typeof finalizeData === 'object' ? Object.keys(finalizeData).sort() : [],
  }));
  if (!finalize.ok || typeof finalizeData?.token !== 'string' || !finalizeData.token) {
    console.log('stage=mweb_generation result=skipped reason=requirements_finalize_failed');
    return;
  }
  const pow = prepareData?.proofofwork ?? prepareData?.proof_of_work ?? null;
  const turnstile = prepareData?.turnstile ?? null;
  const so = prepareData?.so ?? null;
  const arkose = prepareData?.arkose ?? null;
  const challengeGate = {
    force_login: finalizeData.force_login !== false,
    persona_not_anonymous: finalizeData.persona !== 'chatgpt-noauth',
    proof_of_work: Boolean(pow && pow.required !== false),
    turnstile: Boolean(turnstile && turnstile.required !== false),
    so: Boolean(so && so.required !== false),
    arkose: Boolean(arkose && arkose.required !== false),
  };
  if (Object.values(challengeGate).some(Boolean)) {
    console.log(JSON.stringify({ stage: 'mweb_generation', result: 'skipped', reason: 'server_requirements_not_satisfied_without_challenge', challenge_gate: challengeGate }));
    return;
  }

  const sessionId = randomUUID();
  const operationId = randomUUID();
  const conversationState = {
    messages: [],
    parentMessageId: 'client-created-root',
    userMessageCount: 0,
  };
  const conversationPrepareForm = new URLSearchParams({
    conversationRetryOwner: JSON.stringify({ mode: 'anonymous', sessionEpoch: null }),
    conversationState: JSON.stringify(conversationState),
    timezone,
    timezoneOffsetMinutes,
  });
  const conversationPrepare = await fetch(
    base + '/unauth-mweb/conversation/prepare?lightweight_authenticated=0',
    {
      method: 'POST',
      headers: {
        ...headers,
        accept: '*/*',
        'content-type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'oai-session-id': sessionId,
      },
      body: conversationPrepareForm,
      redirect: 'manual',
      signal: AbortSignal.timeout(15000),
    },
  );
  const conversationPrepareText = await conversationPrepare.text();
  let conversationPrepareData = null;
  try { conversationPrepareData = JSON.parse(conversationPrepareText); } catch {}
  console.log(JSON.stringify({
    stage: 'mweb_conversation_prepare',
    status: conversationPrepare.status,
    conduit_token_present: typeof conversationPrepareData?.conduit_token === 'string'
      && conversationPrepareData.conduit_token.length > 0,
    response_keys: conversationPrepareData && typeof conversationPrepareData === 'object'
      ? Object.keys(conversationPrepareData).sort() : [],
    safe_error_text: safeError(conversationPrepareText),
  }));
  if (!conversationPrepare.ok || typeof conversationPrepareData?.conduit_token !== 'string'
      || !conversationPrepareData.conduit_token) {
    console.log('stage=mweb_generation result=skipped reason=conversation_prepare_failed');
    return;
  }

  const updatesForm = new URLSearchParams({
    conversationState: JSON.stringify(conversationState),
    messageMetadata: '{}',
    'oai-session-id': sessionId,
    imageAttachments: '[]',
    pendingImageUploads: '[]',
    prompt,
    chatRequirementsToken: finalizeData.token,
  });
  const updates = await fetch(
    base + '/unauth-mweb/conversation/updates?lightweight_authenticated=0&operationId=' + encodeURIComponent(operationId),
    {
      method: 'POST',
      headers: {
        ...headers,
        accept: 'text/vnd.openai.web-mobile-partial+html',
        'content-type': 'application/x-www-form-urlencoded;charset=UTF-8',
        'oai-session-id': sessionId,
      },
      body: updatesForm,
      redirect: 'manual',
      signal: AbortSignal.timeout(90000),
    },
  );
  const responseBody = await updates.text();
  const assistantBlocks = [...responseBody.matchAll(/<p data-assistant-stream-block="" data-assistant-stream-block-index="(\d+)">(.*?)<\/p>/gs)];
  const conversationIdPresent = /data-conversation-id="[^"]+"/.test(responseBody);
  const messageIdPresent = /data-message-id="[^"]+"/.test(responseBody);
  const expectedSeen = assistantBlocks.some((block) => block[2].toLowerCase().includes(expectedReply));
  console.log(JSON.stringify({
    stage: 'mweb_conversation_updates',
    status: updates.status,
    content_type: updates.headers.get('content-type') ?? 'none',
    body_length: responseBody.length,
    assistant_block_count: assistantBlocks.length,
    conversation_id_present: conversationIdPresent,
    message_id_present: messageIdPresent,
    expected_reply_marker_seen: expectedSeen,
    safe_error_text: safeError(responseBody),
  }));
  if (updates.status === 200 && assistantBlocks.length > 0 && expectedSeen) {
    console.log('stage=mweb_generation result=success');
  } else {
    console.log('stage=mweb_generation result=not_confirmed');
  }
}

main().catch((error) => {
  console.error('stage=mweb_generation error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
