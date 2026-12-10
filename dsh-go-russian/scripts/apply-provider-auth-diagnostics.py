# R35 diagnostic APK trigger: ship the quota-aware provider snapshot parser.
from pathlib import Path

bundle = Path("upstream/app/lib/diagnostics/diagnostics_bundle.dart")
tests = Path("upstream/app/test/diagnostics/diagnostics_bundle_test.dart")
plugin = Path("upstream/app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/diagnostics/DiagnosticsPlugin.kt")

def replace_once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

replace_once(
    plugin,
    """    private fun engineLog(maxBytes: Int): List<String> {
        val dir = File(context.filesDir, "runtime/logs")
        val current = File(dir, "dsh.log")
        val rotated = File(dir, "dsh.log.1")
        val fromCurrent = tail(current, maxBytes)
        val room = maxBytes - fromCurrent.sumOf { it.toByteArray(Charsets.UTF_8).size + 1 }
        val fromRotated = if (room > 1024) tail(rotated, room) else emptyList()
        return fromRotated + fromCurrent
    }""",
    """    private fun engineLog(maxBytes: Int): List<String> {
        val dir = File(context.filesDir, "runtime/logs")
        val current = File(dir, "dsh.log")
        val rotated = File(dir, "dsh.log.1")
        val fromCurrent = tail(current, maxBytes)
        val room = maxBytes - fromCurrent.sumOf { it.toByteArray(Charsets.UTF_8).size + 1 }
        val fromRotated = if (room > 1024) tail(rotated, room) else emptyList()
        return fromRotated + fromCurrent + acpDiagnosticEvents()
    }

    /**
     * ACP keeps its own server logs outside dsh.log. Export only allowlisted
     * event counters, never raw lines, URLs, paths, prompts, or credentials.
     */
    private fun acpDiagnosticEvents(): List<String> {
        val dir = File(context.filesDir, "runtime/rootfs/root/.gemini/antigravity-cli/log")
        val files = dir.listFiles()
            ?.filter { it.isFile && it.name.matches(Regex("acp-server-[A-Za-z0-9._-]+\\\\.log")) }
            ?.sortedBy { it.lastModified() }
            ?.takeLast(6)
            ?: return emptyList()
        val counts = linkedMapOf<String, Int>()
        val lastSeen = linkedMapOf<String, Int>()
        var sequence = 0
        for (file in files) {
            val lines = runCatching { tail(file, 64 * 1024) }.getOrDefault(emptyList())
            for (raw in lines) {
                sequence++
                val line = raw.lowercase()
                val event = when {
                    line.contains("you are not logged into antigravity") -> "server_token_source_warning"
                    line.contains("resourceexhausted") || line.contains("individual quota reached") ||
                        line.contains("http 429") || line.contains("status 429") -> "server_quota_exhausted"
                    line.contains("opening browser for acp sign-in") -> "server_browser_open_requested"
                    line.contains("sign-in was cancelled") -> "server_sign_in_cancelled"
                    line.contains("accounts.google.com/o/oauth2/") -> "server_oauth_url_emitted"
                    line.contains("authenticated via keyring") || line.contains("authenticated successfully") ||
                        line.contains("authentication successful") || line.contains("signed in successfully") -> "server_authenticated"
                    line.contains("session created") -> "server_session_created"
                    line.contains("initialize") -> "server_initialize_observed"
                    else -> null
                }
                if (event != null) {
                    counts[event] = (counts[event] ?: 0) + 1
                    lastSeen[event] = sequence
                }
            }
        }
        return counts.keys.sortedBy { lastSeen[it] ?: 0 }.map { event ->
            "[ACP_DIAG] $event count=${counts[event] ?: 0}"
        }
    }""",
    "include safe Antigravity ACP server-log event counters in diagnostics",
)

replace_once(
    bundle,
    """  /// The app's settings; the API key only as whether one is set.
  static Map<String, Object?> settingsSummary(AppSettings s) => {""",
    """  /// Provider-specific progress reconstructed from safe engine-log markers.
  /// This deliberately reports event categories only: no URLs, prompts,
  /// account identifiers, credentials, response bodies, or raw log lines.
  static Map<String, Object?> providerAuth(DiagnosticsSnapshot s) {
    final providers = <String, Map<String, Object?>>{
      'claude': {'id': 'anthropic', 'events': <String, int>{}},
      'gemini': {'id': 'antigravity-acp', 'events': <String, int>{}},
      'chatgpt': {'id': 'openai-siwc', 'events': <String, int>{}},
      'qwen': {'id': 'qwen', 'events': <String, int>{}},
    };
    final last = <String, String>{};
    final errors = <String, String>{};
    for (final raw in s.engineLog) {
      final line = raw.toLowerCase();
      final matched = <String>[];
      if (RegExp(r'anthropic|claude(?:-code)?').hasMatch(line)) matched.add('claude');
      if (RegExp(r'antigravity|agy[_ -]?acp|\\bacp\\b|\\[acp_').hasMatch(line)) matched.add('gemini');
      if (RegExp(r'openai[_ -]?siwc|siwc').hasMatch(line)) matched.add('chatgpt');
      if (RegExp(r'dashscope|qwen[_ -]?api').hasMatch(line)) matched.add('qwen');
      if (matched.isEmpty) continue;

      String? event;
      final attemptFailure = RegExp(r'attempt_failed.*code=([a-z0-9_]+)').firstMatch(line);
      if (line.contains('failed to import') || line.contains('syntaxerror')) {
        event = 'provider_module_import_failed';
      } else if (attemptFailure != null) {
        final code = attemptFailure.group(1)!;
        const safeCodes = {'region_not_supported', 'network', 'invalid_grant', 'invalid_client',
          'callback_unavailable', 'notification_failed', 'timeout', 'cancelled', 'authorization_rejected'};
        event = safeCodes.contains(code) ? 'authentication_failed_$code' : 'authentication_attempt_failed';
      } else if (line.contains('sign-in started') || line.contains('attempt_started id=')) {
        event = 'authentication_attempt_started';
      } else if (line.contains('login method')) {
        event = 'login_method_selected';
      } else if (line.contains('authorize page at') || line.contains('browser_authorize_notice')) {
        event = 'browser_authorize_notice';
      } else if ((line.contains('failed (') || line.contains('sign-in failed')) &&
          !RegExp(r'network|timeout|econn|enotfound|eai_again').hasMatch(line)) {
        event = 'authentication_attempt_failed';
      } else if (line.contains('handoff=ok') || line.contains('browser_handoff_ok')) {
        event = 'browser_handoff_succeeded';
      } else if (line.contains('handoff=failed') || line.contains('browser_handoff_failed') ||
          line.contains('browser_fallback_failed')) {
        event = 'browser_handoff_failed';
      } else if (line.contains('server_browser_open_requested') || line.contains('opening browser') ||
          line.contains('browser_fallback_start') || line.contains('browser_open_requested')) {
        event = 'browser_open_requested';
      } else if (line.contains('server_sign_in_cancelled')) {
        event = 'oauth_cancelled';
      } else if (line.contains('server_token_source_warning')) {
        event = 'background_token_source_warning';
      } else if (line.contains('server_quota_exhausted')) {
        event = 'quota_exhausted';
      } else if (line.contains('server_oauth_url_emitted')) {
        event = 'oauth_url_emitted';
      } else if (line.contains('server_authenticated')) {
        event = 'authentication_succeeded';
      } else if (line.contains('server_session_created')) {
        event = 'session_created';
      } else if (line.contains('server_initialize_observed')) {
        event = 'protocol_initialize_observed';
      } else if (line.contains('callback_state_accepted') || line.contains('callback_code_accepted') ||
          line.contains('automatic_accepted') || line.contains('manual_accepted') ||
          line.contains('browser_callback_received')) {
        event = 'callback_accepted';
      } else if (line.contains('callback') && RegExp(r'failed|error|invalid|mismatch|cancel|unavailable').hasMatch(line)) {
        event = 'callback_failed';
      } else if (line.contains('token_exchange_started')) {
        event = 'token_exchange_started';
      } else if (line.contains('token_exchange_succeeded')) {
        event = 'token_exchange_succeeded';
      } else if (line.contains('token_exchange_failed_region_not_supported')) {
        event = 'token_exchange_failed_region_not_supported';
      } else if (line.contains('token_exchange_failed_invalid_grant')) {
        event = 'token_exchange_failed_invalid_grant';
      } else if (line.contains('token_exchange_failed_network')) {
        event = 'token_exchange_failed_network';
      } else if (line.contains('token_exchange_failed') || line.contains('token_endpoint_failure')) {
        event = 'token_exchange_failed';
      } else if (line.contains('identity_verified')) {
        event = 'identity_verified';
      } else if (line.contains('grant_saved')) {
        event = 'grant_saved';
      } else if (line.contains('model listing loaded') ||
          (line.contains('model listing from') && line.contains('loaded')) ||
          line.contains('models loaded') || line.contains('model_catalog_loaded')) {
        event = 'model_catalog_loaded';
      } else if (line.contains('model listing') &&
          (line.contains('failed') || line.contains('timeout') || line.contains('timed out') || line.contains('error'))) {
        event = 'model_catalog_failed';
      } else if (line.contains('generation_started') || line.contains('request_started')) {
        event = 'generation_started';
      } else if (line.contains('generation_succeeded') || line.contains('turn finished') ||
          line.contains('response completed')) {
        event = 'generation_succeeded';
      } else if (RegExp(r'econn|enotfound|eai_again|etimedout|network|fetch failed|timeout').hasMatch(line)) {
        event = 'network_error';
      } else if (RegExp(r'http.?403|status.?403|errorcode: .?403').hasMatch(line)) {
        event = 'http_403';
      } else if (RegExp(r'http.?401|status.?401|errorcode: .?401').hasMatch(line)) {
        event = 'http_401';
      } else if (RegExp(r'http.?429|status.?429|errorcode: .?429').hasMatch(line)) {
        event = 'http_429';
      } else if (RegExp(r'http.?5[0-9][0-9]|status.?5[0-9][0-9]').hasMatch(line)) {
        event = 'http_5xx';
      } else if (line.contains('initialize') && (line.contains('acp') || line.contains('antigravity'))) {
        event = 'protocol_initialize_observed';
      }
      if (event == null) continue;
      final markerCount = RegExp(r'count=([0-9]+)').firstMatch(line);
      final increment = markerCount == null ? 1 : (int.tryParse(markerCount.group(1)!) ?? 1);
      for (final provider in matched) {
        final events = providers[provider]!['events']! as Map<String, int>;
        events[event] = (events[event] ?? 0) + increment;
        if (event != 'background_token_source_warning') last[provider] = event;
        if (event == 'authentication_succeeded' || event == 'grant_saved' ||
            event == 'generation_succeeded') {
          errors.remove(provider);
        } else if (event.contains('_failed') || event == 'network_error' ||
            event.startsWith('http_') || event == 'quota_exhausted') {
          errors[provider] = event;
        }
      }
    }
    for (final entry in providers.entries) {
      final events = entry.value['events']! as Map<String, int>;
      entry.value['observed'] = events.isNotEmpty;
      entry.value['lastEvent'] = last[entry.key];
      entry.value['lastFailureCategory'] = errors[entry.key];
      entry.value['state'] = errors[entry.key] == 'quota_exhausted'
          ? 'quota_exhausted'
          : events.containsKey('generation_succeeded')
              ? 'generation_observed'
              : events.containsKey('authentication_succeeded') && errors[entry.key] == null
                  ? 'authenticated_observed'
                  : events.containsKey('grant_saved') && errors[entry.key] == null
                      ? 'grant_saved_observed'
                      : events.isNotEmpty ? 'activity_observed' : 'not_observed';
    }
    return {
      'generatedAt': s.at.toUtc().toIso8601String(),
      'source': 'redacted_engine_log_event_markers',
      'providers': providers,
      'limitations': [
        'No credential values or account identifiers are inspected',
        'No browser, OAuth, token refresh, or model request is initiated by export',
        'not_observed means no matching event was retained, not that the provider is unavailable',
        'Qwen Chat and Qwen API are distinct products and must not be inferred from a generic Qwen log marker',
      ],
    };
  }

  /// The app's settings; the API key only as whether one is set.
  static Map<String, Object?> settingsSummary(AppSettings s) => {""",
    "insert provider auth diagnostics",
)

replace_once(
    bundle,
    """      jsonFile('summary.json', summary(s)),
      jsonFile('settings.json', settingsSummary(s.settings)),""",
    """      jsonFile('summary.json', summary(s)),
      jsonFile('providers.json', providerAuth(s)),
      jsonFile('settings.json', settingsSummary(s.settings)),""",
    "add providers.json to diagnostics ZIP",
)

replace_once(
    tests,
    """    test('the five files, in order', () {
      expect(files.keys, ['summary.json', 'settings.json', 'crash.json', 'engine.log', 'failure.log']);
    });""",
    """    test('the provider report is included without changing existing evidence', () {
      expect(files.keys, ['summary.json', 'providers.json', 'settings.json', 'crash.json', 'engine.log', 'failure.log']);
      final providers = jsonDecode(files['providers.json']!) as Map<String, dynamic>;
      expect(providers['source'], 'redacted_engine_log_event_markers');
      expect((providers['providers'] as Map).keys, ['claude', 'gemini', 'chatgpt', 'qwen']);
    });""",
    "update diagnostics archive contents test",
)

replace_once(
    tests,
    """    test('logs: masked, colour stripped, ordinary lines intact', () {""",
    """    test('ACP background token-source warnings do not override successful authentication', () {
      final snapshot = DiagnosticsSnapshot(
        at: _at,
        status: _status(crashed: false),
        settings: const AppSettings(loaded: true),
        engineLog: [
          '[ACP_DIAG] server_token_source_warning count=60',
          '[ACP_DIAG] server_authenticated count=2',
        ],
      );
      final files = _unzip(DiagnosticsBundle.build(snapshot));
      final report = files['providers.json']!;
      final json = jsonDecode(report) as Map<String, dynamic>;
      final gemini = (json['providers'] as Map<String, dynamic>)['gemini'] as Map;
      expect(gemini['events'], containsPair('background_token_source_warning', 60));
      expect(gemini['events'], containsPair('authentication_succeeded', 2));
      expect(gemini['lastEvent'], 'authentication_succeeded');
      expect(gemini['lastFailureCategory'], isNull);
      expect(gemini['state'], 'authenticated_observed');
      expect(gemini['events'], isNot(containsPair('provider_not_authenticated', 1)));
    });

    test('provider report classifies all four providers without exporting raw log data', () {
      final snapshot = DiagnosticsSnapshot(
        at: _at,
        status: _status(crashed: false),
        settings: const AppSettings(loaded: true),
        engineLog: [
          'anthropic: sign-in started (synthetic-attempt)',
          'anthropic: login method "browser"',
          'anthropic: authorize page at claude.ai',
          'anthropic: Opening browser for sign-in',
          'anthropic: failed (synthetic-attempt)',
          'anthropic: sign-in failed (network)',
          '[ACP_DIAG] protocol_initialize_observed',
          '[ACP_DIAG] server_sign_in_cancelled count=2',
          '[ACP_DIAG] server_oauth_url_emitted count=1',
          'llm-antigravity-acp: failed to import: SyntaxError: Invalid or unexpected token',
          '[ACP_BROWSER] handoff=failed exitCode=1',
          '[ACP_DIAG] server_token_source_warning count=60',
          '[ACP_DIAG] server_authenticated count=2',
          '[ACP_DIAG] server_quota_exhausted count=2',
          'openai-siwc: callback automatic_accepted',
          'openai-codex: login method "browser"',
          'openai-siwc: token_exchange_failed_region_not_supported',
          'openai-siwc: attempt_failed id=synthetic-attempt code=region_not_supported aborted=false',
          'openai-siwc: identity_verified',
          'openai-siwc: grant_saved',
          '[qwen-api] model listing request timed out after 5000 ms',
          '[qwen-chat] model listing request timed out after 5000 ms',
          'PRIVATE_TOKEN=synthetic-secret-value',
        ],
      );
      final files = _unzip(DiagnosticsBundle.build(snapshot));
      final report = files['providers.json']!;
      final json = jsonDecode(report) as Map<String, dynamic>;
      final providers = json['providers'] as Map<String, dynamic>;
      expect((providers['claude'] as Map)['events'], containsPair('authentication_attempt_started', 1));
      expect((providers['claude'] as Map)['events'], containsPair('login_method_selected', 1));
      expect((providers['claude'] as Map)['events'], containsPair('browser_authorize_notice', 1));
      expect((providers['claude'] as Map)['events'], containsPair('browser_open_requested', 1));
      expect((providers['claude'] as Map)['lastFailureCategory'], 'network_error');
      expect((providers['gemini'] as Map)['events'], containsPair('browser_handoff_failed', 1));
      expect((providers['gemini'] as Map)['events'], containsPair('provider_module_import_failed', 1));
      expect((providers['gemini'] as Map)['events'], containsPair('oauth_cancelled', 2));
      expect((providers['gemini'] as Map)['events'], containsPair('background_token_source_warning', 60));
      expect((providers['gemini'] as Map)['events'], containsPair('authentication_succeeded', 2));
      expect((providers['gemini'] as Map)['events'], containsPair('quota_exhausted', 2));
      expect((providers['gemini'] as Map)['lastEvent'], 'quota_exhausted');
      expect((providers['gemini'] as Map)['lastFailureCategory'], 'quota_exhausted');
      expect((providers['gemini'] as Map)['state'], 'quota_exhausted');
      expect((providers['gemini'] as Map)['events'], isNot(contains('provider_not_authenticated')));
      expect((providers['gemini'] as Map)['events'], containsPair('oauth_url_emitted', 1));
      expect((providers['chatgpt'] as Map)['events'], isNot(contains('login_method_selected')));
      expect((providers['chatgpt'] as Map)['events'], containsPair('token_exchange_failed_region_not_supported', 1));
      expect((providers['chatgpt'] as Map)['events'], containsPair('authentication_failed_region_not_supported', 1));
      expect((providers['chatgpt'] as Map)['events'], containsPair('grant_saved', 1));
      expect((providers['chatgpt'] as Map)['state'], 'grant_saved_observed');
      expect((providers['qwen'] as Map)['events'], containsPair('model_catalog_failed', 1));
      expect((providers['qwen'] as Map)['events'], isNot(containsPair('model_catalog_failed', 2)));
      expect(report, isNot(contains('synthetic-secret-value')));
      expect(report, isNot(contains('Opening browser')));
      expect(report, isNot(contains('invalid_grant')));
    });

    test('logs: masked, colour stripped, ordinary lines intact', () {""",
    "add provider event classification and redaction test",
)

replace_once(
    tests,
    """    expect(files.keys, ['summary.json', 'settings.json', 'engine.log']);""",
    """    expect(files.keys, ['summary.json', 'providers.json', 'settings.json', 'engine.log']);""",
    "update non-crash archive contents",
)

print("PROVIDER_AUTH_DIAGNOSTICS_SOURCE_AND_TESTS_APPLIED")

# Final APK trigger 2026-12-10: package the verified provider classifier and ACP guard; no behavior change.
