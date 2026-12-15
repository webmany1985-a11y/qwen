import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const prefix = process.argv[2];
if (!prefix) throw new Error('usage: smoke-chatgpt-anon-compaction.mjs <dsh-runtime-prefix>');

const configPath = join(
  prefix,
  'node_modules',
  '@deepseek-ai',
  'dsh-compaction-basic',
  'lib',
  'config.js',
);
const {
  resolveConfig,
  resolveTargetPolicy,
  resolveCompactSpec,
} = await import(pathToFileURL(configPath).href);

const defaults = resolveConfig();
for (const provider of [
  'custom-chatgpt-anonymous-dsh',
  'custom-chatgpt-anonymous-dsh-2',
]) {
  for (const model of ['gpt-6', 'auto']) {
    const policy = resolveTargetPolicy(defaults, { provider, model });
    assert.equal(policy.headroomTokens, 4096, `${provider}/${model} headroom`);
    assert.equal(policy.maxTokens, 4096, `${provider}/${model} summary cap`);
    const spec = resolveCompactSpec(policy, 34834, 8192);
    assert.equal(spec.thresholdTokens, 22546, `${provider}/${model} pressure threshold`);
    assert.equal(spec.retainTokens, 4262, `${provider}/${model} retained tail`);
    assert.equal(spec.maxTokens, 4096, `${provider}/${model} summary output cap`);
  }
}

const unrelated = resolveTargetPolicy(defaults, {
  provider: 'unrelated-provider',
  model: 'gpt-6',
});
assert.equal(unrelated.headroomTokens, 65536);
assert.equal(unrelated.maxTokens, 65536);
assert.throws(
  () => resolveCompactSpec(unrelated, 34834, 65536),
  /reserves 65536 completion tokens/,
);

const explicit = resolveConfig({
  modelPolicies: [{
    provider: 'custom-chatgpt-anonymous-dsh',
    model: 'gpt-6',
    headroomTokens: 2048,
    maxTokens: 1024,
  }],
});
const explicitPolicy = resolveTargetPolicy(explicit, {
  provider: 'custom-chatgpt-anonymous-dsh',
  model: 'gpt-6',
});
assert.equal(explicitPolicy.headroomTokens, 2048);
assert.equal(explicitPolicy.maxTokens, 1024);

const unrelatedModel = resolveTargetPolicy(defaults, {
  provider: 'custom-chatgpt-anonymous-dsh',
  model: 'gpt-6-mini',
});
assert.equal(unrelatedModel.headroomTokens, 65536);
assert.equal(unrelatedModel.maxTokens, 65536);

console.log('CHATGPT_ANON_COMPACTION_BUDGET_OK');
