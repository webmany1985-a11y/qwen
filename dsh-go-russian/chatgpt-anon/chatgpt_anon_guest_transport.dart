import 'dart:async';
import 'dart:convert';

import 'chatgpt_anon_protocol.dart';

abstract interface class ChatGptAnonGuestBrowser {
  Stream<Map<String, Object?>> get events;
  Future<String?> get currentUrl;
  Future<void> loadGuest([String url = 'https://chatgpt.com/']);
  Future<String?> evaluate(String script);
  Future<bool> clearGuestData();
}

/// Drives the official guest page through its visible DOM. It does not call
/// private HTTP endpoints or synthesize browser/security credentials.
class ChatGptAnonGuestTransport {
  ChatGptAnonGuestTransport(this._browser, {this.readyTimeout = const Duration(minutes: 2)});

  final ChatGptAnonGuestBrowser _browser;
  final Duration readyTimeout;

  Stream<ChatGptAnonTextDelta> send({
    required String prompt,
    required String? conversationUrl,
    required Future<void> abortTrigger,
    required void Function() onNeedsInteraction,
  }) async* {
    if (prompt.trim().isEmpty) {
      throw const ChatGptAnonProtocolException('empty_prompt', 'guest prompt must not be empty');
    }

    final requestId = ChatGptAnonProtocol.newDeviceId();
    final events = StreamController<Map<String, Object?>>();
    final subscription = _browser.events.listen(
      events.add,
      onError: events.addError,
    );
    final iterator = StreamIterator<Map<String, Object?>>(events.stream);
    var aborted = false;
    var finished = false;
    unawaited(abortTrigger.then((_) async {
      if (finished) return;
      aborted = true;
      try {
        await _browser.evaluate(
          'window.__dshAnonGuestDriver?.cancel(${jsonEncode(requestId)})',
        );
      } catch (_) {
        // The page may be navigating or the renderer may have stopped.
      }
    }));

    try {
      final currentUrl = await _browser.currentUrl;
      if (conversationUrl == null) {
        // The root guest page starts a separate browser conversation for a
        // new DSH session. Existing DSH sessions navigate back to their URL.
        await _browser.loadGuest('https://chatgpt.com/');
      } else if (currentUrl != conversationUrl) {
        await _browser.loadGuest(conversationUrl);
      } else {
        // Re-emit readiness for an already-loaded conversation.
        await _browser.evaluate('window.__dshAnonGuestDriver?.inspect()');
      }

      await _waitUntilReady(iterator, onNeedsInteraction, abortTrigger);
      if (conversationUrl != null && !_sameConversation(await _browser.currentUrl, conversationUrl)) {
        throw const ChatGptAnonProtocolException(
          'session_not_restored',
          'The saved ChatGPT guest conversation could not be restored. Retry to send the DSH chat history as a new guest conversation.',
        );
      }
      if (aborted) {
        throw const ChatGptAnonProtocolException('cancelled', 'guest browser request was cancelled before send');
      }
      await _browser.evaluate(
        'window.__dshAnonGuestDriver.send(${jsonEncode({'requestId': requestId, 'prompt': prompt})})',
      );

      while (true) {
        final moved = await Future.any<bool>([
          iterator.moveNext(),
          abortTrigger.then((_) => false),
        ]);
        if (!moved) {
          if (aborted) {
            throw const ChatGptAnonProtocolException('cancelled', 'guest browser request was cancelled');
          }
          break;
        }
        if (aborted) {
          throw const ChatGptAnonProtocolException('cancelled', 'guest browser request was cancelled');
        }
        final rawEvent = iterator.current;
        final eventType = rawEvent['type'];
        if (eventType == 'pageError' || eventType == 'httpError' || eventType == 'sslError' || eventType == 'rendererGone') {
          throw ChatGptAnonProtocolException(
            'guest_page_${eventType.toString()}',
            rawEvent['description']?.toString() ?? 'The ChatGPT guest page failed during generation.',
          );
        }
        final message = _decodeBridgeMessage(rawEvent);
        if (message == null || message['requestId'] != requestId) continue;

        switch (message['type']) {
          case 'started':
            break;
          case 'delta':
            final text = message['text'];
            if (text is String && text.isNotEmpty) {
              yield ChatGptAnonTextDelta(text, actualModel: 'auto');
            }
            break;
          case 'reset':
            final text = message['text'];
            if (text is String) {
              yield ChatGptAnonTextDelta(text, isReset: true, actualModel: 'auto');
            }
            break;
          case 'done':
            finished = true;
            yield ChatGptAnonTextDelta(
              '',
              actualModel: 'auto',
              assistantMessageId: message['assistantMessageId'] is String
                  ? message['assistantMessageId'] as String
                  : null,
              conversationUrl: message['conversationUrl'] is String
                  ? message['conversationUrl'] as String
                  : null,
            );
            return;
          case 'cancelled':
            throw const ChatGptAnonProtocolException('cancelled', 'guest browser request was cancelled');
          case 'needsInteraction':
            onNeedsInteraction();
            throw ChatGptAnonProtocolException(
              'interaction_required',
              message['message']?.toString() ?? 'Complete the visible ChatGPT guest-page check and retry.',
            );
          case 'error':
            throw ChatGptAnonProtocolException(
              message['code']?.toString() ?? 'guest_browser_error',
              message['message']?.toString() ?? 'The ChatGPT guest page could not complete the request.',
            );
        }
      }
      throw const ChatGptAnonProtocolException('guest_stream_ended', 'guest page event stream ended before completion');
    } on TimeoutException {
      onNeedsInteraction();
      throw const ChatGptAnonProtocolException(
        'guest_page_not_ready',
        'ChatGPT guest page did not become ready. Open it and complete any visible check.',
      );
    } finally {
      finished = true;
      await iterator.cancel();
      await subscription.cancel();
      await events.close();
    }
  }

  Future<void> _waitUntilReady(
    StreamIterator<Map<String, Object?>> iterator,
    void Function() onNeedsInteraction,
    Future<void> abortTrigger,
  ) async {
    final deadline = DateTime.now().add(readyTimeout);
    while (DateTime.now().isBefore(deadline)) {
      final remaining = deadline.difference(DateTime.now());
      final moved = await Future.any<bool>([
        iterator.moveNext().timeout(remaining),
        abortTrigger.then((_) => false),
      ]);
      if (!moved) {
        throw const ChatGptAnonProtocolException('cancelled', 'guest browser request was cancelled while waiting for the page');
      }
      final event = iterator.current;
      final eventType = event['type'];
      if (eventType == 'pageError' || eventType == 'httpError' || eventType == 'sslError' || eventType == 'rendererGone') {
        throw ChatGptAnonProtocolException(
          'guest_page_${eventType.toString()}',
          event['description']?.toString() ?? 'The ChatGPT guest page failed to load.',
        );
      }
      final message = _decodeBridgeMessage(event);
      if (message == null) continue;
      final type = message['type'];
      if (type == 'driverStatus' || type == 'driverReady') {
        if (message['challenge'] == true || message['ready'] != true) {
          onNeedsInteraction();
          continue;
        }
        return;
      }
      if (type == 'needsInteraction') {
        onNeedsInteraction();
      }
    }
    throw TimeoutException('ChatGPT guest page readiness timed out.');
  }

  bool _sameConversation(String? current, String target) {
    final currentUri = current == null ? null : Uri.tryParse(current);
    final targetUri = Uri.tryParse(target);
    if (currentUri == null || targetUri == null) return false;
    if (currentUri.scheme != 'https' || targetUri.scheme != 'https') return false;
    if (currentUri.host != 'chatgpt.com' || targetUri.host != 'chatgpt.com') return false;
    final currentSegments = currentUri.pathSegments.where((segment) => segment.isNotEmpty).toList();
    final targetSegments = targetUri.pathSegments.where((segment) => segment.isNotEmpty).toList();
    if (currentSegments.length < 2 || targetSegments.length < 2) return false;
    const validRoots = {'c', 'uc'};
    return validRoots.contains(currentSegments.first) &&
        validRoots.contains(targetSegments.first) &&
        currentSegments.last == targetSegments.last;
  }

  Map<String, Object?>? _decodeBridgeMessage(Map<String, Object?> event) {
    if (event['type'] != 'bridgeMessage' || event['data'] is! String) return null;
    try {
      final decoded = jsonDecode(event['data'] as String);
      if (decoded is Map) {
        return decoded.map((key, value) => MapEntry(key.toString(), value));
      }
    } catch (_) {
      // Ignore unrelated or malformed page messages; the page driver reports
      // request-scoped failures through its own typed events.
    }
    return null;
  }
}
