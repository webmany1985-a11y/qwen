#!/usr/bin/env python3
"""Add the official Antigravity ACP adapter to the Android PRoot runtime build."""
from pathlib import Path
import ast
import sys

root = Path(sys.argv[1]).resolve()
build = root / "runtime/build-runtime.sh"
recipe = root / "runtime/lib/rtbuild.py"

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one marker in {path}, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r15}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r17}"',
    "bump runtime recipe revision")

replace_once(build,
    r'''  local got; got="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
    "$prefix/node_modules/@deepseek-ai/dsh/package.json")"''',
    r'''  # Install the reviewed DSH Antigravity adapter beside the pinned DSH runtime.
  # Its peer dependencies are satisfied by the host DSH 0.2.2-rc.1 packages.
  log "npm install dsh-antigravity-acp@0.3.7 (cpu=$cpu)"
  PATH="$bin:$PATH" npm install --prefix "$prefix" --cpu="$cpu" --os=linux --libc=glibc \
    --registry="$NPM_REGISTRY" --cache "$CACHE/npm" \
    --userconfig "$WORK/empty-user-npmrc" --globalconfig "$WORK/empty-global-npmrc" \
    --ignore-scripts --no-audit --no-fund --update-notifier=false --loglevel=warn \
    --save-exact "git+https://github.com/dannndouglas/dsh-antigravity-acp.git#bfd18e3"
  local acp_got; acp_got="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
    "$prefix/node_modules/dsh-antigravity-acp/package.json")"
  [[ "$acp_got" == "0.3.7" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.7"

  local got; got="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
    "$prefix/node_modules/@deepseek-ai/dsh/package.json")"''',
    "install pinned Antigravity ACP package")

replace_once(build,
    r'''  [[ "$acp_got" == "0.3.7" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.7"''',
    r'''  [[ "$acp_got" == "0.3.7" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.7"
  # Do not download/start the Google ACP server while DSH is merely loading
  # its model catalogue. Expose a clear Gemini sign-in model immediately;
  # the first actual prompt performs the official download and OAuth handoff.
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/adapter.js" <<'PY'
import pathlib, re, sys
path = pathlib.Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
pattern = r"    async listModels\(provider\) \{\n.*?\n    \}\n    async resolveModel"
replacement = """    async listModels(provider) {
        const entries = new Map(
            [...this.catalog, ...this.config.models.map((id) => ({ id, name: id }))].map((model) => [
                model.id,
                { ...model, description: 'Official ACP backend with DSH tools through MCP' },
            ]),
        );
        entries.set(SERVER_DEFAULT, {
            id: SERVER_DEFAULT,
            name: this.catalog.length ? 'Gemini — Server default' : 'Gemini — войти через Google',
            description: this.catalog.length
                ? 'Uses the official Antigravity server default model'
                : 'Отправь первое сообщение: официальный сервер загрузится, откроется вход Google, затем появятся модели Gemini.',
        });
        return [...entries.values()].map((model) => ({
            ...model,
            provider,
            inputModalities: ['text'],
            reasoning: REASONING_META,
        }));
    }
    async resolveModel"""
source, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit(f"expected one listModels method in {path}, replaced {count}")
path.write_text(source, encoding="utf-8")
print("ANTIGRAVITY_LAZY_DISCOVERY_AND_VISIBLE_LOGIN_OK")
PY''',
    "defer ACP download until first message and expose Gemini sign-in model")

replace_once(build,
    r'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$HERE/lib/bridge_dependencies.py"',
    r'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$prefix/package-lock.json"; sha256 "$HERE/lib/rtbuild.py"; sha256 "$HERE/build-runtime.sh"; sha256 "$HERE/lib/bridge_dependencies.py"',
    "include ACP package and recipe in runtime identity")

replace_once(build,
    r'''"dshPatches":%s,"dshGoBridge":"%s"}' \
    "$runtime_version" "$abi" "$DSH_VERSION" "$NODE_VERSION" "$PNPM_VERSION" "$UBUNTU_VERSION" "$PROOT_VERSION" \
    "$(cat "$work/dsh-patches.json")" "$bridge_version")''',
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.7"}' \
    "$runtime_version" "$abi" "$DSH_VERSION" "$NODE_VERSION" "$PNPM_VERSION" "$UBUNTU_VERSION" "$PROOT_VERSION" \
    "$(cat "$work/dsh-patches.json")" "$bridge_version")''',
    "record ACP provider in runtime metadata")

replace_once(build,
    r'''"dshPatches":%s,"dshGoBridge":"%s","build":{"inputsSha256_12":"%s"''',
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.7","build":{"inputsSha256_12":"%s"''',
    "record ACP provider in runtime manifest")

replace_once(recipe,
    r'''        if with_bridge:
            patch += ("#\n"''',
    r'''        # Load the official Antigravity ACP provider in the same DSH profile.
        # The adapter is installed in /opt/dsh by install_dsh(); DSH remains the
        # source of truth for conversation history and model switching.
        if with_pnpm:
            patch += ("#\n"
                      "# Google Antigravity via its official ACP server; browser login is handed to Android.\n"
                      "- insert:\n"
                      "    - id: llm-antigravity-acp\n"
                      "      name: /opt/dsh/node_modules/dsh-antigravity-acp/dist/index.js\n"
                      "- id: agent-default-model\n"
                      "  config:\n"
                      "    provider: antigravity-acp\n"
                      "    model: server-default\n")
        if with_bridge:
            patch += ("#\n"''',
    "register Antigravity adapter in DSH model catalog")

replace_once(recipe,
    r'''    f("etc/apt/apt.conf.d/99dsh-app-proot",''',
    r'''    # ACP's official Google login opens a browser URL. In PRoot, hand that URL
    # to Android's system activity manager so the real browser can complete OAuth.
    f("usr/local/bin/xdg-open",
      "#!/bin/sh\n"
      "set -eu\n"
      "if [ \"$#\" -lt 1 ]; then exit 2; fi\n"
      "exec /system/bin/am start -a android.intent.action.VIEW -d \"$1\"\n",
      0o755)
    s("usr/local/bin/open", "xdg-open")
    f("etc/apt/apt.conf.d/99dsh-app-proot",''',
    "add Android external-browser handoff")

replace_once(recipe,
    r'''        "LANG=C.UTF-8", "TERM=xterm-256color", "TMPDIR=/tmp",''',
    r'''        "LANG=C.UTF-8", "TERM=xterm-256color", "TMPDIR=/tmp",
        "BROWSER=/usr/local/bin/xdg-open",''',
    "expose Android browser opener to runtime processes")


# Patch the exact pinned ACP package after npm has installed it in the runtime.
# This exposes a real human command, not a model prompt or a decorative label.
replace_once(build,
    r'''  [[ "$acp_got" == "0.3.7" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.7"''',
    r'''  [[ "$acp_got" == "0.3.7" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.7"
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/adapter.js" "$prefix/node_modules/dsh-antigravity-acp/dist/index.js" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js" <<'PY'
import pathlib, sys
adapter = pathlib.Path(sys.argv[1])
index = pathlib.Path(sys.argv[2])
source = adapter.read_text(encoding="utf-8")
marker = "    async resolveModel("
login = """    async login(signal) {
        const release = await this.acquire(signal);
        const client = this.controlClient;
        try {
            if (!client.authentications)
                await client.login(signal);
            const session = await client.newSession(signal, false);
            this.catalog = modelCatalog(session);
            if (this.config.toolPolicy === 'bridge' &&
                this.catalog.length &&
                client.initializeResult?.agentCapabilities?.mcpCapabilities?.http) {
                this.controlClient = new AcpClient(this.config, this.runtime, this.warn);
                await this.tools.acceptReadyClient(client);
            }
        }
        catch (error) {
            await client.reset();
            throw classify(error);
        }
        finally {
            release();
        }
    }
"""
if source.count(marker) != 1:
    raise SystemExit(f"expected one adapter resolveModel marker, found {source.count(marker)}")
source = source.replace(marker, login + marker, 1)
adapter.write_text(source, encoding="utf-8")
source = index.read_text(encoding="utf-8")
old = "export const inject = ['llm', 'subprocess'];"
new = "export const inject = ['llm', 'subprocess', 'commands'];"
if source.count(old) != 1:
    raise SystemExit(f"expected one adapter inject declaration, found {source.count(old)}")
source = source.replace(old, new, 1)
old = "    ctx.llm.registerAdapter([resolved.provider], adapter);"
new = """    ctx.llm.registerAdapter([resolved.provider], adapter);
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-login',
        description: 'Sign in to Google for the official Gemini provider',
        handler: async ({ signal }) => {
            try {
                await adapter.client.login(signal);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in command');"""
if source.count(old) != 1:
    raise SystemExit(f"expected one adapter registration statement, found {source.count(old)}")
source = source.replace(old, new, 1)
index.write_text(source, encoding="utf-8")
client = pathlib.Path(sys.argv[3])
source = client.read_text(encoding="utf-8")
old = "            void child.done.then(() => connection.close(), () => connection.close());"
new = """            void child.done.then((result) => {
                if (!this.disposed && !this.stopping)
                    this.notify(`Official ACP subprocess exited (exitCode=${result.exitCode ?? 'unknown'}, signal=${result.signal ?? 'none'}, cancelled=${!!result.cancelled}).`);
                connection.close();
            }, (error) => {
                if (!this.disposed && !this.stopping)
                    this.notify(`Official ACP subprocess failed (${error instanceof Error ? error.name : 'unknown error'}).`);
                connection.close();
            });"""
if source.count(old) != 1:
    raise SystemExit(f"expected one ACP child completion hook, found {source.count(old)}")
source = source.replace(old, new, 1)
client.write_text(source, encoding="utf-8")
for path, marker in ((adapter, "async login(signal)"), (index, "antigravity-login"), (index, "llm/adapters-updated")):
    if marker not in path.read_text(encoding="utf-8"):
        raise SystemExit(f"missing ACP login marker {marker} in {path}")
print("ANTIGRAVITY_ACP_LOGIN_COMMAND_OK")
PY''',
    "patch official ACP adapter with real Google login command")

# The model picker calls the command directly through DSH's commands/execute
# RPC. A new chat gets a blank DSH session first, giving the command an Agent.
model_sheet = root / "app/lib/ui/chat/model_sheet.dart"
replace_once(model_sheet,
    "import '../../state/models_state.dart';\n",
    "import '../../state/connection_state.dart';\nimport '../../state/models_state.dart';\nimport '../../state/sessions_state.dart';\n",
    "wire model picker to active DSH session")
replace_once(model_sheet,
    "  String? _channel;\n",
    "  String? _channel;\n  bool _googleLoginBusy = false;\n",
    "track Google login action state")
replace_once(model_sheet,
    "  void _pickModel(ModelInfo model) {\n",
    r"""  Future<void> _loginWithGoogle() async {
    if (_googleLoginBusy || !_active) return;
    final client = ref.read(activeConnectionProvider).value?.client;
    if (client == null) return;
    setState(() => _googleLoginBusy = true);
    try {
      final existingSession = ref.read(currentSessionProvider);
      final sessionId = existingSession ?? (await client.createSession()).sessionId;
      if (sessionId.isEmpty) throw StateError('Не удалось создать чат для входа в Google.');
      if (existingSession == null) {
        ref.read(currentSessionProvider.notifier).select(sessionId);
      }
      final result = await client.executeCommand(sessionId, '/antigravity-login');
      if (!mounted) return;
      if (!result.success) {
        throw StateError(result.text ?? 'Вход через Google не завершён.');
      }
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(content: Text(result.text ?? 'Google подключён. Обновляю список Gemini.')),
      );
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.maybeOf(context)?.showSnackBar(
          SnackBar(content: Text('Не удалось войти через Google: $error')),
        );
      }
    } finally {
      if (mounted) setState(() => _googleLoginBusy = false);
    }
  }

  void _pickModel(ModelInfo model) {
""",
    "add Google login action to model picker")
replace_once(model_sheet,
    "        else\n          SheetSectionLabel(shown.name),\n        Padding(\n",
    r"""        else
          SheetSectionLabel(shown.name),
        if (shown.id == 'antigravity-acp' &&
            shown.models.any((model) =>
                model.id == 'server-default' && model.name == 'Gemini — войти через Google'))
          Padding(
            padding: const EdgeInsets.fromLTRB(inset, 12, inset, 0),
            child: FilledButton.icon(
              onPressed: !_active || _googleLoginBusy ? null : _loginWithGoogle,
              icon: _googleLoginBusy
                  ? const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.login),
              label: Text(_googleLoginBusy ? 'Открываем Google…' : 'Войти через Google'),
            ),
          ),
        Padding(
""",
    "show real Google sign-in button for unauthenticated Gemini")

ast.parse(recipe.read_text(encoding="utf-8"))
build_text = build.read_text(encoding="utf-8")
for marker in (
    'RUNTIME_REVISION:-r17',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'ANTIGRAVITY_ACP_LOGIN_COMMAND_OK',
    'async login(signal)',
    'antigravity-login',
):
    if marker not in build_text:
        raise SystemExit(f"missing login integration marker: {marker}")
ui_text = model_sheet.read_text(encoding="utf-8")
for marker in ('/antigravity-login', 'Войти через Google', 'activeConnectionProvider'):
    if marker not in ui_text:
        raise SystemExit(f"missing model-picker login marker: {marker}")


# Add Google / Gemini sign-in to the same official-provider settings card as
# DeepSeek and ChatGPT. The model-picker and settings entry share one command.
providers_page = root / "app/lib/ui/providers/providers_page.dart"
replace_once(providers_page,
    "import '../../state/settings_state.dart';\n",
    "import '../../state/settings_state.dart';\nimport '../../state/sessions_state.dart';\n",
    "wire Google sign-in into official provider settings")
replace_once(providers_page,
    "children: [row, if (openAi case final status?) _SubscriptionRow(status: status, ready: openAiReady)],",
    "children: [row, const _GeminiAccountRow(), if (openAi case final status?) _SubscriptionRow(status: status, ready: openAiReady)],",
    "show Gemini account beside other official sign-ins")
insert_before = "/// 「订阅」: ChatGPT and Claude, signed in through the engine's bridge."
gemini_widget = r'''
/// Google OAuth for the official Gemini ACP provider. This is intentionally
/// available from Settings as well as the chat model picker; both surfaces
/// execute the same host command and therefore share the same auth flow.
class _GeminiAccountRow extends ConsumerStatefulWidget {
  const _GeminiAccountRow();

  @override
  ConsumerState<_GeminiAccountRow> createState() => _GeminiAccountRowState();
}

class _GeminiAccountRowState extends ConsumerState<_GeminiAccountRow> {
  bool _busy = false;

  Future<void> _signIn() async {
    if (_busy) return;
    final client = ref.read(activeConnectionProvider).value?.client;
    if (client == null) return;
    setState(() => _busy = true);
    try {
      final existingSession = ref.read(currentSessionProvider);
      final sessionId = existingSession ?? (await client.createSession()).sessionId;
      if (sessionId.isEmpty) throw StateError('Не удалось создать сессию для входа в Google.');
      if (existingSession == null) {
        ref.read(currentSessionProvider.notifier).select(sessionId);
      }
      final result = await client.executeCommand(sessionId, '/antigravity-login');
      if (!mounted) return;
      if (!result.success) {
        throw StateError(result.text ?? 'Вход через Google не завершён.');
      }
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(content: Text(result.text ?? 'Google подключён. Модели Gemini обновляются.')),
      );
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.maybeOf(context)?.showSnackBar(
          SnackBar(content: Text('Не удалось войти через Google: $error')),
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final connection = ref.watch(activeConnectionProvider).value;
    if (connection == null || !connection.isLocal) return const SizedBox.shrink();
    return ListPageRow(
      leading: const Monogram('Gemini'),
      title: 'Gemini · Google',
      subtitle: 'Официальный вход Google для моделей Gemini',
      trailing: LoginCapsule(
        onPressed: _busy ? null : _signIn,
        semanticLabel: 'Войти через Google для Gemini',
      ),
      onTap: _busy ? null : _signIn,
    );
  }
}

'''
replace_once(providers_page, insert_before, gemini_widget + insert_before,
    "add Gemini Google sign-in row to provider settings")

ast.parse(recipe.read_text(encoding="utf-8"))
build_text = build.read_text(encoding="utf-8")
for marker in (
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r17}"',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'sha256 "$prefix/package-lock.json"',
):
    if marker not in build_text:
        raise SystemExit(f"missing runtime integration marker: {marker}")
recipe_text = recipe.read_text(encoding="utf-8")
for marker in (
    'llm-antigravity-acp',
    '/opt/dsh/node_modules/dsh-antigravity-acp/dist/index.js',
    'usr/local/bin/xdg-open',
    'BROWSER=/usr/local/bin/xdg-open',
):
    if marker not in recipe_text:
        raise SystemExit(f"missing Android integration marker: {marker}")

print("ANTIGRAVITY_ACP_ANDROID_RUNTIME_PATCH_OK")
