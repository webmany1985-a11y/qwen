#!/usr/bin/env node
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-error-classification.mjs /path/to/dist/acp/errors.js');
const { classify } = await import(pathToFileURL(entry).href);
const requireFromPackage = createRequire(entry);
const { RequestError } = requireFromPackage('@agentclientprotocol/sdk');

function rpcError(code, message, data = {}) {
  return Object.assign(Object.create(RequestError.prototype), { code, message, data });
}

const quota = classify(rpcError(
  -32000,
  'ResourceExhausted: Individual quota reached; token=DO_NOT_LEAK',
  { reason: 'QUOTA_EXHAUSTED', account: 'private-account@example.invalid' },
));
assert.equal(quota.code, 'ACP_QUOTA_EXHAUSTED');
assert.match(quota.message, /weekly usage quota is exhausted/i);
assert.doesNotMatch(quota.message, /DO_NOT_LEAK|private-account|example\.invalid/i);

const genericResourceExhaustion = classify(rpcError(-32000, 'ResourceExhausted: temporary backend capacity pressure'));
assert.equal(genericResourceExhaustion.code, 'ACP_RPC_ERROR');

const structuredQuota = classify(rpcError(-32000, 'Request failed', { message: 'Usage limit exceeded' }));
assert.equal(structuredQuota.code, 'ACP_QUOTA_EXHAUSTED');

const location = classify(rpcError(
  -32000,
  'User location is not supported for the API use',
  { reason: 'LOCATION_NOT_ELIGIBLE', account: 'private-account@example.invalid' },
));
assert.equal(location.code, 'ACP_LOCATION_NOT_ELIGIBLE');
assert.match(location.message, /detected location is not eligible/i);
assert.doesNotMatch(location.message, /private-account|example\.invalid/i);

const structuredLocation = classify(rpcError(-32000, 'Request failed', { reason: 'LOCATION_NOT_ELIGIBLE' }));
assert.equal(structuredLocation.code, 'ACP_LOCATION_NOT_ELIGIBLE');

const auth = classify(rpcError(-32000, 'Authentication required'));
assert.equal(auth.code, 'ACP_AUTH_REQUIRED');

const generic = classify(rpcError(-32000, 'Unknown backend failure', { detail: 'secret-value' }));
assert.equal(generic.code, 'ACP_RPC_ERROR');
assert.doesNotMatch(generic.message, /secret-value/i);

console.log('ANTIGRAVITY_SAFE_BACKEND_ERROR_CLASSIFICATION_OK quota=classified location=classified secrets=redacted');
