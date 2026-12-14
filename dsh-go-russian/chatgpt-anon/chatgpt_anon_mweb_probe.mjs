#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android 13; Anonymous HTTP diagnostic)';
const deviceId = randomUUID();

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
    console.log('stage=mweb_prepare skipped=landing_not_usable');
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

  // Diagnostic only: send no browser proof, cookies, CAPTCHA, or fabricated
  // fingerprint. Do not attempt to solve or synthesize any challenge.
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
    content_type: prepare.headers.get('content-type') ?? 'none',
    prepare_token_present: typeof prepareData?.prepare_token === 'string' && prepareData.prepare_token.length > 0,
    response_keys: prepareData && typeof prepareData === 'object' ? Object.keys(prepareData).sort() : [],
    challenge_shape: safeShape(prepareData),
    body_length: prepareText.length,
    error_code: typeof prepareData?.error?.code === 'string' ? prepareData.error.code : null,
  }));

  if (!prepare.ok || typeof prepareData?.prepare_token !== 'string' || !prepareData.prepare_token) {
    console.log('stage=mweb_finalize skipped=no_prepare_token');
    return;
  }

  // Test whether the server accepts its own prepare token without any
  // challenge response. If it requires a challenge, stop here.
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
    content_type: finalize.headers.get('content-type') ?? 'none',
    requirements_token_present: typeof finalizeData?.token === 'string' && finalizeData.token.length > 0,
    persona: typeof finalizeData?.persona === 'string' ? finalizeData.persona : null,
    force_login: finalizeData?.force_login === true,
    response_keys: finalizeData && typeof finalizeData === 'object' ? Object.keys(finalizeData).sort() : [],
    body_length: finalizeText.length,
    error_code: typeof finalizeData?.error?.code === 'string' ? finalizeData.error.code : null,
  }));

  if (finalize.ok && typeof finalizeData?.token === 'string' && finalizeData.token.length > 0) {
    // Register a no-message MWeb session using truthful DSH/native context.
    // No browser viewport, web-push capability, cookies, or synthetic signals.
    const sessionId = randomUUID();
    const conversationState = {
      messages: [],
      parentMessageId: 'client-created-root',
      userMessageCount: 0,
    };
    const nativeContext = {
      app_name: 'dsh-android',
      has_web_push_capabilities: false,
      is_dark_mode: true,
      screen_height: 1650,
      screen_width: 720,
      pixel_ratio: 2,
    };
    const form = new URLSearchParams({
      conversationRetryOwner: JSON.stringify({ mode: 'anonymous', sessionEpoch: null }),
      conversationState: JSON.stringify(conversationState),
      clientContextualInfo: JSON.stringify(nativeContext),
      timezone: 'Europe/Minsk',
      timezoneOffsetMinutes: '-180',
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
        body: form,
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
      content_type: conversationPrepare.headers.get('content-type') ?? 'none',
      response_keys: conversationPrepareData && typeof conversationPrepareData === 'object'
        ? Object.keys(conversationPrepareData).sort() : [],
      conduit_token_present: typeof conversationPrepareData?.conduit_token === 'string'
        && conversationPrepareData.conduit_token.length > 0,
      body_length: conversationPrepareText.length,
      safe_error_text: conversationPrepareText.trim().length <= 120
        && /^[A-Za-z0-9 _:-]+$/.test(conversationPrepareText.trim())
        ? conversationPrepareText.trim() : null,
      error_code: typeof conversationPrepareData?.error?.code === 'string'
        ? conversationPrepareData.error.code : null,
    }));
  } else {
    console.log('stage=mweb_conversation_prepare skipped=requirements_token_not_issued');
  }
}

main().catch((error) => {
  console.error('stage=mweb_probe error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
