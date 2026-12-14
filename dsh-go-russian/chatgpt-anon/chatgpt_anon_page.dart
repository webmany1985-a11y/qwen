import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../providers/chatgpt_anon_runtime.dart';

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

  String _challengeLabel(bool present, bool? required) {
    if (!present) return 'не обнаружен';
    if (required == true) return 'обязателен';
    if (required == false) return 'не обязателен';
    return 'неизвестно';
  }

  @override
  Widget build(BuildContext context) {
    final runtime = ref.watch(chatGptAnonRuntimeProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('ChatGPT Anonymous')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(runtime.statusLabel, style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          const Text('Отдельный анонимный маршрут ChatGPT. Он использует собственный DSH device id и не подменяет официальное Android-приложение или Play Integrity. Подключение подтверждает только каталог моделей; доступность генерации показывается отдельно после успешного ответа.'),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy ? null : () => _run(runtime.providerEnabled ? runtime.disableProvider : runtime.enableProvider),
            child: Text(runtime.providerEnabled ? 'Отключить провайдер' : 'Подключить к DSH'),
          ),
          const SizedBox(height: 8),
          OutlinedButton(
            onPressed: _busy || !runtime.isActive ? null : () => _run(runtime.refreshLimits),
            child: const Text('Обновить лимиты'),
          ),
          if (runtime.isAndroidPlatform) ...[
            const SizedBox(height: 8),
            OutlinedButton(
              onPressed: _busy || runtime.androidRequirementsProbeInFlight
                  ? null
                  : () => _run(() async {
                        await runtime.probeAndroidHostRequirements();
                      }),
              child: const Text('Проверить Android Anonymous (без prompt)'),
            ),
            if (runtime.androidRequirementsProbeResult case final probe?) ...[
              const SizedBox(height: 12),
              Text(
                'Android-host preflight · HTTP ${probe.statusCode}',
                style: Theme.of(context).textTheme.titleSmall,
              ),
              Text(
                'persona: ${probe.persona ?? 'не указана'} · force_login: ${probe.forceLogin?.toString() ?? 'не указано'}',
              ),
              Text(
                'token: ${probe.tokenPresent ? 'есть' : 'нет'} · PoW: ${_challengeLabel(probe.proofOfWorkPresent, probe.proofOfWorkRequired)} · Turnstile: ${_challengeLabel(probe.turnstilePresent, probe.turnstileRequired)}',
              ),
              Text(
                'SO: ${_challengeLabel(probe.soPresent, probe.soRequired)} · Arkose: ${_challengeLabel(probe.arkosePresent, probe.arkoseRequired)}',
              ),
              Text(
                probe.requirementsClearForNoMessagePrepare
                    ? 'Login/challenge gate не обнаружен. Prepare и генерация не запускались.'
                    : 'Обнаружен login/challenge/неизвестный gate. Prepare и генерация не запускались.',
              ),
              if (probe.errorCode != null) Text('Код ответа: ${probe.errorCode}'),
            ],
          ],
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
              subtitle: Text(
                [
                  model.id,
                  if (model.reasoningType != null && model.reasoningType!.isNotEmpty)
                    'Reasoning: ${model.reasoningType}',
                  if (model.enabledTools.isNotEmpty)
                    'Tools: ${model.enabledTools.join(', ')}',
                  // The live catalogue's effective availability comes from versions.enabled/slugs;
                  // raw per-model enable_infer/reason fields are not an availability gate.
                ].join(' · '),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
              trailing: model.contextWindow == null ? null : Text(model.contextWindow.toString()),
            ),
          if (runtime.limitsSnapshot case final limits?) ...[
            const SizedBox(height: 12),
            Text('Лимиты', style: Theme.of(context).textTheme.titleSmall),
            for (final row in (limits['limits_progress'] is List ? limits['limits_progress'] as List : const []))
              if (row is Map)
                ListTile(
                  dense: true,
                  title: Text(row['feature_name']?.toString() ?? 'feature'),
                  subtitle: Text('Осталось: ' + (row['remaining']?.toString() ?? 'не сообщено') + ' · Сброс: ' + (row['reset_after']?.toString() ?? 'не сообщён')),
                ),
            for (final row in (limits['model_limits'] is List ? limits['model_limits'] as List : const []))
              if (row is Map)
                ListTile(
                  dense: true,
                  title: const Text('Ограничение модели'),
                  subtitle: Text(row['model_slug']?.toString() ?? 'модель не указана'),
                ),
            for (final row in (limits['blocked_features'] is List ? limits['blocked_features'] as List : const []))
              if (row is Map)
                ListTile(
                  dense: true,
                  title: const Text('Недоступная функция'),
                  subtitle: Text(row['name']?.toString() ?? 'функция не указана'),
                ),
          ],
          if (runtime.activeRequests > 0) Text('Активных запросов: ' + runtime.activeRequests.toString()),
        ],
      ),
    );
  }
}
