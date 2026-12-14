#!/usr/bin/env node
import { randomUUID } from 'node:crypto';

const base = 'https://chatgpt.com';
const userAgent = 'DSH/1.4.1 (Android; Anonymous HTTP diagnostic)';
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
    'oai-language': 'en-US',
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
    response_keys: finalizeData && typeof finalizeData === 'object' ? Object.keys(finalizeData).sort() : [],
    body_length: finalizeText.length,
    error_code: typeof finalizeData?.error?.code === 'string' ? finalizeData.error.code : null,
  }));
}

main().catch((error) => {
  console.error('stage=mweb_probe error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
