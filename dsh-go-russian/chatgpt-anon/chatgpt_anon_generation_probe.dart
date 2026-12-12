import 'dart:async';
import 'dart:io';

import '../lib/providers/chatgpt_anon_client.dart';
import '../lib/providers/chatgpt_anon_protocol.dart';

Future<void> main() async {
  final client = ChatGptAnonClient();
  final deviceId = ChatGptAnonProtocol.newDeviceId();
  try {
    final models = await client.models(deviceId);
    if (models.isEmpty) {
      stderr.writeln('probe=anonymous_generation result=blocked reason=empty_model_catalog');
      exitCode = 2;
      return;
    }
    final autoModels = models.where((entry) => entry.id == 'auto');
    final model = autoModels.isEmpty ? models.first : autoModels.first;
    stdout.writeln('probe=anonymous_generation stage=request model=' + model.id);
    final output = StringBuffer();
    await for (final event in client.send(
      deviceId: deviceId,
      model: model.id,
      prompt: 'Reply with exactly: DSH anonymous generation probe passed.',
      abortTrigger: Completer<void>().future,
    ).timeout(const Duration(seconds: 120))) {
      if (event.isReset) output.clear();
      if (event.text.isNotEmpty) output.write(event.text);
      if (event.actualModel != null && event.actualModel != model.id) {
        stdout.writeln('resolved_model=' + event.actualModel!);
      }
    }
    final reply = output.toString().trim();
    if (reply.isEmpty) {
      stderr.writeln('probe=anonymous_generation result=failed reason=empty_reply');
      exitCode = 3;
      return;
    }
    final excerpt = reply.replaceAll('\r', ' ').replaceAll('\n', ' ');
    stdout.writeln('probe=anonymous_generation result=success reply=' +
      excerpt.substring(0, excerpt.length.clamp(0, 240).toInt()));
  } on ChatGptAnonHttpException catch (error) {
    stderr.writeln('probe=anonymous_generation result=blocked http_status=' +
      error.status.toString() + ' category=' + error.code);
    if (error.detail.isNotEmpty) stderr.writeln('detail=' + error.detail);
    exitCode = 2;
  } on ChatGptAnonProtocolException catch (error) {
    stderr.writeln('probe=anonymous_generation result=failed code=' + error.code + ' message=' + error.message);
    exitCode = 3;
  } catch (error) {
    stderr.writeln('probe=anonymous_generation result=failed error=' + error.runtimeType.toString() + ': ' + error.toString());
    exitCode = 4;
  } finally {
    client.close();
  }
}
