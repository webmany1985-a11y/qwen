import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:webview_flutter/webview_flutter.dart';

import '../../state/providers_state.dart';
import '../../providers/qwen_chat_web_runtime.dart';

/// Persistent full-viewport WebView host. Keeping the viewport stable while
/// hidden prevents responsive chat layouts from collapsing to a 1x1 surface.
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
    final expanded = runtime.isVisible;
    final panel = runtime.isPanelVisible;

    return Positioned.fill(
      child: Stack(
        children: [
          Positioned.fill(
            child: IgnorePointer(
              ignoring: !expanded,
              child: Opacity(
                opacity: expanded ? 1 : 0.01,
                child: WebViewWidget(controller: _controller),
              ),
            ),
          ),
          if (expanded)
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              child: SafeArea(
                bottom: false,
                child: Material(
                  color: Theme.of(context).colorScheme.surface.withValues(alpha: 0.96),
                  elevation: 8,
                  child: SizedBox(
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
                        IconButton(
                          tooltip: 'Закрыть окно',
                          onPressed: runtime.hide,
                          icon: const Icon(Icons.close),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          if (panel && !expanded)
            Positioned(
              right: 12,
              bottom: 12,
              width: MediaQuery.sizeOf(context).width > 344
                  ? 320
                  : MediaQuery.sizeOf(context).width - 24,
              height: 64,
              child: Material(
                color: Theme.of(context).colorScheme.surface,
                elevation: 12,
                borderRadius: BorderRadius.circular(14),
                clipBehavior: Clip.antiAlias,
                child: Row(
                  children: [
                    const SizedBox(width: 14),
                    Expanded(
                      child: Text(
                        'Qwen Chat · выполняется запрос',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: Theme.of(context).textTheme.titleSmall,
                      ),
                    ),
                    IconButton(
                      tooltip: 'Развернуть',
                      onPressed: runtime.show,
                      icon: const Icon(Icons.open_in_full),
                    ),
                    IconButton(
                      tooltip: 'Скрыть',
                      onPressed: runtime.dismissPanel,
                      icon: const Icon(Icons.close),
                    ),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }
}
