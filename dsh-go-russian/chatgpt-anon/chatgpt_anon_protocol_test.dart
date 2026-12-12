import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';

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

    test('model parser skips malformed entries and keeps unknown context null', () {
      final model = ChatGptAnonModel.fromJson({'slug': 'm1', 'title': 'Model One'});
      expect(model?.id, 'm1');
      expect(model?.name, 'Model One');
      expect(model?.contextWindow, isNull);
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
  });
}
