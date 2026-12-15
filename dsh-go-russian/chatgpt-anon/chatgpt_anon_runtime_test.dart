import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../lib/state/provider_backend.dart';
import '../../lib/state/models_state.dart';
import '../../lib/state/providers_state.dart';
import '../../lib/providers/chatgpt_anon_client.dart';
import '../../lib/providers/chatgpt_anon_runtime.dart';
import '../../lib/ui/providers/chatgpt_anon_page.dart';
import '../../lib/ui/providers/providers_page.dart';

typedef _Harness = ({
  ProviderContainer container,
  ChatGptAnonRuntime runtime,
  http.Client localClient,
  ProviderDraft Function() draft,
});

class _FakeProviderBackend implements ProviderBackend {
  @override
  bool get isLocal => true;
  @override
  String get hostLabel => 'test-local';
  @override
  Stream<void> get changes => const Stream<void>.empty();

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class _StreamingClient extends http.BaseClient {
  _StreamingClient(this.onSend);

  final Future<http.StreamedResponse> Function(http.BaseRequest request) onSend;

  @override
  Future<http.StreamedResponse> send(http.BaseRequest request) => onSend(request);

  @override
  void close() {}
}

class _FakeProviderActions extends ProviderActions {
  _FakeProviderActions(Ref ref, this.onSave) : super(ref);
  final void Function(ProviderDraft draft) onSave;

  @override
  Future<String> save(ProviderDraft draft, {CustomProvider? existing}) async {
    onSave(draft);
    return 'custom-chatgpt-anonymous-dsh';
  }

  @override
  Future<int> test(CustomProvider provider) async => 1;

  @override
  Future<void> delete(CustomProvider provider) async {}
}

Future<_Harness> _startHarness(http.Client upstream, {bool resetPreferences = true, bool isAndroid = false}) async {
  if (resetPreferences) SharedPreferences.setMockInitialValues({});
  late ProvidersSnapshot snapshot;
  ProviderDraft? capturedDraft;
  snapshot = const ProvidersSnapshot(supported: true, local: true);
  final container = ProviderContainer(overrides: [
    providerBackendProvider.overrideWithValue(_FakeProviderBackend()),
    customProvidersProvider.overrideWith((ref) async => snapshot),
    // Keep the route-registration tests isolated from the real host connection.
    modelCatalogProvider.overrideWith((ref) async => null),
    providerActionsProvider.overrideWith((ref) => _FakeProviderActions(ref, (draft) {
      capturedDraft = draft;
      snapshot = ProvidersSnapshot(
        supported: true,
        local: true,
        providers: [
          CustomProvider(
            id: 'custom-chatgpt-anonymous-dsh',
            displayName: 'ChatGPT Anonymous (DSH)',
            api: draft.api,
            baseUrl: draft.baseUrl,
            models: draft.models,
            apiKeyEnv: 'CHATGPT_ANON_TEST_KEY',
          ),
        ],
      );
    })),
    chatGptAnonRuntimeProvider.overrideWith((ref) => ChatGptAnonRuntime(
      ref,
      clientFactory: () => ChatGptAnonClient(client: upstream),
      isAndroid: () => isAndroid,
    )),
  ]);
  final runtime = container.read(chatGptAnonRuntimeProvider);
  await runtime.enableProvider();
  final localClient = http.Client();
  return (
    container: container,
    runtime: runtime,
    localClient: localClient,
    draft: () => capturedDraft ?? (throw StateError('provider draft was not saved')),
  );
}

Future<void> _stopHarness(_Harness harness) async {
  await harness.runtime.disableProvider();
  harness.localClient.close();
  harness.container.dispose();
}

Map<String, Object?> _chatBody() => {
  'model': 'auto',
  'stream': true,
  'messages': [
    {'role': 'user', 'content': 'Return a short confirmation.'},
  ],
};

void main() {
  test('Anonymous default is initialized once and preserves a later valid owner choice', () {
    expect(shouldPreserveChatGptAnonDefault(
      previouslyInitialized: false,
      currentSelectionValid: true,
    ), isFalse);
    expect(shouldPreserveChatGptAnonDefault(
      previouslyInitialized: true,
      currentSelectionValid: true,
    ), isTrue);
    expect(shouldPreserveChatGptAnonDefault(
      previouslyInitialized: true,
      currentSelectionValid: false,
    ), isFalse);
  });

  test('ChatGPT anonymous runtime and provider page are wired into Flutter', () {
    expect(chatGptAnonRuntimeProvider, isNotNull);
    expect(const ChatGptAnonPage(), isA<Widget>());
    expect(const ProvidersPage(), isA<Widget>());
  });

  test('Android-host requirements probe uses persistent DSH identity and sends no prompt', () async {
    http.Request? probeRequest;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      expect(request.url.host, 'android.chat.openai.com');
      expect(request.url.path, '/backend-anon/sentinel/chat-requirements');
      probeRequest = request;
      return http.Response(jsonEncode({
        'token': 'secret-probe-token',
        'force_login': false,
      }), 200, headers: {'content-type': 'application/json'});
    });
    final harness = await _startHarness(upstream, isAndroid: true);
    try {
      final preferences = await SharedPreferences.getInstance();
      final persistentDeviceId = preferences.getString('chatgpt_anon_device_id');
      expect(persistentDeviceId, isNotNull);

      final result = await harness.runtime.probeAndroidHostRequirements();
      final request = probeRequest;
      expect(request, isNotNull);
      final headers = {
        for (final entry in request!.headers.entries) entry.key.toLowerCase(): entry.value,
      };
      expect(request.method, 'POST');
      expect(request.body, '{}');
      expect(request.followRedirects, isFalse);
      expect(headers['oai-device-id'], persistentDeviceId);
      expect(headers['oai-client-type'], 'android');
      expect(headers['user-agent'], 'DSH/1.4.1+1 (Android)');
      expect(headers['accept'], 'text/event-stream');
      expect(headers['content-type'], 'application/json');
      expect(headers.containsKey('oai-package-name'), isFalse);
      expect(headers.containsKey('oai-client-version'), isFalse);
      expect(headers.keys.any((key) => key.contains('sentinel') || key.contains('turnstile') || key.contains('proof')), isFalse);
      expect(result.statusCode, HttpStatus.ok);
      expect(result.tokenPresent, isTrue);
      expect(result.requirementsClearForNoMessagePrepare, isTrue);
      expect(result.responseKeys, contains('token'));
      expect(result.toString(), isNot(contains('secret-probe-token')));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('Android-host preflight diagnostics log only safe summary fields', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      return http.Response(jsonEncode({
        'token': 'secret-probe-token',
        'force_login': true,
        'persona': 'chatgpt-noauth',
        'proofofwork': {'required': true},
        'turnstile': {'required': true},
        'so': {'required': true},
      }), 200, headers: {'content-type': 'application/json'});
    });
    final harness = await _startHarness(upstream, isAndroid: true);
    final previousDebugPrint = debugPrint;
    final logged = <String>[];
    debugPrint = (String? message, {int? wrapWidth}) {
      if (message != null) logged.add(message);
    };
    try {
      await harness.runtime.probeAndroidHostRequirements();
      expect(logged, hasLength(1));
      expect(logged.single, contains('http=200'));
      expect(logged.single, contains('force_login=true'));
      expect(logged.single, contains('pow=required'));
      expect(logged.single, contains('turnstile=required'));
      expect(logged.single, contains('so=required'));
      expect(logged.single, isNot(contains('secret-probe-token')));
      expect(logged.single, isNot(contains('chatgpt-noauth')));
    } finally {
      debugPrint = previousDebugPrint;
      await _stopHarness(harness);
    }
  });

  test('Android-host requirements probe reports login and challenge gates without another request', () async {
    var probePosts = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      probePosts++;
      expect(request.url.path, '/backend-anon/sentinel/chat-requirements');
      return http.Response(jsonEncode({
        'token': 'secret-probe-token',
        'force_login': true,
        'persona': 'chatgpt-noauth',
        'proofofwork': {'required': true},
        'turnstile': {'required': true},
        'so': {'required': true},
      }), 200, headers: {'content-type': 'application/json'});
    });
    final harness = await _startHarness(upstream, isAndroid: true);
    try {
      final result = await harness.runtime.probeAndroidHostRequirements();
      expect(probePosts, 1);
      expect(result.forceLogin, isTrue);
      expect(result.persona, 'chatgpt-noauth');
      expect(result.hasRequiredChallenge, isTrue);
      expect(result.requirementsClearForNoMessagePrepare, isFalse);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('Android-host requirements probe is rejected outside Android', () async {
    var probePosts = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      probePosts++;
      return http.Response('{}', 200);
    });
    final harness = await _startHarness(upstream);
    try {
      await expectLater(
        harness.runtime.probeAndroidHostRequirements(),
        throwsA(isA<StateError>()),
      );
      expect(probePosts, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('loopback bridge requires its generated bearer key and lists real models', () async {
    final upstream = MockClient((request) async {
      expect(request.method, 'GET');
      expect(request.url.path, '/backend-anon/models');
      return http.Response(jsonEncode({
        'models': [{'slug': 'auto', 'title': 'Auto'}],
      }), 200);
    });
    final harness = await _startHarness(upstream);
    try {
      expect(harness.runtime.error, contains('основной маршрут не выбран'));
      final base = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/models');
      final denied = await harness.localClient.get(base);
      expect(denied.statusCode, HttpStatus.unauthorized);
      final allowed = await harness.localClient.get(base, headers: {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
      });
      expect(allowed.statusCode, HttpStatus.ok);
      expect(jsonDecode(allowed.body)['data'][0]['id'], 'auto');
      expect(harness.draft().baseUrl, matches(RegExp(r'^http://127\.0\.0\.1:\d+/v1$')));
      expect(harness.runtime.providerEnabled, isTrue);
      expect(harness.runtime.hasSuccessfulTurn, isFalse);
      expect(harness.runtime.statusLabel, contains('основной маршрут не выбран'));
      expect(harness.runtime.statusLabel, isNot(contains('завершилась ошибкой')));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('GPT-6 and Auto use a bounded DSH-local completion reservation', () async {
    final upstream = MockClient((request) async => http.Response(jsonEncode({
      'models': [
        {'slug': 'gpt-6', 'title': 'GPT-6', 'max_tokens': 34834},
        {'slug': 'auto', 'title': 'Auto', 'max_tokens': 34834},
      ],
    }), 200));
    final harness = await _startHarness(upstream);
    try {
      final models = {for (final model in harness.draft().models) model.id: model};
      expect(models.keys, containsAll(['gpt-6', 'auto']));
      for (final id in ['gpt-6', 'auto']) {
        expect(models[id]!.contextWindow, 34834);
        expect(models[id]!.maxTokens, 8192);
      }
    } finally {
      await _stopHarness(harness);
    }
  });

  test('inline conversation detail metadata refreshes visible anonymous limits', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final limits = {
        'type': 'conversation_detail_metadata',
        'limits_progress': [
          {'feature_name': 'file_upload', 'remaining': 2, 'reset_after': '2026-12-15T00:00:00Z'},
        ],
        'model_limits': [{'model_slug': 'gpt-5-6-mini'}],
        'blocked_features': [{'name': 'image_gen'}],
      };
      final frame = {
        'o': 'replace', 'p': '/message', 'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Answer with updated limits']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(limits)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode(_chatBody()),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Answer with updated limits'));
      expect(harness.runtime.limitsSnapshot?['limits_progress'], isA<List>());
      expect((harness.runtime.limitsSnapshot?['model_limits'] as List).single['model_slug'], 'gpt-5-6-mini');
      expect((harness.runtime.limitsSnapshot?['blocked_features'] as List).single['name'], 'image_gen');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('legacy OpenAI model aliases resolve only to available backend slugs', () async {
    Map<String, dynamic>? sentBody;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [
            {'slug': 'auto', 'title': 'Auto'},
            {'slug': 'gpt-5-3-mini', 'title': 'GPT-5.3 Mini'},
          ],
        }), 200);
      }
      sentBody = jsonDecode(request.body) as Map<String, dynamic>;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'gpt-5-3-mini'},
          'content': {'parts': ['Alias resolved']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({..._chatBody(), 'model': 'gpt-4o-mini'}),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Alias resolved'));
      expect(sentBody?['model'], 'gpt-5-3-mini');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('legacy model alias is rejected when its target slug is absent from the live catalogue', () async {
    var generationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      generationCalls++;
      return http.Response('unexpected', 500);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({..._chatBody(), 'model': 'gpt-4o-mini'}),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('gpt-5-3-mini'));
      expect(generationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('session limits use the persistent chat device id, not the probe id', () async {
    String? catalogueDeviceId;
    String? limitsDeviceId;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        catalogueDeviceId = request.headers['OAI-Device-Id'];
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      expect(request.url.path, '/backend-anon/conversation/init');
      limitsDeviceId = request.headers['OAI-Device-Id'];
      return http.Response(jsonEncode({
        'limits_progress': [{'feature_name': 'text', 'remaining': 7, 'reset_after': '2026-12-15T00:00:00Z'}],
      }), 200);
    });
    final harness = await _startHarness(upstream);
    try {
      await harness.runtime.refreshLimits();
      final preferences = await SharedPreferences.getInstance();
      final chatDeviceId = preferences.getString('chatgpt_anon_device_id');
      expect(catalogueDeviceId, isNot(chatDeviceId));
      expect(limitsDeviceId, chatDeviceId);
      expect(harness.runtime.limitsSnapshot?['limits_progress'], isA<List>());
    } finally {
      await _stopHarness(harness);
    }
  });

  test('text attachments are included in the upstream prompt', () async {
    String? sentPrompt;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      sentPrompt = (((body['messages'] as List).single as Map)['content'] as Map)['parts'].toString();
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Attachment read']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'text_attachments': [
            {'name': 'notes.txt', 'content': 'Important fact: the launch date is Friday.'},
          ],
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Attachment read'));
      expect(sentPrompt, contains('[Attached file 1]:'));
      expect(sentPrompt, contains('notes.txt'));
      expect(sentPrompt, contains('Important fact: the launch date is Friday.'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('invalid text attachments are rejected before upstream generation', () async {
    var generationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      generationCalls++;
      return http.Response('unexpected', 500);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({..._chatBody(), 'text_attachments': [{'name': 'missing content'}]}),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('text_attachments'));
      expect(generationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('validated reference turn options reach the upstream request body', () async {
    Map<String, dynamic>? sentBody;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      sentBody = jsonDecode(request.body) as Map<String, dynamic>;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Options accepted']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'force_use_search': true,
          'force_use_tools': false,
          'force_use_canvas': true,
          'thinking_effort': 'extended',
          'service_tier': 'priority',
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Options accepted'));
      expect(sentBody?['force_use_search'], isTrue);
      expect(sentBody?['force_use_tools'], isFalse);
      expect(sentBody?['force_use_canvas'], isTrue);
      expect(sentBody?['thinking_effort'], 'extended');
      expect(sentBody?['service_tier'], 'priority');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('streamed JSON mode buffers raw text and emits only extracted JSON', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Preamble\n```json\n{"streamed":true}\n```']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'stream': true,
          'response_format': {'type': 'json_object'},
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      final streamedFrames = response.body
          .split('\n')
          .where((line) => line.startsWith('data: '))
          .map((line) => line.substring(6))
          .where((data) => data != '[DONE]')
          .map((data) => jsonDecode(data))
          .whereType<Map>();
      final streamedContent = streamedFrames.map((frame) {
        final choices = frame['choices'];
        if (choices is! List || choices.isEmpty) return '';
        final choice = choices.first;
        if (choice is! Map) return '';
        final delta = choice['delta'];
        return delta is Map ? (delta['content'] as String? ?? '') : '';
      }).join();
      expect(streamedContent, '{"streamed":true}');
      expect(response.body, isNot(contains('Preamble')));
      expect(response.body, contains('data: [DONE]'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('invalid JSON decoding keeps the completed upstream cursor committed', () async {
    var historyRequested = false;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (request.method == 'GET' && request.url.path == '/backend-anon/conversation/conversation-json-committed') {
        historyRequested = true;
        return http.Response(jsonEncode({
          'current_node': 'assistant-json-invalid',
          'mapping': {
            'assistant-json-invalid': {
              'parent': 'user-json-invalid',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Not JSON']},
              },
            },
            'user-json-invalid': {
              'parent': 'root',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Return JSON']},
              },
            },
            'root': {'parent': null, 'message': null},
          },
        }), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-json-invalid',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['This is not JSON']},
        },
      };
      return http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': 'conversation-json-committed'})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-json-committed',
      };
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: headers,
        body: jsonEncode({
          ..._chatBody(),
          'stream': false,
          'response_format': {'type': 'json_object'},
        }),
      );
      expect(response.statusCode, HttpStatus.badGateway);
      expect(response.body, contains('invalid_json_reply'));

      final history = await harness.localClient.get(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/history'),
        headers: headers,
      );
      expect(history.statusCode, HttpStatus.ok);
      expect(historyRequested, isTrue);
      expect(history.body, contains('Return JSON'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('text response_format is accepted as ordinary text mode', () async {
    Map<String, dynamic>? sentUpstreamBody;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      sentUpstreamBody = jsonDecode(request.body) as Map<String, dynamic>;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Ordinary text response']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'stream': false,
          'response_format': {'type': 'text'},
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      final completion = jsonDecode(response.body) as Map<String, dynamic>;
      final content = ((completion['choices'] as List).single as Map)['message']['content'];
      expect(content, 'Ordinary text response');
      expect(sentUpstreamBody, isNotNull);
      expect(sentUpstreamBody!.containsKey('response_format'), isFalse);
      final messages = sentUpstreamBody!['messages'] as List;
      final prompt = (messages.single as Map)['content']['parts'].single as String;
      expect(prompt, contains('Return a short confirmation.'));
      expect(prompt, isNot(contains('Respond with valid JSON only')));
      expect(harness.runtime.hasSuccessfulTurn, isTrue);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('JSON response_format returns extracted JSON without appending citations', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {
            'model_slug': 'auto',
            'content_references': [
              {
                'items': [
                  {
                    'title': 'Reference',
                    'url': 'https://example.com/reference',
                    'attribution': 'Example',
                  },
                ],
              },
            ],
          },
          'content': {'parts': ['Result:\n```json\n{"ok":true,"count":2}\n```']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'stream': false,
          'response_format': {'type': 'json_object'},
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      final completion = jsonDecode(response.body) as Map<String, dynamic>;
      final content = ((completion['choices'] as List).single as Map)['message']['content'];
      expect(content, '{"ok":true,"count":2}');
      expect(content, isNot(contains('example.com')));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('upstream max_tokens finish detail is preserved as OpenAI length', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {
            'model_slug': 'auto',
            'finish_details': {'type': 'max_tokens'},
          },
          'content': {'parts': ['A bounded answer']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode(_chatBody()),
      );
      expect(response.statusCode, HttpStatus.ok);
      final finishChunks = response.body
          .split('\n')
          .where((line) => line.startsWith('data: ') && line != 'data: [DONE]')
          .map((line) => jsonDecode(line.substring(6)) as Map<String, dynamic>)
          .where((chunk) => ((chunk['choices'] as List).single as Map)['finish_reason'] != null)
          .toList();
      expect(finishChunks, hasLength(1));
      expect(((finishChunks.single['choices'] as List).single as Map)['finish_reason'], 'length');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('unsupported reference turn options fail locally before upstream generation', () async {
    var generationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      generationCalls++;
      return http.Response('unexpected', 500);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({..._chatBody(), 'thinking_effort': 'maximum'}),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('thinking_effort'));
      expect(generationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('authenticated local translation route uses an isolated utility device id', () async {
    String? catalogueDeviceId;
    String? translationDeviceId;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        catalogueDeviceId = request.headers['OAI-Device-Id'];
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      expect(request.method, 'POST');
      expect(request.url.path, '/backend-anon/language-learning-block/translate');
      translationDeviceId = request.headers['OAI-Device-Id'];
      expect(translationDeviceId, isNotEmpty);
      expect(translationDeviceId, catalogueDeviceId);
      expect(request.headers['X-OpenAI-Target-Path'], '/backend-anon/language-learning-block/translate');
      expect(jsonDecode(request.body), {
        'text': 'Guten Morgen',
        'targetLanguageCode': 'English',
        'sourceLanguageCode': 'German',
      });
      return http.Response(jsonEncode({'translated_text': 'Good morning'}), 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/translate'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          'text': 'Guten Morgen',
          'target_language': 'English',
          'source_language': 'German',
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(jsonDecode(response.body), {'translation': 'Good morning'});
      expect(translationDeviceId, catalogueDeviceId);
      final preferences = await SharedPreferences.getInstance();
      expect(translationDeviceId, isNot(preferences.getString('chatgpt_anon_device_id')));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('local translation route preserves upstream unsupported-language HTTP 400', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      return http.Response(jsonEncode({'detail': 'Invalid target language'}), 400);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/translate'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'text': 'hello', 'target_language': 'en-GB'}),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('Invalid target language'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('local translation route rejects missing target language before upstream request', () async {
    var translationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      translationCalls++;
      return http.Response('{}', 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/translate'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'text': 'Guten Morgen'}),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('target_language'));
      expect(translationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  for (final entry in {403: 'unusual activity', 429: 'rate limit'}.entries) {
    test('loopback bridge preserves upstream HTTP ${entry.key}', () async {
      final upstream = MockClient((request) async {
        if (request.url.path == '/backend-anon/models') {
          return http.Response(jsonEncode({
            'models': [{'slug': 'auto', 'title': 'Auto'}],
          }), 200);
        }
        expect(request.url.path, '/backend-anon/conversation');
        expect(request.headers['OAI-Device-Id'], isNotEmpty);
        final names = request.headers.keys.map((name) => name.toLowerCase()).toSet();
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier', 'x-sentinel-payload',
        }), isEmpty);
        return http.Response(jsonEncode({'detail': entry.value}), entry.key);
      });
      final harness = await _startHarness(upstream);
      try {
        final response = await harness.localClient.post(
          Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
          headers: {
            'Authorization': 'Bearer ${harness.draft().apiKey}',
            'Content-Type': 'application/json',
          },
          body: jsonEncode(_chatBody()),
        );
        expect(response.statusCode, entry.key);
        expect(response.body, contains(entry.value));
        expect(harness.runtime.error, contains(entry.value));
        if (entry.key == 403) {
          expect(harness.runtime.error, contains('upstream unusual-activity restriction'));
        }
        expect(harness.runtime.statusLabel, contains('завершилась ошибкой'));
        expect(harness.runtime.hasSuccessfulTurn, isFalse);
      } finally {
        await _stopHarness(harness);
      }
    });
  }

  test('successful generation clears a previous upstream refusal in the status UI', () async {
    var conversationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      conversationCalls++;
      if (conversationCalls == 1) {
        return http.Response(jsonEncode({'detail': 'unusual activity'}), 403);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'content': {'parts': ['Recovered']},
        },
      };
      return http.Response('data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n', 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
      };
      final rejected = await harness.localClient.post(uri, headers: headers, body: jsonEncode(_chatBody()));
      expect(rejected.statusCode, HttpStatus.forbidden);
      expect(harness.runtime.error, contains('unusual activity'));
      expect(harness.runtime.hasSuccessfulTurn, isFalse);

      final recovered = await harness.localClient.post(uri, headers: headers, body: jsonEncode(_chatBody()));
      expect(recovered.statusCode, HttpStatus.ok);
      expect(recovered.body, contains('Recovered'));
      expect(harness.runtime.error, isNull);
      expect(harness.runtime.hasSuccessfulTurn, isTrue);
      expect(harness.runtime.statusLabel, contains('генерация прошла успешно'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('request-shape diagnostics never include message, tool, or schema contents', () {
    final summary = chatGptAnonRequestShapeDiagnostic({
      'messages': [{'role': 'user', 'content': 'private-message-marker'}],
      'tools': [
        {'type': 'function', 'function': {
          'name': 'private-tool-name',
          'parameters': {'type': 'object', 'properties': {'secret': {'type': 'string'}}},
        }},
      ],
      'tool_choice': 'auto',
      'response_format': {
        'type': 'json_schema',
        'json_schema': {'name': 'private-schema-name', 'schema': {'secret': 'private-schema-marker'}},
      },
    });
    expect(summary, contains('tools=list(count=1)'));
    expect(summary, contains('tool_choice=string(auto)'));
    expect(summary, contains('response_format=map(type=json_schema)'));
    expect(summary, isNot(contains('private-message-marker')));
    expect(summary, isNot(contains('private-tool-name')));
    expect(summary, isNot(contains('private-schema-name')));
    expect(summary, isNot(contains('private-schema-marker')));
  });

  test('mock DSH default agent request with optional tools succeeds as text-only Anonymous', () async {
    Map<String, dynamic>? sentUpstreamBody;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      sentUpstreamBody = jsonDecode(request.body) as Map<String, dynamic>;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Anonymous text-only answer']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'tools': [
            {
              'type': 'function',
              'function': {
                'name': 'search_web',
                'description': 'Search the web for current information.',
                'parameters': {
                  'type': 'object',
                  'properties': {'query': {'type': 'string'}},
                  'required': ['query'],
                },
              },
            },
          ],
          'tool_choice': 'auto',
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Anonymous text-only answer'));
      expect(sentUpstreamBody, isNotNull);
      expect(sentUpstreamBody!.containsKey('tools'), isFalse);
      expect(sentUpstreamBody!.containsKey('tool_choice'), isFalse);
      final messages = sentUpstreamBody!['messages'] as List;
      final content = (messages.single as Map)['content'] as Map;
      expect((content['parts'] as List).single, contains('Return a short confirmation.'));
      expect(harness.runtime.hasSuccessfulTurn, isTrue);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('Anonymous rejects DSH requests that require tool execution', () async {
    var generationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      generationCalls++;
      return http.Response('unexpected', 500);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'tools': [
            {'type': 'function', 'function': {'name': 'must_execute'}},
          ],
          'tool_choice': 'required',
        }),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('required function tools'));
      expect(generationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('Anonymous continues to reject unsupported JSON Schema response format', () async {
    var generationCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      generationCalls++;
      return http.Response('unexpected', 500);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          ..._chatBody(),
          'response_format': {
            'type': 'json_schema',
            'json_schema': {'name': 'answer', 'schema': {'type': 'object'}},
          },
        }),
      );
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('response_format'));
      expect(generationCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('restores the upstream cursor for the same DSH session after runtime restart', () async {
    final sessionId = 'dsh-persisted-session';
    final firstUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-persisted-1',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['First persisted answer']},
        },
      };
      return http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': 'conversation-persisted'})}\n\n'
        'data: ${jsonEncode({'type': 'title_generation', 'title': 'Persisted conversation title'})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final first = await _startHarness(firstUpstream);
    try {
      final response = await first.localClient.post(
        Uri.parse('http://127.0.0.1:${first.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${first.draft().apiKey}',
          'Content-Type': 'application/json',
          'x-deepseek-harness-session-id': sessionId,
        },
        body: jsonEncode(_chatBody()),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('First persisted answer'));
    } finally {
      await _stopHarness(first);
    }

    Map<String, dynamic>? resumedBody;
    final secondUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (request.method == 'GET' && request.url.path == '/backend-anon/conversation/conversation-persisted') {
        return http.Response(jsonEncode({
          'current_node': 'assistant-persisted-1',
          'mapping': {
            'assistant-persisted-1': {
              'parent': 'user-persisted-1',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['First persisted answer']},
              },
            },
            'user-persisted-1': {
              'parent': 'root',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Return a short confirmation.']},
              },
            },
            'root': {'parent': null, 'message': null},
          },
        }), 200);
      }
      resumedBody = jsonDecode(request.body) as Map<String, dynamic>;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-persisted-2',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Restored follow-up answer']},
        },
      };
      return http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': 'conversation-persisted'})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final second = await _startHarness(secondUpstream, resetPreferences: false);
    try {
      final restoredHistory = await second.localClient.get(
        Uri.parse('http://127.0.0.1:${second.runtime.port}/v1/chat/history'),
        headers: {
          'Authorization': 'Bearer ${second.draft().apiKey}',
          'x-deepseek-harness-session-id': sessionId,
        },
      );
      expect(restoredHistory.statusCode, HttpStatus.ok);
      expect(
        (jsonDecode(restoredHistory.body) as Map<String, dynamic>)['title'],
        'Persisted conversation title',
      );
      final followUp = {
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'Return a short confirmation.'},
          {'role': 'assistant', 'content': 'First persisted answer'},
          {'role': 'user', 'content': 'Continue after restart.'},
        ],
      };
      final response = await second.localClient.post(
        Uri.parse('http://127.0.0.1:${second.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${second.draft().apiKey}',
          'Content-Type': 'application/json',
          'x-deepseek-harness-session-id': sessionId,
        },
        body: jsonEncode(followUp),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Restored follow-up answer'));
      expect(resumedBody?['conversation_id'], 'conversation-persisted');
      expect(resumedBody?['parent_message_id'], 'assistant-persisted-1');
      expect((resumedBody?['messages'] as List).single['content']['parts'].single, 'Continue after restart.');
    } finally {
      await _stopHarness(second);
    }
  });

  test('JSON mode is explicitly retracted after a runtime restart', () async {
    const sessionId = 'dsh-json-mode-session';
    String? firstPrompt;
    final firstUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      firstPrompt = ((body['messages'] as List).single['content'] as Map)['parts'].single as String;
      final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-json'};
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-json-1',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['{"ok":true}']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(resume)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final first = await _startHarness(firstUpstream);
    try {
      final response = await first.localClient.post(
        Uri.parse('http://127.0.0.1:${first.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${first.draft().apiKey}',
          'Content-Type': 'application/json',
          'x-deepseek-harness-session-id': sessionId,
        },
        body: jsonEncode({
          ..._chatBody(),
          'response_format': {'type': 'json_object'},
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(firstPrompt, contains('Respond with valid JSON only'));
    } finally {
      await _stopHarness(first);
    }

    String? followUpPrompt;
    final secondUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      followUpPrompt = ((body['messages'] as List).single['content'] as Map)['parts'].single as String;
      final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-json'};
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-json-2',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Ordinary prose restored']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(resume)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final second = await _startHarness(secondUpstream, resetPreferences: false);
    try {
      final response = await second.localClient.post(
        Uri.parse('http://127.0.0.1:${second.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${second.draft().apiKey}',
          'Content-Type': 'application/json',
          'x-deepseek-harness-session-id': sessionId,
        },
        body: jsonEncode({
          'model': 'auto',
          'stream': true,
          'messages': [
            {'role': 'user', 'content': 'Give me JSON.'},
            {'role': 'assistant', 'content': '{"ok":true}'},
            {'role': 'user', 'content': 'Now answer in ordinary prose.'},
          ],
        }),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Ordinary prose restored'));
      expect(followUpPrompt, contains('Stop answering in JSON'));
      expect(followUpPrompt, isNot(contains('Respond with valid JSON only')));
    } finally {
      await _stopHarness(second);
    }
  });

  test('failed partial turn rolls back to the last confirmed upstream cursor', () async {
    var generationCalls = 0;
    Map<String, dynamic>? retryBody;
    final upstream = _StreamingClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.StreamedResponse(
          Stream.value(utf8.encode(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}))),
          HttpStatus.ok,
        );
      }
      generationCalls++;
      if (generationCalls == 1) {
        final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-confirmed'};
        final frame = {
          'o': 'replace', 'p': '/message', 'v': {
            'id': 'assistant-confirmed',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'auto'},
            'content': {'parts': ['Confirmed answer']},
          },
        };
        return http.StreamedResponse(
          Stream.value(utf8.encode('data: ${jsonEncode(resume)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n')),
          HttpStatus.ok,
          headers: {'content-type': 'text/event-stream'},
        );
      }
      if (generationCalls == 2) {
        final controller = StreamController<List<int>>();
        final resume = {'type': 'resume_conversation_token', 'conversation_id': 'unconfirmed-conversation'};
        final frame = {
          'o': 'replace', 'p': '/message', 'v': {
            'id': 'assistant-unconfirmed',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'auto'},
            'content': {'parts': ['Partial unconfirmed answer']},
          },
        };
        controller.add(utf8.encode('data: ${jsonEncode(resume)}\n\n'));
        controller.add(utf8.encode('data: ${jsonEncode(frame)}\n\n'));
        controller.addError(StateError('simulated upstream stream interruption'));
        controller.close();
        return http.StreamedResponse(controller.stream, HttpStatus.ok, headers: {'content-type': 'text/event-stream'});
      }
      retryBody = jsonDecode(await request.finalize().bytesToString()) as Map<String, dynamic>;
      final frame = {
        'o': 'replace', 'p': '/message', 'v': {
          'id': 'assistant-recovered',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Recovered answer']},
        },
      };
      return http.StreamedResponse(
        Stream.value(utf8.encode('data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n')),
        HttpStatus.ok,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-cursor-rollback',
      };
      final first = await harness.localClient.post(uri, headers: headers, body: jsonEncode(_chatBody()));
      expect(first.statusCode, HttpStatus.ok);
      expect(first.body, contains('Confirmed answer'));

      final second = await harness.localClient.post(uri, headers: headers, body: jsonEncode({
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'first'},
          {'role': 'assistant', 'content': 'Confirmed answer'},
          {'role': 'user', 'content': 'turn that will be interrupted'},
        ],
      }));
      expect(second.statusCode, HttpStatus.ok);
      expect(second.body, contains('simulated upstream stream interruption'));

      final third = await harness.localClient.post(uri, headers: headers, body: jsonEncode({
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'first'},
          {'role': 'assistant', 'content': 'Confirmed answer'},
          {'role': 'user', 'content': 'retry after interruption'},
        ],
      }));
      expect(third.statusCode, HttpStatus.ok);
      expect(third.body, contains('Recovered answer'));
      expect(retryBody?['conversation_id'], 'conversation-confirmed');
      expect(retryBody?['parent_message_id'], 'assistant-confirmed');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('failed turn restores the last confirmed conversation title', () async {
    var generation = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (request.method == 'GET') {
        expect(request.url.path, '/backend-anon/conversation/conversation-title-rollback');
        return http.Response(jsonEncode({
          'current_node': 'assistant-1',
          'mapping': {
            'assistant-1': {
              'parent': 'user-1',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Confirmed answer']},
              },
            },
            'user-1': {
              'parent': 'root',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['First question']},
              },
            },
            'root': {'parent': null, 'message': null},
          },
        }), 200);
      }
      generation++;
      if (generation == 1) {
        final resume = {
          'type': 'resume_conversation_token',
          'conversation_id': 'conversation-title-rollback',
        };
        final title = {'type': 'title_generation', 'title': 'Confirmed title'};
        final frame = {
          'o': 'replace',
          'p': '/message',
          'v': {
            'id': 'assistant-title-1',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'auto'},
            'content': {'parts': ['Confirmed answer']},
          },
        };
        return http.Response(
          'data: ${jsonEncode(resume)}\n\n'
          'data: ${jsonEncode(title)}\n\n'
          'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
          200,
          headers: {'content-type': 'text/event-stream'},
        );
      }
      final changedTitle = {'type': 'title_generation', 'title': 'Unconfirmed title'};
      final partial = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-title-2',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Partial answer']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(changedTitle)}\n\n'
        'data: ${jsonEncode(partial)}\n\n'
        'data: {malformed-json}\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-title-rollback',
      };
      final first = await harness.localClient.post(uri, headers: headers, body: jsonEncode(_chatBody()));
      expect(first.statusCode, HttpStatus.ok);

      final second = await harness.localClient.post(uri, headers: headers, body: jsonEncode({
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'First question'},
          {'role': 'assistant', 'content': 'Confirmed answer'},
          {'role': 'user', 'content': 'Interrupt this title update'},
        ],
      }));
      expect(second.statusCode, HttpStatus.ok);
      expect(second.body, contains('malformed_json_frame'));

      final history = await harness.localClient.get(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/history'),
        headers: headers,
      );
      expect(history.statusCode, HttpStatus.ok);
      expect((jsonDecode(history.body) as Map<String, dynamic>)['title'], 'Confirmed title');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('anonymous web citations are appended to the DSH reply', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {
            'model_slug': 'auto',
            'content_references': [
              {
                'items': [
                  {
                    'title': 'Source title',
                    'url': 'https://example.com/article',
                    'attribution': 'Example News',
                  },
                ],
              },
            ],
          },
          'content': {'parts': ['Answer backed by search']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode(_chatBody()),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Answer backed by search'));
      expect(response.body, contains('Sources:'));
      expect(response.body, contains('Source title — Example News: https://example.com/article'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('loopback preflight allows the DSH session header required for continuity', () async {
    final upstream = MockClient((request) async {
      return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final request = http.Request(
        'OPTIONS',
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
      )..headers['Access-Control-Request-Headers'] =
          'authorization,content-type,x-deepseek-harness-session-id';
      final response = await harness.localClient.send(request);
      expect(response.statusCode, HttpStatus.noContent);
      final allowed = response.headers['access-control-allow-headers'] ?? '';
      expect(allowed.toLowerCase(), contains('x-deepseek-harness-session-id'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('authenticated history route restores the same-device conversation transcript', () async {
    String? generationDeviceId;
    String? historyDeviceId;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (request.method == 'POST' && request.url.path == '/backend-anon/conversation') {
        generationDeviceId = request.headers['OAI-Device-Id'];
        final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-history'};
        final frame = {
          'o': 'replace',
          'p': '/message',
          'v': {
            'id': 'assistant-history',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'auto'},
            'content': {'parts': ['Answer from first turn']},
          },
        };
        return http.Response(
          'data: ${jsonEncode(resume)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
          200,
          headers: {'content-type': 'text/event-stream'},
        );
      }
      expect(request.method, 'GET');
      expect(request.url.path, '/backend-anon/conversation/conversation-history');
      historyDeviceId = request.headers['OAI-Device-Id'];
      expect(request.headers['X-OpenAI-Target-Path'], request.url.path);
      return http.Response(jsonEncode({
        'title': 'Restored title',
        'current_node': 'assistant-1',
        'mapping': {
          'assistant-1': {
            'parent': 'user-1',
            'message': {
              'author': {'role': 'assistant'},
              'content': {'parts': ['Answer from first turn']},
            },
          },
          'user-1': {
            'parent': 'root',
            'message': {
              'author': {'role': 'user'},
              'content': {'parts': ['Question from first turn']},
            },
          },
          'root': {
            'parent': null,
            'message': {
              'author': {'role': 'system'},
              'content': {'parts': ['system scaffolding']},
            },
          },
        },
      }), 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-history-session',
      };
      final chat = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: headers,
        body: jsonEncode(_chatBody()),
      );
      expect(chat.statusCode, HttpStatus.ok);

      final history = await harness.localClient.get(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/history'),
        headers: headers,
      );
      expect(history.statusCode, HttpStatus.ok);
      final detail = jsonDecode(history.body) as Map<String, dynamic>;
      expect(detail['id'], 'conversation-history');
      expect(detail['title'], 'Restored title');
      expect(detail['messages'], [
        {'role': 'user', 'content': 'Question from first turn'},
        {'role': 'assistant', 'content': 'Answer from first turn'},
      ]);
      expect(historyDeviceId, generationDeviceId);
      final preferences = await SharedPreferences.getInstance();
      expect(historyDeviceId, preferences.getString('chatgpt_anon_device_id'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('history route does not send an upstream request for a session without a conversation', () async {
    var historyCalls = 0;
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      historyCalls++;
      return http.Response('{}', 200);
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.get(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/history'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'x-deepseek-harness-session-id': 'dsh-empty-history',
        },
      );
      expect(response.statusCode, HttpStatus.notFound);
      expect(response.body, contains('No upstream conversation'));
      expect(historyCalls, 0);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('uses the DSH session id to continue upstream conversations without mixing chats', () async {
    final requests = <Map<String, dynamic>>[];
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      requests.add(body);
      final index = requests.length;
      final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-1'};
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-$index',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Answer $index']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(resume)}\n\ndata: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-session-one',
      };
      final first = await harness.localClient.post(uri, headers: headers, body: jsonEncode(_chatBody()));
      expect(first.statusCode, HttpStatus.ok);

      final followUp = {
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'Return a short confirmation.'},
          {'role': 'assistant', 'content': 'Answer 1'},
          {'role': 'user', 'content': 'Continue with the second turn.'},
        ],
      };
      final second = await harness.localClient.post(uri, headers: headers, body: jsonEncode(followUp));
      expect(second.statusCode, HttpStatus.ok);
      expect(requests[1]['conversation_id'], 'conversation-1');
      expect(requests[1]['parent_message_id'], 'assistant-1');
      expect((requests[1]['messages'] as List).single['content']['parts'].single, 'Continue with the second turn.');

      final otherHeaders = {...headers, 'x-deepseek-harness-session-id': 'dsh-session-two'};
      final other = await harness.localClient.post(uri, headers: otherHeaders, body: jsonEncode(_chatBody()));
      expect(other.statusCode, HttpStatus.ok);
      expect(requests[2].containsKey('conversation_id'), isFalse);
      expect((requests[2]['messages'] as List).single['content']['parts'].single, contains('Return a short confirmation.'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('loopback bridge converts upstream SSE to OpenAI chat completion chunks', () async {
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({
          'models': [{'slug': 'auto', 'title': 'Auto'}],
        }), 200);
      }
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['DSH bridge stream OK']},
        },
      };
      return http.Response(
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final harness = await _startHarness(upstream);
    try {
      final response = await harness.localClient.post(
        Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
        headers: {
          'Authorization': 'Bearer ${harness.draft().apiKey}',
          'Content-Type': 'application/json',
        },
        body: jsonEncode(_chatBody()),
      );
      expect(response.statusCode, HttpStatus.ok);
      expect(response.headers['content-type'], contains('text/event-stream'));
      expect(response.body, contains('DSH bridge stream OK'));
      expect(response.body, contains('[DONE]'));
      expect(harness.runtime.hasSuccessfulTurn, isTrue);
      expect(harness.runtime.statusLabel, contains('генерация прошла успешно'));
      expect(harness.runtime.error, isNull);
    } finally {
      await _stopHarness(harness);
    }
  });
  test('compaction requests are stateless and a changed DSH checkpoint starts a fresh upstream conversation after restart', () async {
    const sessionId = 'dsh-compaction-isolation';
    final firstRequests = <Map<String, dynamic>>[];
    final firstUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (request.method == 'GET' &&
          request.url.path == '/backend-anon/conversation/conversation-before-compaction') {
        return http.Response(jsonEncode({
          'title': 'Original user conversation',
          'current_node': null,
          'mapping': {},
        }), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      firstRequests.add(body);
      final isCompaction = firstRequests.length == 2;
      final conversationId = isCompaction
          ? 'conversation-summary-only'
          : 'conversation-before-compaction';
      final assistantId = isCompaction ? 'assistant-summary-only' : 'assistant-before-compaction';
      final answer = isCompaction ? 'Internal summary output' : 'Original user answer';
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': assistantId,
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': [answer]},
        },
      };
      final title = isCompaction ? 'Internal summary title' : 'Original user conversation';
      return http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': conversationId})}\n\n'
        'data: ${jsonEncode({'type': 'title_generation', 'title': title})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final first = await _startHarness(firstUpstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${first.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${first.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': sessionId,
      };
      final initial = await first.localClient.post(uri, headers: headers, body: jsonEncode({
        'model': 'auto',
        'stream': true,
        'messages': [{'role': 'user', 'content': 'Original user question'}],
      }));
      expect(initial.statusCode, HttpStatus.ok);
      expect(initial.body, contains('Original user answer'));

      final compaction = await first.localClient.post(
        uri,
        headers: {...headers, 'x-dsh-request-purpose': 'compaction'},
        body: jsonEncode({
          'model': 'auto',
          'stream': true,
          'tools': [
            {
              'type': 'function',
              'function': {
                'name': 'unused_tool',
                'parameters': {'type': 'object'},
              },
            },
          ],
          'tool_choice': 'auto',
          'response_format': {'type': 'text'},
          'messages': [
            {'role': 'user', 'content': 'Original user question'},
            {
              'role': 'assistant',
              'content': null,
              'tool_calls': [
                {
                  'id': 'call-1',
                  'type': 'function',
                  'function': {
                    'name': 'read_file',
                    'arguments': '{"path":"README.md"}',
                  },
                },
              ],
            },
            {
              'role': 'tool',
              'tool_call_id': 'call-1',
              'name': 'read_file',
              'content': 'README contents',
            },
            {'role': 'assistant', 'content': 'Original user answer'},
            {'role': 'user', 'content': 'Summarize this conversation into a checkpoint.'},
          ],
        }),
      );
      expect(compaction.statusCode, HttpStatus.ok);
      expect(compaction.body, contains('Internal summary output'));
      expect(first.runtime.hasSuccessfulTurn, isTrue);
      expect(firstRequests, hasLength(2));
      expect(firstRequests[1].containsKey('conversation_id'), isFalse);
      expect(firstRequests[1].containsKey('tools'), isFalse);
      final servicePrompt = (firstRequests[1]['messages'] as List)
          .single['content']['parts'].single as String;
      expect(servicePrompt, contains('Original user question'));
      expect(servicePrompt, contains('Original user answer'));
      expect(servicePrompt, contains('[TOOL CALL id=call-1] read_file arguments: {"path":"README.md"}'));
      expect(servicePrompt, contains('TOOL RESULT (read_file, call_id=call-1):\nREADME contents'));
      expect(servicePrompt, contains('Summarize this conversation'));

      final history = await first.localClient.get(
        Uri.parse('http://127.0.0.1:${first.runtime.port}/v1/chat/history'),
        headers: headers,
      );
      expect(history.statusCode, HttpStatus.ok);
      expect(
        (jsonDecode(history.body) as Map<String, dynamic>)['title'],
        'Original user conversation',
      );
    } finally {
      await _stopHarness(first);
    }

    final resumedRequests = <Map<String, dynamic>>[];
    final secondUpstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      final body = jsonDecode(request.body) as Map<String, dynamic>;
      resumedRequests.add(body);
      final index = resumedRequests.length;
      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-after-compaction-$index',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Answer after compaction $index']},
        },
      };
      return http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': 'conversation-after-compaction'})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      );
    });
    final second = await _startHarness(secondUpstream, resetPreferences: false);
    try {
      final uri = Uri.parse('http://127.0.0.1:${second.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${second.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': sessionId,
      };
      final compactedMessages = [
        {'role': 'user', 'content': '<compacted-summary>Checkpoint A</compacted-summary>'},
        {'role': 'user', 'content': 'Question after compaction'},
      ];
      final afterCompaction = await second.localClient.post(
        uri,
        headers: headers,
        body: jsonEncode({'model': 'auto', 'stream': true, 'messages': compactedMessages}),
      );
      expect(afterCompaction.statusCode, HttpStatus.ok);
      expect(resumedRequests, hasLength(1));
      expect(resumedRequests[0].containsKey('conversation_id'), isFalse);
      final restartedPrompt = (resumedRequests[0]['messages'] as List)
          .single['content']['parts'].single as String;
      expect(restartedPrompt, contains('Checkpoint A'));
      expect(restartedPrompt, contains('Question after compaction'));

      final followUp = await second.localClient.post(
        uri,
        headers: headers,
        body: jsonEncode({
          'model': 'auto',
          'stream': true,
          'messages': [
            ...compactedMessages,
            {'role': 'assistant', 'content': 'Answer after compaction 1'},
            {'role': 'user', 'content': 'Follow-up after compaction'},
          ],
        }),
      );
      expect(followUp.statusCode, HttpStatus.ok);
      expect(resumedRequests, hasLength(2));
      expect(resumedRequests[1]['conversation_id'], 'conversation-after-compaction');
      expect(resumedRequests[1]['parent_message_id'], 'assistant-after-compaction-1');
      expect(
        (resumedRequests[1]['messages'] as List).single['content']['parts'].single,
        'Follow-up after compaction',
      );
    } finally {
      await _stopHarness(second);
    }
  });

  test('compaction and ordinary requests for one DSH session cannot overlap', () async {
    final requestStarted = Completer<void>();
    final responseGate = Completer<http.Response>();
    final upstream = MockClient((request) async {
      if (request.url.path == '/backend-anon/models') {
        return http.Response(jsonEncode({'models': [{'slug': 'auto', 'title': 'Auto'}]}), 200);
      }
      if (!requestStarted.isCompleted) requestStarted.complete();
      return responseGate.future;
    });
    final harness = await _startHarness(upstream);
    try {
      final uri = Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions');
      final headers = {
        'Authorization': 'Bearer ${harness.draft().apiKey}',
        'Content-Type': 'application/json',
        'x-deepseek-harness-session-id': 'dsh-compaction-busy',
      };
      final compactionFuture = harness.localClient.post(
        uri,
        headers: {...headers, 'x-dsh-request-purpose': 'compaction'},
        body: jsonEncode({
          'model': 'auto',
          'stream': true,
          'messages': [
            {'role': 'user', 'content': 'History to summarize'},
            {'role': 'user', 'content': 'Summarize this history'},
          ],
        }),
      );
      await requestStarted.future;
      final concurrent = await harness.localClient.post(
        uri,
        headers: headers,
        body: jsonEncode(_chatBody()),
      );
      expect(concurrent.statusCode, HttpStatus.conflict);

      final frame = {
        'o': 'replace',
        'p': '/message',
        'v': {
          'id': 'assistant-compaction-busy',
          'author': {'role': 'assistant'},
          'metadata': {'model_slug': 'auto'},
          'content': {'parts': ['Compaction completed']},
        },
      };
      responseGate.complete(http.Response(
        'data: ${jsonEncode({'type': 'resume_conversation_token', 'conversation_id': 'conversation-compaction-busy'})}\n\n'
        'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      ));
      final compaction = await compactionFuture;
      expect(compaction.statusCode, HttpStatus.ok);
      expect(harness.runtime.hasSuccessfulTurn, isFalse);
    } finally {
      if (!responseGate.isCompleted) {
        responseGate.complete(http.Response('{}', 500));
      }
      await _stopHarness(harness);
    }
  });

}
