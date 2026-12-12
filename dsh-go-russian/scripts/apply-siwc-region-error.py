from pathlib import Path

root = Path("upstream")
provider = root / "app/assets/engine/auth/siwc/provider.mjs"
tests = root / "app/tool/engine_auth/siwc-provider.test.mjs"


def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


replace_once(
    provider,
    """      if (LOGIN_ERRORS.has(error?.code)) {
        throw new LlmError('This provider needs a ChatGPT login with plan access.', 'SIWC_SIGN_IN_REQUIRED')
      }
      throw new LlmError('OpenAI authorization is temporarily unavailable.', 'SIWC_AUTH_UNAVAILABLE')""",
    """      if (error?.code === 'siwc_region_not_supported') {
        throw new LlmError('OpenAI does not support authorization from this region.', 'SIWC_REGION_NOT_SUPPORTED')
      }
      if (LOGIN_ERRORS.has(error?.code)) {
        throw new LlmError('This provider needs a ChatGPT login with plan access.', 'SIWC_SIGN_IN_REQUIRED')
      }
      throw new LlmError('OpenAI authorization is temporarily unavailable.', 'SIWC_AUTH_UNAVAILABLE')""",
    "preserve explicit OpenAI region rejection through the provider adapter",
)

region_test = """test('region-rejected ChatGPT authorization stays distinct in model catalog and inference', async () => {
  const regionError = Object.assign(new Error('private upstream response detail'), {
    code: 'siwc_region_not_supported',
  })
  const { adapter, requests } = harness(
    () => assert.fail('a region-denied credential must not reach an OpenAI API request'),
    { token: async () => { throw regionError } },
  )
  const isRegionError = (error) => {
    assert.equal(error.code, 'SIWC_REGION_NOT_SUPPORTED')
    assert.equal(error.message, 'OpenAI does not support authorization from this region.')
    assert.ok(!error.message.includes('private upstream response detail'))
    return true
  }
  await assert.rejects(adapter.listModels(provider), isRegionError)
  await assert.rejects(collect(adapter.stream(options)), isRegionError)
  assert.equal(requests.length, 0)
})

"""
anchor = "test('expired OAuth and an API key cannot reach inference', async (t) => {"
replace_once(
    tests,
    anchor,
    region_test + anchor,
    "cover region rejection in both model discovery and inference",
)

source = provider.read_text(encoding="utf-8")
test_source = tests.read_text(encoding="utf-8")
if "error?.code === 'siwc_region_not_supported'" not in source:
    raise SystemExit("provider region rejection mapping is missing")
if "SIWC_REGION_NOT_SUPPORTED" not in source:
    raise SystemExit("distinct region error code is missing")
if test_source.count("region-rejected ChatGPT authorization stays distinct") != 1:
    raise SystemExit("region rejection regression test was not inserted exactly once")
print("SIWC_REGION_ERROR_OK; OpenAI region rejection remains distinct and does not reach inference.")
