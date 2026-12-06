import { readFile } from 'node:fs/promises';

const adapterPath = process.argv[2];
if (!adapterPath) throw new Error('usage: node smoke-agy-login-routing.mjs /path/to/dist/adapter.js');

const source = await readFile(adapterPath, 'utf8');
const start = source.indexOf('    async beginLogin(signal) {');
const end = source.indexOf('    async finishLogin(signal) {', start);
if (start < 0 || end <= start) throw new Error('patched ACP adapter has no complete beginLogin method');

const body = source.slice(start, end);
const authCall = body.indexOf('client.beginLogin(signal)');
if (authCall < 0) throw new Error('beginLogin does not invoke official ACP oauth-personal authentication');

const preAuth = body.slice(0, authCall);
if (/client\\.newSession\\(signal, false\\)/.test(preAuth) ||
    /discovered\\.length\\s*>\\s*0\\s*\\)\\s*return undefined/.test(preAuth)) {
  throw new Error('beginLogin can incorrectly skip OAuth when an unauthenticated model catalogue exists');
}

if (!body.includes('this.bindCatalogUpdates(client)')) {
  throw new Error('beginLogin does not preserve ACP catalogue update handling');
}

console.log('ANTIGRAVITY_ACP_LOGIN_ALWAYS_AUTHENTICATES_OK');
