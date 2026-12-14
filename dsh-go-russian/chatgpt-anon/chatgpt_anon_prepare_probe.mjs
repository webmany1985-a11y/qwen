#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android; Anonymous HTTP diagnostic)';
const deviceId = randomUUID();

function headerValue(response, name) {
  return response.headers.get(name) ?? 'none';
}

async function main() {
  // Obtain the current public build ID using an ordinary HTTP GET.
  // No cookies, account session, browser fingerprint, or proxy are used.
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
    console.log('stage=conversation_prepare skipped=landing_not_usable');
    return;
  }

  // This is a no-message conduit preparation request only. It deliberately
  // omits Sentinel/PoW/Turnstile values and all browser-specific headers.
  const payload = {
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

  const response = await fetch(base + '/backend-anon/f/conversation/prepare', {
    method: 'POST',
    headers: {
      accept: 'application/json',
      'content-type': 'application/json',
      'user-agent': userAgent,
      'oai-device-id': deviceId,
      'oai-client-version': buildId,
    },
    body: JSON.stringify(payload),
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
  });
  const body = await response.text();
  let parsed = null;
  try { parsed = JSON.parse(body); } catch {}
  console.log(JSON.stringify({
    stage: 'conversation_prepare',
    status: response.status,
    cf_mitigated: headerValue(response, 'cf-mitigated'),
    content_type: headerValue(response, 'content-type'),
    conduit_token_present: typeof parsed?.conduit_token === 'string' && parsed.conduit_token.length > 0,
    response_keys: parsed && typeof parsed === 'object' ? Object.keys(parsed).sort() : [],
    body_length: body.length,
    error_code: typeof parsed?.error?.code === 'string' ? parsed.error.code : null,
  }));
  // No conversation endpoint is called. No prompt or inference is sent.
}

main().catch((error) => {
  console.error('stage=probe error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
