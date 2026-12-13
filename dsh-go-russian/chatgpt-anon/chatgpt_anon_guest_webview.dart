import 'dart:async';
import 'dart:io' show Platform;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';

class ChatGptAnonGuestWebViewController {
  ChatGptAnonGuestWebViewController._(int viewId)
      : _methods = MethodChannel('dsh.chatgpt.guest/methods/$viewId'),
        _events = EventChannel('dsh.chatgpt.guest/events/$viewId');

  final MethodChannel _methods;
  final EventChannel _events;

  Stream<Map<String, Object?>> get events => _events.receiveBroadcastStream().map((event) {
        if (event is Map) return event.map((key, value) => MapEntry(key.toString(), value));
        return <String, Object?>{'type': 'invalidEvent'};
      });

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
    _subscription = controller.events.listen((event) {
      widget.onEvent?.call(event);
    });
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
