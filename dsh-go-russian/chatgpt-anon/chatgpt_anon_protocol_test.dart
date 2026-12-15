import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import '../../lib/providers/chatgpt_anon_client.dart';
import '../../lib/providers/chatgpt_anon_protocol.dart';

void main() {
  group('ChatGptAnonProtocol', () {
    test('normalizes complete text history and preserves roles', () {
      final prompt = ChatGptAnonProtocol.normalizeMessages([
        {'role': 'system', 'content': 'Be concise.'},
        {'role': 'developer', 'content': 'Stay factual.'},
        {'role': 'user', 'content': 'Question'},
        {'role': 'assistant', 'content': 'Earlier answer'},
        {'role': 'tool', 'content': 'Tool output'},
      ]);
      expect(prompt, contains('SYSTEM:\nBe concise.'));
      expect(prompt, contains('DEVELOPER:\nStay factual.'));
      expect(prompt, contains('USER:\nQuestion'));
      expect(prompt, contains('ASSISTANT:\nEarlier answer'));
      expect(prompt, contains('TOOL RESULT:\nTool output'));
    });

    test('extracts only the newest user turn for an established session', () {
      final messages = [
        {'role': 'user', 'content': 'first prompt'},
        {'role': 'assistant', 'content': 'first answer'},
        {'role': 'user', 'content': [{'type': 'text', 'text': 'second prompt'}]},
      ];
      expect(ChatGptAnonProtocol.lastUserMessage(messages), 'second prompt');
      expect(() => ChatGptAnonProtocol.lastUserMessage([{'role': 'assistant', 'content': 'no user'}]), throwsFormatException);
    });

    test('accepts text content arrays and rejects multimodal parts', () {
      final prompt = ChatGptAnonProtocol.normalizeMessages([
        {'role': 'user', 'content': [
          {'type': 'text', 'text': 'one'}, {'type': 'text', 'text': ' two'},
        ]},
      ]);
      expect(prompt, contains('one two'));
      expect(() => ChatGptAnonProtocol.normalizeMessages([
        {'role': 'user', 'content': [{'type': 'image_url', 'image_url': {'url': 'https://example.invalid/a.png'}}]},
      ]), throwsFormatException);
    });

    test('rejects unknown roles, absent user turns and tool calls', () {
      expect(() => ChatGptAnonProtocol.normalizeMessages([{'role': 'system', 'content': 'only system'}]), throwsFormatException);
      expect(() => ChatGptAnonProtocol.normalizeMessages([{'role': 'alien', 'content': 'x'}]), throwsFormatException);
      expect(() => ChatGptAnonProtocol.normalizeMessages([{'role': 'user', 'content': 'x', 'tool_calls': []}]), throwsFormatException);
    });

    test('flattens structured tool-call history into text only for compaction', () {
      final messages = [
        {'role': 'user', 'content': 'Read the project overview.'},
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
        {'role': 'assistant', 'content': 'I found the project overview.'},
      ];
      expect(() => ChatGptAnonProtocol.normalizeMessages(messages), throwsFormatException);
      final prompt = ChatGptAnonProtocol.normalizeMessages(messages, allowToolHistory: true);
      expect(prompt, contains('[TOOL CALL id=call-1] read_file arguments: {"path":"README.md"}'));
      expect(prompt, contains('TOOL RESULT (read_file, call_id=call-1):\nREADME contents'));
    });

    test('builds the verified request body subset and no identity headers', () {
      final body = ChatGptAnonProtocol.buildConversationBody(message: 'hello', model: 'gpt-test', id: 'message-1');
      expect(body['action'], 'next');
      expect(body['model'], 'gpt-test');
      expect(body['stream'], isTrue);
      expect((body['messages'] as List).single['author'], {'role': 'user'});
      expect(body.containsKey('Authorization'), isFalse);
      expect(body.containsKey('X-Sentinel-Payload'), isFalse);
    });

    test('reference turn options are emitted only when explicitly supplied', () {
      final body = ChatGptAnonProtocol.buildConversationBody(
        message: 'Search and reason.',
        model: 'gpt-test',
        id: 'message-options',
        forceUseSearch: true,
        forceUseTools: false,
        forceUseCanvas: true,
        thinkingEffort: 'extended',
        serviceTier: 'priority',
      );
      expect(body['force_use_search'], isTrue);
      expect(body['force_use_tools'], isFalse);
      expect(body['force_use_canvas'], isTrue);
      expect(body['thinking_effort'], 'extended');
      expect(body['service_tier'], 'priority');
      final defaults = ChatGptAnonProtocol.buildConversationBody(
        message: 'Plain.',
        model: 'auto',
        id: 'message-defaults',
      );
      expect(defaults.containsKey('force_use_search'), isFalse);
      expect(defaults.containsKey('force_use_tools'), isFalse);
      expect(defaults.containsKey('force_use_canvas'), isFalse);
      expect(defaults.containsKey('thinking_effort'), isFalse);
      expect(defaults.containsKey('service_tier'), isFalse);
    });

    test('unsupported thinking effort and service tier are rejected locally', () {
      expect(
        () => ChatGptAnonProtocol.buildConversationBody(
          message: 'x', model: 'auto', id: 'm', thinkingEffort: 'maximum',
        ),
        throwsFormatException,
      );
      expect(
        () => ChatGptAnonProtocol.buildConversationBody(
          message: 'x', model: 'auto', id: 'm', serviceTier: 'turbo',
        ),
        throwsFormatException,
      );
    });

    test('text attachments are formatted with bounded text-only content', () {
      expect(ChatGptAnonProtocol.formatTextAttachments([
        {'name': 'notes.txt', 'content': 'first line\nsecond line'},
        {'name': 'brief.md', 'content': '# Summary'},
      ]), '[Attached file 1]:\nnotes.txt\nfirst line\nsecond line\n\n[Attached file 2]:\nbrief.md\n# Summary');
      expect(ChatGptAnonProtocol.formatTextAttachments(null), '');
      expect(
        () => ChatGptAnonProtocol.formatTextAttachments([{'name': 'image.png', 'content': ''}]),
        throwsFormatException,
      );
      expect(
        () => ChatGptAnonProtocol.formatTextAttachments([{'name': 'missing content'}]),
        throwsFormatException,
      );
    });

    test('text attachment count and byte limits are enforced', () {
      final tooMany = List.generate(17, (index) => {
        'name': 'file-$index.txt',
        'content': 'text',
      });
      expect(() => ChatGptAnonProtocol.formatTextAttachments(tooMany), throwsFormatException);

      final tooLargeFile = {
        'name': 'large.txt',
        'content': List.filled(256 * 1024 + 1, 'x').join(),
      };
      expect(() => ChatGptAnonProtocol.formatTextAttachments([tooLargeFile]), throwsFormatException);

      final tooLargeCombined = List.generate(5, (index) => {
        'name': 'part-$index.txt',
        'content': List.filled(210 * 1024, 'x').join(),
      });
      expect(() => ChatGptAnonProtocol.formatTextAttachments(tooLargeCombined), throwsFormatException);
    });

    test('JSON reply extraction strips fences and surrounding prose', () {
      expect(
        ChatGptAnonProtocol.extractJsonReply('Result:\n```json\n{"ok":true,"count":2}\n```'),
        '{"ok":true,"count":2}',
      );
      expect(
        ChatGptAnonProtocol.extractJsonReply('Prefix [1,2,3] suffix'),
        '[1,2,3]',
      );
      expect(
        ChatGptAnonProtocol.decodeJsonReply('```json\n{"valid":true}\n```'),
        '{"valid":true}',
      );
      expect(
        () => ChatGptAnonProtocol.decodeJsonReply('not JSON'),
        throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'invalid_json_reply')),
      );
    });

    test('upstream finish details map to OpenAI finish reasons', () {
      expect(ChatGptAnonProtocol.extractFinishReason({
        'message': {
          'metadata': {'finish_details': {'type': 'max_tokens'}},
          'status': 'finished_successfully',
        },
      }), 'length');
      expect(ChatGptAnonProtocol.extractFinishReason({
        'message': {
          'metadata': {'finish_details': {'type': 'safety'}},
        },
      }), 'content_filter');
      expect(ChatGptAnonProtocol.extractFinishReason({
        'message': {'status': 'finished_successfully'},
      }), 'stop');
      expect(ChatGptAnonProtocol.completion(
        id: 'chatcmpl-test',
        model: 'auto',
        text: 'truncated',
        finishReason: 'length',
      )['choices'], [
        {
          'index': 0,
          'message': {'role': 'assistant', 'content': 'truncated'},
          'finish_reason': 'length',
        },
      ]);
    });

    test('model parser preserves raw inference metadata without assuming picker availability', () {
      final model = ChatGptAnonModel.fromJson({
        'slug': 'm1',
        'title': 'Model One',
        'reasoning_type': 'reasoning',
        'enabled_tools': ['web_search', 'code_interpreter'],
        'enable_infer': false,
        'reason': 'unsupported_model',
      });
      expect(model?.id, 'm1');
      expect(model?.name, 'Model One');
      expect(model?.contextWindow, isNull);
      expect(model?.reasoningType, 'reasoning');
      expect(model?.enabledTools, ['web_search', 'code_interpreter']);
      expect(model?.enabledForInference, isFalse);
      expect(model?.unavailableReason, 'unsupported_model');
      final unknown = ChatGptAnonModel.fromJson({'slug': 'm2', 'title': 'Model Two'});
      expect(unknown?.enabledForInference, isNull);
      expect(ChatGptAnonModel.fromJson({'title': 'missing slug'}), isNull);
    });

    test('legacy model aliases resolve to reference backend slugs', () {
      expect(ChatGptAnonProtocol.resolveModelAlias('gpt-4o'), 'auto');
      expect(ChatGptAnonProtocol.resolveModelAlias('gpt-4o-mini'), 'gpt-5-3-mini');
      expect(ChatGptAnonProtocol.resolveModelAlias('gpt-4'), 'gpt-5-5');
      expect(ChatGptAnonProtocol.resolveModelAlias('gpt-3.5-turbo'), 'gpt-5-3-mini');
      expect(ChatGptAnonProtocol.resolveModelAlias('gpt-6'), 'gpt-6');
    });

    test('citation parser accepts HTTP sources and excludes unsafe schemes', () {
      final citations = ChatGptAnonProtocol.parseCitations([
        {
          'items': [
            {'title': 'A source', 'url': 'https://example.com/article', 'attribution': 'Example News'},
            {'title': 'Unsafe', 'url': 'javascript:alert(1)'},
            {'url': 'https://example.org/other'},
          ],
        },
      ]);
      expect(citations, hasLength(2));
      expect(citations.first.title, 'A source');
      expect(citations.first.attribution, 'Example News');
      expect(citations.last.title, 'https://example.org/other');
      expect(
        ChatGptAnonProtocol.formatCitations([...citations, citations.first]),
        '\n\nSources:\n- A source — Example News: https://example.com/article\n- https://example.org/other: https://example.org/other',
      );
    });

    test('conversation history follows parent links rather than map order', () {
      final detail = ChatGptAnonProtocol.parseConversationDetail(
        jsonEncode({
          'title': 'Restored conversation',
          'current_node': 'assistant-2',
          'mapping': {
            // Deliberately shuffled: chronological order is not map order.
            'assistant-2': {
              'parent': 'user-2',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Second answer']},
              },
            },
            'root': {
              'parent': null,
              'message': {
                'author': {'role': 'system'},
                'content': {'parts': ['hidden system']},
              },
            },
            'assistant-1': {
              'parent': 'user-1',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['First answer']},
              },
            },
            'user-2': {
              'parent': 'assistant-1',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Second question']},
              },
            },
            'user-1': {
              'parent': 'root',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['First question']},
              },
            },
          },
        }),
        conversationId: 'conversation-1',
      );
      expect(detail['id'], 'conversation-1');
      expect(detail['title'], 'Restored conversation');
      expect(detail['messages'], [
        {'role': 'user', 'content': 'First question'},
        {'role': 'assistant', 'content': 'First answer'},
        {'role': 'user', 'content': 'Second question'},
        {'role': 'assistant', 'content': 'Second answer'},
      ]);
    });

    test('conversation history preserves assistant citations and all text parts', () {
      final detail = ChatGptAnonProtocol.parseConversationDetail(
        jsonEncode({
          'current_node': 'assistant',
          'mapping': {
            'assistant': {
              'parent': 'user',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Answer ', '\uE000', 'continued.']},
                'metadata': {
                  'model_slug': 'gpt-test',
                  'finish_details': {'type': 'max_tokens'},
                  'content_references': [
                    {
                      'items': [
                        {
                          'title': 'Source title',
                          'url': 'https://example.com/source',
                          'attribution': 'Example',
                        },
                        {
                          'title': 'Unsafe',
                          'url': 'javascript:alert(1)',
                        },
                      ],
                    },
                  ],
                },
              },
            },
            'user': {
              'parent': 'root',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Question']},
              },
            },
            'root': {'parent': null, 'message': null},
          },
        }),
        conversationId: 'conversation-citations',
      );
      expect(detail['messages'], [
        {'role': 'user', 'content': 'Question'},
        {
          'role': 'assistant',
          'content': 'Answer continued.',
          'model': 'gpt-test',
          'finish_reason': 'length',
          'citations': [
            {
              'title': 'Source title',
              'url': 'https://example.com/source',
              'attribution': 'Example',
            },
          ],
        },
      ]);
    });

    test('conversation history safely stops on cyclic or missing parent nodes', () {
      final detail = ChatGptAnonProtocol.parseConversationDetail(
        jsonEncode({
          'current_node': 'a',
          'mapping': {
            'a': {
              'parent': 'b',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Answer']},
              },
            },
            'b': {
              'parent': 'a',
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Question']},
              },
            },
          },
        }),
        conversationId: 'cycle',
      );
      expect(detail['messages'], [
        {'role': 'user', 'content': 'Question'},
        {'role': 'assistant', 'content': 'Answer'},
      ]);
    });

    test('conversation history rejects malformed JSON and absent mapping', () {
      expect(
        () => ChatGptAnonProtocol.parseConversationDetail('{bad', conversationId: 'c1'),
        throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'malformed_conversation_json')),
      );
      expect(
        () => ChatGptAnonProtocol.parseConversationDetail('{}', conversationId: 'c1'),
        throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'invalid_conversation')),
      );
    });

    test('OpenAI models endpoint includes reference capability metadata', () {
      final model = ChatGptAnonModel.fromJson({
        'slug': 'gpt-test',
        'title': 'GPT Test',
        'reasoning_type': 'reasoning',
        'enabled_tools': ['web_search'],
        'enable_infer': false,
        'reason': 'unsupported_model',
        'max_tokens': 128000,
      })!;
      final response = ChatGptAnonProtocol.modelsResponse([model]);
      final item = (response['data'] as List).single as Map;
      expect(item['id'], 'gpt-test');
      expect(item['reasoning_type'], 'reasoning');
      expect(item['enabled_tools'], ['web_search']);
      expect(item['enabled_for_inference'], isFalse);
      expect(item['unavailable_reason'], 'unsupported_model');
      expect(item['context_window'], 128000);
    });

    test('delta applier appends, replaces, truncates and removes', () {
      final applier = ChatGptAnonDeltaApplier();
      applier.apply({'o': 'replace', 'p': '/message/content/parts/0', 'v': 'Hello'});
      applier.apply({'o': 'append', 'p': '/message/content/parts/0', 'v': ' world'});
      expect(ChatGptAnonProtocol.extractReplyText(applier.document), 'Hello world');
      applier.apply({'o': 'truncate', 'p': '/message/content/parts/0', 'v': 5});
      expect(ChatGptAnonProtocol.extractReplyText(applier.document), 'Hello');
      applier.apply({'o': 'remove', 'p': '/message/content/parts/0'});
      expect(ChatGptAnonProtocol.extractReplyText(applier.document), '');
    });

    test('delta applier ignores negative and excessive array indices safely', () {
      final applier = ChatGptAnonDeltaApplier();
      applier.apply({'o': 'replace', 'p': '/message/content/parts', 'v': ['safe']});
      expect(() => applier.apply({
        'o': 'replace', 'p': '/message/content/parts/-1/text', 'v': 'bad',
      }), returnsNormally);
      expect(() => applier.apply({
        'o': 'replace', 'p': '/message/content/parts/100001/text', 'v': 'bad',
      }), returnsNormally);
      expect(applier.document['message']['content']['parts'], ['safe']);
    });

    test('reply extraction rejects user echo and strips private markers', () {
      expect(ChatGptAnonProtocol.extractReplyText({'message': {
        'author': {'role': 'user'}, 'content': {'parts': ['echo']},
      }}), '');
      expect(ChatGptAnonProtocol.stripPuaMarkers('before\uE200cite\uE202payload\uE201after'), 'beforeafter');
    });

    test('SSE reader handles split UTF-8, CRLF and [DONE]', () async {
      final bytes = utf8.encode('event: delta\r\ndata: {"text":"café"}\r\n\r\ndata: [DONE]\r\n\r\ndata: {"ignored":true}\n');
      final chunks = [bytes.sublist(0, 35), bytes.sublist(35, 38), bytes.sublist(38)];
      final frames = await ChatGptAnonProtocol.readSse(Stream.fromIterable(chunks)).toList();
      expect(frames, hasLength(1));
      expect(frames.single.event, 'delta');
      expect(frames.single.data, '{"text":"café"}');
    });

    test('bounded request body preserves split UTF-8 and rejects oversized streams', () async {
      final bytes = utf8.encode('hello café');
      final decoded = await ChatGptAnonProtocol.readBoundedUtf8(
        Stream.fromIterable([bytes.sublist(0, 7), bytes.sublist(7)]),
        maxBytes: 32,
      );
      expect(decoded, 'hello café');
      await expectLater(
        ChatGptAnonProtocol.readBoundedUtf8(
          Stream.fromIterable([List<int>.filled(8, 65), List<int>.filled(8, 66)]),
          maxBytes: 12,
        ),
        throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'request_too_large')),
      );
    });

    test('bounded request body rejects invalid UTF-8', () async {
      await expectLater(
        ChatGptAnonProtocol.readBoundedUtf8(Stream.value([0xff, 0xfe]), maxBytes: 8),
        throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'invalid_utf8')),
      );
    });

  group('ChatGptAnonClient', () {
    const deviceId = '123e4567-e89b-42d3-a456-426614174000';

    test('model discovery sends DSH device id only and parses live model shape', () async {
      final mock = MockClient((request) async {
        expect(request.method, 'GET');
        expect(request.url.path, '/backend-anon/models');
        expect(request.headers['OAI-Device-Id'], deviceId);
        final names = request.headers.keys.map((name) => name.toLowerCase()).toSet();
        expect(request.headers['X-OpenAI-Target-Path'], '/backend-anon/models');
        expect(request.headers['Accept-Language'], 'en-US,en;q=0.9');
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'user-agent', 'chatgpt-account-id',
        }), isEmpty);
        return http.Response(jsonEncode({
          'models': [{'slug': 'gpt-test', 'title': 'Test model', 'max_tokens': 32000}],
        }), 200, headers: {'content-type': 'application/json'});
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final models = await client.models(deviceId);
        expect(models, hasLength(1));
        expect(models.single.id, 'gpt-test');
        expect(models.single.contextWindow, 32000);
      } finally {
        client.close();
      }
    });

    test('reference language translation uses camelCase fields and parses translation', () async {
      final mock = MockClient((request) async {
        expect(request.method, 'POST');
        expect(request.url.path, '/backend-anon/language-learning-block/translate');
        expect(request.headers['OAI-Device-Id'], deviceId);
        expect(request.headers['X-OpenAI-Target-Path'], '/backend-anon/language-learning-block/translate');
        final body = jsonDecode(request.body) as Map<String, dynamic>;
        expect(body, {
          'text': 'Guten Morgen',
          'targetLanguageCode': 'English',
          'sourceLanguageCode': 'German',
        });
        expect(body.containsKey('target_language'), isFalse);
        final names = request.headers.keys.map((name) => name.toLowerCase()).toSet();
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'user-agent', 'chatgpt-account-id',
        }), isEmpty);
        return http.Response(jsonEncode({'translation': 'Good morning'}), 200);
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final translated = await client.translate(
          deviceId: deviceId,
          text: 'Guten Morgen',
          targetLanguageCode: 'English',
          sourceLanguageCode: 'German',
        );
        expect(translated, 'Good morning');
      } finally {
        client.close();
      }
    });

    test('translation reports malformed upstream JSON with a bounded excerpt', () async {
      final client = ChatGptAnonClient(client: MockClient((request) async =>
        http.Response('<html>upstream gateway error</html>', 200),
      ));
      try {
        await expectLater(
          client.translate(deviceId: deviceId, text: 'hello', targetLanguageCode: 'English'),
          throwsA(isA<ChatGptAnonProtocolException>()
            .having((error) => error.code, 'code', 'malformed_translation_json')
            .having((error) => error.message, 'message', contains('upstream gateway error'))),
        );
      } finally {
        client.close();
      }
    });

    test('unsupported translation language preserves upstream HTTP 400', () async {
      final client = ChatGptAnonClient(client: MockClient((request) async =>
        http.Response(jsonEncode({'detail': 'Invalid target language'}), 400),
      ));
      try {
        await expectLater(
          client.translate(deviceId: deviceId, text: 'hello', targetLanguageCode: 'en-GB'),
          throwsA(isA<ChatGptAnonHttpException>()
            .having((error) => error.status, 'status', 400)
            .having((error) => error.code, 'code', 'invalid_request')
            .having((error) => error.detail, 'detail', contains('Invalid target language'))),
        );
      } finally {
        client.close();
      }
    });

    test('translation rejects empty text locally before any upstream request', () async {
      var calls = 0;
      final client = ChatGptAnonClient(client: MockClient((request) async {
        calls++;
        return http.Response('{}', 200);
      }));
      try {
        await expectLater(
          client.translate(deviceId: deviceId, text: '  ', targetLanguageCode: 'English'),
          throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'invalid_translation')),
        );
        expect(calls, 0);
      } finally {
        client.close();
      }
    });

    test('conversation history GET is scoped to the same device and encoded route', () async {
      final mock = MockClient((request) async {
        expect(request.method, 'GET');
        expect(request.url.path, '/backend-anon/conversation/conversation_123');
        expect(request.headers['OAI-Device-Id'], deviceId);
        expect(request.headers['X-OpenAI-Target-Path'], request.url.path);
        expect(request.headers['Accept'], 'application/json');
        final names = request.headers.keys.map((name) => name.toLowerCase()).toSet();
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'user-agent', 'chatgpt-account-id',
        }), isEmpty);
        return http.Response(jsonEncode({
          'title': 'A conversation',
          'current_node': 'a',
          'mapping': {
            'a': {
              'parent': 'u',
              'message': {
                'author': {'role': 'assistant'},
                'content': {'parts': ['Answer']},
              },
            },
            'u': {
              'parent': null,
              'message': {
                'author': {'role': 'user'},
                'content': {'parts': ['Question']},
              },
            },
          },
        }), 200);
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final detail = await client.conversation(
          deviceId: deviceId,
          conversationId: 'conversation_123',
        );
        expect(detail['title'], 'A conversation');
        expect(detail['messages'], [
          {'role': 'user', 'content': 'Question'},
          {'role': 'assistant', 'content': 'Answer'},
        ]);
      } finally {
        client.close();
      }
    });

    test('conversation history rejects unsafe ids before network access', () async {
      var calls = 0;
      final client = ChatGptAnonClient(client: MockClient((request) async {
        calls++;
        return http.Response('{}', 200);
      }));
      try {
        await expectLater(
          client.conversation(deviceId: deviceId, conversationId: '../other'),
          throwsA(isA<ChatGptAnonProtocolException>()
            .having((error) => error.code, 'code', 'invalid_conversation_id')),
        );
        expect(calls, 0);
      } finally {
        client.close();
      }
    });

    test('model discovery follows enabled versions, not the unrelated enable_infer flag', () async {
      final mock = MockClient((request) async => http.Response(jsonEncode({
        'models': [
          {'slug': 'gpt-5-6', 'title': 'GPT-5.6', 'enable_infer': false},
          {'slug': 'gpt-6', 'title': 'GPT-6', 'enable_infer': false},
          {'slug': 'gpt-6-mini', 'title': 'GPT-6 Mini', 'enable_infer': false},
          {'slug': 'auto', 'title': 'Auto', 'enable_infer': false},
        ],
        'versions': [
          {'id': '6', 'enabled': true, 'slugs': ['gpt-6']},
          {'id': 'auto', 'enabled': true, 'slugs': ['auto']},
          {'id': 'legacy', 'enabled': false, 'slugs': ['gpt-5-6', 'gpt-6-mini']},
        ],
      }), 200));
      final client = ChatGptAnonClient(client: mock);
      try {
        final models = await client.models(deviceId);
        expect(models.map((model) => model.id), ['gpt-6', 'auto']);
        expect(models.every((model) => model.enabledForInference == false), isTrue);
      } finally {
        client.close();
      }
    });

    test('model discovery fails explicitly when the server disables every version', () async {
      final mock = MockClient((request) async => http.Response(jsonEncode({
        'models': [
          {'slug': 'gpt-6', 'title': 'GPT-6', 'enable_infer': false},
          {'slug': 'auto', 'title': 'Auto', 'enable_infer': false},
        ],
        'versions': [
          {'id': '6', 'enabled': false, 'slugs': ['gpt-6']},
          {'id': 'auto', 'enabled': false, 'slugs': ['auto']},
        ],
      }), 200));
      final client = ChatGptAnonClient(client: mock);
      try {
        await expectLater(
          client.models(deviceId),
          throwsA(isA<ChatGptAnonProtocolException>()
            .having((error) => error.code, 'code', 'no_available_models')
            .having((error) => error.message, 'message', contains('enabled version'))),
        );
      } finally {
        client.close();
      }
    });

    test('conversation request uses the anonymous DTO and streams assistant text', () async {
      final mock = MockClient((request) async {
        expect(request.method, 'POST');
        expect(request.url.path, '/backend-anon/conversation');
        expect(request.headers['OAI-Device-Id'], deviceId);
        final names = request.headers.keys.map((name) => name.toLowerCase()).toSet();
        expect(request.headers['X-OpenAI-Target-Path'], '/backend-anon/conversation');
        expect(request.headers['Cache-Control'], 'no-cache');
        expect(request.headers['oai-session-id'], isNotEmpty);
        expect(request.headers['x-oai-convo-session-id'], isNotEmpty);
        expect(request.headers['x-oai-turn-trace-id'], isNotEmpty);
        expect(request.headers['oai-session-id'], isNot(request.headers['x-oai-convo-session-id']));
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'user-agent', 'chatgpt-account-id',
        }), isEmpty);
        final body = jsonDecode(request.body) as Map<String, dynamic>;
        expect(body['action'], 'next');
        expect(body['model'], 'gpt-test');
        expect(body['force_use_sse'], isTrue);
        final limits = {
          'type': 'conversation_detail_metadata',
          'limits_progress': [
            {'feature_name': 'file_upload', 'remaining': 3, 'reset_after': '2026-12-15T00:00:00Z'},
          ],
          'model_limits': [{'model_slug': 'gpt-5-6-mini'}],
          'blocked_features': [{'name': 'image_gen'}],
        };
        final frame = {
          'o': 'replace',
          'p': '/message',
          'v': {
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'gpt-test'},
            'content': {'parts': ['DSH adapter works']},
          },
        };
        return http.Response(
          'data: ' + jsonEncode(limits) + '\r\n\r\ndata: ' + jsonEncode(frame) + '\r\n\r\ndata: [DONE]\r\n\r\n',
          200,
          headers: {'content-type': 'text/event-stream'},
        );
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final events = await client.send(
          deviceId: deviceId,
          model: 'gpt-test',
          prompt: 'Return a short confirmation.',
          abortTrigger: Completer<void>().future,
        ).toList();
        expect(events.first.text, 'DSH adapter works');
        expect(events.first.limitsSnapshot?['limits_progress'], isA<List>());
        expect((events.first.limitsSnapshot?['model_limits'] as List).single['model_slug'], 'gpt-5-6-mini');
        expect(events.last.actualModel, 'gpt-test');
      } finally {
        client.close();
      }
    });

    test('continues an upstream conversation with its prior assistant message id', () async {
      final mock = MockClient((request) async {
        final body = jsonDecode(request.body) as Map<String, dynamic>;
        expect(body['conversation_id'], 'conversation-1');
        expect(body['parent_message_id'], 'assistant-1');
        final resume = {'type': 'resume_conversation_token', 'conversation_id': 'conversation-1'};
        final frame = {
          'o': 'replace',
          'p': '/message',
          'v': {
            'id': 'assistant-2',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'gpt-test'},
            'content': {'parts': ['Second turn']},
          },
        };
        return http.Response(
          'data: ' + jsonEncode(resume) + '\n\ndata: ' + jsonEncode(frame) + '\n\ndata: [DONE]\n\n',
          200,
          headers: {'content-type': 'text/event-stream'},
        );
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final events = await client.send(
          deviceId: deviceId,
          model: 'gpt-test',
          prompt: 'second prompt',
          conversationId: 'conversation-1',
          parentMessageId: 'assistant-1',
          abortTrigger: Completer<void>().future,
        ).toList();
        expect(events.first.text, 'Second turn');
        expect(events.first.conversationId, 'conversation-1');
        expect(events.first.assistantMessageId, 'assistant-2');
        expect(events.last.assistantMessageId, 'assistant-2');
      } finally {
        client.close();
      }
    });

    test('empty conversation control metadata is ignored and titles are trimmed', () async {
      final mock = MockClient((request) async {
        final controls = [
          {'type': 'resume_conversation_token', 'conversation_id': ''},
          {'type': 'title_generation', 'title': ''},
          {'type': 'title_generation', 'title': '   '},
          {'type': 'title_generation', 'title': '  Confirmed title  '},
          {'type': 'resume_conversation_token', 'conversation_id': 'conversation-valid'},
        ];
        final frame = {
          'o': 'replace',
          'p': '/message',
          'v': {
            'id': 'assistant-control',
            'author': {'role': 'assistant'},
            'metadata': {'model_slug': 'gpt-test'},
            'content': {'parts': ['A valid answer']},
          },
        };
        final wire = [
          for (final control in controls) 'data: ${jsonEncode(control)}\n\n',
          'data: ${jsonEncode(frame)}\n\ndata: [DONE]\n\n',
        ].join();
        return http.Response(wire, 200, headers: {'content-type': 'text/event-stream'});
      });
      final client = ChatGptAnonClient(client: mock);
      try {
        final events = await client.send(
          deviceId: deviceId,
          model: 'gpt-test',
          prompt: 'hello',
          abortTrigger: Completer<void>().future,
        ).toList();
        final controlEvent = events.firstWhere(
          (event) => event.title != null || event.conversationId != null,
        );
        expect(controlEvent.title, 'Confirmed title');
        expect(controlEvent.conversationId, 'conversation-valid');
      } finally {
        client.close();
      }
    });

    test('compaction fingerprint tracks internal checkpoints and ignores ordinary messages', () {
      const ordinary = [
        {'role': 'user', 'content': 'hello'},
        {'role': 'assistant', 'content': 'ordinary answer'},
      ];
      expect(ChatGptAnonProtocol.compactionFingerprint(ordinary), isNull);

      const checkpointA = [
        {'role': 'user', 'content': '<compacted-summary>Checkpoint A</compacted-summary>'},
        {'role': 'user', 'content': 'next question'},
      ];
      const checkpointB = [
        {'role': 'user', 'content': '<compacted-summary>Checkpoint B</compacted-summary>'},
        {'role': 'user', 'content': 'next question'},
      ];
      final fingerprintA = ChatGptAnonProtocol.compactionFingerprint(checkpointA);
      expect(fingerprintA, isNotNull);
      expect(ChatGptAnonProtocol.compactionFingerprint(checkpointA), fingerprintA);
      expect(ChatGptAnonProtocol.compactionFingerprint(checkpointB), isNot(fingerprintA));
      expect(
        ChatGptAnonProtocol.compactionFingerprint([
          ...checkpointA,
          {'role': 'assistant', 'content': 'another ordinary answer'},
        ]),
        fingerprintA,
      );
    });

    test('malformed JSON SSE frames fail explicitly instead of being silently dropped', () async {
      final mock = MockClient((request) async => http.Response(
        'data: this-is-not-json\n\n',
        200,
        headers: {'content-type': 'text/event-stream'},
      ));
      final client = ChatGptAnonClient(client: mock);
      try {
        await expectLater(
          client.send(
            deviceId: deviceId,
            model: 'gpt-test',
            prompt: 'hello',
            abortTrigger: Completer<void>().future,
          ).toList(),
          throwsA(isA<ChatGptAnonProtocolException>().having((e) => e.code, 'code', 'malformed_json_frame')),
        );
      } finally {
        client.close();
      }
    });

    test('403 unusual activity is distinguished from generic eligibility and rate-limit errors', () async {
      final cases = [
        {'status': 403, 'body': 'blocked', 'code': 'forbidden_or_ineligible'},
        {'status': 403, 'body': '{"detail":"Unusual activity detected"}', 'code': 'unusual_activity'},
        {'status': 429, 'body': 'blocked', 'code': 'rate_limited'},
      ];
      for (final entry in cases) {
        final status = entry['status'] as int;
        final code = entry['code'] as String;
        final body = entry['body'] as String;
        final client = ChatGptAnonClient(client: MockClient((request) async => http.Response(body, status)));
        try {
          await expectLater(client.models(deviceId), throwsA(isA<ChatGptAnonHttpException>()
            .having((error) => error.status, 'status', status)
            .having((error) => error.code, 'code', code)));
        } finally {
          client.close();
        }
      }
    });
  });
  });
}
