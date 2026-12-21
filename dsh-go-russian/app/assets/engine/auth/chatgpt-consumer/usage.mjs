// SPDX-License-Identifier: MIT
// Strictly decode only the Android usage-window DTO fields confirmed by the
// public APK serializers. This does not infer plan, entitlement, or reset policy.

function usageError(message) {
  return Object.assign(new Error(message), { code: 'CHATGPT_CONSUMER_USAGE_MALFORMED' })
}

function record(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

function parseWindow(value, field) {
  if (value == null) return null
  if (!record(value)) throw usageError(field + ' must be an object or null')

  const usedPercent = value.usedPercent === undefined ? null : value.usedPercent
  if (usedPercent !== null && (typeof usedPercent !== 'number' || !Number.isFinite(usedPercent))) {
    throw usageError(field + '.usedPercent must be a finite number or null')
  }
  if (!Number.isSafeInteger(value.limitWindowSeconds)) {
    throw usageError(field + '.limitWindowSeconds must be an integer')
  }
  if (!Number.isSafeInteger(value.resetAfterSeconds)) {
    throw usageError(field + '.resetAfterSeconds must be an integer')
  }
  return {
    usedPercent,
    limitWindowSeconds: value.limitWindowSeconds,
    resetAfterSeconds: value.resetAfterSeconds,
  }
}

function parseRateLimit(value, field) {
  if (value == null) return null
  if (!record(value)) throw usageError(field + ' must be an object or null')
  return {
    primaryWindow: parseWindow(value.primaryWindow, field + '.primaryWindow'),
    secondaryWindow: parseWindow(value.secondaryWindow, field + '.secondaryWindow'),
  }
}

export function parseChatGptConsumerUsageWindows(payload) {
  if (!record(payload)) throw usageError('usage response must be an object')
  const result = {}
  if (Object.hasOwn(payload, 'rateLimit')) {
    result.rateLimit = parseRateLimit(payload.rateLimit, 'rateLimit')
  }
  if (Object.hasOwn(payload, 'codeReviewRateLimit')) {
    result.codeReviewRateLimit = parseRateLimit(payload.codeReviewRateLimit, 'codeReviewRateLimit')
  }
  return result
}
