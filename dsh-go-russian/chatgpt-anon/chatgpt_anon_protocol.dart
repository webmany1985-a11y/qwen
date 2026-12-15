import 'dart:async';
import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';

class ChatGptAnonModel {
  const ChatGptAnonModel({required this.id, required this.name, this.contextWindow, this.reasoningType, this.enabledTools = const [], this.enabledForInference, this.unavailableReason});
  final String id;
  final String name;
  final int? contextWindow;
  final String? reasoningType;
  final List<String> enabledTools;
  final bool? enabledForInference;
  final String? unavailableReason;

  static ChatGptAnonModel? fromJson(Object? raw) {
    if (raw is! Map || raw['slug'] is! String) return null;
    final slug = raw['slug'] as String;
    return ChatGptAnonModel(
      id: slug,
      name: raw['title'] is String ? raw['title'] as String : slug,
      contextWindow: raw['max_tokens'] is int ? raw['max_tokens'] as int : null,
      reasoningType: raw['reasoning_type']?.toString(),
      enabledTools: raw['enabled_tools'] is List ? (raw['enabled_tools'] as List).map((e) => e.toString()).toList() : const [],
      enabledForInference: raw['enable_infer'] is bool ? raw['enable_infer'] as bool : null,
      unavailableReason: raw['reason'] is String ? raw['reason'] as String : null,
    );
  }
}

class ChatGptAnonProtocolException implements Exception {
  const ChatGptAnonProtocolException(this.code, this.message);
  final String code;
  final String message;
  @override
  String toString() => 'ChatGptAnonProtocolException($code): $message';
}

class ChatGptAnonFrame {
  const ChatGptAnonFrame(this.event, this.data);
  final String? event;
  final String data;
}

class ChatGptAnonCitation {
  const ChatGptAnonCitation({
    required this.title,
    required this.url,
    this.attribution,
  });
  final String title;
  final String url;
  final String? attribution;
}

class ChatGptAnonTextDelta {
  const ChatGptAnonTextDelta(
    this.text, {
    this.isReset = false,
    this.actualModel,
    this.title,
    this.conversationId,
    this.assistantMessageId,
    this.limitsSnapshot,
    this.citations,
    this.finishReason,
  });
  final String text;
  final bool isReset;
  final String? actualModel;
  final String? title;
  final String? conversationId;
  final String? assistantMessageId;
  final Map<String, dynamic>? limitsSnapshot;
  final List<ChatGptAnonCitation>? citations;
  final String? finishReason;
}

class ChatGptAnonProtocol {
  ChatGptAnonProtocol._();

  static const Map<String, String> modelAliases = {
    'gpt-4o': 'auto',
    'gpt-4o-mini': 'gpt-5-3-mini',
    'gpt-4': 'gpt-5-5',
    'gpt-3.5-turbo': 'gpt-5-3-mini',
  };

  /// Resolves legacy OpenAI-compatible model names to the reference backend
  /// slugs. The caller must still check the resolved slug against the live
  /// enabled catalogue before sending a request.
  static String resolveModelAlias(String model) => modelAliases[model] ?? model;

  static String newDeviceId([Random? random]) {
    final rng = random ?? Random.secure();
    final bytes = List<int>.generate(16, (_) => rng.nextInt(256));
    bytes[6] = (bytes[6] & 0x0f) | 0x40;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    final hex = bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
    return hex.substring(0, 8) + '-' + hex.substring(8, 12) + '-' + hex.substring(12, 16) + '-' + hex.substring(16, 20) + '-' + hex.substring(20);
  }

  static String newLocalKey([Random? random]) {
    final rng = random ?? Random.secure();
    final bytes = List<int>.generate(32, (_) => rng.nextInt(256));
    return base64Url.encode(bytes).replaceAll('=', '');
  }

  static bool authorized(String? header, String key) => key.isNotEmpty && header == 'Bearer $key';

  static String normalizeMessages(Object? raw, {bool allowToolHistory = false}) {
    if (raw is! List) throw const FormatException('messages must be an array');
    final lines = <String>[
      'SYSTEM:\nThis ChatGPT anonymous bridge supports text only and cannot invoke external DSH function tools. Answer directly in text.',
    ];
    var hasUser = false;
    for (final item in raw) {
      if (item is! Map) throw const FormatException('each message must be an object');
      final role = item['role']?.toString() ?? '';
      if (!const ['system', 'developer', 'user', 'assistant', 'tool'].contains(role)) {
        throw FormatException('unsupported message role: $role');
      }
      if (!allowToolHistory && (item.containsKey('tool_calls') || item.containsKey('function_call'))) {
        throw const FormatException('function calling is not supported by this bridge');
      }
      final content = _textContent(item['content']);
      final toolHistory = allowToolHistory ? _formatToolHistory(item) : '';
      final combinedContent = [content, toolHistory]
          .where((part) => part.isNotEmpty)
          .join('\n');
      if (role == 'user') hasUser = true;
      final label = role == 'tool' ? 'TOOL RESULT' + _toolResultSuffix(item) : role.toUpperCase();
      lines.add('$label:\n$combinedContent');
    }
    if (!hasUser) throw const FormatException('at least one user message is required');
    return lines.join('\n\n');
  }

  static String _formatToolHistory(Map item) {
    final blocks = <String>[];
    final rawToolCalls = item['tool_calls'];
    if (rawToolCalls != null) {
      if (rawToolCalls is! List) throw const FormatException('tool_calls must be an array');
      for (final rawCall in rawToolCalls) {
        if (rawCall is! Map) throw const FormatException('each tool_call must be an object');
        final id = rawCall['id']?.toString();
        final idSuffix = id == null || id.isEmpty ? '' : ' id=' + id;
        final function = rawCall['function'];
        if (function is Map) {
          final name = function['name']?.toString() ?? 'unknown';
          final rawArguments = function['arguments'];
          final arguments = rawArguments == null
              ? '{}'
              : rawArguments is String ? rawArguments : jsonEncode(rawArguments);
          blocks.add('[TOOL CALL' + idSuffix + '] ' + name + ' arguments: ' + arguments);
        } else {
          blocks.add('[TOOL CALL' + idSuffix + '] ' + jsonEncode(rawCall));
        }
      }
    }
    final rawFunctionCall = item['function_call'];
    if (rawFunctionCall != null) {
      if (rawFunctionCall is! Map) throw const FormatException('function_call must be an object');
      final name = rawFunctionCall['name']?.toString() ?? 'unknown';
      final rawArguments = rawFunctionCall['arguments'];
      final arguments = rawArguments == null
          ? '{}'
          : rawArguments is String ? rawArguments : jsonEncode(rawArguments);
      blocks.add('[FUNCTION CALL] ' + name + ' arguments: ' + arguments);
    }
    return blocks.join('\n');
  }

  static String _toolResultSuffix(Map item) {
    final details = <String>[];
    final name = item['name']?.toString();
    final callId = item['tool_call_id']?.toString();
    if (name != null && name.isNotEmpty) details.add(name);
    if (callId != null && callId.isNotEmpty) details.add('call_id=' + callId);
    return details.isEmpty ? '' : ' (' + details.join(', ') + ')';
  }

  static String formatTextAttachments(Object? raw) {
    if (raw == null) return '';
    if (raw is! List) throw const FormatException('text_attachments must be an array');
    if (raw.length > 16) throw const FormatException('at most 16 text attachments are supported');
    var totalBytes = 0;
    final blocks = <String>[];
    for (var index = 0; index < raw.length; index++) {
      final item = raw[index];
      if (item is! Map || item['name'] is! String || item['content'] is! String) {
        throw FormatException('text_attachments[$index] requires string name and content fields');
      }
      final name = (item['name'] as String).trim().replaceAll(RegExp(r'[\r\n]+'), ' ');
      final content = item['content'] as String;
      if (name.isEmpty || name.length > 256 || content.trim().isEmpty) {
        throw FormatException('text_attachments[$index] has an empty or invalid name/content');
      }
      final bytes = utf8.encode(name).length + utf8.encode(content).length;
      if (bytes > 256 * 1024) {
        throw FormatException('text_attachments[$index] exceeds the 256 KiB per-file limit');
      }
      totalBytes += bytes;
      if (totalBytes > 1024 * 1024) {
        throw const FormatException('text attachments exceed the 1 MiB combined limit');
      }
      blocks.add('[Attached file ${index + 1}]:\n$name\n$content');
    }
    return blocks.join('\n\n');
  }

  /// Fingerprints durable DSH compaction checkpoints carried in message history.
  /// Only internal checkpoint framing participates; ordinary user text is ignored.
  static String? compactionFingerprint(Object? raw) {
    if (raw is! List) throw const FormatException('messages must be an array');
    final checkpoints = <List<String>>[];
    for (final item in raw) {
      if (item is! Map) throw const FormatException('each message must be an object');
      final role = item['role']?.toString() ?? '';
      final content = _textContent(item['content']);
      if (content.contains('<compacted-summary>') || content.contains('</compacted-summary>')) {
        checkpoints.add([role, content]);
      }
    }
    if (checkpoints.isEmpty) return null;
    final bytes = utf8.encode(jsonEncode(checkpoints));
    var hashA = 0x811c9dc5;
    var hashB = 0x9e3779b9;
    for (final byte in bytes) {
      hashA = ((hashA ^ byte) * 0x01000193) & 0xffffffff;
      hashB = ((hashB ^ (byte + 0x9d)) * 0x85ebca6b) & 0xffffffff;
    }
    return hashA.toRadixString(16).padLeft(8, '0') +
        hashB.toRadixString(16).padLeft(8, '0');
  }

  static String lastUserMessage(Object? raw) {
    if (raw is! List) throw const FormatException('messages must be an array');
    for (final item in raw.reversed) {
      if (item is! Map) throw const FormatException('each message must be an object');
      if (item['role']?.toString() == 'user') {
        final content = _textContent(item['content']);
        if (content.trim().isEmpty) throw const FormatException('last user message must not be empty');
        return content;
      }
    }
    throw const FormatException('at least one user message is required');
  }

  static String _textContent(Object? value) {
    if (value == null) return '';
    if (value is String) return value;
    if (value is List) {
      final parts = <String>[];
      for (final part in value) {
        if (part is Map && part['type'] == 'text' && part['text'] is String) {
          parts.add(part['text'] as String);
        } else {
          throw const FormatException('ChatGPT anonymous bridge currently supports text-only messages');
        }
      }
      return parts.join();
    }
    throw const FormatException('ChatGPT anonymous bridge currently supports text-only messages');
  }

  static List<ChatGptAnonCitation> parseCitations(Object? raw) {
    if (raw is! List) return const [];
    final citations = <ChatGptAnonCitation>[];
    for (final reference in raw) {
      if (reference is! Map || reference['items'] is! List) continue;
      for (final item in reference['items'] as List) {
        if (item is! Map || item['url'] is! String) continue;
        final url = item['url'] as String;
        final uri = Uri.tryParse(url);
        if (uri == null || (uri.scheme != 'http' && uri.scheme != 'https') || uri.host.isEmpty) continue;
        final rawTitle = item['title'];
        final rawAttribution = item['attribution'];
        citations.add(ChatGptAnonCitation(
          title: (rawTitle is String && rawTitle.isNotEmpty ? rawTitle : url)
              .replaceAll(RegExp(r'\s+'), ' ')
              .trim(),
          url: uri.toString(),
          attribution: rawAttribution is String
              ? rawAttribution.replaceAll(RegExp(r'\s+'), ' ').trim()
              : null,
        ));
      }
    }
    return List.unmodifiable(citations);
  }

  static String formatCitations(List<ChatGptAnonCitation> citations) {
    if (citations.isEmpty) return '';
    final lines = <String>[];
    final seen = <String>{};
    for (final citation in citations) {
      if (!seen.add(citation.url)) continue;
      final attribution = citation.attribution == null || citation.attribution!.isEmpty
          ? ''
          : ' — ' + citation.attribution!;
      lines.add('- ' + citation.title + attribution + ': ' + citation.url);
    }
    return lines.isEmpty ? '' : '\n\nSources:\n' + lines.join('\n');
  }

  /// Parses the anonymous conversation tree into chronological text turns.
  /// The backend's mapping order is unspecified; follow current_node -> parent
  /// links and reverse the collected chain instead of trusting map order.
  static Map<String, Object?> parseConversationDetail(
    String body, {
    required String conversationId,
  }) {
    final Object? decoded;
    try {
      decoded = jsonDecode(body);
    } on FormatException catch (error) {
      final excerpt = body.substring(0, body.length.clamp(0, 300).toInt());
      throw ChatGptAnonProtocolException(
        'malformed_conversation_json',
        'conversation $conversationId is not JSON: $excerpt (${error.message})',
      );
    }
    if (decoded is! Map) {
      throw const ChatGptAnonProtocolException(
        'invalid_conversation',
        'conversation detail must be a JSON object',
      );
    }
    final mapping = decoded['mapping'];
    if (mapping is! Map) {
      throw const ChatGptAnonProtocolException(
        'invalid_conversation',
        'conversation detail has no mapping object',
      );
    }
    final messages = <Map<String, Object?>>[];
    final seen = <String>{};
    Object? node = decoded['current_node'];
    while (node is String && seen.add(node)) {
      final entry = mapping[node];
      if (entry is! Map) break;
      final message = entry['message'];
      if (message is Map) {
        final author = message['author'];
        final role = author is Map ? author['role'] : null;
        final content = message['content'];
        final parts = content is Map ? content['parts'] : null;
        final text = parts is List ? stripPuaMarkers(parts.whereType<String>().join()) : '';
        if ((role == 'user' || role == 'assistant') && text.trim().isNotEmpty) {
          final metadata = message['metadata'];
          final contentReferences = metadata is Map ? metadata['content_references'] : null;
          final citations = role == 'assistant' ? parseCitations(contentReferences) : const <ChatGptAnonCitation>[];
          final modelSlug = metadata is Map && metadata['model_slug'] is String
              ? metadata['model_slug'] as String
              : null;
          final finishReason = role == 'assistant'
              ? extractFinishReason({'message': message})
              : null;
          messages.add({
            'role': role,
            'content': text,
            if (role == 'assistant' && modelSlug != null && modelSlug.isNotEmpty) 'model': modelSlug,
            if (finishReason != null) 'finish_reason': finishReason,
            if (citations.isNotEmpty)
              'citations': [
                for (final citation in citations)
                  {
                    'title': citation.title,
                    'url': citation.url,
                    if (citation.attribution != null) 'attribution': citation.attribution,
                  },
              ],
          });
        }
      }
      node = entry['parent'];
    }
    return {
      'id': conversationId,
      'title': decoded['title'] is String ? decoded['title'] : null,
      'messages': messages.reversed.toList(growable: false),
    };
  }

  static Map<String, Object?> buildConversationBody({
    required String message,
    required String model,
    required String id,
    String? conversationId,
    String? parentMessageId,
    bool? forceUseSearch,
    bool? forceUseTools,
    bool? forceUseCanvas,
    String? thinkingEffort,
    String? serviceTier,
  }) {
    if (message.trim().isEmpty) throw const FormatException('message must not be empty');
    if (model.trim().isEmpty) throw const FormatException('model must not be empty');
    if (thinkingEffort != null && !const ['standard', 'extended', 'max'].contains(thinkingEffort)) {
      throw FormatException('unsupported thinking_effort: $thinkingEffort');
    }
    if (serviceTier != null && !const ['standard', 'priority'].contains(serviceTier)) {
      throw FormatException('unsupported service_tier: $serviceTier');
    }
    return {
      'action': 'next',
      'parent_message_id': parentMessageId ?? newDeviceId(),
      'messages': [
        {
          'id': id,
          'author': {'role': 'user'},
          'content': {'content_type': 'text', 'parts': [message]},
          'status': 'finished_successfully',
          'recipient': 'all',
          'metadata': {'model_slug': model, 'default_model_slug': model},
        },
      ],
      'model': model,
      'history_and_training_disabled': false,
      'fork_from_shared_post': false,
      'enable_message_followups': true,
      'force_use_sse': true,
      'force_paragen': false,
      'supported_encodings': ['v1'],
      'supports_buffering': true,
      'timezone_offset_min': DateTime.now().timeZoneOffset.inMinutes,
      'system_hints': <String>[],
      'is_onboarding_conversation': false,
      'client_prepare_state': 'none',
      'stream': true,
      if (conversationId != null) 'conversation_id': conversationId,
      if (forceUseSearch != null) 'force_use_search': forceUseSearch,
      if (forceUseTools != null) 'force_use_tools': forceUseTools,
      if (forceUseCanvas != null) 'force_use_canvas': forceUseCanvas,
      if (thinkingEffort != null) 'thinking_effort': thinkingEffort,
      if (serviceTier != null) 'service_tier': serviceTier,
    };
  }

  static Future<String> readBoundedUtf8(
    Stream<List<int>> chunks, {
    required int maxBytes,
    Duration? idleTimeout,
  }) async {
    if (maxBytes < 0) throw ArgumentError.value(maxBytes, 'maxBytes');
    final builder = BytesBuilder(copy: false);
    var size = 0;
    final source = idleTimeout == null ? chunks : chunks.timeout(idleTimeout);
    await for (final chunk in source) {
      size += chunk.length;
      if (size > maxBytes) {
        throw const ChatGptAnonProtocolException('request_too_large', 'request body exceeds the configured byte limit');
      }
      builder.add(chunk);
    }
    try {
      return utf8.decode(builder.takeBytes());
    } on FormatException catch (error) {
      throw ChatGptAnonProtocolException('invalid_utf8', error.toString());
    }
  }

  static Map<String, Object?> modelsResponse(List<ChatGptAnonModel> models) => {
    'object': 'list',
    'data': [
      for (final model in models)
        {
          'id': model.id,
          'object': 'model',
          'created': 0,
          'owned_by': 'chatgpt-anonymous',
          'name': model.name,
          if (model.contextWindow != null) 'context_window': model.contextWindow,
          if (model.reasoningType != null) 'reasoning_type': model.reasoningType,
          if (model.enabledTools.isNotEmpty) 'enabled_tools': model.enabledTools,
          if (model.enabledForInference != null) 'enabled_for_inference': model.enabledForInference,
          if (model.unavailableReason != null) 'unavailable_reason': model.unavailableReason,
        },
    ],
  };

  static Map<String, Object?> chunk({
    required String id,
    required String model,
    required Map<String, Object?> delta,
    String? finishReason,
  }) => {
    'id': id,
    'object': 'chat.completion.chunk',
    'created': DateTime.now().millisecondsSinceEpoch ~/ 1000,
    'model': model,
    'choices': [
      {'index': 0, 'delta': delta, 'finish_reason': finishReason},
    ],
  };

  static Map<String, Object?> completion({
    required String id,
    required String model,
    required String text,
    String finishReason = 'stop',
  }) => {
    'id': id,
    'object': 'chat.completion',
    'created': DateTime.now().millisecondsSinceEpoch ~/ 1000,
    'model': model,
    'choices': [
      {'index': 0, 'message': {'role': 'assistant', 'content': text}, 'finish_reason': finishReason},
    ],
  };

  static String sseFrame(Object? data) => 'data: ' + jsonEncode(data) + '\n\n';

  static String extractJsonReply(String reply) {
    var text = reply.trim();
    if (text.startsWith('```')) {
      final lines = text.split('\n');
      lines.removeAt(0);
      if (lines.isNotEmpty && lines.last.trimLeft().startsWith('```')) {
        lines.removeLast();
      }
      text = lines.join('\n').trim();
    }
    for (final pair in const [('{', '}'), ('[', ']')]) {
      final start = text.indexOf(pair.$1);
      final end = text.lastIndexOf(pair.$2);
      if (start != -1 && end > start) {
        final candidate = text.substring(start, end + 1);
        try {
          jsonDecode(candidate);
          return candidate;
        } on FormatException {
          // Try the other outer JSON shape before giving up.
        }
      }
    }
    return text;
  }

  static String decodeJsonReply(String reply) {
    final candidate = extractJsonReply(reply);
    try {
      jsonDecode(candidate);
      return candidate;
    } on FormatException catch (error) {
      final excerpt = candidate.substring(0, candidate.length.clamp(0, 200).toInt());
      throw ChatGptAnonProtocolException(
        'invalid_json_reply',
        'the reply was not JSON (${error.message}): $excerpt',
      );
    }
  }

  static String? extractFinishReason(Map<String, dynamic> document) {
    final message = document['message'];
    if (message is! Map) return null;
    final metadata = message['metadata'];
    if (metadata is Map) {
      final details = metadata['finish_details'];
      if (details is Map && details['type'] is String) {
        return _openAiFinishReason(details['type'] as String);
      }
    }
    final status = message['status'];
    return status is String ? _openAiFinishReason(status) : null;
  }

  static String _openAiFinishReason(String upstream) {
    switch (upstream) {
      case 'max_tokens':
      case 'length':
        return 'length';
      case 'content_filter':
      case 'safety':
        return 'content_filter';
      case 'tool_calls':
        return 'tool_calls';
      default:
        return 'stop';
    }
  }

  static String stripPuaMarkers(String text) {
    final structured = RegExp(r'\uE200([^\uE202]*)\uE202([\s\S]*?)\uE201');
    return text.replaceAll(structured, '').replaceAll(RegExp(r'[\uE000-\uF8FF]'), '');
  }

  static String extractReplyText(Map<String, dynamic> document) {
    final message = document['message'];
    if (message is! Map) return '';
    final author = message['author'];
    final role = author is Map ? author['role'] : null;
    if (role is String && role != 'assistant') return '';
    final content = message['content'];
    if (content is! Map || content['parts'] is! List || (content['parts'] as List).isEmpty) return '';
    final first = (content['parts'] as List).first;
    return first is String ? first : '';
  }

  static Stream<ChatGptAnonFrame> readSse(Stream<List<int>> bytes) async* {
    String? event;
    try {
      await for (final line in bytes.transform(const Utf8Decoder()).transform(const LineSplitter())) {
        if (line.isEmpty) {
          event = null;
          continue;
        }
        if (line.startsWith('event:')) {
          event = line.substring(6).trim();
          continue;
        }
        if (!line.startsWith('data:')) continue;
        final data = line.substring(5).trim();
        if (data == '[DONE]') return;
        yield ChatGptAnonFrame(event, data);
        event = null;
      }
    } on FormatException catch (error) {
      throw ChatGptAnonProtocolException('malformed_sse', error.toString());
    }
  }
}

const int _maxDeltaArrayIndex = 100000;

class ChatGptAnonDeltaApplier {
  Map<String, dynamic> document = {};
  String lastPath = '';

  void apply(Map<String, dynamic> delta) {
    final op = (delta['o'] ?? delta['operation'] ?? '').toString().toLowerCase();
    final rawPath = delta['p'] ?? delta['path'];
    final value = delta.containsKey('v') ? delta['v'] : delta['value'];
    if (op == 'patch' || (op.isEmpty && value is List && rawPath == null)) {
      final saved = lastPath;
      try {
        for (final item in value as List) {
          if (item is Map) apply(Map<String, dynamic>.from(item));
        }
      } finally {
        lastPath = saved;
      }
      return;
    }
    final path = rawPath == null ? lastPath : rawPath.toString();
    if (rawPath != null) lastPath = path;
    final parts = path.split('/').where((part) => part.isNotEmpty).toList();
    if (parts.any((part) => const {'__proto__', 'prototype', 'constructor'}.contains(part))) return;
    final current = _read(parts);
    switch (op.isEmpty ? 'append' : op) {
      case 'add':
      case 'replace':
        _write(parts, value);
        break;
      case 'append':
        if (current is String && value is String) {
          _write(parts, current + value);
        } else if (current is List) {
          _write(parts, [...current, if (value is List) ...value else value]);
        } else if (current is Map && value is Map) {
          _write(parts, {...current, ...value});
        } else {
          _write(parts, value);
        }
        break;
      case 'truncate':
        if (value is int && value >= 0 && current is String && value <= current.length) {
          _write(parts, current.substring(0, value));
        } else if (value is int && value >= 0 && current is List && value <= current.length) {
          _write(parts, current.take(value).toList());
        }
        break;
      case 'remove':
        _remove(parts);
        break;
    }
  }

  dynamic _read(List<String> parts) {
    dynamic node = document;
    for (final part in parts) {
      if (node is List) {
        final index = int.tryParse(part);
        if (index == null || index < 0 || index >= node.length) return null;
        node = node[index];
      } else if (node is Map && node.containsKey(part)) {
        node = node[part];
      } else {
        return null;
      }
    }
    return node;
  }

  dynamic _parent(List<String> parts) {
    dynamic node = document;
    for (var i = 0; i < parts.length - 1; i++) {
      final part = parts[i];
      final nextIsIndex = int.tryParse(parts[i + 1]) != null;
      if (node is List) {
        final index = int.tryParse(part);
        if (index == null || index < 0 || index > _maxDeltaArrayIndex) return null;
        while (node.length <= index) { node.add(nextIsIndex ? <dynamic>[] : <String, dynamic>{}); }
        node = node[index];
      } else if (node is Map) {
        node[part] ??= nextIsIndex ? <dynamic>[] : <String, dynamic>{};
        node = node[part];
      } else {
        return null;
      }
    }
    return node;
  }

  void _write(List<String> parts, dynamic value) {
    if (parts.isEmpty) {
      if (value is Map) document = Map<String, dynamic>.from(value);
      return;
    }
    final parent = _parent(parts);
    final key = parts.last;
    if (parent is List) {
      final index = int.tryParse(key);
      if (index == null || index < 0 || index > _maxDeltaArrayIndex) return;
      while (parent.length <= index) { parent.add(null); }
      parent[index] = value;
    } else if (parent is Map) {
      parent[key] = value;
    }
  }

  void _remove(List<String> parts) {
    if (parts.isEmpty) return;
    final parent = _parent(parts);
    final key = parts.last;
    if (parent is List) {
      final index = int.tryParse(key);
      if (index != null && index >= 0 && index < parent.length) parent.removeAt(index);
    } else if (parent is Map) {
      parent.remove(key);
    }
  }
}
