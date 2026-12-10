import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:webview_flutter/webview_flutter.dart';

import '../../state/providers_state.dart';
import '../../providers/qwen_chat_web_runtime.dart';

/// Persistent WebView host. The platform view remains mounted at 1x1 while
/// hidden so the same on-device browser session can serve DSH requests.
class QwenChatWebViewHost extends ConsumerStatefulWidget {
  const QwenChatWebViewHost({super.key});

  @override
  ConsumerState<QwenChatWebViewHost> createState() => _QwenChatWebViewHostState();
}

class _QwenChatWebViewHostState extends ConsumerState<QwenChatWebViewHost> {
  late final WebViewController _controller;

  @override
  void initState() {
    super.initState();
    final runtime = ref.read(qwenChatWebRuntimeProvider);
    _controller = WebViewController();
    unawaited(_configure(runtime));
  }

  Future<void> _configure(QwenChatWebRuntime runtime) async {
    try {
      await _controller.setJavaScriptMode(JavaScriptMode.unrestricted);
      await _controller.addJavaScriptChannel(
        'DshQwen',
        onMessageReceived: (message) {
          runtime.handleJavaScriptMessage(message.message);
        },
      );
      await _controller.setNavigationDelegate(
        NavigationDelegate(
          onPageFinished: runtime.onPageFinished,
          onWebResourceError: (error) => runtime.setPageError(error.description),
        ),
      );
      runtime.attachController(_controller);
      await runtime.restoreIfConfigured();
    } catch (error) {
      runtime.setPageError('Не удалось подготовить WebView Qwen: $error');
    }
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(providerBackendProvider, (previous, next) {
      if (next?.isLocal == true) {
        unawaited(ref.read(qwenChatWebRuntimeProvider).restoreIfConfigured());
      }
    });
    final runtime = ref.watch(qwenChatWebRuntimeProvider);
    final size = MediaQuery.sizeOf(context);
    final expanded = runtime.isVisible;
    final panel = runtime.isPanelVisible;
    final width = expanded ? size.width : panel ? 320.0 : 1.0;
    final height = expanded ? size.height : panel ? 260.0 : 1.0;
    final left = expanded ? 0.0 : panel ? (size.width > 328 ? size.width - 328 : 0.0) : 0.0;
    final top = expanded ? 0.0 : panel ? (size.height > 268 ? size.height - 268 : 0.0) : 0.0;

    return Positioned(
      left: left,
      top: top,
      width: width,
      height: height,
      child: IgnorePointer(
        ignoring: !expanded && !panel,
        child: Opacity(
          opacity: expanded || panel ? 1 : 0.01,
          child: Material(
            color: Theme.of(context).colorScheme.surface,
            elevation: expanded || panel ? 12 : 0,
            borderRadius: BorderRadius.circular(expanded ? 0 : 14),
            clipBehavior: Clip.antiAlias,
            child: Column(
              children: [
                if (expanded || panel)
                  SizedBox(
                    height: 42,
                    child: Row(
                      children: [
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            runtime.isBusy ? 'Qwen Chat · выполняется запрос' : 'Qwen Chat',
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: Theme.of(context).textTheme.titleSmall,
                          ),
                        ),
                        if (panel)
                          IconButton(
                            tooltip: 'Развернуть',
                            onPressed: runtime.show,
                            icon: const Icon(Icons.open_in_full),
                          ),
                        IconButton(
                          tooltip: 'Закрыть окно',
                          onPressed: panel ? runtime.dismissPanel : runtime.hide,
                          icon: const Icon(Icons.close),
                        ),
                      ],
                    ),
                  ),
                Expanded(child: WebViewWidget(controller: _controller)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
