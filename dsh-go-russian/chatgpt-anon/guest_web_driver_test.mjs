import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

const source = await readFile(new URL('./guest_web_driver.js', import.meta.url), 'utf8');

test('guest browser driver is valid JavaScript', () => {
  assert.doesNotThrow(() => new vm.Script(source));
});

test('driver uses the visible ChatGPT DOM and exposes send, cancel, and manual-interaction events', () => {
  assert.match(source, /window\.__dshAnonGuestDriver = \{ inspect, send, cancel \}/);
  assert.match(source, /type: 'needsInteraction'/);
  assert.match(source, /type: 'delta'/);
  assert.match(source, /finish\('done'\)/);
  assert.match(source, /finish\('cancelled'\)/);
  assert.match(source, /data-message-author-role="assistant"/);
});

test('driver rechecks readiness after the user completes a visible browser check', () => {
  assert.match(source, /new MutationObserver/);
  assert.match(source, /readinessObserver\.observe/);
  assert.match(source, /inspect\(\)/);
});

test('driver does not call private endpoints or synthesize anti-bot credentials', () => {
  assert.doesNotMatch(source, /fetch\s*\(|XMLHttpRequest|proof_token|turnstile|document\.cookie|localStorage/);
});
