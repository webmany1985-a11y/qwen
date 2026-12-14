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
  // This is a diagnostic, not an availability assertion. A server-side
  // rejection is recorded and does not trigger retries or further requests.
}

main().catch((error) => {
  console.error('stage=probe error=' + String(error?.message ?? error));
  process.exitCode = 1;
});
