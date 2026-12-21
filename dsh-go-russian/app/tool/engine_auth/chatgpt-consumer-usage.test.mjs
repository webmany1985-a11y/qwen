import test from 'node:test'
import assert from 'node:assert/strict'
import { parseChatGptConsumerUsageWindows } from '../../assets/engine/auth/chatgpt-consumer/usage.mjs'

test('decodes the confirmed primary and secondary rate-limit window fields', () => {
  const result = parseChatGptConsumerUsageWindows({
    rateLimit: {
      primaryWindow: { usedPercent: 42.5, limitWindowSeconds: 18000, resetAfterSeconds: 1200 },
      secondaryWindow: { usedPercent: null, limitWindowSeconds: 604800, resetAfterSeconds: 86400 },
    },
  })
  assert.deepEqual(result, {
    rateLimit: {
      primaryWindow: { usedPercent: 42.5, limitWindowSeconds: 18000, resetAfterSeconds: 1200 },
      secondaryWindow: { usedPercent: null, limitWindowSeconds: 604800, resetAfterSeconds: 86400 },
    },
  })
})

test('preserves a nullable rate-limit object and optional absent windows', () => {
  assert.deepEqual(parseChatGptConsumerUsageWindows({ rateLimit: null, codeReviewRateLimit: {} }), {
    rateLimit: null,
    codeReviewRateLimit: { primaryWindow: null, secondaryWindow: null },
  })
})

test('does not infer a plan or entitlement from usage-window data', () => {
  const result = parseChatGptConsumerUsageWindows({
    rateLimit: { primaryWindow: { usedPercent: 1, limitWindowSeconds: 60, resetAfterSeconds: 10 } },
  })
  assert.equal(Object.hasOwn(result, 'plan'), false)
  assert.equal(Object.hasOwn(result, 'entitlement'), false)
})

test('rejects malformed or incomplete rate-limit windows', () => {
  assert.throws(() => parseChatGptConsumerUsageWindows(null), { code: 'CHATGPT_CONSUMER_USAGE_MALFORMED' })
  assert.throws(() => parseChatGptConsumerUsageWindows({
    rateLimit: { primaryWindow: { usedPercent: '42', limitWindowSeconds: 60, resetAfterSeconds: 10 } },
  }), { code: 'CHATGPT_CONSUMER_USAGE_MALFORMED' })
  assert.throws(() => parseChatGptConsumerUsageWindows({
    rateLimit: { primaryWindow: { usedPercent: 42, limitWindowSeconds: 60 } },
  }), { code: 'CHATGPT_CONSUMER_USAGE_MALFORMED' })
})
