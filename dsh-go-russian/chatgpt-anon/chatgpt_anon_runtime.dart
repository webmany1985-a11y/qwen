import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:dsh_client/dsh_client.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/legacy.dart' show ChangeNotifierProvider;
import 'package:shared_preferences/shared_preferences.dart';

import '../state/engine_settings_state.dart';
import '../state/model_defaults_state.dart';
import '../state/models_state.dart';
import '../state/providers_state.dart';
import 'chatgpt_anon_client.dart';
import 'chatgpt_anon_protocol.dart';

typedef ChatGptAnonClientFactory = ChatGptAnonClient Function();
typedef ChatGptAnonPlatformCheck = bool Function();

// DSH-local completion reservation for the Anonymous routes. The loopback
// bridge does not forward max_tokens to the upstream Anonymous endpoint.
const int _chatGptAnonDshCompletionReservation = 8192;
const Set<String> _chatGptAnonModelsWithBoundedCompletion = {'gpt-6', 'auto'};

/// Returns only request-shape metadata safe for diagnostics. Never include
/// message text, tool names, parameter schemas, credentials, or raw field values.
String chatGptAnonRequestShapeDiagnostic(Map<String, dynamic> body) {
  String typeLabel(Object? value) {
    if (value == null) return 'null';
    if (value is String) return 'string';
    if (value is bool) return 'bool';
    if (value is num) return 'number';
    if (value is List) return 'list';
    if (value is Map) return 'map';
    return 'other';
  }

  String toolsLabel() {
    if (!body.containsKey('tools')) return 'absent';
    final value = body['tools'];
    if (value is List) return 'list(count=${value.length})';
    return typeLabel(value);
  }

  String choiceLabel() {
    if (!body.containsKey('tool_choice')) return 'absent';
    final value = body['tool_choice'];
    if (value is String) {
      return const {'auto', 'none', 'required'}.contains(value)
          ? 'string($value)'
          : 'string(other)';
    }
    return typeLabel(value);
  }

  String responseFormatLabel() {
    if (!body.containsKey('response_format')) return 'absent';
    final value = body['response_format'];
    if (value is Map) {
      final formatType = value['type'];
      final safeType = formatType is String &&
              const {'json_object', 'json_schema', 'text'}.contains(formatType)
          ? formatType
          : formatType == null
              ? 'null'
              : 'other';
      return 'map(type=$safeType)';
    }
    return typeLabel(value);
  }

  return 'tools=${toolsLabel()}; tool_choice=${choiceLabel()}; '
      'response_format=${responseFormatLabel()}';
}

/// Do not overwrite a valid owner-selected new-chat default after Anonymous
/// has been initialized once. Reapply only for first setup or a stale selection.
bool shouldPreserveChatGptAnonDefault({
  required bool previouslyInitialized,
  required bool currentSelectionValid,
}) => previouslyInitialized && currentSelectionValid;

class _ChatGptAnonSessionState {
  String? conversationId;
  String? parentMessageId;
  bool busy = false;
  bool restored = false;
  bool jsonModeUsed = false;
  String? title;
  String? compactionFingerprint;
}

final chatGptAnonRuntimeProvider = ChangeNotifierProvider<ChatGptAnonRuntime>((ref) => ChatGptAnonRuntime(ref));

/// Local OpenAI Chat Completions bridge for the anonymous Android endpoint.
/// It uses a DSH-owned device id and never impersonates the official Android
/// package or manufactures a Play Integrity result.
/// Safe, bounded Android-host preflight summary. Never logs token values, device IDs,
/// response bodies, or arbitrary server strings.
String chatGptAnonRequirementsSafeDiagnostic(ChatGptAnonRequirementsProbeResult result) {
  String gate(bool present, bool? required) {
    if (!present) return 'absent';
    if (required == true) return 'required';
    if (required == false) return 'not-required';
    return 'unknown';
  }

  return 'ChatGPT Android-host requirements preflight: '
      'http=${result.statusCode} '
      'json_valid=${result.jsonValid} '
      'token_present=${result.tokenPresent} '
      'force_login=${result.forceLogin?.toString() ?? 'unknown'} '
      'pow=${gate(result.proofOfWorkPresent, result.proofOfWorkRequired)} '
      'turnstile=${gate(result.turnstilePresent, result.turnstileRequired)} '
      'so=${gate(result.soPresent, result.soRequired)} '
      'arkose=${gate(result.arkosePresent, result.arkoseRequired)} '
      'error_code_present=${result.errorCode != null} '
      'response_key_count=${result.responseKeys.length} '
      'body_length=${result.bodyLength} '
      'cf_mitigated_present=${result.cfMitigated != null}';
}

class ChatGptAnonRuntime extends ChangeNotifier {
  ChatGptAnonRuntime(
    this._ref, {
    ChatGptAnonClientFactory? clientFactory,
    ChatGptAnonPlatformCheck? isAndroid,
  })  : _clientFactory = clientFactory ?? ChatGptAnonClient.new,
        _isAndroid = isAndroid ?? (() => Platform.isAndroid) {
    _ref.listen<ProviderBackend?>(providerBackendProvider, (previous, next) {
      if (next?.isLocal == true) {
        unawaited(restoreIfConfigured());
      } else {
        _providerEnabled = false;
        unawaited(_stopServer());
      }
    });
    unawaited(restoreIfConfigured());
  }
  final Ref _ref;
  final ChatGptAnonClientFactory _clientFactory;
  final ChatGptAnonPlatformCheck _isAndroid;

  HttpServer? _server;
  StreamSubscription<HttpRequest>? _subscription;
  ChatGptAnonClient? _client;
  String? _deviceId;
  String? _utilityDeviceId;
  String? _localKey;
  int? _port;
  List<ChatGptAnonModel> _models = const [];
  final Map<String, _ChatGptAnonSessionState> _sessions = {};
  Map<String, dynamic>? _limits;
  bool _active = false;
  bool _starting = false;
  Future<void>? _restoreInFlight;
  bool _providerEnabled = false;
  bool _hasSuccessfulTurn = false;
  bool _hasGenerationError = false;
  int _activeRequests = 0;
  String? _error;
  ChatGptAnonRequirementsProbeResult? _androidRequirementsProbeResult;
  bool _androidRequirementsProbeInFlight = false;

  bool get isActive => _active;
  bool get isStarting => _starting;
  bool get providerEnabled => _providerEnabled;
  bool get hasSuccessfulTurn => _hasSuccessfulTurn;
  int get activeRequests => _activeRequests;
  int? get port => _port;
  String? get error => _error;
  bool get isAndroidPlatform => _isAndroid();
  bool get androidRequirementsProbeInFlight => _androidRequirementsProbeInFlight;
  ChatGptAnonRequirementsProbeResult? get androidRequirementsProbeResult => _androidRequirementsProbeResult;
  List<ChatGptAnonModel> get models => List.unmodifiable(_models);
  Map<String, dynamic>? get limitsSnapshot => _limits == null ? null : Map<String, dynamic>.from(_limits!);

  String get statusLabel {
    if (_starting) return 'Подключение к ChatGPT anonymous…';
    if (!_active) return 'Не запущено';
    if (_hasGenerationError && _providerEnabled) return 'Маршрут DSH зарегистрирован; последняя генерация завершилась ошибкой';
    if (_error case final error? when error.isNotEmpty) return error;
    if (_providerEnabled) {
      return _hasSuccessfulTurn
          ? 'Последняя генерация прошла успешно'
          : 'Маршрут DSH зарегистрирован; генерация ещё не проверена';
    }
    return 'Модели получены; осталось включить маршрут DSH';
  }

  Future<void> start() async {
    if (_active) return;
    if (_starting) throw StateError('ChatGPT anonymous bridge is already starting.');
    final backend = _ref.read(providerBackendProvider);
    if (backend == null || !backend.isLocal) {
      throw StateError('ChatGPT anonymous bridge requires the local DSH engine.');
    }
    _starting = true;
    _error = null;
    _hasGenerationError = false;
    notifyListeners();
    try {
      final preferences = await SharedPreferences.getInstance();
      _deviceId = preferences.getString('chatgpt_anon_device_id');
      if (_deviceId == null || _deviceId!.length < 16) {
        _deviceId = ChatGptAnonProtocol.newDeviceId();
        await preferences.setString('chatgpt_anon_device_id', _deviceId!);
      }
      _localKey = ChatGptAnonProtocol.newLocalKey();
      _utilityDeviceId ??= ChatGptAnonProtocol.newDeviceId();
      _client = _clientFactory();
      // Reference client uses one throwaway probe identity for catalogue,
      // utility translation and client-level limits. Keep catalogue discovery
      // off the persistent chat device ID; session limits still use _deviceId.
      _hasSuccessfulTurn = false;
      _models = await _client!.models(_utilityDeviceId!);
      if (_models.isEmpty) throw const ChatGptAnonProtocolException('empty_catalog', 'anonymous endpoint returned no models');
      _server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      _port = _server!.port;
      _subscription = _server!.listen(
        (request) => unawaited(_handleRequest(request)),
        onError: (Object error) { _error = 'Локальный ChatGPT bridge: $error'; notifyListeners(); },
      );
      _active = true;
    } catch (error) {
      await _stopServer();
      _error = _describeError(error);
      rethrow;
    } finally {
      _starting = false;
      notifyListeners();
    }
  }

  Future<void> refreshLimits() async {
    final client = _client;
    final deviceId = _deviceId;
    if (client == null || deviceId == null) throw StateError('ChatGPT anonymous bridge is not running.');
    try {
      _limits = await client.limits(deviceId);
      _error = null;
    } catch (error) {
      _error = _describeError(error);
      rethrow;
    }
    notifyListeners();
  }

  /// Runs one requirements-only request against the Android Anonymous host.
  /// It reuses the existing persistent DSH device id and never creates a new
  /// identity, sends a prompt, or submits challenge material.
  Future<ChatGptAnonRequirementsProbeResult> probeAndroidHostRequirements() async {
    if (!_isAndroid()) {
      throw StateError('Проверка Android Anonymous доступна только внутри Android-приложения DSH.');
    }
    if (_androidRequirementsProbeInFlight) {
      throw StateError('Проверка Android Anonymous уже выполняется.');
    }
    _androidRequirementsProbeInFlight = true;
    _androidRequirementsProbeResult = null;
    notifyListeners();

    ChatGptAnonClient? temporaryClient;
    try {
      final preferences = await SharedPreferences.getInstance();
      final deviceId = _deviceId ?? preferences.getString('chatgpt_anon_device_id');
      if (deviceId == null || deviceId.length < 16) {
        throw StateError(
          'Нет сохранённого DSH device id. Сначала один раз запусти ChatGPT Anonymous; проверка сама не создаёт новую identity.',
        );
      }
      final ChatGptAnonClient client;
      if (_client != null) {
        client = _client!;
      } else {
        final createdClient = _clientFactory();
        temporaryClient = createdClient;
        client = createdClient;
      }
      final result = await client.probeAndroidHostRequirements(deviceId);
      _androidRequirementsProbeResult = result;
      debugPrint(chatGptAnonRequirementsSafeDiagnostic(result));
      return result;
    } finally {
      temporaryClient?.close();
      _androidRequirementsProbeInFlight = false;
      notifyListeners();
    }
  }

  Future<void> enableProvider() async {
    final pendingRestore = _restoreInFlight;
    if (pendingRestore != null) await pendingRestore;
    if (!_active) await start();
    final backend = _ref.read(providerBackendProvider);
    if (backend == null || !backend.isLocal) throw StateError('Only the local DSH engine can use this loopback bridge.');
    final snapshot = await _ref.read(customProvidersProvider.future);
    await _saveProvider(existing: _findProvider(snapshot));
  }

  Future<void> _saveProvider({CustomProvider? existing}) async {
    final port = _port;
    final key = _localKey;
    if (port == null || key == null) throw StateError('Local ChatGPT bridge has not started.');
    final specs = [
      for (final model in _models)
        ProviderModelSpec(
          id: model.id,
          name: model.name == model.id ? null : model.name,
          contextWindow: model.contextWindow,
          maxTokens: _chatGptAnonModelsWithBoundedCompletion.contains(model.id)
              ? _chatGptAnonDshCompletionReservation
              : null,
          input: const ['text'],
        ),
    ];
    final actions = _ref.read(providerActionsProvider);
    final id = await actions.save(
      ProviderDraft(
        name: 'ChatGPT Anonymous (DSH)',
        api: ProviderApi.openaiCompletions,
        baseUrl: 'http://127.0.0.1:$port/v1',
        apiKey: key,
        models: specs,
      ),
      existing: existing,
    );
    _ref.invalidate(customProvidersProvider);
    final snapshot = await _ref.read(customProvidersProvider.future);
    final provider = snapshot?.byId(id);
    if (provider == null) throw StateError('DSH did not return the ChatGPT anonymous route.');
    final count = await actions.test(provider);
    if (count < 1) throw StateError('Local ChatGPT anonymous bridge returned no models to DSH.');
    _providerEnabled = true;
    _hasSuccessfulTurn = false;
    _hasGenerationError = false;
    _error = null;
    final defaultSelected = await _ensurePrimaryModel(id);
    if (!defaultSelected && _error == null) {
      _error = 'Anonymous зарегистрирован, но основной маршрут не выбран; выберите его вручную в настройках модели.';
    }
    notifyListeners();
  }

  /// Applies Anonymous as the new-chat default on first successful setup.
  /// Once initialized, a valid later selection made by the owner is preserved.
  Future<bool> _ensurePrimaryModel(String routeId) async {
    try {
      final preferences = await SharedPreferences.getInstance();
      _ref.invalidate(modelCatalogProvider);
      final catalog = await _ref.read(modelCatalogProvider.future);
      if (catalog == null) return false;
      final candidates = catalog.models.where((model) => model.provider == routeId).toList();
      if (candidates.isEmpty) return false;

      final settings = await _ref.read(engineSettingsProvider.future);
      if (settings == null || !canEditDefaultModel(settings)) return false;
      final initialized = preferences.getBool('chatgpt_anon_primary_route_selected') == true;
      final currentSelection = defaultModelSelection(settings);
      if (shouldPreserveChatGptAnonDefault(
        previouslyInitialized: initialized,
        currentSelectionValid: isValidModelSelection(catalog, currentSelection),
      )) {
        return true;
      }

      final model = candidates.where((entry) => entry.id == 'auto').firstOrNull ?? candidates.first;
      final selection = ModelSelection(
        provider: model.provider,
        model: model.id,
        reasoningEffort: startingEffort(model),
      );
      final editor = _ref.read(engineSettingsProvider.notifier).edit(settings);
      if (!editor.active) return false;
      final ok = await editor.write(
        defaultModelSettingsNs,
        defaultModelOps(selection),
        fields: defaultModelSelectionFields,
      );
      if (!ok || !editor.active) return false;
      await _ref.read(engineSettingsProvider.notifier).refresh();
      final confirmed = _ref.read(engineSettingsProvider).value;
      if (confirmed == null ||
          defaultModelSelection(confirmed)?.provider != routeId ||
          defaultModelSelection(confirmed)?.model != model.id) return false;
      await preferences.setBool('chatgpt_anon_primary_route_selected', true);
      return true;
    } catch (error) {
      // Provider registration remains usable even if host default settings are
      // unavailable; the route stays visible and can be selected manually.
      _error = 'Anonymous зарегистрирован, но выбор основного маршрута не подтверждён: $error';
      return false;
    }
  }

  Future<void> restoreIfConfigured() {
    final pending = _restoreInFlight;
    if (pending != null) return pending;
    late final Future<void> tracked;
    tracked = _restoreIfConfiguredImpl().whenComplete(() {
      if (identical(_restoreInFlight, tracked)) _restoreInFlight = null;
    });
    _restoreInFlight = tracked;
    return tracked;
  }

  Future<void> _restoreIfConfiguredImpl() async {
    if (_starting) return;
    try {
      final backend = _ref.read(providerBackendProvider);
      if (backend == null || !backend.isLocal) {
        if (_active) await _stopServer();
        _providerEnabled = false;
        return;
      }
      final snapshot = await _ref.read(customProvidersProvider.future);
      final existing = _findProvider(snapshot);
      if (existing == null) {
        if (_active) await _stopServer();
        _providerEnabled = false;
        return;
      }
      if (!_active) await start();
      // Rewrites a stale loopback port/key after engine or app restart.
      await _saveProvider(existing: existing);
    } catch (error) {
      _error = 'Не удалось восстановить ChatGPT Anonymous: ' + _describeError(error);
      notifyListeners();
    } finally {
      notifyListeners();
    }
  }

  Future<void> disableProvider() async {
    final pendingRestore = _restoreInFlight;
    if (pendingRestore != null) await pendingRestore;
    final snapshot = await _ref.read(customProvidersProvider.future);
    final existing = _findProvider(snapshot);
    if (existing != null) await _ref.read(providerActionsProvider).delete(existing);
    _providerEnabled = false;
    _hasSuccessfulTurn = false;
    _sessions.clear();
    await _stopServer();
    notifyListeners();
  }

  CustomProvider? _findProvider(ProvidersSnapshot? snapshot) {
    if (snapshot == null) return null;
    for (final provider in snapshot.providers) {
      if (provider.displayName == 'ChatGPT Anonymous (DSH)') return provider;
    }
    return null;
  }

  Future<void> _handleRequest(HttpRequest request) async {
    final response = request.response;
    try {
      if (request.method == 'OPTIONS') {
        response.statusCode = HttpStatus.noContent;
        response.headers.set('Access-Control-Allow-Origin', 'http://127.0.0.1');
        response.headers.set('Access-Control-Allow-Headers', 'Authorization, Content-Type, X-Deepseek-Harness-Session-Id');
        response.headers.set('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
        await response.close();
        return;
      }
      if (request.method == 'GET' && request.uri.path == '/health') {
        await _sendJson(response, HttpStatus.ok, {'status': _active ? 'ready' : 'stopped', 'models': _models.length, 'active_requests': _activeRequests});
        return;
      }
      if (!ChatGptAnonProtocol.authorized(request.headers.value(HttpHeaders.authorizationHeader), _localKey ?? '')) {
        await _sendJson(response, HttpStatus.unauthorized, {'error': {'message': 'Local ChatGPT bridge authorization failed.'}});
        return;
      }
      if (request.method == 'GET' && request.uri.path == '/v1/models') {
        await _sendJson(response, HttpStatus.ok, ChatGptAnonProtocol.modelsResponse(_models));
        return;
      }
      if (request.method == 'GET' && request.uri.path == '/v1/chat/history') {
        await _handleHistory(request);
        return;
      }
      if (request.method == 'POST' && request.uri.path == '/v1/translate') {
        await _handleTranslate(request);
        return;
      }
      if (request.method == 'POST' && request.uri.path == '/v1/chat/completions') {
        await _handleChat(request);
        return;
      }
      await _sendJson(response, HttpStatus.notFound, {'error': {'message': 'Unknown local ChatGPT bridge route.'}});
    } catch (error) {
      try { await _sendJson(response, HttpStatus.internalServerError, {'error': {'message': _describeError(error)}}); } catch (_) {}
    }
  }

  Future<void> _handleHistory(HttpRequest request) async {
    final response = request.response;
    final rawSessionId = request.headers.value('x-deepseek-harness-session-id');
    final session = _sessionFor(rawSessionId);
    if (session == null) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'A valid DSH conversation session header is required.'},
      });
      return;
    }
    if (session.busy) {
      await _sendJson(response, HttpStatus.conflict, {
        'error': {'message': 'A request is already active for this DSH conversation.'},
      });
      return;
    }
    final client = _client;
    final deviceId = _deviceId;
    if (client == null || deviceId == null) {
      await _sendJson(response, HttpStatus.serviceUnavailable, {
        'error': {'message': 'ChatGPT anonymous bridge is not active.'},
      });
      return;
    }
    session.busy = true;
    _activeRequests++;
    notifyListeners();
    try {
      await _restoreSessionState(session, rawSessionId, deviceId);
      final conversationId = session.conversationId;
      if (conversationId == null || conversationId.isEmpty) {
        await _sendJson(response, HttpStatus.notFound, {
          'error': {'message': 'No upstream conversation is stored for this DSH session.'},
        });
        return;
      }
      final detail = await client.conversation(
        deviceId: deviceId,
        conversationId: conversationId,
      );
      // The title control event may arrive before the history endpoint has
      // populated its detail response. Prefer the backend detail when present.
      final responseDetail = Map<String, Object?>.from(detail);
      if (responseDetail['title'] == null && session.title != null) {
        responseDetail['title'] = session.title;
      }
      // History is read-only: even an empty or partial transcript must not
      // mutate the last confirmed conversation cursor.
      await _sendJson(response, HttpStatus.ok, responseDetail);
    } catch (error) {
      final status = error is ChatGptAnonHttpException ? switch (error.status) {
        400 || 422 => HttpStatus.badRequest,
        401 => HttpStatus.unauthorized,
        403 => HttpStatus.forbidden,
        404 => HttpStatus.notFound,
        429 => HttpStatus.tooManyRequests,
        >= 500 => HttpStatus.badGateway,
        _ => HttpStatus.badGateway,
      } : HttpStatus.badGateway;
      await _sendJson(response, status, {'error': {'message': _describeError(error)}});
    } finally {
      session.busy = false;
      _activeRequests--;
      notifyListeners();
    }
  }

  Future<void> _handleTranslate(HttpRequest request) async {
    final response = request.response;
    Map<String, dynamic> body;
    try {
      final raw = await ChatGptAnonProtocol.readBoundedUtf8(
        request,
        maxBytes: 1024 * 1024,
        idleTimeout: const Duration(seconds: 30),
      );
      final decoded = jsonDecode(raw);
      if (decoded is! Map) throw const FormatException('request body must be an object');
      body = Map<String, dynamic>.from(decoded);
    } catch (error) {
      final status = error is TimeoutException
          ? HttpStatus.requestTimeout
          : error is ChatGptAnonProtocolException && error.code == 'request_too_large'
              ? HttpStatus.requestEntityTooLarge
              : HttpStatus.badRequest;
      await _sendJson(response, status, {'error': {'message': 'Invalid translation request: $error'}});
      return;
    }
    final text = body['text'];
    final target = body['target_language'];
    final source = body['source_language'];
    if (text is! String || text.trim().isEmpty || target is! String || target.trim().isEmpty ||
        (source != null && source is! String)) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'Translation requires non-empty text and target_language; source_language must be a string when supplied.'},
      });
      return;
    }
    final client = _client;
    final deviceId = _utilityDeviceId;
    if (client == null || deviceId == null) {
      await _sendJson(response, HttpStatus.serviceUnavailable, {'error': {'message': 'ChatGPT anonymous bridge is not active.'}});
      return;
    }
    try {
      final translated = await client.translate(
        deviceId: deviceId,
        text: text,
        targetLanguageCode: target,
        sourceLanguageCode: source as String?,
      );
      await _sendJson(response, HttpStatus.ok, {'translation': translated});
    } catch (error) {
      final status = error is ChatGptAnonHttpException ? switch (error.status) {
        400 || 422 => HttpStatus.badRequest,
        401 => HttpStatus.unauthorized,
        403 => HttpStatus.forbidden,
        429 => HttpStatus.tooManyRequests,
        _ => HttpStatus.badGateway,
      } : HttpStatus.badGateway;
      await _sendJson(response, status, {'error': {'message': _describeError(error)}});
    }
  }

  String _sessionStorageKey(String deviceId, String sessionId) =>
      'chatgpt_anon_session:$deviceId:${base64Url.encode(utf8.encode(sessionId))}';

  Future<void> _restoreSessionState(
    _ChatGptAnonSessionState state,
    String? sessionId,
    String deviceId,
  ) async {
    if (state.restored) return;
    state.restored = true;
    if (sessionId == null || sessionId.isEmpty) return;
    try {
      final preferences = await SharedPreferences.getInstance();
      final raw = preferences.getString(_sessionStorageKey(deviceId, sessionId));
      if (raw == null || raw.isEmpty) return;
      final decoded = jsonDecode(raw);
      if (decoded is! Map ||
          (decoded['version'] != 1 && decoded['version'] != 2 &&
              decoded['version'] != 3 && decoded['version'] != 4)) return;
      final conversationId = decoded['conversation_id'];
      final parentMessageId = decoded['parent_message_id'];
      state.jsonModeUsed = decoded['json_mode_used'] == true;
      state.title = decoded['title'] is String ? decoded['title'] as String : null;
      state.compactionFingerprint = decoded['compaction_fingerprint'] is String
          ? decoded['compaction_fingerprint'] as String
          : null;
      if (conversationId is String && conversationId.isNotEmpty &&
          parentMessageId is String && parentMessageId.isNotEmpty) {
        state.conversationId = conversationId;
        state.parentMessageId = parentMessageId;
      }
    } catch (_) {
      // A damaged or unavailable local cursor must not prevent a new chat.
      // It is intentionally not paired with a different device id.
    }
  }

  Future<void> _persistSessionState(
    _ChatGptAnonSessionState state,
    String? sessionId,
    String deviceId,
  ) async {
    if (sessionId == null || sessionId.isEmpty) return;
    try {
      final preferences = await SharedPreferences.getInstance();
      final key = _sessionStorageKey(deviceId, sessionId);
      final conversationId = state.conversationId;
      final parentMessageId = state.parentMessageId;
      if (conversationId == null || conversationId.isEmpty ||
          parentMessageId == null || parentMessageId.isEmpty) {
        await preferences.remove(key);
        return;
      }
      await preferences.setString(key, jsonEncode({
        'version': 4,
        'conversation_id': conversationId,
        'parent_message_id': parentMessageId,
        'json_mode_used': state.jsonModeUsed,
        if (state.title != null) 'title': state.title,
        if (state.compactionFingerprint != null)
          'compaction_fingerprint': state.compactionFingerprint,
      }));
    } catch (_) {
      // Persistence is best-effort; a local storage failure must not turn a
      // successfully completed upstream answer into a failed chat request.
    }
  }

  _ChatGptAnonSessionState? _sessionFor(String? rawId) {
    if (rawId == null || rawId.isEmpty || rawId.length > 128 || RegExp(r'[\r\n\0]').hasMatch(rawId)) return null;
    final existing = _sessions.remove(rawId);
    final state = existing ?? _ChatGptAnonSessionState();
    _sessions[rawId] = state;
    while (_sessions.length > 128) {
      String? oldest;
      for (final entry in _sessions.entries) {
        if (!entry.value.busy && entry.key != rawId) {
          oldest = entry.key;
          break;
        }
      }
      if (oldest == null) break;
      _sessions.remove(oldest);
    }
    return state;
  }

  Future<void> _handleChat(HttpRequest request) async {
    final response = request.response;
    Map<String, dynamic> body;
    try {
      final raw = await ChatGptAnonProtocol.readBoundedUtf8(
        request,
        maxBytes: 2 * 1024 * 1024,
        idleTimeout: const Duration(seconds: 30),
      );
      final decoded = jsonDecode(raw);
      if (decoded is! Map) throw const FormatException('request body must be an object');
      body = Map<String, dynamic>.from(decoded);
    } catch (error) {
      final status = error is TimeoutException
          ? HttpStatus.requestTimeout
          : error is ChatGptAnonProtocolException && error.code == 'request_too_large'
              ? HttpStatus.requestEntityTooLarge
              : HttpStatus.badRequest;
      await _sendJson(response, status, {'error': {'message': 'Invalid chat request: $error'}});
      return;
    }

    final requestPurpose = request.headers.value('x-dsh-request-purpose');
    if (requestPurpose != null && requestPurpose != 'compaction') {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'Unsupported DSH request purpose.'},
      });
      return;
    }
    final isCompactionRequest = requestPurpose == 'compaction';

    final String fullPrompt;
    final String lastUserMessage;
    final responseFormat = body['response_format'];
    try {
      fullPrompt = ChatGptAnonProtocol.normalizeMessages(body['messages'], allowToolHistory: isCompactionRequest);
      lastUserMessage = ChatGptAnonProtocol.lastUserMessage(body['messages']);
    } catch (error) {
      await _sendJson(response, HttpStatus.badRequest, {'error': {'message': error.toString()}});
      return;
    }
    final String attachmentText;
    try {
      attachmentText = ChatGptAnonProtocol.formatTextAttachments(body['text_attachments']);
    } catch (error) {
      await _sendJson(response, HttpStatus.badRequest, {'error': {'message': error.toString()}});
      return;
    }
    final tools = body['tools'];
    final toolChoice = body['tool_choice'];
    if (body.containsKey('tools') ||
        body.containsKey('tool_choice') ||
        body.containsKey('response_format')) {
      debugPrint('[ChatGPT Anonymous] DSH request shape: ${chatGptAnonRequestShapeDiagnostic(body)}');
    }
    // DSH's normal request builder offers optional tools with tool_choice=auto.
    // Anonymous is deliberately text-only: ignore those optional declarations,
    // but fail closed when DSH requires a tool call or sends malformed tool data.
    final hasOptionalToolOffers = tools is List &&
        tools.isNotEmpty &&
        (toolChoice == null || toolChoice == 'auto' || toolChoice == 'none');
    final malformedTools = tools != null && tools is! List;
    final requiresUnsupportedToolCall =
        toolChoice != null && toolChoice != 'auto' && toolChoice != 'none';
    final unsupportedResponseFormat = responseFormat != null &&
        !(responseFormat is Map &&
            const {'json_object', 'text'}.contains(responseFormat['type']));
    if (malformedTools || requiresUnsupportedToolCall || unsupportedResponseFormat) {
      await _sendJson(response, HttpStatus.badRequest, {'error': {'message': 'ChatGPT anonymous bridge supports text prompts only; required function tools and this response_format are not supported.'}});
      return;
    }
    if (!isCompactionRequest && hasOptionalToolOffers) {
      debugPrint('[ChatGPT Anonymous] Ignoring optional DSH function-tool offers; no tools are executed by this text-only route.');
    }
    final forceUseSearchRaw = body['force_use_search'];
    final forceUseToolsRaw = body['force_use_tools'];
    final forceUseCanvasRaw = body['force_use_canvas'];
    final thinkingEffortRaw = body['thinking_effort'];
    final serviceTierRaw = body['service_tier'];
    if ((forceUseSearchRaw != null && forceUseSearchRaw is! bool) ||
        (forceUseToolsRaw != null && forceUseToolsRaw is! bool) ||
        (forceUseCanvasRaw != null && forceUseCanvasRaw is! bool)) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'force_use_search, force_use_tools and force_use_canvas must be booleans when supplied.'},
      });
      return;
    }
    if (thinkingEffortRaw != null &&
        (thinkingEffortRaw is! String || !const ['standard', 'extended', 'max'].contains(thinkingEffortRaw))) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'thinking_effort must be one of: standard, extended, max.'},
      });
      return;
    }
    if (serviceTierRaw != null &&
        (serviceTierRaw is! String || !const ['standard', 'priority'].contains(serviceTierRaw))) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'service_tier must be one of: standard, priority.'},
      });
      return;
    }
    final forceUseSearch = forceUseSearchRaw as bool?;
    final forceUseTools = forceUseToolsRaw as bool?;
    final forceUseCanvas = forceUseCanvasRaw as bool?;
    final thinkingEffort = thinkingEffortRaw as String?;
    final serviceTier = serviceTierRaw as String?;
    final requestedModel = body['model'] is String ? body['model'] as String : 'auto';
    final model = ChatGptAnonProtocol.resolveModelAlias(requestedModel);
    if (model != 'auto' && !_models.any((entry) => entry.id == model)) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'Unknown ChatGPT anonymous model: ' + requestedModel + ' (resolved slug: ' + model + ')'},
      });
      return;
    }
    final client = _client;
    final deviceId = _deviceId;
    if (client == null || deviceId == null) {
      await _sendJson(response, HttpStatus.serviceUnavailable, {'error': {'message': 'ChatGPT anonymous bridge is not active.'}});
      return;
    }

    final rawSessionId = request.headers.value('x-deepseek-harness-session-id');
    final session = _sessionFor(rawSessionId);
    if (isCompactionRequest && session == null) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'A valid DSH conversation session header is required for compaction.'},
      });
      return;
    }
    if (session?.busy == true) {
      await _sendJson(response, HttpStatus.conflict, {'error': {'message': 'A request is already active for this DSH conversation.'}});
      return;
    }
    if (session != null) {
      // Set busy before awaiting storage so two concurrent requests cannot
      // both restore and advance the same upstream cursor.
      session.busy = true;
      await _restoreSessionState(session, rawSessionId, deviceId);
    }
    final compactionFingerprint = isCompactionRequest
        ? null
        : ChatGptAnonProtocol.compactionFingerprint(body['messages']);
    if (!isCompactionRequest && session != null &&
        compactionFingerprint != session.compactionFingerprint) {
      // A new DSH checkpoint means its durable surface no longer matches the
      // upstream conversation. Clear the old cursor before sending full history.
      session.conversationId = null;
      session.parentMessageId = null;
      session.title = null;
      await _persistSessionState(session, rawSessionId, deviceId);
    }
    // Keep the last confirmed upstream cursor until the new turn completes.
    // The reference session implementation rolls back all staged state on
    // failure; dropping these IDs here would silently fork the next DSH turn.
    final previousConversationId = session?.conversationId;
    final previousParentMessageId = session?.parentMessageId;
    final previousJsonModeUsed = session?.jsonModeUsed ?? false;
    final previousTitle = session?.title;
    final previousCompactionFingerprint = session?.compactionFingerprint;
    final continuing = !isCompactionRequest &&
        session?.conversationId != null && session?.parentMessageId != null;
    final selectedPrompt = continuing ? lastUserMessage : fullPrompt;
    final promptWithAttachments = attachmentText.isEmpty
        ? selectedPrompt
        : attachmentText + '\n\n' + selectedPrompt;
    final jsonMode = responseFormat is Map && responseFormat['type'] == 'json_object';
    final String prompt = isCompactionRequest
        ? promptWithAttachments
        : jsonMode
            ? promptWithAttachments + '\n\nSYSTEM: Respond with valid JSON only. Do not use markdown fences or add prose.'
            : previousJsonModeUsed
                ? promptWithAttachments + '\n\nSYSTEM: Stop answering in JSON. Reply in ordinary prose from now on, unless I ask for JSON again.'
                : promptWithAttachments;
    final id = 'chatcmpl-' + DateTime.now().microsecondsSinceEpoch.toString();
    final streamMode = body['stream'] == true;
    final abort = Completer<void>();
    var responseStarted = false;
    var output = '';
    var actualModel = model;
    var finishReason = 'stop';
    var citations = <ChatGptAnonCitation>[];
    var sessionStateCommitted = false;
    _activeRequests++;
    notifyListeners();
    unawaited(response.done.then<void>((_) {}, onError: (Object _) {
      if (!abort.isCompleted) abort.complete();
    }));
    try {
      Future<void> beginStream() async {
        if (responseStarted) return;
        response.statusCode = HttpStatus.ok;
        response.headers.contentType = ContentType('text', 'event-stream', charset: 'utf-8');
        response.headers.set('Cache-Control', 'no-cache');
        response.headers.set('Connection', 'keep-alive');
        response.bufferOutput = false;
        responseStarted = true;
        response.write(ChatGptAnonProtocol.sseFrame(ChatGptAnonProtocol.chunk(id: id, model: model, delta: const {'role': 'assistant'})));
        await response.flush();
      }
      await for (final event in client.send(
        deviceId: deviceId,
        model: model,
        prompt: prompt,
        abortTrigger: abort.future,
        conversationId: continuing ? session?.conversationId : null,
        parentMessageId: continuing ? session?.parentMessageId : null,
        forceUseSearch: forceUseSearch,
        forceUseTools: forceUseTools,
        forceUseCanvas: forceUseCanvas,
        thinkingEffort: thinkingEffort,
        serviceTier: serviceTier,
      )) {
        if (event.limitsSnapshot != null) {
          _limits = event.limitsSnapshot;
          notifyListeners();
        }
        if (event.citations != null) {
          citations = event.citations!;
        }
        if (event.title != null && session != null && !isCompactionRequest) {
          session.title = event.title;
        }
        if (session != null && !isCompactionRequest) {
          if (event.conversationId != null) session.conversationId = event.conversationId;
          if (event.assistantMessageId != null) session.parentMessageId = event.assistantMessageId;
        }
        if (event.actualModel != null) actualModel = event.actualModel!;
        if (event.finishReason != null) finishReason = event.finishReason!;
        if (event.isReset) {
          if (streamMode && !jsonMode && output.isNotEmpty) {
            throw const ChatGptAnonProtocolException('response_rewritten', 'upstream rewrote already-streamed text; OpenAI deltas cannot retract prior tokens');
          }
          output = event.text;
          if (streamMode && !jsonMode && output.isNotEmpty) {
            await beginStream();
            response.write(ChatGptAnonProtocol.sseFrame(ChatGptAnonProtocol.chunk(id: id, model: actualModel, delta: {'content': output})));
            await response.flush();
          }
        } else if (event.text.isNotEmpty) {
          output += event.text;
          if (streamMode && !jsonMode) {
            await beginStream();
            response.write(ChatGptAnonProtocol.sseFrame(ChatGptAnonProtocol.chunk(id: id, model: actualModel, delta: {'content': event.text})));
            await response.flush();
          }
        }
      }
      if (output.isEmpty) throw const ChatGptAnonProtocolException('empty_reply', 'ChatGPT anonymous returned no assistant text');
      final citationSuffix = jsonMode || isCompactionRequest
          ? ''
          : ChatGptAnonProtocol.formatCitations(citations);
      if (citationSuffix.isNotEmpty) {
        output += citationSuffix;
        if (streamMode) {
          await beginStream();
          response.write(ChatGptAnonProtocol.sseFrame(
            ChatGptAnonProtocol.chunk(id: id, model: actualModel, delta: {'content': citationSuffix}),
          ));
          await response.flush();
        }
      }
      if (session != null && !isCompactionRequest) {
        if (session.conversationId == null || session.parentMessageId == null) {
          session.conversationId = null;
          session.parentMessageId = null;
        }
        session.jsonModeUsed = jsonMode;
        session.compactionFingerprint = compactionFingerprint;
        await _persistSessionState(session, rawSessionId, deviceId);
      }
      // The upstream turn is committed even if local JSON decoding later fails.
      sessionStateCommitted = true;
      if (jsonMode) output = ChatGptAnonProtocol.decodeJsonReply(output);
      if (streamMode) {
        if (jsonMode) {
          await beginStream();
          response.write(ChatGptAnonProtocol.sseFrame(
            ChatGptAnonProtocol.chunk(id: id, model: actualModel, delta: {'content': output}),
          ));
          await response.flush();
        }
        response.write(ChatGptAnonProtocol.sseFrame(ChatGptAnonProtocol.chunk(id: id, model: actualModel, delta: const {}, finishReason: finishReason)));
        response.write('data: [DONE]\n\n');
        await response.close();
        responseStarted = true;
      } else {
        await _sendJson(response, HttpStatus.ok, ChatGptAnonProtocol.completion(id: id, model: actualModel, text: output, finishReason: finishReason));
      }
      if (!isCompactionRequest) {
        _hasSuccessfulTurn = true;
        _hasGenerationError = false;
        _error = null;
      }
    } catch (error) {
      if (session != null && !sessionStateCommitted) {
        session.conversationId = previousConversationId;
        session.parentMessageId = previousParentMessageId;
        session.jsonModeUsed = previousJsonModeUsed;
        session.title = previousTitle;
        session.compactionFingerprint = previousCompactionFingerprint;
        // A failed turn must not publish a title that came from its partial stream.
        // Restore the last confirmed title alongside the conversation cursor.
      }
      final cancelled = error is ChatGptAnonProtocolException && error.code == 'cancelled';
      if (!cancelled && !isCompactionRequest) {
        _hasSuccessfulTurn = false;
        _hasGenerationError = true;
        _error = _describeError(error);
        notifyListeners();
      }
      if (!abort.isCompleted) abort.complete();
      if (streamMode && responseStarted) {
        try {
          response.write(ChatGptAnonProtocol.sseFrame({'error': {'message': _describeError(error)}}));
          response.write('data: [DONE]\n\n');
          await response.close();
        } catch (_) {}
      } else if (!responseStarted) {
        final status = error is ChatGptAnonHttpException ? switch (error.status) {
          400 || 422 => HttpStatus.badRequest,
          401 => HttpStatus.unauthorized,
          403 => HttpStatus.forbidden,
          429 => HttpStatus.tooManyRequests,
          _ => HttpStatus.badGateway,
        } : HttpStatus.badGateway;
        try { await _sendJson(response, status, {'error': {'message': _describeError(error)}}); } catch (_) {}
      }
    } finally {
      if (session != null) session.busy = false;
      if (!abort.isCompleted) abort.complete();
      _activeRequests--;
      notifyListeners();
    }
  }

  Future<void> _sendJson(HttpResponse response, int status, Object body) async {
    response.statusCode = status;
    response.headers.contentType = ContentType.json;
    response.write(jsonEncode(body));
    await response.close();
  }

  String _describeError(Object error) {
    if (error is ChatGptAnonHttpException) {
      if (error.status == 403 && error.code == 'unusual_activity') {
        return 'Anonymous endpoint rejected this request as unusual activity (HTTP 403); this is an upstream unusual-activity restriction, not a local DSH quota or transport failure. ' + error.detail;
      }
      if (error.status == 403) return 'Endpoint rejected the honest DSH client (HTTP 403). No official-app identity or attestation spoofing is attempted. ' + error.detail;
      if (error.status == 429) return 'Anonymous endpoint rate limit (HTTP 429). ' + error.detail;
      return 'Anonymous endpoint HTTP ' + error.status.toString() + ' (' + error.code + '). ' + error.detail;
    }
    if (error is ChatGptAnonProtocolException) {
      if (error.code == 'no_available_models') {
        return 'Anonymous каталог получен, но сервер не объявил ни одной доступной версии модели (versions.enabled).';
      }
      return error.code + ': ' + error.message;
    }
    return error.toString();
  }

  Future<void> _stopServer() async {
    await _subscription?.cancel();
    _subscription = null;
    await _server?.close(force: true);
    _server = null;
    _port = null;
    _localKey = null;
    _active = false;
    _client?.close();
    _client = null;
  }

  @override
  void dispose() {
    unawaited(_stopServer());
    super.dispose();
  }
}
