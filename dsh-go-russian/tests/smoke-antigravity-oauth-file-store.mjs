#!/usr/bin/env node
// Runtime-only CI guard: verify the official CLI writes its authorized OAuth session to the isolated file store.
import { readFile } from 'node:fs/promises';

const entry = process.argv[2];
if (!entry) throw new Error('usage: smoke-antigravity-oauth-file-store.mjs /path/to/dist/acp/client.js');

const source = await readFile(entry, 'utf8');
const required = [
  "AGY_CLI_FORCE_FILE_TOKEN_STORAGE: '1'",
  "AGY_CLI_DISABLE_AUTO_UPDATE: '1'",
  "HOME', 'GEMINI_HOME', 'PATH', 'TMPDIR'",
  "DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile",
];
for (const marker of required) {
  if (!source.includes(marker)) {
    throw new Error('Antigravity OAuth file-store environment is missing required marker: ' + marker);
  }
}
if (source.includes('AGY_ACP_FORCE_FILE_STORAGE')) {
  throw new Error('obsolete file-storage environment variable must not be used');
}
console.log('ANTIGRAVITY_OAUTH_FILE_STORE_ENV_OK');
