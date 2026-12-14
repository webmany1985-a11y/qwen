import 'dart:async';
import 'dart:convert';
import 'dart:io' show Platform;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'chatgpt_anon_guest_transport.dart';

class ChatGptAnonGuestWebViewControllerNotifier extends Notifier<ChatGptAnonGuestBrowser?> {
  @override
  ChatGptAnonGuestBrowser? build() => null;

  void setController(ChatGptAnonGuestBrowser? value) => state = value;
}

class ChatGptAnonGuestWebViewVisibleNotifier extends Notifier<bool> {
  @override
  bool build() => false;

  void setVisible(bool value) => state = value;
}

class ChatGptAnonGuestWebViewStatusNotifier extends Notifier<String> {
  @override
  String build() => 'idle';

  void setStatus(String value) => state = value;
}

final chatGptAnonGuestWebViewControllerProvider = NotifierProvider<
    ChatGptAnonGuestWebViewControllerNotifier, ChatGptAnonGuestBrowser?>(
  ChatGptAnonGuestWebViewControllerNotifier.new,
);
final chatGptAnonGuestWebViewVisibleProvider = NotifierProvider<
    ChatGptAnonGuestWebViewVisibleNotifier, bool>(
  ChatGptAnonGuestWebViewVisibleNotifier.new,
);
final chatGptAnonGuestWebViewStatusProvider = NotifierProvider<
    ChatGptAnonGuestWebViewStatusNotifier, String>(
  ChatGptAnonGuestWebViewStatusNotifier.new,
);

class ChatGptAnonGuestWebViewController implements ChatGptAnonGuestBrowser {
  ChatGptAnonGuestWebViewController._(int viewId)
      : _methods = MethodChannel('dsh.chatgpt.guest/methods/$viewId'),
        _events = EventChannel('dsh.chatgpt.guest/events/$viewId');

  final MethodChannel _methods;
  final EventChannel _events;
  late final Stream<Map<String, Object?>> _eventStream =
      _events.receiveBroadcastStream().map((event) {
    if (event is Map) return event.map((key, value) => MapEntry(key.toString(), value));
    return <String, Object?>{'type': 'invalidEvent'};
  }).asBroadcastStream();

  Stream<Map<String, Object?>> get events => _eventStream;

  Future<void> loadGuest([String url = 'https://chatgpt.com/']) =>
      _methods.invokeMethod<void>('loadGuest', {'url': url});

  Future<String?> evaluate(String script) =>
      _methods.invokeMethod<String>('evaluate', {'script': script});

  Future<String?> get currentUrl => _methods.invokeMethod<String>('currentUrl');

  Future<bool> get canGoBack => _methods.invokeMethod<bool>('canGoBack').then((value) => value ?? false);

  Future<void> goBack() => _methods.invokeMethod<void>('goBack');

  Future<void> reload() => _methods.invokeMethod<void>('reload');

  Future<bool> clearGuestData() =>
      _methods.invokeMethod<bool>('clearGuestData').then((value) => value ?? false);
}

class ChatGptAnonGuestWebView extends StatefulWidget {
  const ChatGptAnonGuestWebView({
    super.key,
    required this.onControllerCreated,
    this.onEvent,
  });

  final ValueChanged<ChatGptAnonGuestWebViewController> onControllerCreated;
  final ValueChanged<Map<String, Object?>>? onEvent;

  @override
  State<ChatGptAnonGuestWebView> createState() => _ChatGptAnonGuestWebViewState();
}

class _ChatGptAnonGuestWebViewState extends State<ChatGptAnonGuestWebView> {
  StreamSubscription<Map<String, Object?>>? _subscription;

  @override
  void dispose() {
    _subscription?.cancel();
    super.dispose();
  }

  void _onPlatformViewCreated(int viewId) {
    final controller = ChatGptAnonGuestWebViewController._(viewId);
    _subscription = controller.events.listen(widget.onEvent);
    widget.onControllerCreated(controller);
  }

  @override
  Widget build(BuildContext context) {
    if (!Platform.isAndroid) return const SizedBox.shrink();
    return AndroidView(
      viewType: 'dsh.chatgpt.guest_webview',
      creationParams: const <String, Object?>{},
      creationParamsCodec: const StandardMessageCodec(),
      onPlatformViewCreated: _onPlatformViewCreated,
    );
  }
}

/// Kept mounted by DshApp so the isolated guest profile survives navigation
/// between Providers and Chat. It is shown only when the user needs to interact
/// with the official guest page (for example, to complete a visible challenge).
class ChatGptAnonGuestWebViewHost extends ConsumerStatefulWidget {
  const ChatGptAnonGuestWebViewHost({super.key});

  @override
  ConsumerState<ChatGptAnonGuestWebViewHost> createState() => _ChatGptAnonGuestWebViewHostState();
}

class _ChatGptAnonGuestWebViewHostState extends ConsumerState<ChatGptAnonGuestWebViewHost> {
  void _onControllerCreated(ChatGptAnonGuestBrowser controller) {
    ref.read(chatGptAnonGuestWebViewControllerProvider.notifier).setController(controller);
  }

  void _onEvent(Map<String, Object?> event) {
    final type = event['type']?.toString() ?? '';
    final status = ref.read(chatGptAnonGuestWebViewStatusProvider.notifier);
    switch (type) {
      case 'capabilities':
        status.setStatus(event['ready'] == true ? 'ready' : 'unsupported');
      case 'pageStarted':
        status.setStatus('loading');
      case 'pageFinished':
        status.setStatus('page-loaded');
        unawaited(_installDriver());
      case 'pageError':
      case 'httpError':
      case 'sslError':
      case 'rendererGone':
        status.setStatus('error: $type');
      case 'bridgeMessage':
        final raw = event['data'];
        if (raw is String) {
          try {
            final message = jsonDecode(raw);
            if (message is Map) {
              final messageType = message['type']?.toString() ?? '';
              if (messageType == 'driverReady') {
                final challenge = message['challenge'] == true;
                status.setStatus(challenge ? 'needs-interaction' : (message['ready'] == true ? 'ready' : 'page-loaded'));
                if (challenge) ref.read(chatGptAnonGuestWebViewVisibleProvider.notifier).setVisible(true);
              }
              if (messageType == 'driverStatus') {
                final challenge = message['challenge'] == true;
                status.setStatus(challenge ? 'needs-interaction' : (message['ready'] == true ? 'ready' : 'page-loaded'));
                if (challenge) ref.read(chatGptAnonGuestWebViewVisibleProvider.notifier).setVisible(true);
              }
              if (messageType == 'needsInteraction') {
                status.setStatus('needs-interaction');
                ref.read(chatGptAnonGuestWebViewVisibleProvider.notifier).setVisible(true);
              }
              if (messageType == 'started') status.setStatus('generating');
              if (messageType == 'done') status.setStatus('ready');
              if (messageType == 'error') status.setStatus('error: ${message['code'] ?? 'browser'}');
            }
          } catch (_) {
            status.setStatus('driver-message-error');
          }
        }
        break;
    }
  }

  Future<void> _installDriver() async {
    final controller = ref.read(chatGptAnonGuestWebViewControllerProvider);
    if (controller == null) return;
    try {
      final script = await rootBundle.loadString('assets/chatgpt_anon_guest_driver.js');
      await controller.evaluate(script);
    } catch (error) {
      if (mounted) ref.read(chatGptAnonGuestWebViewStatusProvider.notifier).setStatus('driver-error: $error');
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!Platform.isAndroid) return const SizedBox.shrink();
    final visible = ref.watch(chatGptAnonGuestWebViewVisibleProvider);
    return Positioned.fill(
      child: Offstage(
        offstage: !visible,
        child: Stack(
          fit: StackFit.expand,
          children: [
            ChatGptAnonGuestWebView(
              onControllerCreated: _onControllerCreated,
              onEvent: _onEvent,
            ),
            if (visible)
              Positioned(
                top: 8,
                right: 8,
                child: SafeArea(
                  child: Material(
                    color: Colors.black54,
                    shape: const CircleBorder(),
                    child: IconButton(
                      tooltip: 'Close guest browser',
                      color: Colors.white,
                      icon: const Icon(Icons.close),
                      onPressed: () => ref.read(chatGptAnonGuestWebViewVisibleProvider.notifier).state = false,
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
