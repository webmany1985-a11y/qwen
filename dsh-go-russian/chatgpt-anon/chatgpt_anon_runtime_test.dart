import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../../lib/state/provider_backend.dart';
import '../../lib/state/models_state.dart';
import '../../lib/state/providers_state.dart';
import '../../lib/providers/chatgpt_anon_protocol.dart';
import '../../lib/providers/chatgpt_anon_guest_transport.dart';
import '../../lib/providers/chatgpt_anon_guest_webview.dart';
import '../../lib/providers/chatgpt_anon_runtime.dart';
import '../../lib/ui/providers/chatgpt_anon_page.dart';
import '../../lib/ui/providers/providers_page.dart';

typedef _Harness = ({
  ProviderContainer container,
  ChatGptAnonRuntime runtime,
  http.Client localClient,
  ProviderDraft Function() draft,
  _FakeGuestBrowser browser,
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

class _FakeGuestBrowserNotifier extends ChatGptAnonGuestWebViewControllerNotifier {
  _FakeGuestBrowserNotifier(this.browser);
  final ChatGptAnonGuestBrowser browser;

  @override
  ChatGptAnonGuestBrowser? build() => browser;
}

class _FakeGuestBrowser implements ChatGptAnonGuestBrowser {
  final StreamController<Map<String, Object?>> _events =
      StreamController<Map<String, Object?>>.broadcast(sync: true);
  final List<String> loadedUrls = [];
  final List<String> prompts = [];
  String? _currentUrl;
  int _conversationCounter = 0;
  bool challengeFirst = false;
  bool holdNext = false;

  @override
  Stream<Map<String, Object?>> get events => _events.stream;

  @override
  Future<String?> get currentUrl async => _currentUrl;

  void _emit(Map<String, Object?> message) {
    _events.add({'type': 'bridgeMessage', 'data': jsonEncode(message)});
  }

  void _ready({bool challenge = false}) {
    _emit({'type': 'driverStatus', 'ready': !challenge, 'challenge': challenge});
  }

  @override
  Future<void> loadGuest([String url = 'https://chatgpt.com/']) async {
    _currentUrl = url;
    loadedUrls.add(url);
    if (challengeFirst) {
      challengeFirst = false;
      _ready(challenge: true);
      Timer(const Duration(milliseconds: 25), _ready);
    } else {
      _ready();
    }
  }

  @override
  Future<bool> clearGuestData() async => true;

  @override
  Future<String?> evaluate(String script) async {
    if (script.contains('inspect()')) {
      _ready();
      return null;
    }
    if (script.contains('.send(')) {
      final match = RegExp(r'\.send\((.*)\)$').firstMatch(script);
      if (match == null) throw StateError('send payload not found');
      final payload = jsonDecode(match.group(1)!) as Map<String, dynamic>;
      final requestId = payload['requestId'] as String;
      prompts.add(payload['prompt'] as String);
      _emit({'type': 'started', 'requestId': requestId});
      if (holdNext) {
        holdNext = false;
        return null;
      }
      _emit({'type': 'delta', 'requestId': requestId, 'text': 'Guest reply'});
      if (_currentUrl == null || !_currentUrl!.contains('/c/')) {
        _conversationCounter++;
        _currentUrl = 'https://chatgpt.com/c/guest-$_conversationCounter';
      }
      _emit({
        'type': 'done',
        'requestId': requestId,
        'text': 'Guest reply',
        'conversationUrl': _currentUrl,
        'assistantMessageId': 'assistant-$_conversationCounter',
      });
      return null;
    }
    if (script.contains('.cancel(')) {
      final match = RegExp(r'\.cancel\((.*)\)$').firstMatch(script);
      if (match != null) {
        final requestId = jsonDecode(match.group(1)!) as String;
        _emit({'type': 'cancelled', 'requestId': requestId});
      }
      return null;
    }
    return null;
  }

  Future<void> close() => _events.close();
}

Future<_Harness> _startHarness({
  bool challengeFirst = false,
  bool holdNext = false,
}) async {
  SharedPreferences.setMockInitialValues({});
  late ProvidersSnapshot snapshot;
  ProviderDraft? capturedDraft;
  snapshot = const ProvidersSnapshot(supported: true, local: true);
  final browser = _FakeGuestBrowser()
    ..challengeFirst = challengeFirst
    ..holdNext = holdNext;
  final container = ProviderContainer(overrides: [
    providerBackendProvider.overrideWithValue(_FakeProviderBackend()),
    customProvidersProvider.overrideWith((ref) async => snapshot),
    // Keep route-registration tests independent of the live host connection.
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
    chatGptAnonGuestWebViewControllerProvider.overrideWith(
      () => _FakeGuestBrowserNotifier(browser),
    ),
  ]);
  final runtime = container.read(chatGptAnonRuntimeProvider);
  await runtime.enableProvider();
  final localClient = http.Client();
  return (
    container: container,
    runtime: runtime,
    localClient: localClient,
    draft: () => capturedDraft ?? (throw StateError('provider draft was not saved')),
    browser: browser,
  );
}

Future<void> _stopHarness(_Harness harness) async {
  await harness.runtime.disableProvider();
  harness.localClient.close();
  await harness.browser.close();
  harness.container.dispose();
}

Map<String, Object?> _chatBody({String message = 'Return a short confirmation.'}) => {
  'model': 'auto',
  'stream': true,
  'messages': [
    {'role': 'user', 'content': message},
  ],
};

Future<http.Response> _send(
  _Harness harness, {
  Map<String, Object?>? body,
  String sessionId = 'dsh-session-one',
}) {
  return harness.localClient.post(
    Uri.parse('http://127.0.0.1:${harness.runtime.port}/v1/chat/completions'),
    headers: {
      'Authorization': 'Bearer ${harness.draft().apiKey}',
      'Content-Type': 'application/json',
      'x-deepseek-harness-session-id': sessionId,
    },
    body: jsonEncode(body ?? _chatBody()),
  );
}

void main() {
  test('ChatGPT anonymous runtime and provider page are wired into Flutter', () {
    expect(chatGptAnonRuntimeProvider, isNotNull);
    expect(const ChatGptAnonPage(), isA<Widget>());
    expect(const ProvidersPage(), isA<Widget>());
  });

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

  test('loopback bridge requires its generated bearer key and exposes only auto', () async {
    final harness = await _startHarness();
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
      expect(harness.draft().models.single.id, 'auto');
      expect(harness.draft().baseUrl, matches(RegExp(r'^http://127\.0\.0\.1:\d+/v1$')));
      expect(harness.runtime.providerEnabled, isTrue);
      expect(harness.runtime.hasSuccessfulTurn, isFalse);
      expect(harness.runtime.statusLabel, contains('основной маршрут не выбран'));
    } finally {
      await _stopHarness(harness);
    }
  });

  test('ordinary DSH chat streams the official guest-page reply through the local provider', () async {
    final harness = await _startHarness();
    try {
      final response = await _send(harness);
      expect(response.statusCode, HttpStatus.ok);
      expect(response.headers['content-type'], contains('text/event-stream'));
      expect(response.body, contains('Guest reply'));
      expect(response.body, contains('[DONE]'));
      expect(harness.browser.prompts.single, contains('Return a short confirmation.'));
      expect(harness.runtime.hasSuccessfulTurn, isTrue);
      expect(harness.runtime.statusLabel, contains('генерация прошла успешно'));
      expect(harness.runtime.error, isNull);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('guest browser requires manual interaction when a page check is present', () async {
    final harness = await _startHarness(challengeFirst: true);
    try {
      final response = await _send(harness);
      expect(response.statusCode, HttpStatus.ok);
      expect(response.body, contains('Guest reply'));
      expect(harness.container.read(chatGptAnonGuestWebViewVisibleProvider), isTrue);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('DSH session URLs continue the same guest conversation and isolate other chats', () async {
    final harness = await _startHarness();
    try {
      final first = await _send(harness, body: _chatBody(message: 'First DSH turn.'));
      expect(first.statusCode, HttpStatus.ok);
      expect(harness.browser.prompts.last, contains('First DSH turn.'));
      final firstConversation = await harness.browser.currentUrl;

      final followUp = await _send(harness, body: {
        'model': 'auto',
        'stream': true,
        'messages': [
          {'role': 'user', 'content': 'First DSH turn.'},
          {'role': 'assistant', 'content': 'Guest reply'},
          {'role': 'user', 'content': 'Continue the same DSH chat.'},
        ],
      });
      expect(followUp.statusCode, HttpStatus.ok);
      expect(harness.browser.prompts.last, 'Continue the same DSH chat.');
      expect(await harness.browser.currentUrl, firstConversation);

      final other = await _send(
        harness,
        body: _chatBody(message: 'A separate DSH conversation.'),
        sessionId: 'dsh-session-two',
      );
      expect(other.statusCode, HttpStatus.ok);
      expect(harness.browser.prompts.last, contains('A separate DSH conversation.'));
      expect(harness.browser.loadedUrls.last, 'https://chatgpt.com/');
      expect(await harness.browser.currentUrl, isNot(firstConversation));

      final returnToFirst = await _send(
        harness,
        body: {
          'model': 'auto',
          'stream': true,
          'messages': [
            {'role': 'user', 'content': 'First DSH turn.'},
            {'role': 'assistant', 'content': 'Guest reply'},
            {'role': 'user', 'content': 'Continue after switching away.'},
          ],
        },
      );
      expect(returnToFirst.statusCode, HttpStatus.ok);
      expect(harness.browser.loadedUrls.last, firstConversation);
      expect(harness.browser.prompts.last, 'Continue after switching away.');
    } finally {
      await _stopHarness(harness);
    }
  });

  test('loopback bridge rejects function tools before invoking the guest page', () async {
    final harness = await _startHarness();
    try {
      final response = await _send(harness, body: {
        ..._chatBody(),
        'tools': [
          {'type': 'function', 'function': {'name': 'unsafe_to_execute'}},
        ],
      });
      expect(response.statusCode, HttpStatus.badRequest);
      expect(response.body, contains('function tools'));
      expect(harness.browser.prompts, isEmpty);
    } finally {
      await _stopHarness(harness);
    }
  });

  test('guest browser cancellation invokes the visible page stop action', () async {
    final browser = _FakeGuestBrowser()..holdNext = true;
    final abort = Completer<void>();
    final transport = ChatGptAnonGuestTransport(browser);
    final future = transport.send(
      prompt: 'Cancel this guest request.',
      conversationUrl: null,
      abortTrigger: abort.future,
      onNeedsInteraction: () {},
    ).toList();
    await Future<void>.delayed(const Duration(milliseconds: 10));
    abort.complete();
    await expectLater(
      future,
      throwsA(isA<ChatGptAnonProtocolException>()),
    );
    await browser.close();
  });
}
