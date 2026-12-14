#!/usr/bin/env python3
"""Install the isolated ChatGPT anonymous loopback adapter into the pinned DSH tree."""
from pathlib import Path
import shutil
import sys

if len(sys.argv) != 2:
    raise SystemExit('usage: apply-chatgpt-anon.py <dsh-go-root>')
root = Path(sys.argv[1]).resolve()
source = Path(__file__).resolve().parent.parent / 'chatgpt-anon'
app = root / 'app'
if not (app / 'lib/ui/providers/providers_page.dart').is_file():
    raise SystemExit(f'not a DSH source tree: {root}')

copies = {
    'chatgpt_anon_protocol.dart': app / 'lib/providers/chatgpt_anon_protocol.dart',
    'chatgpt_anon_client.dart': app / 'lib/providers/chatgpt_anon_client.dart',
    'chatgpt_anon_runtime.dart': app / 'lib/providers/chatgpt_anon_runtime.dart',
    'chatgpt_anon_guest_webview.dart': app / 'lib/providers/chatgpt_anon_guest_webview.dart',
    'chatgpt_anon_guest_transport.dart': app / 'lib/providers/chatgpt_anon_guest_transport.dart',
    'chatgpt_anon_page.dart': app / 'lib/ui/providers/chatgpt_anon_page.dart',
    'chatgpt_anon_protocol_test.dart': app / 'test/providers/chatgpt_anon_protocol_test.dart',
    'chatgpt_anon_runtime_test.dart': app / 'test/providers/chatgpt_anon_runtime_test.dart',
    'chatgpt_anon_live_probe.dart': app / 'tool/chatgpt_anon_live_probe.dart',
    'chatgpt_anon_generation_probe.dart': app / 'tool/chatgpt_anon_generation_probe.dart',
}
for name, target in copies.items():
    src = source / name
    if not src.is_file():
        raise SystemExit(f'missing source asset: {src}')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)

# Forward DSH's durable session id only to the local Anonymous loopback route.
bridge_lib = root / 'runtime/bridge/dsh-go-bridge/lib'
bridge_helper = source / 'dsh_session_header.mjs'
bridge_helper_target = bridge_lib / 'chatgpt-anon-session-header.js'
if not bridge_helper.is_file():
    raise SystemExit(f'missing source asset: {bridge_helper}')
bridge_helper_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(bridge_helper, bridge_helper_target)
bridge_entry = bridge_lib / 'index.js'
bridge_text = bridge_entry.read_text(encoding='utf-8')
bridge_import_anchor = 'import { STREAM_PATH, createNativeRoutes } from "./native/routes.js";\n'
bridge_import = 'import { contributeChatGptAnonSessionHeader } from "./chatgpt-anon-session-header.js";\n'
if 'chatgpt-anon-session-header.js' not in bridge_text:
    if bridge_import_anchor not in bridge_text:
        raise SystemExit('dsh-go-bridge index.js import anchor changed; refusing partial session-header integration')
    bridge_text = bridge_text.replace(bridge_import_anchor, bridge_import_anchor + bridge_import, 1)
bridge_apply_anchor = 'export function apply(ctx, config) {\n'
bridge_listener = '  // Pass the host-owned DSH Session id through to the local Anonymous bridge.\n  ctx.on("llm-pi-ai/request-headers", contributeChatGptAnonSessionHeader);\n'
if 'ctx.on("llm-pi-ai/request-headers", contributeChatGptAnonSessionHeader);' not in bridge_text:
    if bridge_apply_anchor not in bridge_text:
        raise SystemExit('dsh-go-bridge apply anchor changed; refusing partial session-header integration')
    bridge_text = bridge_text.replace(bridge_apply_anchor, bridge_apply_anchor + bridge_listener, 1)
bridge_entry.write_text(bridge_text, encoding='utf-8')
bridge_package = bridge_lib.parent / 'package.json'
package_text = bridge_package.read_text(encoding='utf-8')
package_anchor = '    "lib/index.js",\n'
package_entry = '    "lib/chatgpt-anon-session-header.js",\n'
if 'lib/chatgpt-anon-session-header.js' not in package_text:
    if package_anchor not in package_text:
        raise SystemExit('dsh-go-bridge package.json files anchor changed; refusing unbundled helper')
    package_text = package_text.replace(package_anchor, package_anchor + package_entry, 1)
bridge_package.write_text(package_text, encoding='utf-8')

guest_driver_source = source / 'guest_web_driver.js'
guest_driver_target = app / 'assets/chatgpt_anon_guest_driver.js'
if not guest_driver_source.is_file():
    raise SystemExit(f'missing guest browser driver source: {guest_driver_source}')
guest_driver_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(guest_driver_source, guest_driver_target)
pubspec = app / 'pubspec.yaml'
pubspec_text = pubspec.read_text(encoding='utf-8')
pubspec_anchor = '    - assets/engine/auth/siwc/\n'
pubspec_asset = '    - assets/chatgpt_anon_guest_driver.js\n'
if 'assets/chatgpt_anon_guest_driver.js' not in pubspec_text:
    if pubspec_anchor not in pubspec_text:
        raise SystemExit('pubspec.yaml assets anchor changed; refusing unbundled browser driver')
    pubspec_text = pubspec_text.replace(pubspec_anchor, pubspec_anchor + pubspec_asset, 1)
pubspec.write_text(pubspec_text, encoding='utf-8')

# Add a dedicated Android WebView with an isolated ChatGPT guest profile.
webview_source = source / 'android/ChatGptGuestWebViewPlugin.kt'
webview_target = app / 'android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/chatgpt/ChatGptGuestWebViewPlugin.kt'
if not webview_source.is_file():
    raise SystemExit(f'missing Android guest WebView source: {webview_source}')
webview_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(webview_source, webview_target)
engine_entry = app / 'android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/DshFlutterEngine.kt'
engine_text = engine_entry.read_text(encoding='utf-8')
engine_import_anchor = 'import io.github.ccch1mneyyy.dsh_app.voice.VoicePlugin\n'
engine_import = 'import io.github.ccch1mneyyy.dsh_app.chatgpt.ChatGptGuestWebViewPlugin\n'
if 'import io.github.ccch1mneyyy.dsh_app.chatgpt.ChatGptGuestWebViewPlugin' not in engine_text:
    if engine_import_anchor not in engine_text:
        raise SystemExit('DshFlutterEngine import anchor changed; refusing partial guest WebView registration')
    engine_text = engine_text.replace(engine_import_anchor, engine_import_anchor + engine_import, 1)
engine_plugin_anchor = '            engine.plugins.add(VoicePlugin())\n'
engine_plugin = '            engine.plugins.add(ChatGptGuestWebViewPlugin())\n'
if 'engine.plugins.add(ChatGptGuestWebViewPlugin())' not in engine_text:
    if engine_plugin_anchor not in engine_text:
        raise SystemExit('DshFlutterEngine plugin anchor changed; refusing unregistered guest WebView')
    engine_text = engine_text.replace(engine_plugin_anchor, engine_plugin_anchor + engine_plugin, 1)
engine_entry.write_text(engine_text, encoding='utf-8')

# Keep the loopback route alive from app startup, not only after opening Providers.
app_entry = app / 'lib/app.dart'
app_text = app_entry.read_text()
app_import_anchor = "import 'state/app_info.dart';\n"
app_import_line = "import 'providers/chatgpt_anon_runtime.dart';\n"
if "import 'providers/chatgpt_anon_runtime.dart';" not in app_text:
    if app_import_anchor not in app_text:
        raise SystemExit('app.dart import anchor changed; refusing partial integration')
    app_text = app_text.replace(app_import_anchor, app_import_anchor + app_import_line, 1)
startup_anchor = "    super.initState();\n"
startup_line = "    // Restore the Anonymous route whenever the local DSH engine becomes ready.\n    ref.read(chatGptAnonRuntimeProvider);\n"
if 'ref.read(chatGptAnonRuntimeProvider);' not in app_text:
    if startup_anchor not in app_text:
        raise SystemExit('app.dart initState anchor changed; refusing partial integration')
    app_text = app_text.replace(startup_anchor, startup_anchor + startup_line, 1)
app_guest_import_anchor = "import 'providers/chatgpt_anon_runtime.dart';\n"
app_guest_import = "import 'providers/chatgpt_anon_guest_webview.dart';\n"
if 'import \'providers/chatgpt_anon_guest_webview.dart\';' not in app_text:
    if app_guest_import_anchor not in app_text:
        raise SystemExit('app.dart guest WebView import anchor changed; refusing partial host registration')
    app_text = app_text.replace(app_guest_import_anchor, app_guest_import_anchor + app_guest_import, 1)
stack_anchor = '                  const LaunchLayer(),\n'
stack_host = '                  const ChatGptAnonGuestWebViewHost(),\n'
if 'const ChatGptAnonGuestWebViewHost(),' not in app_text:
    if stack_anchor not in app_text:
        raise SystemExit('app.dart root Stack anchor changed; refusing unmounted guest WebView host')
    app_text = app_text.replace(stack_anchor, stack_anchor + stack_host, 1)
app_entry.write_text(app_text)

page = app / 'lib/ui/providers/providers_page.dart'
text = page.read_text()
import_anchor = "import 'provider_form_page.dart';\n"
import_line = "import 'chatgpt_anon_page.dart';\nimport '../../providers/chatgpt_anon_runtime.dart';\n"
if "import 'chatgpt_anon_page.dart';" not in text:
    if import_anchor not in text:
        raise SystemExit('providers_page.dart import anchor changed; refusing partial integration')
    text = text.replace(import_anchor, import_anchor + import_line, 1)
row_anchor = '        _OfficialAccounts(openAi: official, openAiReady: officialReady),\n'
if '_ChatGptAnonCard(),' not in text:
    if row_anchor not in text:
        raise SystemExit('providers_page.dart card anchor changed; refusing partial integration')
    text = text.replace(row_anchor, row_anchor + '        const _ChatGptAnonCard(),\n', 1)
class_anchor = 'class _SubscriptionAccounts extends StatelessWidget {\n'
card_class = '''class _ChatGptAnonCard extends ConsumerStatefulWidget {
  const _ChatGptAnonCard();

  @override
  ConsumerState<_ChatGptAnonCard> createState() => _ChatGptAnonCardState();
}

class _ChatGptAnonCardState extends ConsumerState<_ChatGptAnonCard> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) ref.read(chatGptAnonRuntimeProvider).restoreIfConfigured();
    });
  }

  @override
  Widget build(BuildContext context) {
    final runtime = ref.watch(chatGptAnonRuntimeProvider);
    final tone = runtime.providerEnabled
        ? StatusTone.ok
        : runtime.isStarting
            ? StatusTone.busy
            : StatusTone.idle;
    return Padding(
      padding: const EdgeInsets.only(bottom: 24),
      child: ListPageCard(
        title: 'ChatGPT Anonymous',
        children: [
          ListPageRow(
            leading: const Monogram('ChatGPT'),
            title: 'ChatGPT Anonymous (DSH)',
            subtitle: runtime.statusLabel,
            trailing: ProviderDot(tone),
            chevron: true,
            onTap: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const ChatGptAnonPage()),
            ),
          ),
        ],
      ),
    );
  }
}

'''
if 'class _ChatGptAnonCard extends ConsumerStatefulWidget' not in text:
    if class_anchor not in text:
        raise SystemExit('providers_page.dart class anchor changed; refusing partial integration')
    text = text.replace(class_anchor, card_class + class_anchor, 1)
page.write_text(text)

print('CHATGPT_ANON_APPLIED')
for target in copies.values():
    print(f'COPIED {target.relative_to(root)} bytes={target.stat().st_size}')
print('PATCHED app/lib/ui/providers/providers_page.dart')
