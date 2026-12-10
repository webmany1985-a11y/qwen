import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:dsh_client/dsh_client.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/legacy.dart' show ChangeNotifierProvider;
import 'package:webview_flutter/webview_flutter.dart';

import '../state/providers_state.dart';
import 'qwen_chat_web_protocol.dart';

final qwenChatWebRuntimeProvider =
    ChangeNotifierProvider<QwenChatWebRuntime>((ref) => QwenChatWebRuntime(ref));

/// Local, loopback-only adapter from DSH OpenAI Chat Completions to the
/// ordinary visible Qwen Chat page. It never reads WebView cookies or tokens.
class QwenChatWebRuntime extends ChangeNotifier {
  QwenChatWebRuntime(this._ref);

  final Ref _ref;
  WebViewController? _webView;
  HttpServer? _server;
  StreamSubscription<HttpRequest>? _serverSubscription;
  final Map<String, StreamController<Map<String, dynamic>>> _pending = {};

  String? _apiKey;
  String? _providerId;
  int? _port;
  bool _active = false;
  bool _starting = false;
  bool _visible = false;
  bool _busy = false;
  bool _panelDismissed = false;
  bool _pageReady = false;
  bool _providerEnabled = false;
  bool _restoring = false;
  Completer<void>? _pageLoadCompleter;
  String? _error;

  bool get isActive => _active;
  bool get isStarting => _starting;
  bool get isVisible => _visible;
  bool get isBusy => _busy;
  bool get isPanelVisible => _busy && !_visible && !_panelDismissed;
  bool get isPageReady => _pageReady;
  bool get providerEnabled => _providerEnabled;
  String? get error => _error;
  int? get port => _port;
  String? get providerId => _providerId;

  String get statusLabel {
    if (_starting) return 'Запуск локального шлюза…';
    if (!_active) return 'Не запущено';
    if (_error != null && _error!.isNotEmpty) return _error!;
    if (!_pageReady) return 'Qwen Chat ещё не готов к запросам';
    if (_providerEnabled) return 'Подключено к DSH';
    return 'Страница Qwen готова — осталось подключить модель';
  }

  void attachController(WebViewController controller) {
    _webView = controller;
  }

  void onPageFinished(String url) {
    final uri = Uri.tryParse(url);
    final completer = _pageLoadCompleter;
    if (uri != null && (uri.scheme == 'https' || uri.scheme == 'http') &&
        completer != null && !completer.isCompleted) {
      completer.complete();
    }
    notifyListeners();
  }

  void setPageError(String message) {
    _error = message;
    notifyListeners();
  }

  void show() {
    _visible = true;
    _panelDismissed = false;
    notifyListeners();
  }

  void hide() {
    _visible = false;
    _panelDismissed = true;
    notifyListeners();
  }

  void dismissPanel() {
    _panelDismissed = true;
    notifyListeners();
  }

  Future<void> openSession() async {
    show();
    try {
      await start();
    } catch (_) {
      hide();
      rethrow;
    }
  }

  Future<void> start() async {
    if (_active) return;
    final controller = _webView;
    if (controller == null) {
      throw StateError('Qwen WebView host is not mounted.');
    }
    _starting = true;
    _error = null;
    notifyListeners();
    try {
      _apiKey = _newLocalKey();
      _server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      _port = _server!.port;
      _serverSubscription = _server!.listen(
        (request) => unawaited(_handleRequest(request)),
        onError: (Object error) => setPageError('Локальный шлюз: $error'),
      );
      _active = true;
      _pageLoadCompleter = Completer<void>();
      await controller.loadRequest(Uri.parse('https://chat.qwen.ai'));
      await _pageLoadCompleter!.future.timeout(const Duration(seconds: 45));
      await checkPageReady();
    } catch (error) {
      await _stopServer();
      _error = 'Не удалось запустить Qwen WebView: $error';
      rethrow;
    } finally {
      _starting = false;
      notifyListeners();
    }
  }

  /// Restores an already-enabled provider after app restart. The browser
  /// cookie jar remains in Android WebView; only the local bridge key/port
  /// are rotated and written to the local engine's credential vault.
  Future<void> restoreIfConfigured() async {
    if (_active || _restoring) return;
    final backend = _ref.read(providerBackendProvider);
    if (backend == null || !backend.isLocal) return;
    _restoring = true;
    try {
      final snapshot = await _ref.read(customProvidersProvider.future);
      final existing = _findProvider(snapshot);
      if (existing == null) return;
      await start();
      await _saveProvider(existing: existing);
    } catch (error) {
      _error = 'Не удалось восстановить Qwen Chat: $error';
      notifyListeners();
    } finally {
      _restoring = false;
    }
  }

  Future<bool> checkPageReady() async {
    final controller = _webView;
    if (controller == null || !_active) return false;
    try {
      final result = await controller.runJavaScriptReturningResult(
        QwenChatWebProtocol.statusScript,
      );
      final status = result.toString().replaceAll('"', '').trim();
      _pageReady = status == 'ready';
      _error = switch (status) {
        'ready' => null,
        'challenge' => 'Qwen просит пройти проверку вручную в открытом окне.',
        _ => 'Войдите в Qwen Chat или дождитесь появления поля ввода.',
      };
      notifyListeners();
      return _pageReady;
    } catch (error) {
      _error = 'Не удалось проверить состояние страницы Qwen: $error';
      notifyListeners();
      return false;
    }
  }

  Future<void> enableProvider() async {
    if (!_active) await start();
    if (!_pageReady) {
      final pageReady = await checkPageReady();
      if (!pageReady) {
        throw StateError(_error ?? 'Поле ввода Qwen Chat ещё не готово.');
      }
    }
    final backend = _ref.read(providerBackendProvider);
    if (backend == null || !backend.isLocal) {
      throw StateError('Qwen Chat Web bridge работает только с локальным DSH engine.');
    }
    final snapshot = await _ref.read(customProvidersProvider.future);
    await _saveProvider(existing: _findProvider(snapshot));
  }

  Future<void> _saveProvider({CustomProvider? existing}) async {
    final port = _port;
    final key = _apiKey;
    if (port == null || key == null) {
      throw StateError('Локальный Qwen шлюз ещё не запущен.');
    }
    final actions = _ref.read(providerActionsProvider);
    final id = await actions.save(
      ProviderDraft(
        name: 'Qwen Chat Web',
        api: ProviderApi.openaiCompletions,
        baseUrl: 'http://127.0.0.1:$port/v1',
        apiKey: key,
        models: const [
          ProviderModelSpec(
            id: QwenChatWebProtocol.modelId,
            name: QwenChatWebProtocol.modelName,
          ),
        ],
      ),
      existing: existing,
    );
    _ref.invalidate(customProvidersProvider);
    final snapshot = await _ref.read(customProvidersProvider.future);
    final provider = snapshot?.byId(id);
    if (provider == null) {
      throw StateError('DSH не вернул созданный маршрут Qwen Chat Web.');
    }
    final modelCount = await actions.test(provider);
    if (modelCount < 1) {
      throw StateError('Локальный Qwen шлюз не прошёл проверку /models.');
    }
    _providerId = id;
    _providerEnabled = true;
    _error = null;
    notifyListeners();
  }

  Future<void> disableProvider() async {
    final snapshot = await _ref.read(customProvidersProvider.future);
    final provider = _findProvider(snapshot);
    if (provider != null) {
      await _ref.read(providerActionsProvider).delete(provider);
    }
    _providerEnabled = false;
    _providerId = null;
    notifyListeners();
  }

  CustomProvider? _findProvider(ProvidersSnapshot? snapshot) {
    if (snapshot == null) return null;
    for (final provider in snapshot.providers) {
      if (provider.displayName == 'Qwen Chat Web') return provider;
    }
    return null;
  }

  void handleJavaScriptMessage(String message) {
    Object? decoded;
    try {
      decoded = jsonDecode(message);
    } catch (_) {
      return;
    }
    if (decoded is! Map) return;
    final event = Map<String, dynamic>.from(decoded);
    final id = event['id'];
    if (id is! String) return;
    final stream = _pending[id];
    if (stream == null || stream.isClosed) return;
    stream.add(event);
    final type = event['type'];
    if (type == 'done' || type == 'error' || type == 'cancelled') {
      unawaited(stream.close());
    }
  }

  Future<void> _handleRequest(HttpRequest request) async {
    final response = request.response;
    try {
      if (request.method == 'OPTIONS') {
        response.statusCode = HttpStatus.noContent;
        response.headers.set('Access-Control-Allow-Origin', 'http://127.0.0.1');
        response.headers.set('Access-Control-Allow-Headers', 'Authorization, Content-Type');
        response.headers.set('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
        await response.close();
        return;
      }
      if (request.method == 'GET' && request.uri.path == '/health') {
        await _sendJson(response, HttpStatus.ok, {
          'status': _active ? 'ready' : 'stopped',
          'page_ready': _pageReady,
          'busy': _busy,
        });
        return;
      }
      if (!QwenChatWebProtocol.authorized(
        request.headers.value(HttpHeaders.authorizationHeader),
        _apiKey ?? '',
      )) {
        await _sendJson(response, HttpStatus.unauthorized, {
          'error': {'message': 'Local Qwen bridge authorization failed.'},
        });
        return;
      }
      if (request.method == 'GET' && request.uri.path == '/v1/models') {
        await _sendJson(response, HttpStatus.ok, QwenChatWebProtocol.modelsResponse());
        return;
      }
      if (request.method == 'POST' && request.uri.path == '/v1/chat/completions') {
        await _handleChat(request);
        return;
      }
      await _sendJson(response, HttpStatus.notFound, {
        'error': {'message': 'Unknown local Qwen bridge route.'},
      });
    } catch (error) {
      try {
        await _sendJson(response, HttpStatus.internalServerError, {
          'error': {'message': 'Local Qwen bridge failed: $error'},
        });
      } catch (_) {}
    }
  }

  Future<void> _handleChat(HttpRequest request) async {
    final response = request.response;
    if (_busy) {
      await _sendJson(response, HttpStatus.tooManyRequests, {
        'error': {'message': 'Qwen Chat Web bridge already has an active request.'},
      });
      return;
    }
    final controller = _webView;
    if (!_active || controller == null) {
      await _sendJson(response, HttpStatus.serviceUnavailable, {
        'error': {'message': 'Open the Qwen Chat Web session first.'},
      });
      return;
    }

    Map<String, dynamic> body;
    try {
      final raw = await utf8.decoder.bind(request).join();
      final decoded = jsonDecode(raw);
      if (decoded is! Map) throw const FormatException('request body must be an object');
      body = Map<String, dynamic>.from(decoded);
    } catch (error) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'Invalid chat request: $error'},
      });
      return;
    }

    final String prompt;
    try {
      prompt = QwenChatWebProtocol.normalizeMessages(body['messages']);
    } catch (error) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': error.toString()},
      });
      return;
    }

    final pageStatus = await _pageStatus();
    _pageReady = pageStatus == 'ready';
    _error = switch (pageStatus) {
      'ready' => null,
      'challenge' => 'Qwen просит пройти проверку вручную в открытом окне.',
      _ => 'Войдите в Qwen Chat или дождитесь появления поля ввода.',
    };
    notifyListeners();
    if (pageStatus != 'ready') {
      _visible = true;
      _panelDismissed = false;
      notifyListeners();
      final status = pageStatus == 'challenge'
          ? HttpStatus.forbidden
          : HttpStatus.unauthorized;
      await _sendJson(response, status, {
        'error': {
          'message': pageStatus == 'challenge'
              ? 'Complete the Qwen browser check manually, then retry.'
              : 'Sign in to Qwen Chat in the visible WebView, then retry.',
        },
      });
      return;
    }
    _pageReady = true;

    final id = 'chatcmpl-' + DateTime.now().microsecondsSinceEpoch.toString();
    final model = body['model'] is String
        ? body['model'] as String
        : QwenChatWebProtocol.modelId;
    if (model != QwenChatWebProtocol.modelId) {
      await _sendJson(response, HttpStatus.badRequest, {
        'error': {'message': 'Choose the Qwen Chat Web current-selection model alias.'},
      });
      return;
    }
    final streamMode = body['stream'] == true;
    final events = StreamController<Map<String, dynamic>>.broadcast(sync: true);
    _pending[id] = events;
    final iterator = StreamIterator<Map<String, dynamic>>(events.stream);
    _busy = true;
    _panelDismissed = false;
    notifyListeners();

    var responseStarted = false;
    final output = StringBuffer();
    try {
      unawaited(response.done.then<void>((_) {}, onError: (Object _) {
        _cancelRequest(id);
      }));
      await controller.runJavaScript(
        QwenChatWebProtocol.buildAutomationScript(id: id, prompt: prompt),
      );
      final hasFirst = await iterator
          .moveNext()
          .timeout(const Duration(seconds: 30), onTimeout: () => false);
      if (!hasFirst) {
        await _sendJson(response, HttpStatus.gatewayTimeout, {
          'error': {'message': 'Qwen Chat did not start responding in time.'},
        });
        return;
      }
      final first = iterator.current;
      if (first['type'] == 'error') {
        await _sendBridgeError(response, first);
        return;
      }
      if (first['type'] != 'started') {
        await _sendJson(response, HttpStatus.badGateway, {
          'error': {'message': 'Unexpected Qwen WebView event.'},
        });
        return;
      }

      if (streamMode) {
        response.statusCode = HttpStatus.ok;
        response.headers.contentType = ContentType('text', 'event-stream', charset: 'utf-8');
        response.headers.set('Cache-Control', 'no-cache');
        response.headers.set('Connection', 'keep-alive');
        response.bufferOutput = false;
        responseStarted = true;
        response.write(QwenChatWebProtocol.sseFrame(
          QwenChatWebProtocol.chunk(
            id: id,
            model: model,
            delta: const {'role': 'assistant'},
          ),
        ));
        await response.flush();
      }

      var finished = false;
      while (await iterator.moveNext()) {
        final event = iterator.current;
        switch (event['type']) {
          case 'delta':
            final delta = event['text'];
            if (delta is String && delta.isNotEmpty) {
              output.write(delta);
              if (streamMode) {
                response.write(QwenChatWebProtocol.sseFrame(
                  QwenChatWebProtocol.chunk(
                    id: id,
                    model: model,
                    delta: {'content': delta},
                  ),
                ));
                await response.flush();
              }
            }
            break;
          case 'done':
            finished = true;
            break;
          case 'cancelled':
            finished = true;
            break;
          case 'error':
            if (streamMode) {
              response.write(QwenChatWebProtocol.sseFrame({
                'error': {'message': event['message'] ?? 'Qwen Chat UI failed.'},
              }));
              response.write('data: [DONE]\n\n');
              await response.close();
              responseStarted = true;
            } else {
              await _sendBridgeError(response, event);
            }
            return;
        }
        if (finished) break;
      }

      if (!finished || output.isEmpty) {
        if (streamMode) {
          response.write(QwenChatWebProtocol.sseFrame({
            'error': {'message': 'Qwen Chat returned no response text.'},
          }));
          response.write('data: [DONE]\n\n');
          await response.close();
          responseStarted = true;
        } else {
          await _sendJson(response, HttpStatus.badGateway, {
            'error': {'message': 'Qwen Chat returned no response text.'},
          });
        }
        return;
      }

      if (streamMode) {
        response.write(QwenChatWebProtocol.sseFrame(
          QwenChatWebProtocol.chunk(
            id: id,
            model: model,
            delta: const {},
            finishReason: 'stop',
          ),
        ));
        response.write('data: [DONE]\n\n');
        await response.close();
        responseStarted = true;
      } else {
        await _sendJson(
          response,
          HttpStatus.ok,
          QwenChatWebProtocol.completion(
            id: id,
            model: model,
            text: output.toString(),
          ),
        );
      }
    } catch (error) {
      _cancelRequest(id);
      if (!responseStarted) {
        try {
          await _sendJson(response, HttpStatus.badGateway, {
            'error': {'message': 'Qwen Chat WebView request failed: $error'},
          });
        } catch (_) {}
      }
    } finally {
      await iterator.cancel();
      _pending.remove(id);
      if (!events.isClosed) await events.close();
      _busy = false;
      notifyListeners();
    }
  }

  Future<void> _sendBridgeError(
    HttpResponse response,
    Map<String, dynamic> event,
  ) async {
    final code = event['code']?.toString() ?? 'qwen_ui_error';
    final status = switch (code) {
      'not_logged_in' => HttpStatus.unauthorized,
      'challenge_required' => HttpStatus.forbidden,
      'rate_limited' => HttpStatus.tooManyRequests,
      'generation_timeout' => HttpStatus.gatewayTimeout,
      _ => HttpStatus.badGateway,
    };
    await _sendJson(response, status, {
      'error': {
        'message': event['message']?.toString() ?? 'Qwen Chat UI request failed.',
        'code': code,
      },
    });
  }

  Future<String> _pageStatus() async {
    final controller = _webView;
    if (controller == null) return 'login';
    try {
      final result = await controller.runJavaScriptReturningResult(
        QwenChatWebProtocol.statusScript,
      );
      return result.toString().replaceAll('"', '').trim();
    } catch (_) {
      return 'login';
    }
  }

  void _cancelRequest(String id) {
    final controller = _webView;
    if (controller == null) return;
    unawaited(controller.runJavaScript(
      'if (window.__dshQwenCancel) window.__dshQwenCancel(' +
          jsonEncode(id) +
          ');',
    ).catchError((Object _) {}));
  }

  Future<void> _sendJson(
    HttpResponse response,
    int status,
    Object body,
  ) async {
    response.statusCode = status;
    response.headers.contentType = ContentType.json;
    response.write(jsonEncode(body));
    await response.close();
  }

  String _newLocalKey() {
    final random = Random.secure();
    final bytes = List<int>.generate(32, (_) => random.nextInt(256));
    return base64Url.encode(bytes).replaceAll('=', '');
  }

  Future<void> _stopServer() async {
    await _serverSubscription?.cancel();
    _serverSubscription = null;
    await _server?.close(force: true);
    _server = null;
    _port = null;
    _apiKey = null;
    _active = false;
  }

  @override
  void dispose() {
    unawaited(_stopServer());
    for (final stream in _pending.values) {
      if (!stream.isClosed) unawaited(stream.close());
    }
    _pending.clear();
    super.dispose();
  }
}
