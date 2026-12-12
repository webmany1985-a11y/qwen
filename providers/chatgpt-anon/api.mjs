/** Parse the anonymous endpoint's model catalogue without inventing aliases. */
export function parseModels(payload) {
  const value = typeof payload === 'string' ? JSON.parse(payload) : payload;
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('models response must be a JSON object');
  if (value.models == null) return [];
  if (!Array.isArray(value.models)) throw new TypeError('models must be an array');
  return value.models.flatMap(model => {
    if (!model || typeof model !== 'object' || Array.isArray(model) || typeof model.slug !== 'string') return [];
    return [{
      id: model.slug,
      title: model.title == null ? model.slug : String(model.title),
      contextWindow: Number.isInteger(model.max_tokens) ? model.max_tokens : null,
      reasoningType: model.reasoning_type == null ? null : String(model.reasoning_type),
      enabledTools: Array.isArray(model.enabled_tools) ? model.enabled_tools.map(String) : [],
    }];
  });
}

/** Preserve absent quota values as absent; never manufacture a zero balance. */
export function parseLimits(payload) {
  const value = typeof payload === 'string' ? JSON.parse(payload) : payload;
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('limits response must be a JSON object');
  const remaining = {}, resetAfter = {};
  const rows = value.limits_progress ?? [], modelRows = value.model_limits ?? [], blockedRows = value.blocked_features ?? [];
  if (!Array.isArray(rows) || !Array.isArray(modelRows) || !Array.isArray(blockedRows)) throw new TypeError('limits response contains an invalid list field');
  for (const row of rows) {
    if (!row || typeof row !== 'object' || typeof row.feature_name !== 'string') continue;
    if (Number.isInteger(row.remaining)) remaining[row.feature_name] = row.remaining;
    if (typeof row.reset_after === 'string') {
      const timestamp = Date.parse(row.reset_after);
      if (Number.isFinite(timestamp)) resetAfter[row.feature_name] = new Date(timestamp).toISOString();
    }
  }
  return {
    remaining, resetAfter,
    cappedModels: modelRows.flatMap(row => row && typeof row.model_slug === 'string' ? [row.model_slug] : []),
    blockedFeatures: blockedRows.flatMap(row => row && typeof row.name === 'string' ? [row.name] : []),
  };
}
