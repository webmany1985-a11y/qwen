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

# Forward DSH's durable session id and auxiliary request purpose only to the local Anonymous loopback route.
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

# Patch the pinned DSH compaction engine after npm installation, before runtime sealing.
# This is route-scoped to ChatGPT Anonymous GPT-6/Auto; unrelated providers keep stock defaults.
test_root = source.parent / 'tests'
runtime_policy = root / 'runtime/lib/chatgpt_anon_compaction_policy.py'
runtime_smoke = root / 'runtime/tests/smoke-chatgpt-anon-compaction.mjs'
for src, target in (
    (test_root / 'patch-chatgpt-anon-compaction.py', runtime_policy),
    (test_root / 'smoke-chatgpt-anon-compaction.mjs', runtime_smoke),
):
    if not src.is_file():
        raise SystemExit(f'missing ChatGPT Anonymous compaction source asset: {src}')
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)

build_runtime = root / 'runtime/build-runtime.sh'

def replace_runtime_once(old: str, new: str, label: str) -> None:
    text = build_runtime.read_text(encoding='utf-8')
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f'{label}: expected exactly one runtime build anchor, found {count}')
    build_runtime.write_text(text.replace(old, new, 1), encoding='utf-8')

replace_runtime_once(
    'RUNTIME_REVISION="${RUNTIME_REVISION:-r15}"  # r14 + per-family DNS under PRoot, input recovery, session deletion and upload resolver fixes, title and boot cache work; DSH as r12',
    'RUNTIME_REVISION="${RUNTIME_REVISION:-r17}"  # r16 + isolate Anonymous compaction requests and reset upstream cursor after DSH history replacement',
    'bump DSH runtime revision for Anonymous compaction policy',
)
replace_runtime_once(
    '''  "${PY[@]}" patch-dsh --prefix "$prefix" --dsh-version "$DSH_VERSION" --target android --patches "$HERE/patches" \\
    --out "$work/dsh-patches.json" --target-report "$work/dsh-patch-target.json" >&2
  local bridge="$work/dsh-go-bridge"''',
    '''  "${PY[@]}" patch-dsh --prefix "$prefix" --dsh-version "$DSH_VERSION" --target android --patches "$HERE/patches" \\
    --out "$work/dsh-patches.json" --target-report "$work/dsh-patch-target.json" >&2
  log "apply ChatGPT Anonymous model-specific compaction budgets"
  python3 -I "$HERE/lib/chatgpt_anon_compaction_policy.py" "$prefix"
  node --check "$prefix/node_modules/@deepseek-ai/dsh-compaction-basic/lib/index.js"
  node "$HERE/tests/smoke-chatgpt-anon-compaction.mjs" "$prefix"
  local bridge="$work/dsh-go-bridge"''',
    'apply Anonymous compaction policy to the pinned runtime build',
)
replace_runtime_once(
    'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$HERE/lib/bridge_dependencies.py"',
    'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$HERE/lib/bridge_dependencies.py"; sha256 "$HERE/lib/chatgpt_anon_compaction_policy.py"; sha256 "$HERE/tests/smoke-chatgpt-anon-compaction.mjs"; sha256 "$bridge/lib/chatgpt-anon-session-header.js"',
    'include Anonymous compaction patch and test in runtime identity',
)

# Remove artifacts left by the previously installed experimental WebView path.
# Anonymous uses the direct HTTP client; these files must not remain in the DSH build.
stale_webview_files = [
    app / 'lib/providers/chatgpt_anon_guest_webview.dart',
    app / 'lib/providers/chatgpt_anon_guest_transport.dart',
    app / 'assets/chatgpt_anon_guest_driver.js',
    app / 'android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/chatgpt/ChatGptGuestWebViewPlugin.kt',
]
for stale_file in stale_webview_files:
    if stale_file.is_file():
        stale_file.unlink()

pubspec = app / 'pubspec.yaml'
pubspec_text = pubspec.read_text(encoding='utf-8')
pubspec_text = pubspec_text.replace('    - assets/chatgpt_anon_guest_driver.js\n', '')
pubspec.write_text(pubspec_text, encoding='utf-8')

engine_entry = app / 'android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/DshFlutterEngine.kt'
if engine_entry.is_file():
    engine_text = engine_entry.read_text(encoding='utf-8')
    engine_text = engine_text.replace('import io.github.ccch1mneyyy.dsh_app.chatgpt.ChatGptGuestWebViewPlugin\n', '')
    engine_text = engine_text.replace('            engine.plugins.add(ChatGptGuestWebViewPlugin())\n', '')
    engine_entry.write_text(engine_text, encoding='utf-8')

app_entry = app / 'lib/app.dart'
app_text = app_entry.read_text(encoding='utf-8')
app_text = app_text.replace("import 'providers/chatgpt_anon_guest_webview.dart';\n", '')
app_text = app_text.replace('                  const ChatGptAnonGuestWebViewHost(),\n', '')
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
app_entry.write_text(app_text, encoding='utf-8')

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
