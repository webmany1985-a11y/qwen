import 'dart:io' show Platform;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../providers/qwen_chat_web_runtime.dart';

class QwenChatWebSessionPage extends ConsumerWidget {
  const QwenChatWebSessionPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final runtime = ref.watch(qwenChatWebRuntimeProvider);
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(title: const Text('Qwen Chat Web')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Card(
            child: ListTile(
              leading: Icon(
                runtime.providerEnabled ? Icons.check_circle : Icons.language,
                color: runtime.providerEnabled
                    ? theme.colorScheme.primary
                    : theme.colorScheme.onSurfaceVariant,
              ),
              title: const Text('Состояние подключения'),
              subtitle: Text(runtime.statusLabel),
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'Вход выполняется вручную в обычном окне Qwen Chat. Сессия остаётся '
            'в Android WebView; DSH не читает и не копирует cookies или токены. '
            'Готовность определяется по видимому полю ввода и не подтверждает '
            'тариф, план или остаток квоты аккаунта.',
          ),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: !Platform.isAndroid || runtime.isStarting
                ? null
                : () async {
                    try {
                      await runtime.openSession();
                    } catch (_) {}
                  },
            icon: runtime.isStarting
                ? const SizedBox(
                    width: 18,
                    height: 18,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.open_in_browser),
            label: const Text('Открыть Qwen Chat и войти'),
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: runtime.isActive
                ? () async {
                    await runtime.checkPageReady();
                  }
                : null,
            icon: const Icon(Icons.verified_user_outlined),
            label: const Text('Проверить готовность чата'),
          ),
          const SizedBox(height: 8),
          FilledButton.icon(
            onPressed: runtime.isPageReady && !runtime.providerEnabled
                ? () async {
                    try {
                      await runtime.enableProvider();
                    } catch (error) {
                      runtime.setPageError(error.toString());
                    }
                  }
                : null,
            icon: const Icon(Icons.add_link),
            label: const Text('Подключить как модель DSH'),
          ),
          if (runtime.providerEnabled) ...[
            const SizedBox(height: 8),
            OutlinedButton.icon(
              onPressed: () async {
                try {
                  await runtime.disableProvider();
                } catch (error) {
                  runtime.setPageError(error.toString());
                }
              },
              icon: const Icon(Icons.link_off),
              label: const Text('Отключить провайдер'),
            ),
          ],
          if (runtime.isActive) ...[
            const SizedBox(height: 12),
            Text(
              'Локальный адрес: 127.0.0.1:' +
                  (runtime.port ?? 0).toString() +
                  '/v1',
              style: theme.textTheme.bodySmall,
            ),
            const Text(
              'Модель в списке DSH называется “Qwen Chat Web — текущая модель”. '
              'Фактическую модель нужно выбрать в окне Qwen Chat.',
            ),
          ],
          const SizedBox(height: 16),
          Text(
            'Ограничения первого этапа: только текстовые сообщения; DSH-вызовы '
            'внешних инструментов, изображения, аудио и видео пока не поддерживаются. '
            'Каталог пока представлен одним честно обозначенным alias текущего выбора, '
            'а не выдуманным списком моделей.',
            style: theme.textTheme.bodySmall,
          ),
          if (runtime.error != null && runtime.error!.isNotEmpty) ...[
            const SizedBox(height: 16),
            Card(
              color: theme.colorScheme.errorContainer,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Text(
                  runtime.error!,
                  style: TextStyle(color: theme.colorScheme.onErrorContainer),
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
