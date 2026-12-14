#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android; Anonymous HTTP diagnostic)';
const deviceId = randomUUID();
const expectedReply = 'forty-two';
// The expected answer deliberately does not appear in the prompt, so an
// echoed user message cannot be mistaken for an assistant reply.
const prompt = 'What is six times seven? Answer in English words only.';

function value(response, name) {
  return response.headers.get(name) ?? 'none';
}

async function jsonOrNull(response) {
  const text = await response.text();
  try { return { text, data: JSON.parse(text) }; }
  catch { return { text, data: null }; }
}

function challengeRequired(item) {
  // Unknown/missing "required" is treated conservatively as required.
  return Boolean(item && item.required !== false);
}

async function main() {
  const landing = await fetch(base + '/', {
    method: 'GET',
    headers: { accept: 'text/html', 'user-agent': userAgent },
    redirect: 'manual',
    signal: AbortSignal.timeout(20000),
  });
  const html = await landing.text();
  const buildId = html.match(/data-build=["']([^"']+)["']/i)?.[1] ?? null;
  console.log(JSON.stringify({
    stage: 'landing',
    status: landing.status,
    cf_mitigated: value(landing, 'cf-mitigated'),
    build_id_present: Boolean(buildId),
  }));
  if (!landing.ok || !buildId) {
    console.log('stage=generation result=skipped reason=landing_unavailable');
    return;
  }

  const headers = {
    accept: 'application/json',
    'content-type': 'application/json',
    'user-agent': userAgent,
    'oai-device-id': deviceId,
    'oai-client-version': buildId,
    'oai-language': 'en-US',
  };
  const requirementsResponse = await fetch(base + '/backend-anon/sentinel/chat-requirements', {
    method: 'POST',
    headers,
    body: JSON.stringify({ p: null }),
    redirect: 'manual',
    signal: AbortSignal.timeout(20000),
  });
  const requirements = await jsonOrNull(requirementsResponse);
  const data = requirements.data;
  const pow = data?.proofofwork ?? data?.proof_of_work ?? null;
  const turnstile = data?.turnstile ?? null;
  const so = data?.so ?? null;
  const arkose = data?.arkose ?? null;
  const blocked = {
    force_login: data?.force_login !== false,
    persona_not_anonymous: data?.persona !== 'chatgpt-noauth',
    proof_of_work: challengeRequired(pow),
    turnstile: challengeRequired(turnstile),
    so: challengeRequired(so),
    arkose: challengeRequired(arkose),
    token_missing: typeof data?.token !== 'string' || data.token.length === 0,
  };
  console.log(JSON.stringify({
    stage: 'requirements',
    status: requirementsResponse.status,
    cf_mitigated: value(requirementsResponse, 'cf-mitigated'),
    token_present: !blocked.token_missing,
    persona: typeof data?.persona === 'string' ? data.persona : null,
    challenge_gate: blocked,
  }));
  if (!requirementsResponse.ok || Object.values(blocked).some(Boolean)) {
    console.log('stage=generation result=skipped reason=server_requirements_not_satisfied_without_challenge');
    return;
  }

  const preparePayload = {
    action: 'next',
    fork_from_shared_post: false,
    parent_message_id: 'client-created-root',
    model: 'auto',
    timezone_offset_min: 0,
    history_and_training_disabled: true,
    conversation_mode: { kind: 'primary_assistant' },
    system_hints: [],
    supports_buffering: true,
    supported_encodings: ['v1'],
  };
  const prepareResponse = await fetch(base + '/backend-anon/f/conversation/prepare', {
    method: 'POST',
    headers,
    body: JSON.stringify(preparePayload),
    redirect: 'manual',
    signal: AbortSignal.timeout(20000),
  });
  const prepared = await jsonOrNull(prepareResponse);
  const conduitToken = prepared.data?.conduit_token;
  console.log(JSON.stringify({
    stage: 'conversation_prepare',
    status: prepareResponse.status,
    conduit_token_present: typeof conduitToken === 'string' && conduitToken.length > 0,
    response_keys: prepared.data && typeof prepared.data === 'object' ? Object.keys(prepared.data).sort() : [],
  }));
  if (!prepareResponse.ok || typeof conduitToken !== 'string' || conduitToken.length === 0) {
    console.log('stage=generation result=skipped reason=conduit_prepare_failed');
    return;
  }

  const messageId = randomUUID();
  const conversationPayload = {
    action: 'next',
    parent_message_id: 'client-created-root',
    messages: [{
      id: messageId,
      author: { role: 'user' },
      content: { content_type: 'text', parts: [prompt] },
      status: 'finished_successfully',
      recipient: 'all',
      metadata: { model_slug: 'auto', default_model_slug: 'auto' },
    }],
    model: 'auto',
    timezone_offset_min: 0,
    history_and_training_disabled: true,
    fork_from_shared_post: false,
    enable_message_followups: true,
    force_use_sse: true,
    force_paragen: false,
    supported_encodings: ['v1'],
    supports_buffering: true,
    system_hints: [],
    is_onboarding_conversation: false,
    client_prepare_state: 'none',
    stream: true,
  };
  const conversationHeaders = {
    ...headers,
    accept: 'text/event-stream',
    'openai-sentinel-chat-requirements-token': data.token,
    'x-conduit-token': conduitToken,
  };
  // Exactly one generation request, and only after the server reported no
  // required PoW, Turnstile, so, Arkose, or login challenge.
  const response = await fetch(base + '/backend-anon/f/conversation', {
    method: 'POST',
    headers: conversationHeaders,
    body: JSON.stringify(conversationPayload),
    redirect: 'manual',
    signal: AbortSignal.timeout(90000),
  });
  const body = await response.text();
  const expectedSeen = body.toLowerCase().includes(expectedReply);
  const doneSeen = /data:\s*\[DONE\]/.test(body);
  console.log(JSON.stringify({
    stage: 'conversation',
    status: response.status,
    content_type: value(response, 'content-type'),
    body_length: body.length,
    expected_reply_marker_seen: expectedSeen,
    sse_done_seen: doneSeen,
    response_keys: (() => {
      try { const parsed = JSON.parse(body); return parsed && typeof parsed === 'object' ? Object.keys(parsed).sort() : []; }
      catch { return []; }
    })(),
  }));
  if (response.status === 200 && expectedSeen && doneSeen) {
    console.log('stage=generation result=success');
  } else {
    console.log('stage=generation result=not_confirmed');
  }
}

main().catch((error) => {
  console.error('stage=generation error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
