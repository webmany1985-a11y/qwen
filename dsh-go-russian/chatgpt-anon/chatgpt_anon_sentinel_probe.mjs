#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android; Anonymous HTTP diagnostic)';
const deviceId = randomUUID();

function headerValue(response, name) {
  return response.headers.get(name) ?? 'none';
}

async function main() {
  // Read only the public landing page to obtain its current build identifier.
  // No browser cookies, browser fingerprint, account session, or proxy are used.
  const landing = await fetch(base + '/', {
    method: 'GET',
    headers: {
      accept: 'text/html',
      'user-agent': userAgent,
    },
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const html = await landing.text();
  const buildId = html.match(/data-build=["']([^"']+)["']/i)?.[1] ?? null;
  console.log(`stage=landing status=${landing.status} cf_mitigated=${headerValue(landing, 'cf-mitigated')} build_id_present=${Boolean(buildId)}`);

  if (!landing.ok || !buildId) {
    console.log('stage=sentinel skipped=landing_not_usable');
    return;
  }

  // One requirements-only POST. It deliberately sends no browser proof,
  // cookies, Sentinel token, Turnstile value, or fabricated client context.
  const response = await fetch(base + '/backend-anon/sentinel/chat-requirements', {
    method: 'POST',
    headers: {
      accept: 'application/json',
      'content-type': 'application/json',
      'user-agent': userAgent,
      'oai-device-id': deviceId,
      'oai-client-version': buildId,
    },
    body: JSON.stringify({ p: null }),
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const body = await response.text();
  let parsed = null;
  try { parsed = JSON.parse(body); } catch {}
  const pow = parsed?.proofofwork ?? parsed?.proof_of_work ?? null;
  const turnstile = parsed?.turnstile ?? null;
  console.log(JSON.stringify({
    stage: 'sentinel_requirements',
    status: response.status,
    cf_mitigated: headerValue(response, 'cf-mitigated'),
    content_type: headerValue(response, 'content-type'),
    token_present: typeof parsed?.token === 'string' && parsed.token.length > 0,
    proof_of_work_present: Boolean(pow),
    proof_of_work_required: pow?.required === true,
    turnstile_present: Boolean(turnstile),
    turnstile_required: turnstile?.required === true,
    turnstile_dx_present: typeof turnstile?.dx === 'string' && turnstile.dx.length > 0,
    so_present: Boolean(parsed?.so),
    so_required: parsed?.so?.required === true,
    so_collector_dx_present: typeof parsed?.so?.collector_dx === 'string' && parsed.so.collector_dx.length > 0,
    so_snapshot_dx_present: typeof parsed?.so?.snapshot_dx === 'string' && parsed.so.snapshot_dx.length > 0,
    persona: typeof parsed?.persona === 'string' ? parsed.persona : null,
    force_login: parsed?.force_login === true,
    response_keys: parsed && typeof parsed === 'object' ? Object.keys(parsed).sort() : [],
    body_length: body.length,
    error_code: typeof parsed?.error?.code === 'string' ? parsed.error.code : null,
  }));
  // Test only the direct conduit handshake. This does not submit a message,
  // invoke generation, or send challenge material.
  if (response.ok && typeof parsed?.token === 'string' && parsed.token.length > 0) {
    const conduit = await fetch(base + '/backend-anon/f/conversation/prepare', {
      method: 'POST',
      headers: {
        accept: 'application/json',
        'content-type': 'application/json',
        'user-agent': userAgent,
        'oai-device-id': deviceId,
        'oai-client-version': buildId,
      },
      body: JSON.stringify({
        action: 'next',
        parent_message_id: 'client-created-root',
        model: 'auto',
        timezone_offset_min: 0,
        history_and_training_disabled: true,
        conversation_mode: { kind: 'primary_assistant' },
        system_hints: [],
        supports_buffering: true,
        supported_encodings: ['v1'],
      }),
      redirect: 'manual',
      signal: AbortSignal.timeout(15000),
    });
    const conduitBody = await conduit.text();
    let conduitParsed = null;
    try { conduitParsed = JSON.parse(conduitBody); } catch {}
    console.log(JSON.stringify({
      stage: 'conversation_prepare',
      status: conduit.status,
      cf_mitigated: headerValue(conduit, 'cf-mitigated'),
      content_type: headerValue(conduit, 'content-type'),
      conduit_token_present: typeof conduitParsed?.conduit_token === 'string' && conduitParsed.conduit_token.length > 0,
      response_keys: conduitParsed && typeof conduitParsed === 'object' ? Object.keys(conduitParsed).sort() : [],
      error_code: typeof conduitParsed?.error?.code === 'string' ? conduitParsed.error.code : null,
      body_length: conduitBody.length,
    }));
  } else {
    console.log('stage=conversation_prepare skipped=requirements_not_usable');
  }

  // This is a diagnostic, not an availability assertion. A server-side
  // rejection is recorded and does not trigger retries or further requests.
}

main().catch((error) => {
  console.error('stage=probe error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
