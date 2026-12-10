import 'package:flutter_test/flutter_test.dart';

import '../../lib/providers/qwen_chat_web_protocol.dart';
// Compile the runtime and UI integration points in this focused test run.
// ignore: unused_import
import '../../lib/providers/qwen_chat_web_runtime.dart';
// ignore: unused_import
import '../../lib/ui/providers/qwen_chat_web_view_host.dart';
// ignore: unused_import
import '../../lib/ui/providers/qwen_chat_web_session_page.dart';
// ignore: unused_import
import '../../lib/ui/providers/providers_page.dart';
// ignore: unused_import
import '../../lib/app.dart';

void main() {
  group('QwenChatWebProtocol', () {
    test('advertises one explicit current-UI-selection alias', () {
      final response = QwenChatWebProtocol.modelsResponse();
      final data = response['data'] as List;
      expect(data, hasLength(1));
      expect((data.single as Map)['id'], QwenChatWebProtocol.modelId);
      expect(QwenChatWebProtocol.modelName, contains('current UI selection'));
    });

    test('normalizes complete text history without losing roles', () {
      final prompt = QwenChatWebProtocol.normalizeMessages([
        {'role': 'system', 'content': 'Be concise.'},
        {'role': 'developer', 'content': 'Stay factual.'},
        {'role': 'user', 'content': 'Question'},
        {'role': 'assistant', 'content': 'Earlier answer'},
        {'role': 'tool', 'content': 'Tool output'},
        {'role': 'user', 'content': 'Follow-up'},
      ]);
      expect(prompt, contains('SYSTEM:\nThis text bridge cannot invoke external DSH function tools'));
      expect(prompt, contains('SYSTEM:\nBe concise.'));
      expect(prompt, contains('DEVELOPER:\nStay factual.'));
      expect(prompt, contains('USER:\nQuestion'));
      expect(prompt, contains('ASSISTANT:\nEarlier answer'));
      expect(prompt, contains('TOOL RESULT:\nTool output'));
      expect(prompt, contains('USER:\nFollow-up'));
      expect(prompt, contains('cannot invoke external DSH function tools'));
    });

    test('accepts text-only content arrays', () {
      final prompt = QwenChatWebProtocol.normalizeMessages([
        {
          'role': 'user',
          'content': [
            {'type': 'text', 'text': 'one'},
            {'type': 'text', 'text': ' two'},
          ],
        },
      ]);
      expect(prompt, contains('one two'));
    });

    test('rejects multimodal parts rather than dropping them', () {
      expect(
        () => QwenChatWebProtocol.normalizeMessages([
          {
            'role': 'user',
            'content': [
              {'type': 'image_url', 'image_url': {'url': 'https://example.invalid/x.png'}},
            ],
          },
        ]),
        throwsFormatException,
      );
    });

    test('rejects a message with no role', () {
      expect(
        () => QwenChatWebProtocol.normalizeMessages([
          {'content': 'missing role'},
        ]),
        throwsFormatException,
      );
    });

    test('requires a user turn', () {
      expect(
        () => QwenChatWebProtocol.normalizeMessages([
          {'role': 'system', 'content': 'Only system'},
        ]),
        throwsFormatException,
      );
    });

    test('checks the local bearer exactly', () {
      expect(QwenChatWebProtocol.authorized('Bearer local-key', 'local-key'), isTrue);
      expect(QwenChatWebProtocol.authorized('Bearer other-key', 'local-key'), isFalse);
      expect(QwenChatWebProtocol.authorized(null, 'local-key'), isFalse);
      expect(QwenChatWebProtocol.authorized('Bearer local-key', ''), isFalse);
    });

    test('builds OpenAI SSE chunks and frames', () {
      final chunk = QwenChatWebProtocol.chunk(
        id: 'chatcmpl-test',
        model: QwenChatWebProtocol.modelId,
        delta: const {'content': 'hello'},
      );
      expect(chunk['object'], 'chat.completion.chunk');
      expect((chunk['choices'] as List).single['delta'], {'content': 'hello'});
      expect(
        QwenChatWebProtocol.sseFrame({'ok': true}),
        'data: {"ok":true}\n\n',
      );
    });

    test('automation uses visible DOM only and never reads session secrets', () {
      final script = QwenChatWebProtocol.buildAutomationScript(
        id: 'request-1',
        prompt: 'hello',
      );
      expect(script, contains('DshQwen.postMessage'));
      expect(script, contains('MutationObserver'));
      expect(script, contains('generationStarted'));
      expect(script, contains('findStop'));
      expect(script, contains('new chat'));
      expect(script, contains('__dshQwenCancel'));
      expect(script, isNot(contains('document.cookie')));
      expect(script, contains("node.closest('[data-role=\"user\"]"));
      expect(script, isNot(contains('localStorage')));
      expect(script, isNot(contains('sessionStorage')));
      expect(script, isNot(contains('/api/v2/')));
      expect(script, isNot(contains('fetch(')));
      expect(script, isNot(contains('XMLHttpRequest')));
    });

    test('encodes prompt as a JavaScript value', () {
      const prompt = 'quote " slash \\ and text';
      final script = QwenChatWebProtocol.buildAutomationScript(
        id: 'request-2',
        prompt: prompt,
      );
      expect(script, contains('"quote \\" slash \\\\ and text"'));
    });
  });
}
