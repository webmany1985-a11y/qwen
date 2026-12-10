#!/usr/bin/env python3
from pathlib import Path
import shutil

workspace = Path.cwd()
upstream = workspace / "upstream"
source_root = Path(__file__).resolve().parents[1] / "qwen-chat-webview"

if not upstream.is_dir():
    raise SystemExit("Expected the pinned upstream checkout at ./upstream")
if not source_root.is_dir():
    raise SystemExit(f"Qwen WebView source directory is missing: {source_root}")

copy_map = {
    "qwen_chat_web_protocol.dart": "app/lib/providers/qwen_chat_web_protocol.dart",
    "qwen_chat_web_runtime.dart": "app/lib/providers/qwen_chat_web_runtime.dart",
    "qwen_chat_web_view_host.dart": "app/lib/ui/providers/qwen_chat_web_view_host.dart",
    "qwen_chat_web_session_page.dart": "app/lib/ui/providers/qwen_chat_web_session_page.dart",
    "qwen_chat_web_runtime_test.dart": "app/test/providers/qwen_chat_web_runtime_test.dart",
}

for source_name, destination_name in copy_map.items():
    source = source_root / source_name
    destination = upstream / destination_name
    if not source.is_file():
        raise SystemExit(f"Missing Qwen WebView source: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    source_bytes = source.read_bytes()
    if destination.exists() and destination.read_bytes() != source_bytes:
        raise SystemExit(f"Refusing to overwrite an unexpected upstream file: {destination}")
    if not destination.exists():
        shutil.copyfile(source, destination)


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor in {path}, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


app = upstream / "app/lib/app.dart"
replace_once(
    app,
    "import 'ui/launch/launch_overlay.dart';",
    "import 'ui/launch/launch_overlay.dart';\n"
    "import 'ui/providers/qwen_chat_web_view_host.dart';",
    "Qwen WebView host import",
)
replace_once(
    app,
    "                  const LaunchLayer(),",
    "                  const LaunchLayer(),\n"
    "                  if (widget.home == null && Platform.isAndroid)\n"
    "                    const QwenChatWebViewHost(),",
    "Qwen WebView root host",
)

providers = upstream / "app/lib/ui/providers/providers_page.dart"
replace_once(
    providers,
    "import 'subscription_sheet.dart';",
    "import 'subscription_sheet.dart';\n"
    "import '../../providers/qwen_chat_web_runtime.dart';\n"
    "import 'qwen_chat_web_session_page.dart';",
    "Qwen WebView provider imports",
)
replace_once(
    providers,
    "  Widget build(BuildContext context, WidgetRef ref) {\n    final l10n = context.l10n;\n    final conn = ref.watch(readListLiveConnectionProvider);",
    "  Widget build(BuildContext context, WidgetRef ref) {\n"
    "    final l10n = context.l10n;\n"
    "    final qwenRuntime = ref.watch(qwenChatWebRuntimeProvider);\n"
    "    final conn = ref.watch(readListLiveConnectionProvider);",
    "Qwen WebView runtime watch",
)
replace_once(
    providers,
    "        _OfficialAccounts(openAi: official, openAiReady: officialReady),",
    "        _OfficialAccounts(openAi: official, openAiReady: officialReady),\n"
    "        ListPageCard(\n"
    "          title: 'Qwen Chat',\n"
    "          children: [\n"
    "            ListPageRow(\n"
    "              leading: const Monogram('Qwen'),\n"
    "              title: 'Qwen Chat Web',\n"
    "              subtitle: qwenRuntime.providerEnabled\n"
    "                  ? 'Подключено к локальному DSH'\n"
    "                  : 'Вход через встроенный WebView',\n"
    "              trailing: ProviderDot(\n"
    "                qwenRuntime.providerEnabled ? StatusTone.ok : StatusTone.idle,\n"
    "              ),\n"
    "              chevron: true,\n"
    "              onTap: () => _push(context, const QwenChatWebSessionPage()),\n"
    "            ),\n"
    "          ],\n"
    "        ),",
    "Qwen WebView provider row",
)

protocol = source_root / "qwen_chat_web_protocol.dart"
protocol_text = protocol.read_text(encoding="utf-8")
for forbidden in (
    "document.cookie",
    "localStorage",
    "sessionStorage",
    "fetch(",
    "XMLHttpRequest",
    "/api/v2/",
):
    if forbidden in protocol_text:
        raise SystemExit(f"Qwen WebView protocol must not access private session/API material: {forbidden}")

runtime_text = (source_root / "qwen_chat_web_runtime.dart").read_text(encoding="utf-8")
if "InternetAddress.loopbackIPv4" not in runtime_text:
    raise SystemExit("Qwen local bridge must bind only to IPv4 loopback")
if "ProviderApi.openaiCompletions" not in runtime_text:
    raise SystemExit("Qwen bridge must register the OpenAI-compatible provider route")

print("QWEN_CHAT_WEBVIEW_TRANSFORM_OK files=5 host=android-only bridge=loopback")
