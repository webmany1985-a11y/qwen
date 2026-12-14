import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../providers/chatgpt_anon_runtime.dart';
import '../../providers/chatgpt_anon_guest_webview.dart';

class ChatGptAnonPage extends ConsumerStatefulWidget {
  const ChatGptAnonPage({super.key});
  @override
  ConsumerState<ChatGptAnonPage> createState() => _ChatGptAnonPageState();
}

class _ChatGptAnonPageState extends ConsumerState<ChatGptAnonPage> {
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) ref.read(chatGptAnonRuntimeProvider).restoreIfConfigured();
    });
  }

  Future<void> _run(Future<void> Function() action) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      await action();
    } catch (error) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(error.toString())));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final runtime = ref.watch(chatGptAnonRuntimeProvider);
    final guestBrowser = ref.watch(chatGptAnonGuestWebViewControllerProvider);
    final guestBrowserStatus = ref.watch(chatGptAnonGuestWebViewStatusProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('ChatGPT Anonymous')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(runtime.statusLabel, style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          const Text('Отдельный анонимный маршрут ChatGPT. Он использует собственный DSH device id и не подменяет официальное Android-приложение или Play Integrity. Подключение подтверждает только каталог моделей; доступность генерации показывается отдельно после успешного ответа.'),
          const SizedBox(height: 16),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Гостевой браузер ChatGPT', style: Theme.of(context).textTheme.titleSmall),
                  const SizedBox(height: 6),
                  Text('Изолированный гостевой профиль — транспорт обычного чата DSH. При первой генерации открывается официальная страница ChatGPT; если появится проверка, окно станет видимым и её нужно пройти вручную. DSH читает ответ из отображаемого чата и передаёт поток в обычный диалог. Закрытые API и поддельные токены не используются.'),
                  const SizedBox(height: 8),
                  Text('Статус: $guestBrowserStatus'),
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed: guestBrowser == null ? null : () => _run(() async {
                      ref.read(chatGptAnonGuestWebViewVisibleProvider.notifier).setVisible(true);
                      final currentUrl = await guestBrowser.currentUrl;
                      if (currentUrl == null || currentUrl.isEmpty) {
                        ref.read(chatGptAnonGuestWebViewStatusProvider.notifier).setStatus('loading');
                        await guestBrowser.loadGuest();
                      }
                    }),
                    icon: const Icon(Icons.open_in_browser),
                    label: const Text('Открыть гостевую страницу'),
                  ),
                  TextButton(
                    onPressed: guestBrowser == null ? null : () => _run(() async {
                      await guestBrowser.clearGuestData();
                    }),
                    child: const Text('Очистить только гостевой профиль'),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy ? null : () => _run(runtime.providerEnabled ? runtime.disableProvider : runtime.enableProvider),
            child: Text(runtime.providerEnabled ? 'Отключить провайдер' : 'Подключить к DSH'),
          ),
          const SizedBox(height: 8),
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 8),
            child: Text('Квота гостевого веб-маршрута не предоставляется в структурированном виде.'),
          ),
          if (_busy || runtime.isStarting) const Padding(padding: EdgeInsets.all(16), child: Center(child: CircularProgressIndicator())),
          if (runtime.error case final error? when error.isNotEmpty) ...[
            const SizedBox(height: 12),
            Text(error, style: TextStyle(color: Theme.of(context).colorScheme.error)),
          ],
          const SizedBox(height: 20),
          Text('Модели (' + runtime.models.length.toString() + ')', style: Theme.of(context).textTheme.titleSmall),
          for (final model in runtime.models)
            ListTile(
              dense: true,
              title: Text(model.name),
              subtitle: Text(model.id),
              trailing: model.contextWindow == null ? null : Text(model.contextWindow.toString()),
            ),

          if (runtime.activeRequests > 0) Text('Активных запросов: ' + runtime.activeRequests.toString()),
        ],
      ),
    );
  }
}
