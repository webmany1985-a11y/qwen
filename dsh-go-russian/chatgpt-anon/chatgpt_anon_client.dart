import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import 'chatgpt_anon_protocol.dart';

class ChatGptAnonHttpException implements Exception {
  const ChatGptAnonHttpException(this.status, this.code, this.detail);
  final int status;
  final String code;
  final String detail;
  @override
  String toString() => 'ChatGPT anonymous HTTP $status ($code): $detail';
}

class ChatGptAnonClient {
  ChatGptAnonClient({http.Client? client, this.connectTimeout = const Duration(seconds: 10), this.idleTimeout = const Duration(seconds: 60)}) : _client = client ?? http.Client();

  final http.Client _client;
  final Duration connectTimeout;
  final Duration idleTimeout;

  Map<String, String> _headers(
    String deviceId, {
    required String targetPath,
    bool streaming = false,
  }) => {
    'OAI-Device-Id': deviceId,
    'X-OpenAI-Target-Path': targetPath,
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': streaming ? 'text/event-stream, application/json' : 'application/json',
    if (streaming) ...{
      'Cache-Control': 'no-cache',
      // These are per-request trace identifiers, not device or app identity.
      // Keep them distinct for each turn; never synthesize Sentinel or
      // Play Integrity evidence.
      'oai-session-id': ChatGptAnonProtocol.newDeviceId(),
      'x-oai-convo-session-id': ChatGptAnonProtocol.newDeviceId(),
      'x-oai-turn-trace-id': ChatGptAnonProtocol.newDeviceId(),
    },
  };

  Object? _decodeJsonResponse(String body, String context) {
    try {
      return jsonDecode(body);
    } on FormatException catch (error) {
      final excerpt = body.substring(0, body.length.clamp(0, 300).toInt());
      throw ChatGptAnonProtocolException(
        'malformed_${context}_json',
        'response body is not valid JSON: $excerpt (${error.message})',
      );
    }
  }

  Future<List<ChatGptAnonModel>> models(String deviceId) async {
    final response = await _client.get(Uri.https('android.chat.openai.com', '/backend-anon/models'), headers: _headers(deviceId, targetPath: '/backend-anon/models')).timeout(idleTimeout);
    if (response.statusCode != 200) throw _error(response.statusCode, response.body);
    final decoded = _decodeJsonResponse(response.body, 'models');
    if (decoded is! Map || decoded['models'] is! List) throw const ChatGptAnonProtocolException('invalid_models', 'models response must contain a models array');
    final parsed = [for (final item in decoded['models'] as List) if (ChatGptAnonModel.fromJson(item) case final model?) model];
    // The top-level enable_infer flag is not the model-picker availability
    // contract: the live catalogue currently sets it false even for the
    // enabled Auto and GPT-6 versions. Use the explicit versions.enabled/slugs
    // metadata when the server provides it; older catalogues without versions
    // retain the historical all-models fallback.
    final rawVersions = decoded['versions'];
    if (rawVersions is List) {
      final enabledSlugs = <String>{};
      var hasVersionEligibility = false;
      for (final rawVersion in rawVersions) {
        if (rawVersion is! Map || rawVersion['enabled'] is! bool) continue;
        hasVersionEligibility = true;
        if (rawVersion['enabled'] != true || rawVersion['slugs'] is! List) continue;
        for (final slug in rawVersion['slugs'] as List) {
          if (slug is String && slug.isNotEmpty) enabledSlugs.add(slug);
        }
      }
      if (hasVersionEligibility) {
        final available = parsed.where((model) => enabledSlugs.contains(model.id)).toList();
        if (parsed.isNotEmpty && available.isEmpty) {
          throw ChatGptAnonProtocolException(
            'no_available_models',
            'anonymous catalogue returned ${parsed.length} models but no enabled version slug matched them',
          );
        }
        return available;
      }
    }
    return parsed;
  }

  Future<Map<String, dynamic>> limits(String deviceId) async {
    final response = await _client.post(
      Uri.https('android.chat.openai.com', '/backend-anon/conversation/init'),
      headers: {..._headers(deviceId, targetPath: '/backend-anon/conversation/init'), 'Content-Type': 'application/json'},
      body: jsonEncode({'conversation_mode_kind': 'primary_assistant'}),
    ).timeout(idleTimeout);
    if (response.statusCode != 200) throw _error(response.statusCode, response.body);
    final decoded = _decodeJsonResponse(response.body, 'limits');
    if (decoded is! Map) throw const ChatGptAnonProtocolException('invalid_limits', 'limits response must be an object');
    return Map<String, dynamic>.from(decoded);
  }

  /// Fetches a conversation created by this same anonymous device.
  /// Anonymous conversations are not listable and another device may receive
  /// 404; callers must preserve their local history if this fetch fails.
  Future<Map<String, Object?>> conversation({
    required String deviceId,
    required String conversationId,
  }) async {
    if (conversationId.isEmpty ||
        conversationId.length > 128 ||
        !RegExp(r'^[A-Za-z0-9_-]+
  /// This is a separate utility request, not a chat-completion turn.
  Future<String> translate({
    required String deviceId,
    required String text,
    required String targetLanguageCode,
    String? sourceLanguageCode,
  }) async {
    if (text.trim().isEmpty) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'text must not be empty');
    }
    if (targetLanguageCode.trim().isEmpty) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'targetLanguageCode must not be empty');
    }
    final response = await _client.post(
      Uri.https('android.chat.openai.com', '/backend-anon/language-learning-block/translate'),
      headers: {
        ..._headers(deviceId, targetPath: '/backend-anon/language-learning-block/translate'),
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'text': text,
        // The reference endpoint uniquely uses camelCase for language codes.
        'targetLanguageCode': targetLanguageCode,
        if (sourceLanguageCode != null && sourceLanguageCode.isNotEmpty)
          'sourceLanguageCode': sourceLanguageCode,
      }),
    ).timeout(idleTimeout);
    if (response.statusCode != 200) throw _error(response.statusCode, response.body);
    final decoded = _decodeJsonResponse(response.body, 'translation');
    if (decoded is! Map) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'translation response must be an object');
    }
    for (final key in const ['translation', 'translated_text', 'text']) {
      final value = decoded[key];
      if (value is String && value.isNotEmpty) return value;
    }
    return '';
  }

  Stream<ChatGptAnonTextDelta> send({
    required String deviceId,
    required String model,
    required String prompt,
    required Future<void> abortTrigger,
    String? conversationId,
    String? parentMessageId,
  }) async* {
    final body = ChatGptAnonProtocol.buildConversationBody(
      message: prompt,
      model: model,
      id: ChatGptAnonProtocol.newDeviceId(),
      conversationId: conversationId,
      parentMessageId: parentMessageId,
    );
    final request = http.AbortableRequest('POST', Uri.https('android.chat.openai.com', '/backend-anon/conversation'), abortTrigger: abortTrigger)
      ..headers.addAll({
        ..._headers(deviceId, targetPath: '/backend-anon/conversation', streaming: true),
        'Content-Type': 'application/json',
      })
      ..body = jsonEncode(body);
    final http.StreamedResponse response;
    try {
      response = await _client.send(request).timeout(connectTimeout);
    } on TimeoutException {
      throw const ChatGptAnonProtocolException('connect_timeout', 'no response headers before timeout');
    } on http.RequestAbortedException {
      throw const ChatGptAnonProtocolException('cancelled', 'request cancelled');
    }
    if (response.statusCode != 200) {
      final excerpt = await response.stream.transform(utf8.decoder).take(1).join();
      throw _error(response.statusCode, excerpt);
    }
    final applier = ChatGptAnonDeltaApplier();
    var emitted = '';
    var actualModel = model;
    String? assistantMessageId;
    Map<String, dynamic>? inlineLimits;
    var title = <String, String>{};
    await for (final frame in ChatGptAnonProtocol.readSse(response.stream.timeout(idleTimeout))) {
      final Object? decoded;
      if (frame.data.isEmpty) continue;
      try {
        decoded = jsonDecode(frame.data);
      } on FormatException catch (error) {
        throw ChatGptAnonProtocolException('malformed_json_frame', error.toString());
      }
      if (decoded is! Map) {
        throw const ChatGptAnonProtocolException('invalid_json_frame', 'SSE data frame must contain a JSON object');
      }
      final value = Map<String, dynamic>.from(decoded);
      final type = value['type'];
      if (type is String) {
        if (type == 'resume_conversation_token' && value['conversation_id'] is String) {
          title['conversationId'] = value['conversation_id'] as String;
        } else if (type == 'title_generation' && value['title'] is String) {
          title['title'] = value['title'] as String;
        } else if (type == 'conversation_detail_metadata') {
          inlineLimits = value;
        }
        continue;
      }
      if (value['error'] != null) throw ChatGptAnonProtocolException('server_error', value['error'].toString());
      applier.apply(value);
      final message = applier.document['message'];
      if (message is Map && message['author'] is Map && (message['author'] as Map)['role'] == 'assistant') {
        if (message['id'] is String && (message['id'] as String).isNotEmpty) {
          assistantMessageId = message['id'] as String;
        }
        final metadata = message['metadata'];
        if (metadata is Map) {
          final slug = metadata['model_slug'] ?? metadata['resolved_model_slug'];
          if (slug is String && slug.isNotEmpty) actualModel = slug;
        }
      }
      final clean = ChatGptAnonProtocol.stripPuaMarkers(ChatGptAnonProtocol.extractReplyText(applier.document));
      if (clean != emitted) {
        final reset = !clean.startsWith(emitted);
        final delta = reset ? clean : clean.substring(emitted.length);
        emitted = clean;
        if (delta.isNotEmpty || reset) {
          yield ChatGptAnonTextDelta(
            delta,
            isReset: reset,
            actualModel: actualModel,
            title: title.remove('title'),
            conversationId: title.remove('conversationId'),
            assistantMessageId: assistantMessageId,
            limitsSnapshot: inlineLimits,
          );
          inlineLimits = null;
        }
      }
    }
    if (emitted.isEmpty) throw const ChatGptAnonProtocolException('empty_reply', 'endpoint completed without assistant text');
    yield ChatGptAnonTextDelta(
      '',
      actualModel: actualModel,
      title: title.remove('title'),
      conversationId: title.remove('conversationId'),
      assistantMessageId: assistantMessageId,
      limitsSnapshot: inlineLimits,
    );
  }

  ChatGptAnonHttpException _error(int status, String body) {
    final normalized = body.toLowerCase();
    final code = status == 403 && (normalized.contains('unusual activity') || normalized.contains('unusual_activity'))
        ? 'unusual_activity'
        : switch (status) {
            401 => 'unauthorized',
            403 => 'forbidden_or_ineligible',
            429 => 'rate_limited',
            400 || 422 => 'invalid_request',
            >= 500 => 'server_error',
            _ => 'http_error',
          };
    return ChatGptAnonHttpException(status, code, body.substring(0, body.length.clamp(0, 300).toInt()));
  }

  void close() => _client.close();
}
).hasMatch(conversationId)) {
      throw const ChatGptAnonProtocolException(
        'invalid_conversation_id',
        'conversationId must contain only letters, digits, underscore or hyphen',
      );
    }
    final path = '/backend-anon/conversation/$conversationId';
    final response = await _client.get(
      Uri.https('android.chat.openai.com', path),
      headers: _headers(deviceId, targetPath: path),
    ).timeout(idleTimeout);
    if (response.statusCode != 200) throw _error(response.statusCode, response.body);
    return ChatGptAnonProtocol.parseConversationDetail(
      response.body,
      conversationId: conversationId,
    );
  }

  /// Translates text using the reference anonymous language-learning endpoint.
  /// This is a separate utility request, not a chat-completion turn.
  Future<String> translate({
    required String deviceId,
    required String text,
    required String targetLanguageCode,
    String? sourceLanguageCode,
  }) async {
    if (text.trim().isEmpty) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'text must not be empty');
    }
    if (targetLanguageCode.trim().isEmpty) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'targetLanguageCode must not be empty');
    }
    final response = await _client.post(
      Uri.https('android.chat.openai.com', '/backend-anon/language-learning-block/translate'),
      headers: {
        ..._headers(deviceId, targetPath: '/backend-anon/language-learning-block/translate'),
        'Content-Type': 'application/json',
      },
      body: jsonEncode({
        'text': text,
        // The reference endpoint uniquely uses camelCase for language codes.
        'targetLanguageCode': targetLanguageCode,
        if (sourceLanguageCode != null && sourceLanguageCode.isNotEmpty)
          'sourceLanguageCode': sourceLanguageCode,
      }),
    ).timeout(idleTimeout);
    if (response.statusCode != 200) throw _error(response.statusCode, response.body);
    final decoded = _decodeJsonResponse(response.body, 'translation');
    if (decoded is! Map) {
      throw const ChatGptAnonProtocolException('invalid_translation', 'translation response must be an object');
    }
    for (final key in const ['translation', 'translated_text', 'text']) {
      final value = decoded[key];
      if (value is String && value.isNotEmpty) return value;
    }
    return '';
  }

  Stream<ChatGptAnonTextDelta> send({
    required String deviceId,
    required String model,
    required String prompt,
    required Future<void> abortTrigger,
    String? conversationId,
    String? parentMessageId,
  }) async* {
    final body = ChatGptAnonProtocol.buildConversationBody(
      message: prompt,
      model: model,
      id: ChatGptAnonProtocol.newDeviceId(),
      conversationId: conversationId,
      parentMessageId: parentMessageId,
    );
    final request = http.AbortableRequest('POST', Uri.https('android.chat.openai.com', '/backend-anon/conversation'), abortTrigger: abortTrigger)
      ..headers.addAll({
        ..._headers(deviceId, targetPath: '/backend-anon/conversation', streaming: true),
        'Content-Type': 'application/json',
      })
      ..body = jsonEncode(body);
    final http.StreamedResponse response;
    try {
      response = await _client.send(request).timeout(connectTimeout);
    } on TimeoutException {
      throw const ChatGptAnonProtocolException('connect_timeout', 'no response headers before timeout');
    } on http.RequestAbortedException {
      throw const ChatGptAnonProtocolException('cancelled', 'request cancelled');
    }
    if (response.statusCode != 200) {
      final excerpt = await response.stream.transform(utf8.decoder).take(1).join();
      throw _error(response.statusCode, excerpt);
    }
    final applier = ChatGptAnonDeltaApplier();
    var emitted = '';
    var actualModel = model;
    String? assistantMessageId;
    Map<String, dynamic>? inlineLimits;
    var title = <String, String>{};
    await for (final frame in ChatGptAnonProtocol.readSse(response.stream.timeout(idleTimeout))) {
      final Object? decoded;
      if (frame.data.isEmpty) continue;
      try {
        decoded = jsonDecode(frame.data);
      } on FormatException catch (error) {
        throw ChatGptAnonProtocolException('malformed_json_frame', error.toString());
      }
      if (decoded is! Map) {
        throw const ChatGptAnonProtocolException('invalid_json_frame', 'SSE data frame must contain a JSON object');
      }
      final value = Map<String, dynamic>.from(decoded);
      final type = value['type'];
      if (type is String) {
        if (type == 'resume_conversation_token' && value['conversation_id'] is String) {
          title['conversationId'] = value['conversation_id'] as String;
        } else if (type == 'title_generation' && value['title'] is String) {
          title['title'] = value['title'] as String;
        } else if (type == 'conversation_detail_metadata') {
          inlineLimits = value;
        }
        continue;
      }
      if (value['error'] != null) throw ChatGptAnonProtocolException('server_error', value['error'].toString());
      applier.apply(value);
      final message = applier.document['message'];
      if (message is Map && message['author'] is Map && (message['author'] as Map)['role'] == 'assistant') {
        if (message['id'] is String && (message['id'] as String).isNotEmpty) {
          assistantMessageId = message['id'] as String;
        }
        final metadata = message['metadata'];
        if (metadata is Map) {
          final slug = metadata['model_slug'] ?? metadata['resolved_model_slug'];
          if (slug is String && slug.isNotEmpty) actualModel = slug;
        }
      }
      final clean = ChatGptAnonProtocol.stripPuaMarkers(ChatGptAnonProtocol.extractReplyText(applier.document));
      if (clean != emitted) {
        final reset = !clean.startsWith(emitted);
        final delta = reset ? clean : clean.substring(emitted.length);
        emitted = clean;
        if (delta.isNotEmpty || reset) {
          yield ChatGptAnonTextDelta(
            delta,
            isReset: reset,
            actualModel: actualModel,
            title: title.remove('title'),
            conversationId: title.remove('conversationId'),
            assistantMessageId: assistantMessageId,
            limitsSnapshot: inlineLimits,
          );
          inlineLimits = null;
        }
      }
    }
    if (emitted.isEmpty) throw const ChatGptAnonProtocolException('empty_reply', 'endpoint completed without assistant text');
    yield ChatGptAnonTextDelta(
      '',
      actualModel: actualModel,
      title: title.remove('title'),
      conversationId: title.remove('conversationId'),
      assistantMessageId: assistantMessageId,
      limitsSnapshot: inlineLimits,
    );
  }

  ChatGptAnonHttpException _error(int status, String body) {
    final normalized = body.toLowerCase();
    final code = status == 403 && (normalized.contains('unusual activity') || normalized.contains('unusual_activity'))
        ? 'unusual_activity'
        : switch (status) {
            401 => 'unauthorized',
            403 => 'forbidden_or_ineligible',
            429 => 'rate_limited',
            400 || 422 => 'invalid_request',
            >= 500 => 'server_error',
            _ => 'http_error',
          };
    return ChatGptAnonHttpException(status, code, body.substring(0, body.length.clamp(0, 300).toInt()));
  }

  void close() => _client.close();
}
