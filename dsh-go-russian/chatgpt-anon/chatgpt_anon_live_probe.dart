import 'dart:io';

import '../lib/providers/chatgpt_anon_client.dart';
import '../lib/providers/chatgpt_anon_protocol.dart';

Future<void> main() async {
  final client = ChatGptAnonClient();
  final deviceId = ChatGptAnonProtocol.newDeviceId();
  try {
    final models = await client.models(deviceId);
    stdout.writeln('probe=anonymous_models http_status=200 model_count=' + models.length.toString());
    for (final model in models) {
      stdout.writeln('model_id=' + model.id);
    }
  } on ChatGptAnonHttpException catch (error) {
    // A server-side 401/403/429 is a useful result, not a reason to retry or
    // impersonate another client. Do not dump cookies, tokens or full bodies.
    stdout.writeln('probe=anonymous_models http_status=' + error.status.toString() + ' category=' + error.code);
    if (error.detail.isNotEmpty) stdout.writeln('detail=' + error.detail);
  } catch (error) {
    stderr.writeln('probe=anonymous_models transport_error=' + error.runtimeType.toString() + ': ' + error.toString());
    exitCode = 1;
  } finally {
    client.close();
  }
}
