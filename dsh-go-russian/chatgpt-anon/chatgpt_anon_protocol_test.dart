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

    test('builds the verified request body subset and no identity headers', () {
      final body = ChatGptAnonProtocol.buildConversationBody(message: 'hello', model: 'gpt-test', id: 'message-1');
      expect(body['action'], 'next');
      expect(body['model'], 'gpt-test');
      expect(body['stream'], isTrue);
      expect((body['messages'] as List).single['author'], {'role': 'user'});
      expect(body.containsKey('Authorization'), isFalse);
      expect(body.containsKey('X-Sentinel-Payload'), isFalse);
    });

    test('model parser preserves inference eligibility and unsupported reason', () {
      final model = ChatGptAnonModel.fromJson({
        'slug': 'm1',
        'title': 'Model One',
        'enable_infer': false,
        'reason': 'unsupported_model',
      });
      expect(model?.id, 'm1');
      expect(model?.name, 'Model One');
      expect(model?.contextWindow, isNull);
      expect(model?.enabledForInference, isFalse);
      expect(model?.unavailableReason, 'unsupported_model');
      final unknown = ChatGptAnonModel.fromJson({'slug': 'm2', 'title': 'Model Two'});
      expect(unknown?.enabledForInference, isNull);
      expect(ChatGptAnonModel.fromJson({'title': 'missing slug'}), isNull);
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
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'x-openai-target-path',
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

    test('model discovery excludes models explicitly disabled for inference', () async {
      final mock = MockClient((request) async => http.Response(jsonEncode({
        'models': [
          {'slug': 'disabled', 'title': 'Disabled', 'enable_infer': false, 'reason': 'unsupported_model'},
          {'slug': 'enabled', 'title': 'Enabled', 'enable_infer': true},
          {'slug': 'unknown', 'title': 'Unknown'},
        ],
      }), 200));
      final client = ChatGptAnonClient(client: mock);
      try {
        final models = await client.models(deviceId);
        expect(models.map((model) => model.id), ['enabled', 'unknown']);
      } finally {
        client.close();
      }
    });

    test('model discovery fails explicitly when every model is disabled for inference', () async {
      final mock = MockClient((request) async => http.Response(jsonEncode({
        'models': [
          {'slug': 'gpt-6', 'title': 'GPT-6', 'enable_infer': false, 'reason': 'unsupported_model'},
          {'slug': 'auto', 'title': 'Auto', 'enable_infer': false, 'reason': 'unsupported_model'},
        ],
      }), 200));
      final client = ChatGptAnonClient(client: mock);
      try {
        await expectLater(
          client.models(deviceId),
          throwsA(isA<ChatGptAnonProtocolException>()
            .having((error) => error.code, 'code', 'no_supported_models')
            .having((error) => error.message, 'message', contains('unsupported_model'))),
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
        expect(names.intersection({
          'oai-package-name', 'oai-client-type', 'x-device-tier',
          'x-sentinel-payload', 'x-openai-target-path',
        }), isEmpty);
        final body = jsonDecode(request.body) as Map<String, dynamic>;
        expect(body['action'], 'next');
        expect(body['model'], 'gpt-test');
        expect(body['force_use_sse'], isTrue);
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
          'data: ' + jsonEncode(frame) + '\r\n\r\ndata: [DONE]\r\n\r\n',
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

    test('403 and 429 are reported as distinct server outcomes', () async {
      for (final entry in {403: 'forbidden_or_ineligible', 429: 'rate_limited'}.entries) {
        final client = ChatGptAnonClient(client: MockClient((request) async => http.Response('blocked', entry.key)));
        try {
          await expectLater(client.models(deviceId), throwsA(isA<ChatGptAnonHttpException>()
            .having((error) => error.status, 'status', entry.key)
            .having((error) => error.code, 'code', entry.value)));
        } finally {
          client.close();
        }
      }
    });
  });
  });
}
