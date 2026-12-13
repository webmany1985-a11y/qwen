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

# Keep the loopback route alive from app startup, not only after opening Providers.
app_entry = app / 'lib/app.dart'
app_text = app_entry.read_text()
app_import_anchor = "import 'state/app_info.dart';\\n"
app_import_line = "import 'providers/chatgpt_anon_runtime.dart';\\n"
if "import 'providers/chatgpt_anon_runtime.dart';" not in app_text:
    if app_import_anchor not in app_text:
        raise SystemExit('app.dart import anchor changed; refusing partial integration')
    app_text = app_text.replace(app_import_anchor, app_import_anchor + app_import_line, 1)
startup_anchor = "    super.initState();\\n"
startup_line = "    // Restore the Anonymous route whenever the local DSH engine becomes ready.\\n    ref.read(chatGptAnonRuntimeProvider);\\n"
if 'ref.read(chatGptAnonRuntimeProvider);' not in app_text:
    if startup_anchor not in app_text:
        raise SystemExit('app.dart initState anchor changed; refusing partial integration')
    app_text = app_text.replace(startup_anchor, startup_anchor + startup_line, 1)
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
