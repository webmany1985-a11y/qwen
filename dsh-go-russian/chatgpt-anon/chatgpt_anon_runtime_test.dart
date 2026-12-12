import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../../lib/providers/chatgpt_anon_runtime.dart';
import '../../lib/ui/providers/chatgpt_anon_page.dart';
import '../../lib/ui/providers/providers_page.dart';

void main() {
  test('ChatGPT anonymous runtime and provider page are wired into Flutter', () {
    expect(chatGptAnonRuntimeProvider, isNotNull);
    expect(const ChatGptAnonPage(), isA<Widget>());
    expect(const ProvidersPage(), isA<Widget>());
  });
}
