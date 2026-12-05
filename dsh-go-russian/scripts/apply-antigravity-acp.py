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
  # The standalone agy_acp_server.par 1.3.x/1.4.x aborts on 39-bit ARM64 VA.
  # Use Google's first-party Go CLI ACP mode instead (agy acp); pin and verify its release.
  local agy_cli_version=1.5.24 agy_cli_asset agy_cli_sha256
  case "$cpu" in
    arm64)
      agy_cli_asset=agy_cli_linux_arm64.tar.gz
      agy_cli_sha256=f52384af98841b81c8ed47748301688a3df011e47da67c5f0592c525a64f2a36
      ;;
    x64)
      agy_cli_asset=agy_cli_linux_x64.tar.gz
      agy_cli_sha256=65bbc9ed7e880eece4a7ff8a81c16fd7f469010384080708a531cf3f1fe1520e
      ;;
    *) die "unsupported Antigravity CLI cpu=$cpu" ;;
  esac
  local agy_cli_archive="$CACHE/agy-cli-${agy_cli_version}-${cpu}.tar.gz"
  local agy_cli_url="https://github.com/google-antigravity/antigravity-cli/releases/download/${agy_cli_version}/${agy_cli_asset}"
  mkdir -p "$CACHE"
  if [[ ! -f "$agy_cli_archive" ]] || [[ "$(sha256sum "$agy_cli_archive" | cut -d' ' -f1)" != "$agy_cli_sha256" ]]; then
    rm -f "$agy_cli_archive" "$agy_cli_archive.tmp"
    log "download official Antigravity CLI $agy_cli_version ($cpu)"
    curl -fL --retry 4 --retry-all-errors --connect-timeout 20 --max-time 900 "$agy_cli_url" -o "$agy_cli_archive.tmp"
    echo "$agy_cli_sha256  $agy_cli_archive.tmp" | sha256sum -c -
    mv "$agy_cli_archive.tmp" "$agy_cli_archive"
  fi
  echo "$agy_cli_sha256  $agy_cli_archive" | sha256sum -c -
  local agy_cli_dir="$prefix/antigravity-cli"
  mkdir -p "$agy_cli_dir"
  tar -xzf "$agy_cli_archive" -C "$agy_cli_dir" --no-same-owner
  local agy_cli_bin
  agy_cli_bin="$(find "$agy_cli_dir" \( -type f -o -type l \) -name antigravity -print -quit)"
  [[ -n "$agy_cli_bin" ]] || die "official Antigravity CLI archive has no antigravity executable"
  chmod 0755 "$agy_cli_bin"
  if [[ "$agy_cli_bin" != "$agy_cli_dir/antigravity" && ! -x "$agy_cli_dir/antigravity" ]]; then
    rm -f "$agy_cli_dir/antigravity"
    local agy_cli_relative="${agy_cli_bin#"$agy_cli_dir"/}"
    ln -s "$agy_cli_relative" "$agy_cli_dir/antigravity"
  fi
  [[ -x "$agy_cli_dir/antigravity" ]] || die "official Antigravity CLI executable is not runnable"
  local agy_cli_file_type
  agy_cli_file_type="$(file -b "$agy_cli_dir/antigravity")"
  case "$cpu:$agy_cli_file_type" in
    arm64:*aarch64*|x64:*x86-64*) ;;
    *) die "official Antigravity CLI has wrong ELF architecture: $agy_cli_file_type" ;;
  esac
  # The official CLI is bundled in /opt/dsh at build time. Keep process startup lazy:
  # DSH loads its model catalogue without starting ACP; the explicit sign-in command
  # starts agy acp and performs native Google OAuth only when the user requests it.
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/adapter.js" <<'PY'
import pathlib, re, sys
path = pathlib.Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
pattern = r"    async listModels\(provider\) \{\n.*?\n    \}\n(?=    async (?:login|resolveModel)\()"
replacement = """    async listModels(provider) {
        // After explicit Google OAuth, create an ACP session and load the real
        // Gemini catalogue. Before login, keep discovery lazy and side-effect free.
        if (!this.catalog.length && this.client.authentications) {
            const session = await this.client.newSession(this.lifetime.signal, false);
            this.catalog = modelCatalog(session);
        }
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
"""
source, count = re.subn(pattern, replacement, source, count=1, flags=re.S)
if count != 1:
    raise SystemExit(f"expected one listModels method in {path}, replaced {count}")
if "async login(signal)" not in source:
    raise SystemExit("ACP adapter login method was lost during lazy model patch")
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
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.7","antigravityCli":"1.5.24"}' \
    "$runtime_version" "$abi" "$DSH_VERSION" "$NODE_VERSION" "$PNPM_VERSION" "$UBUNTU_VERSION" "$PROOT_VERSION" \
    "$(cat "$work/dsh-patches.json")" "$bridge_version")''',
    "record ACP provider in runtime metadata")

replace_once(build,
    r'''"dshPatches":%s,"dshGoBridge":"%s","build":{"inputsSha256_12":"%s"''',
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.7","antigravityCli":"1.5.24","build":{"inputsSha256_12":"%s"''',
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
                      "      config:\n"
                      "        command: /opt/dsh/antigravity-cli/antigravity\n"
                      "        autoInstall: false\n"
                      "        args:\n"
                      "          - acp\n"
                      "- id: agent-default-model\n"
                      "  config:\n"
                      "    provider: antigravity-acp\n"
                      "    model: server-default\n")
        if with_bridge:
            patch += ("#\n"''',
    "register Antigravity adapter in DSH model catalog")

replace_once(recipe,
    r'''        "dshGoBridge": {"version": v["dshGoBridge"], "path": DSH_GO_BRIDGE} if v.get("dshGoBridge") else None,''',
    r'''        "dshGoBridge": {"version": v["dshGoBridge"], "path": DSH_GO_BRIDGE} if v.get("dshGoBridge") else None,
        "antigravityAcp": v.get("antigravityAcp"),
        "antigravityCli": v.get("antigravityCli"),''',
    "record official Antigravity CLI backend in runtime manifest")

replace_once(recipe,
    r'''    f("etc/apt/apt.conf.d/99dsh-app-proot",''',
    r'''    # Google ACP invokes xdg-open directly and ignores BROWSER. It runs inside
    # PRoot, so hand the OAuth URL back to the DSH host app through a private file.
    # Flutter then opens the URL with Android's supported Custom Tab/browser API.
    # Never log or persist the URL outside the short-lived ACP working directory.
    f("usr/local/bin/xdg-open",
      "#!/bin/sh\n"
      "HOME_DIR=\"$HOME\"\n"
      "[ -n \"$HOME_DIR\" ] || HOME_DIR=/root\n"
      "LOG_DIR=\"$HOME_DIR/.gemini/antigravity-cli/log\"\n"
      "mkdir -p \"$LOG_DIR\" 2>/dev/null || true\n"
      "LOG_FILE=\"$LOG_DIR/dsh-android-browser-handoff.log\"\n"
      "log_event() { echo \"[ACP_BROWSER] $1\" >> \"$LOG_FILE\" 2>/dev/null || true; }\n"
      "if [ \"$#\" -lt 1 ]; then log_event event=invalid_arguments; exit 2; fi\n"
      "case \"$1\" in https://accounts.google.com/*) ;; *) log_event event=blocked_host; exit 3 ;; esac\n"
      "if [ -z \"$DSH_ACP_BROWSER_URL_FILE\" ]; then log_event event=missing_target; exit 127; fi\n"
      "umask 077\n"
      "if printf '%s' \"$1\" > \"$DSH_ACP_BROWSER_URL_FILE\"; then\n"
      "  log_event event=url_queued\n"
      "  exit 0\n"
      "else\n"
      "  log_event event=write_failed\n"
      "  exit 1\n"
      "fi\n",
      0o755)
    f("etc/apt/apt.conf.d/99dsh-app-proot",''',
    "hand Google OAuth URL from ACP to Flutter without guest Binder access")

replace_once(recipe,
    r'''        "LANG=C.UTF-8", "TERM=xterm-256color", "TMPDIR=/tmp",''',
    r'''        "LANG=C.UTF-8", "TERM=xterm-256color", "TMPDIR=/tmp",
        "BROWSER=/usr/local/bin/xdg-open",''',
    "expose Android browser opener to runtime processes")

# The Android runtime upgrader deliberately moves only app-owned paths. Keep
# its Kotlin allowlist and the generated manifest descriptor in exact sync;
# otherwise the APK contains the opener but an upgrade silently leaves it out.
engine_upgrade = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/EngineUpgrade.kt"
engine_upgrade_test = root / "app/android/app/src/test/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/EngineUpgradeTest.kt"

replace_once(recipe,
    r'''] + ["usr/local/bin/" + name for name in ("dsh", "node", "npm", "npx", "corepack", *PNPM_BINS)]''',
    r'''] + ["usr/local/bin/" + name for name in ("dsh", "node", "npm", "npx", "corepack", *PNPM_BINS, "xdg-open")]''',
    "include ACP browser shims in generated engine paths")

engine_source = engine_upgrade.read_text(encoding="utf-8")
engine_marker = r'''    "usr/local/bin/corepack", "usr/local/bin/pnpm", "usr/local/bin/pnpx", "usr/local/bin/pn", "usr/local/bin/pnx",
)'''
if engine_marker in engine_source:
    replace_once(engine_upgrade,
        engine_marker,
        r'''    "usr/local/bin/corepack", "usr/local/bin/pnpm", "usr/local/bin/pnpx", "usr/local/bin/pn", "usr/local/bin/pnx",
    "usr/local/bin/xdg-open",
)''',
        "include ACP browser shims in Android engine paths")
elif '"usr/local/bin/xdg-open"' in engine_source:
    print("Android engine paths already include xdg-open (patch 0111)")
else:
    raise SystemExit("Android engine path marker changed unexpectedly")

replace_once(engine_upgrade_test,
    r'''    @Test fun everyDirectorySyncFailureCanBeRetriedWithoutLosingEitherSystemOrPayload() {''',
    r'''    @Test fun browserHandoffShimIsIncludedInEngineUpgrade() {
        installed()
        val rootfsShim = File(base, "rootfs/usr/local/bin/xdg-open")
        val stagingShim = File(base, "staging/usr/local/bin/xdg-open")
        rootfsShim.writeText("old browser shim")
        stagingShim.writeText("new browser shim")

        EngineUpgrade(base, sync = {}).activate("new", spec)

        assertEquals("new browser shim", rootfsShim.readText())
        assertEquals("new", File(base, "rootfs.version").readText())
        assertUsers()
    }

    @Test fun everyDirectorySyncFailureCanBeRetriedWithoutLosingEitherSystemOrPayload() {''',
    "test browser handoff shim survives Android engine upgrades")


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
login = """    async beginLogin(signal) {
        const release = await this.acquire(signal);
        const client = this.controlClient;
        try {
            if (client.authentications > 0) return undefined;
            try {
                const session = await client.newSession(signal, false);
                this.catalog = modelCatalog(session);
                return undefined;
            }
            catch (error) {
                if (error?.code !== 'ACP_AUTH_REQUIRED') throw error;
            }
            return await client.beginLogin(signal);
        }
        catch (error) {
            await client.reset();
            throw classify(error);
        }
        finally {
            release();
        }
    }
    async finishLogin(signal) {
        const release = await this.acquire(signal);
        const client = this.controlClient;
        try {
            await client.finishLogin(signal);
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
    async cancelLogin() {
        const release = await this.acquire(this.lifetime.signal);
        try {
            await this.controlClient.cancelLogin();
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
        description: 'Start Google sign-in for the official Gemini provider',
        handler: async ({ signal }) => {
            try {
                const url = await adapter.beginLogin(signal);
                if (!url) {
                    await adapter.listModels(resolved.provider);
                    ctx.emit('llm/adapters-updated');
                    return { kind: 'success', text: 'Google sign-in is already complete.' };
                }
                return { kind: 'success', text: 'DSH_BROWSER_URL:' + url };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in URL command');
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-login-finish',
        description: 'Finish Google sign-in after the browser callback',
        handler: async ({ signal }) => {
            try {
                await adapter.finishLogin(signal);
                await adapter.listModels(resolved.provider);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in completion command');
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-login-cancel',
        description: 'Cancel a pending Google sign-in',
        handler: async () => {
            try {
                await adapter.cancelLogin();
                return { kind: 'success', text: 'Google sign-in cancelled.' };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in cancellation command');"""
if source.count(old) != 1:
    raise SystemExit(f"expected one adapter registration statement, found {source.count(old)}")
source = source.replace(old, new, 1)
index.write_text(source, encoding="utf-8")
client = pathlib.Path(sys.argv[3])
source = client.read_text(encoding="utf-8")
old = "            void child.done.then(() => connection.close(), () => connection.close());"
new = """            void child.done.then((result) => {
                this.lastExit = {
                    exitCode: Number.isInteger(result?.exitCode) ? result.exitCode : null,
                    signal: typeof result?.signal === 'string' ? result.signal : null,
                    cancelled: !!result?.cancelled,
                };
                if (!this.disposed && (!this.stopping || this.lastFailure))
                    this.notify('[ACP_DIAG] process_exit exitCode=' + (this.lastExit.exitCode ?? 'unknown') +
                        ' signal=' + (this.lastExit.signal ?? 'none') + ' cancelled=' + this.lastExit.cancelled);
                connection.close();
            }, (error) => {
                const reason = diagnosticCode(error);
                this.lastExit = { error: reason };
                if (!this.disposed && (!this.stopping || this.lastFailure))
                    this.notify('[ACP_DIAG] process_failure reason=' + reason);
                connection.close();
            });"""
if source.count(old) != 1:
    raise SystemExit(f"expected one ACP child completion hook, found {source.count(old)}")
source = source.replace(old, new, 1)
env_old = "                env: { PYTHONUNBUFFERED: '1' },"
env_new = """                env: {
                    ...Object.fromEntries([
                        'HOME', 'PATH', 'TMPDIR', 'BROWSER', 'LANG', 'LC_ALL',
                        'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'XDG_DATA_HOME',
                        'SSL_CERT_FILE', 'SSL_CERT_DIR', 'NODE_EXTRA_CA_CERTS', 'TZ',
                    ].filter((key) => typeof process.env[key] === 'string')
                      .map((key) => [key, process.env[key]])),
                    // ACP hands the Google URL to the private temp file; Flutter opens it.
                    DISPLAY: process.env.DISPLAY || ':0',
                    DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile,
                    AGY_CLI_DISABLE_AUTO_UPDATE: '1',
                    PYTHONUNBUFFERED: '1',
                },"""
if source.count(env_old) != 1:
    raise SystemExit(f"expected one ACP subprocess environment block, found {source.count(env_old)}")
source = source.replace(env_old, env_new, 1)
client.write_text(source, encoding="utf-8")
for path, marker in ((adapter, "async beginLogin(signal)"), (index, "antigravity-login-finish"), (index, "llm/adapters-updated")):
    if marker not in path.read_text(encoding="utf-8"):
        raise SystemExit(f"missing ACP login marker {marker} in {path}")
print("ANTIGRAVITY_ACP_LOGIN_COMMAND_OK")
PY''',
    "patch official ACP adapter with real Google login command")

 
# Instrument the complete official-server install, subprocess and OAuth path.
# This code is injected into runtime/build-runtime.sh and runs after npm install.
replace_once(build,
    'print("ANTIGRAVITY_ACP_LOGIN_COMMAND_OK")\nPY\n',
    r'''print("ANTIGRAVITY_ACP_LOGIN_COMMAND_OK")
PY
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/installer.js" "$prefix/node_modules/dsh-antigravity-acp/dist/config.js" "$prefix/node_modules/dsh-antigravity-acp/dist/index.js" <<'PY'
import pathlib, sys

client_path, installer_path, config_path, index_path = map(pathlib.Path, sys.argv[1:])

def once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one marker in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

once(client_path,
    "import { mkdtemp, rm } from 'node:fs/promises';\n",
    "import { mkdtemp, readFile, rm, unlink } from 'node:fs/promises';\n",
    "add private OAuth URL file reader")
once(client_path,
    "      this.cwd = cwd;\n",
    "      this.cwd = cwd;\n      this.browserUrlFile = join(this.cwd, 'browser-url.txt');\n      await unlink(this.browserUrlFile).catch(() => {});\n",
    "create private Google browser URL handoff file")
once(client_path,
    "  async reset() {\n    if (this.stopping) return this.stopping;\n",
    "  async reset() {\n    if (this.stopping) return this.stopping;\n    this.loginController?.abort();\n    this.loginController = undefined;\n    this.pendingAuthentication = undefined;\n    if (this.browserUrlFile) await unlink(this.browserUrlFile).catch(() => {});\n",
    "abort and clean pending ACP login")

# A diagnostic code is an enum-like code only. Never log exception messages,
# causes, paths, stderr, OAuth URLs, headers, or environment contents.
once(client_path,
    "import { modelOption, selectValues } from '../models.js';\n",
    """import { modelOption, selectValues } from '../models.js';

function diagnosticCode(error) {
    for (const value of [error?.code, error?.cause?.code]) {
        if (typeof value === 'string' && /^[A-Z0-9_]{1,48}$/.test(value))
            return value;
    }
    const name = error?.name;
    return typeof name === 'string' && /^[A-Za-z][A-Za-z0-9]{0,39}$/.test(name)
        ? name.toUpperCase()
        : 'UNKNOWN';
}
""",
    "add safe ACP error classifier")
once(client_path,
    "    processStarts = 0;\n",
    """    processStarts = 0;
    browserUrlFile;
    pendingAuthentication;
    loginController;
    lastStage = 'idle';
    lastFailure;
    lastExit;
    lastBrowserHandoff;
    lastOauthUrlEmitted = false;
    browserFallbackTimer;
""",
    "add ACP diagnostic state")
once(client_path,
    "            child.stderr?.resume();",
    """            if (child.stderr) {
                let stderrBuffer = '';
                const scheduleBrowserFallback = (url) => {
                    if (this.browserFallbackTimer)
                        clearTimeout(this.browserFallbackTimer);
                    this.browserFallbackTimer = setTimeout(() => {
                        this.browserFallbackTimer = undefined;
                        if (this.lastBrowserHandoff || this.disposed || !this.connected)
                            return;
                        this.notify('[ACP_DIAG] browser_fallback_start');
                        try {
                            const opener = this.runtime.spawn({
                                argv: ['/usr/local/bin/xdg-open', url],
                                cwd: this.cwd ?? '/tmp',
                                stdio: { stdin: 'pipe', stdout: 'pipe', stderr: 'pipe' },
                                graceMs: this.config.disposeGraceMs,
                                env: {
                                    ...Object.fromEntries([
                                        'HOME', 'PATH', 'TMPDIR', 'BROWSER', 'LANG', 'LC_ALL',
                                        'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'XDG_DATA_HOME',
                                        'LD_LIBRARY_PATH', 'SSL_CERT_FILE', 'SSL_CERT_DIR',
                                        'NODE_EXTRA_CA_CERTS', 'TZ',
                                    ].filter((key) => typeof process.env[key] === 'string')
                                      .map((key) => [key, process.env[key]])),
                                    // The opener runs inside the Android-backed PRoot namespace.
                                    // Preserve the Android shell environment needed by /system/bin/am.
                                    DISPLAY: process.env.DISPLAY || ':0',
                                    ANDROID_ROOT: process.env.ANDROID_ROOT || '/system',
                                    ANDROID_DATA: process.env.ANDROID_DATA || '/data',
                                    ANDROID_STORAGE: process.env.ANDROID_STORAGE || '/storage',
                                },
                            });
                            opener.stdin?.end();
                            opener.stdout?.resume();
                            let openerBuffer = '';
                            opener.stderr?.setEncoding('utf8');
                            opener.stderr?.on('data', (chunk) => {
                                openerBuffer += chunk;
                                let openerNewline;
                                while ((openerNewline = openerBuffer.indexOf('\\n')) >= 0) {
                                    const openerLine = openerBuffer.slice(0, openerNewline).trim();
                                    openerBuffer = openerBuffer.slice(openerNewline + 1);
                                    if (openerLine.startsWith('[ACP_BROWSER]')) {
                                        this.lastBrowserHandoff = openerLine.slice(14, 142);
                                        this.notify('[ACP_DIAG] browser_' + this.lastBrowserHandoff);
                                    }
                                }
                            });
                            opener.stderr?.resume();
                            void opener.done.then((result) => {
                                if (!this.lastBrowserHandoff)
                                    this.notify('[ACP_DIAG] browser_fallback_exit exitCode=' + (Number.isInteger(result?.exitCode) ? result.exitCode : 'unknown'));
                            }, (error) => this.notify('[ACP_DIAG] browser_fallback_failed reason=' + diagnosticCode(error)));
                        } catch (error) {
                            this.notify('[ACP_DIAG] browser_fallback_failed reason=' + diagnosticCode(error));
                        }
                    }, 1500);
                };
                child.stderr.setEncoding('utf8');
                child.stderr.on('data', (chunk) => {
                    stderrBuffer += chunk;
                    let newline;
                    while ((newline = stderrBuffer.indexOf('\\n')) >= 0) {
                        const line = stderrBuffer.slice(0, newline).trim();
                        stderrBuffer = stderrBuffer.slice(newline + 1);
                        if (line.startsWith('[ACP_BROWSER]')) {
                            this.lastBrowserHandoff = line.slice(14, 142);
                            if (this.browserFallbackTimer) {
                                clearTimeout(this.browserFallbackTimer);
                                this.browserFallbackTimer = undefined;
                            }
                            this.notify('[ACP_DIAG] browser_' + this.lastBrowserHandoff);
                        } else if (this.lastStage === 'oauth_authenticate') {
                            if (/no browser is available/i.test(line))
                                this.notify('[ACP_DIAG] server_browser_unavailable');
                            const match = line.match(/https:\/\/accounts\.google\.com\/o\/oauth2\/[^\s"'<>]+/);
                            if (match) {
                                const rawUrl = match[0].replace(/[),.;]+$/, '');
                                try {
                                    const parsedUrl = new URL(rawUrl);
                                    if (parsedUrl.hostname === 'accounts.google.com' && parsedUrl.pathname.startsWith('/o/oauth2/')) {
                                        this.lastOauthUrlEmitted = true;
                                        this.notify('[ACP_DIAG] oauth_url_emitted host=accounts.google.com');
                                        scheduleBrowserFallback(parsedUrl.href);
                                    }
                                } catch {
                                    this.notify('[ACP_DIAG] oauth_url_parse_failed');
                                }
                            }
                        }
                    }
                    if (stderrBuffer.length > 4096)
                        stderrBuffer = stderrBuffer.slice(-4096);
                });
                child.stderr.resume();
            }""",
    "open official Google OAuth URL from stderr when server does not invoke browser")
once(client_path,
    """        try {
            const command = await resolveCommand(this.config, this.runtime, signal, this.notify);
            const cwd = this.cwd ?? (await mkdtemp(join(tmpdir(), 'dsh-antigravity-acp-')));""",
    """        let stage = 'resolve_command';
        this.lastStage = stage;
        this.notify('[ACP_DIAG] stage=' + stage + ' platform=' + process.platform + ' arch=' + process.arch);
        try {
            const command = await resolveCommand(this.config, this.runtime, signal, (message) => this.notify(message));
            stage = 'create_temp_dir';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const cwd = this.cwd ?? (await mkdtemp(join(tmpdir(), 'dsh-antigravity-acp-')));""",
    "instrument executable resolution and temp directory")
once(client_path,
    """            this.cwd = cwd;
            this.child = this.runtime.spawn({""",
    """            this.cwd = cwd;
            stage = 'spawn';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage + ' executable=' + String(command).split('/').pop());
            this.child = this.runtime.spawn({""",
    "instrument official process spawn")
once(client_path,
    """            const child = this.child;
            if (!child.stdin || !child.stdout)""",
    """            const child = this.child;
            stage = 'stdio_check';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage + ' stdin=' + !!child.stdin + ' stdout=' + !!child.stdout + ' stderr=' + !!child.stderr);
            if (!child.stdin || !child.stdout)""",
    "instrument subprocess stdio")
once(client_path,
    "            const connection = connectTransport(child.stdout, child.stdin, (event) => this.onUpdate?.(event), (request) => this.onPermission?.(request));",
    """            stage = 'connect_transport';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const connection = connectTransport(child.stdout, child.stdin, (event) => this.onUpdate?.(event), (request) => this.onPermission?.(request));""",
    "instrument ACP transport connection")
once(client_path,
    "            const init = await this.bounded(connection.agent.request(methods.agent.initialize, {",
    """            stage = 'initialize_request';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const init = await this.bounded(connection.agent.request(methods.agent.initialize, {""",
    "instrument ACP initialize request")
# The prior login patch added an exit callback. Preserve its exit facts even
# when failure cleanup has started, but do not report expected clean shutdowns.
client = client_path.read_text(encoding="utf-8")
exit_guard = "if (!this.disposed && (!this.stopping || this.lastFailure))"
if client.count(exit_guard) != 2:
    raise SystemExit(f"expected two instrumented ACP child exit guards, found {client.count(exit_guard)}")

once(client_path,
    """            this.initializeResult = init;
        }
        catch (error) {
            await this.reset();
            throw signal?.aborted ? aborted() : classify(error);
        }""",
    """            this.initializeResult = init;
            stage = 'ready';
            this.lastStage = stage;
            this.lastFailure = undefined;
            const authAvailable = !!init.authMethods?.some((method) => method.id === this.config.auth);
            this.notify('[ACP_DIAG] stage=ready protocol=' + init.protocolVersion + ' authMethodAvailable=' + authAvailable + ' mcpHttp=' + !!init.agentCapabilities?.mcpCapabilities?.http);
        }
        catch (error) {
            const reason = diagnosticCode(error);
            this.lastStage = stage;
            this.lastFailure = stage + ':' + reason;
            this.notify('[ACP_DIAG] failure stage=' + stage + ' reason=' + reason);
            try {
                await this.reset();
            }
            catch (cleanupError) {
                this.notify('[ACP_DIAG] cleanup_failure reason=' + diagnosticCode(cleanupError));
            }
            throw signal?.aborted ? aborted() : classify(error);
        }""",
    "preserve original ACP startup failure")
once(client_path,
    """    async login(signal) {
        await this.start(signal);
        const method = this.initializeResult?.authMethods?.find((m) => m.id === this.config.auth);
        if (!method || ('type' in method && method.type === 'terminal'))
            throw acpError('This server does not advertise protocol-driven oauth-personal authentication.', 'ACP_AUTH_UNSUPPORTED');
        this.notify('Authorize your Google account in the browser opened by the official Antigravity server. DSH will continue automatically.');
        await this.bounded(this.connection.agent.request(methods.agent.authenticate, { methodId: method.id }), this.config.authTimeoutMs, signal);
        this.authentications++;
    }""",
    """    async beginLogin(signal) {
        await this.start(signal);
        if (this.pendingAuthentication)
            throw acpError('A Google sign-in is already pending.', 'ACP_AUTH_IN_PROGRESS');
        const method = this.initializeResult?.authMethods?.find((m) => m.id === this.config.auth);
        if (!method || ('type' in method && method.type === 'terminal'))
            throw acpError('This server does not advertise protocol-driven Google OAuth.', 'ACP_AUTH_UNSUPPORTED');
        this.loginController = new AbortController();
        const authentication = this.bounded(
            this.connection.agent.request(methods.agent.authenticate, { methodId: method.id }),
            this.config.authTimeoutMs,
            this.loginController.signal,
        ).then(() => { this.authentications++; });
        this.pendingAuthentication = authentication;
        authentication.catch(() => {});
        this.lastStage = 'oauth_authenticate';
        this.notify('[ACP_DIAG] stage=oauth_authenticate method=oauth-personal');
        try {
            return await this.waitForBrowserUrl(signal);
        }
        catch (error) {
            await this.cancelLogin();
            throw classify(error);
        }
    }
    async waitForBrowserUrl(signal) {
        if (!this.browserUrlFile)
            throw acpError('The private Google browser handoff file is unavailable.', 'ACP_BROWSER_URL_MISSING');
        const deadline = Date.now() + 30000;
        while (Date.now() < deadline) {
            if (signal?.aborted) throw aborted();
            try {
                const raw = (await readFile(this.browserUrlFile, 'utf8')).trim();
                await unlink(this.browserUrlFile).catch(() => {});
                if (!raw || raw.length > 8192)
                    throw acpError('The Google authorization URL is invalid.', 'ACP_BROWSER_URL_INVALID');
                const url = new URL(raw);
                if (url.protocol !== 'https:' || url.hostname !== 'accounts.google.com' || url.username || url.password)
                    throw acpError('The Google authorization URL host is not allowed.', 'ACP_BROWSER_URL_INVALID');
                return url.toString();
            }
            catch (error) {
                if (error?.code !== 'ENOENT') throw error;
            }
            await new Promise((resolve) => setTimeout(resolve, 100));
        }
        throw acpError('The official ACP server did not hand off a Google authorization URL.', 'ACP_BROWSER_URL_MISSING');
    }
    async finishLogin(signal) {
        if (!this.pendingAuthentication)
            throw acpError('There is no pending Google sign-in.', 'ACP_AUTH_NOT_STARTED');
        await this.bounded(this.pendingAuthentication, this.config.authTimeoutMs, signal);
        this.pendingAuthentication = undefined;
        this.loginController = undefined;
        this.lastStage = 'authenticated';
        this.lastFailure = undefined;
        this.notify('[ACP_DIAG] stage=authenticated');
    }
    async cancelLogin() {
        this.loginController?.abort();
        await this.reset();
    }
    async login(signal) {
        throw acpError('Start Google sign-in from DSH Settings or the model picker.', 'ACP_AUTH_REQUIRED');
    }""",
    "instrument Google OAuth protocol")
once(client_path,
    "                return url.toString();\n",
    "                this.lastOauthUrlEmitted = true;\n                this.lastStage = 'browser_url_received';\n                this.notify('[ACP_DIAG] stage=browser_url_received');\n                return url.toString();\n",
    "record safe Google URL handoff state")

once(client_path,
    """    async dispose() {
        this.disposed = true;""",
    """    diagnostics() {
        return {
            stage: this.lastStage,
            failure: this.lastFailure ?? null,
            processExit: this.lastExit ?? null,
            browserHandoff: this.lastBrowserHandoff ?? null,
            oauthUrlEmitted: this.lastOauthUrlEmitted,
            connected: this.connected,
            processStarts: this.processStarts,
            authentications: this.authentications,
            platform: process.platform,
            arch: process.arch,
        };
    }
    async dispose() {
        if (this.browserFallbackTimer)
            clearTimeout(this.browserFallbackTimer);
        this.disposed = true;""",
    "expose safe ACP diagnostic snapshot")

# The official archive is large. Give slow Android links a realistic deadline,
# retry transient transport errors, and preserve the failed stage/code.
once(config_path,
    "installTimeoutMs: z.natural().default(180000),",
    "installTimeoutMs: z.natural().default(3600000),",
    "extend official server install deadline")

once(config_path,
    "requestTimeoutMs: z.natural().default(30000),",
    "requestTimeoutMs: z.natural().default(120000),",
    "allow slow Android ACP cold starts")
once(installer_path,
    "import { chmod, lstat, mkdir, mkdtemp, readFile, rename, rm, unlink, writeFile, } from 'node:fs/promises';",
    "import { chmod, lstat, mkdir, mkdtemp, readFile, rename, rm, statfs, unlink, writeFile, } from 'node:fs/promises';",
    "import disk-space inspection")
once(installer_path,
    "function safeName(name) {",
    """function safeFailureCode(error) {
    for (const value of [error?.code, error?.cause?.code]) {
        if (typeof value === 'string' && /^[A-Z0-9_]{1,48}$/.test(value))
            return value;
    }
    const name = error?.name;
    return typeof name === 'string' && /^[A-Za-z][A-Za-z0-9]{0,39}$/.test(name)
        ? name.toUpperCase()
        : 'UNKNOWN';
}
function safeName(name) {""",
    "add installer error classifier")

once(installer_path,
    "throw Error('unsafe archive entry');",
    "throw acpError('Official ACP archive contains an unsafe entry.', 'ACP_ARCHIVE_UNSAFE');",
    "classify unsafe ACP archive entries")
once(installer_path,
    "throw Error('archive too large');",
    "throw acpError('Official ACP archive expands beyond the supported size limit.', 'ACP_ARCHIVE_TOO_LARGE');",
    "classify oversized ACP archive")

old_installer = """    let stage;
    try {
        signal.throwIfAborted();
        await mkdir(root, { recursive: true, mode: 0o700 });
        stage = await mkdtemp(join(root, '.install-'));
        const archive = join(stage, 'download.zip'), payload = join(stage, 'payload');
        options.notify?.('Preparing official Antigravity server automatically. The first download may take a few minutes.');
        const response = await (options.fetch ?? globalThis.fetch)(artifact.url, {
            signal,
            redirect: 'error',
        });
        if (!response.ok ||
            !response.body ||
            Number(response.headers.get('content-length') ?? 0) > 512 * 1024 * 1024)
            throw Error('download failed');
        let received = 0;
        const limit = new Transform({
            transform(chunk, _encoding, callback) {
                received += chunk.length;
                callback(received > 512 * 1024 * 1024 ? Error('download too large') : null, chunk);
            },
        });
        await pipeline(Readable.fromWeb(response.body), limit, createWriteStream(archive, { flags: 'wx', mode: 0o600 }), { signal });
        await mkdir(payload, { mode: 0o700 });
        const files = await unpack(archive, payload, signal);
        if (!files.some((file) => file.name === artifact.command && file.size > 0))
            throw Error('missing server');
        // The complete archive (including sibling helpers) is retained unmodified.
        await chmod(join(payload, artifact.command), 0o700);
        await writeFile(join(payload, '.dsh-ready.json'), JSON.stringify({ version: SERVER_VERSION, files }), { flag: 'wx', mode: 0o600 });
        signal.throwIfAborted();
        // Short cross-process publication lock: no installer can quarantine another
        // installer's freshly completed cache. Interrupted lock owners are detected.
        const unlock = await publicationLock(__DIR__, signal);
        try {
            if (!(await ready(directory, artifact.command))) {
                try {
                    await rename(directory, join(stage, 'obsolete'));
                }
                catch (error) {
                    if (error.code !== 'ENOENT')
                        throw error;
                }
                await rename(payload, directory);
            }
        }
        finally {
            await unlock();
        }
        if (!(await ready(directory, artifact.command)))
            throw Error('invalid cache');
        options.notify?.('Official Antigravity server is ready.');
        return join(directory, artifact.command);
    }
    catch {
        if (options.signal?.aborted)
            throw aborted();
        throw acpError('Automatic official Antigravity download failed. Check internet access and free disk space, then retry in DSH.', 'ACP_INSTALL_FAILED');
    }"""
old_installer = old_installer.replace("__DIR__", chr(96) + chr(36) + "{directory}.lock" + chr(96))
new_installer = """    let stage;
    let installStage = 'cache_root';
    let responseStatus = 0;
    let downloadedBytes = 0;
    let fileCount = 0;
    let expandedBytes = 0;
    const startedAt = Date.now();
    try {
        signal.throwIfAborted();
        await mkdir(root, { recursive: true, mode: 0o700 });
        installStage = 'disk_check';
        try {
            const space = await statfs(root);
            const freeBytes = Number(space.bavail) * Number(space.bsize);
            options.notify?.('[ACP_DIAG] disk_check freeBytes=' + freeBytes);
            if (Number.isFinite(freeBytes) && freeBytes < 1536 * 1024 * 1024)
                throw acpError('Not enough free storage for the official ACP server archive and extraction.', 'ACP_DISK_SPACE_LOW');
        }
        catch (error) {
            if (error?.code === 'ACP_DISK_SPACE_LOW')
                throw error;
            options.notify?.('[ACP_DIAG] disk_check_unavailable reason=' + safeFailureCode(error));
        }
        installStage = 'stage_create';
        stage = await mkdtemp(join(root, '.install-'));
        const archive = join(stage, 'download.zip'), payload = join(stage, 'payload');
        options.notify?.('[ACP_DIAG] install_start platform=' + process.platform + ' arch=' + process.arch + ' timeoutMs=' + (options.timeoutMs ?? 900000));
        options.notify?.('Preparing official Antigravity server automatically. The first download may take a few minutes.');
        installStage = 'download';
        let response;
        let received = 0;
        let lastDownloadError;
        let downloadAttempts = 0;
        for (let attempt = 1; attempt <= 3; attempt++) {
            downloadAttempts = attempt;
            await rm(archive, { force: true });
            responseStatus = 0;
            try {
                response = await (options.fetch ?? globalThis.fetch)(artifact.url, {
                    signal,
                    redirect: 'error',
                });
                responseStatus = response.status;
                if (!response.ok || !response.body ||
                    Number(response.headers.get('content-length') ?? 0) > 512 * 1024 * 1024) {
                    await response.body?.cancel().catch(() => {});
                    throw acpError('Official ACP download returned HTTP ' + response.status + ' or an invalid body.', 'ACP_DOWNLOAD_HTTP_' + response.status);
                }
                received = 0;
                const limit = new Transform({
                    transform(chunk, _encoding, callback) {
                        received += chunk.length;
                        callback(received > 512 * 1024 * 1024 ? acpError('Official ACP download exceeds the size limit.', 'ACP_DOWNLOAD_TOO_LARGE') : null, chunk);
                    },
                });
                await pipeline(Readable.fromWeb(response.body), limit, createWriteStream(archive, { flags: 'wx', mode: 0o600 }), { signal });
                downloadedBytes = received;
                if (downloadedBytes === 0)
                    throw acpError('Official ACP download returned an empty archive.', 'ACP_DOWNLOAD_EMPTY');
                break;
            }
            catch (error) {
                lastDownloadError = error;
                await rm(archive, { force: true }).catch(() => {});
                const reason = safeFailureCode(error);
                const retryable = ['ECONNRESET', 'ETIMEDOUT', 'EAI_AGAIN', 'ENOTFOUND', 'ECONNREFUSED', 'EHOSTUNREACH', 'ENETUNREACH', 'ECONNABORTED', 'EPIPE', 'ERR_STREAM_PREMATURE_CLOSE',
                    'UND_ERR_CONNECT_TIMEOUT', 'UND_ERR_HEADERS_TIMEOUT', 'UND_ERR_BODY_TIMEOUT', 'UND_ERR_SOCKET', 'TYPEERROR', 'FETCHERROR', 'ABORTERROR'].includes(reason) ||
                    responseStatus === 429 || responseStatus >= 500;
                if (signal.aborted || !retryable || attempt === 3)
                    throw error;
                options.notify?.('[ACP_DIAG] download_retry attempt=' + attempt + ' reason=' + reason);
                await delay(2000 * attempt, undefined, { signal });
            }
        }
        if (!downloadedBytes)
            throw lastDownloadError ?? Error('download produced no bytes');
        options.notify?.('[ACP_DIAG] download_complete http=' + responseStatus + ' bytes=' + downloadedBytes + ' attempts=' + downloadAttempts);
        installStage = 'unpack';
        await mkdir(payload, { mode: 0o700 });
        const files = await unpack(archive, payload, signal);
        fileCount = files.length;
        expandedBytes = files.reduce((total, file) => total + file.size, 0);
        options.notify?.('[ACP_DIAG] unpack_complete files=' + fileCount + ' expandedBytes=' + expandedBytes);
        installStage = 'validate_archive';
        if (!files.some((file) => file.name === artifact.command && file.size > 0))
            throw acpError('The official ACP archive does not contain its server executable.', 'ACP_SERVER_BINARY_MISSING');
        installStage = 'chmod_binary';
        await chmod(join(payload, artifact.command), 0o700);
        installStage = 'write_receipt';
        await writeFile(join(payload, '.dsh-ready.json'), JSON.stringify({ version: SERVER_VERSION, files }), { flag: 'wx', mode: 0o600 });
        signal.throwIfAborted();
        installStage = 'publish_lock';
        const unlock = await publicationLock(__DIR__, signal);
        try {
            installStage = 'publish_cache';
            if (!(await ready(directory, artifact.command))) {
                try {
                    await rename(directory, join(stage, 'obsolete'));
                }
                catch (error) {
                    if (error.code !== 'ENOENT')
                        throw error;
                }
                await rename(payload, directory);
            }
        }
        finally {
            await unlock();
        }
        installStage = 'verify_cache';
        if (!(await ready(directory, artifact.command)))
            throw acpError('The published official ACP cache failed its integrity check.', 'ACP_CACHE_INVALID');
        options.notify?.('[ACP_DIAG] install_complete files=' + fileCount + ' expandedBytes=' + expandedBytes + ' elapsedMs=' + (Date.now() - startedAt));
        options.notify?.('Official Antigravity server is ready.');
        return join(directory, artifact.command);
    }
    catch (error) {
        const reason = safeFailureCode(error);
        options.notify?.('[ACP_DIAG] install_failed stage=' + installStage + ' reason=' + reason + ' http=' + responseStatus + ' downloadedBytes=' + downloadedBytes + ' files=' + fileCount + ' expandedBytes=' + expandedBytes + ' elapsedMs=' + (Date.now() - startedAt));
        if (options.signal?.aborted)
            throw aborted();
        if (signal.aborted)
            throw acpError('Official ACP installation timed out during ' + installStage + ' (' + reason + ').', 'ACP_INSTALL_TIMEOUT');
        throw acpError('Automatic official Antigravity installation failed during ' + installStage + ' (' + reason + ', HTTP ' + (responseStatus || 0) + ').', 'ACP_INSTALL_FAILED');
    }"""
new_installer = new_installer.replace("__DIR__", chr(96) + chr(36) + "{directory}.lock" + chr(96))
once(installer_path, old_installer, new_installer, "instrument and retry official ACP installation")

# Make the diagnostics available as a DSH command and log login failures.
once(index_path,
    """                await adapter.login(signal);
                await adapter.listModels(resolved.provider);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in command');""",
    """                await adapter.login(signal);
                await adapter.listModels(resolved.provider);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                const state = adapter.diagnostics();
                ctx.logger.warn('[ACP_DIAG] login_command_failed stage=' + (state.client?.stage ?? 'unknown') + ' reason=' + (state.client?.failure ?? error?.code ?? 'UNKNOWN'));
                return { kind: 'error', text: error instanceof Error ? error.message : 'Google sign-in failed.' };
            }
        },
    }), 'antigravity-acp: Google sign-in command');
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-doctor',
        description: 'Show safe diagnostics for the official Google Gemini ACP connection',
        handler: async () => ({
            kind: 'success',
            text: JSON.stringify({
                ...adapter.diagnostics(),
                runtime: { platform: process.platform, arch: process.arch },
                install: {
                    autoInstall: resolved.autoInstall,
                    timeoutMs: resolved.installTimeoutMs,
                    commandConfigured: !!resolved.command,
                },
            }, null, 2),
        }),
    }), 'antigravity-acp: safe diagnostics command');""",
    "add safe ACP doctor command")

# The adapter already reports aggregate counters; include the detailed client
# snapshot without exposing any path, environment value, prompt or credential.
adapter_path = index_path.parent / "adapter.js"

once(adapter_path,
    """        catch (error) {
            await client.reset();
            throw classify(error);
        }
        finally {""",
    """        catch (error) {
            const reason = typeof error?.code === 'string' && /^[A-Z0-9_]{1,48}$/.test(error.code)
                ? error.code
                : (typeof error?.name === 'string' ? error.name.toUpperCase() : 'UNKNOWN');
            this.warn('[ACP_DIAG] adapter_login_failed stage=' + client.lastStage + ' reason=' + reason);
            try {
                await client.reset();
            }
            catch (cleanupError) {
                this.warn('[ACP_DIAG] adapter_login_cleanup_failed reason=' + (typeof cleanupError?.code === 'string' ? cleanupError.code : 'UNKNOWN'));
            }
            throw classify(error);
        }
        finally {""",
    "preserve Google login failure across cleanup")
once(adapter_path,
    """            idleToolProcesses: this.tools.idle,
        };""",
    """            idleToolProcesses: this.tools.idle,
            client: this.client.diagnostics(),
        };""",
    "expose ACP client diagnostics")

for path, marker in (
    (client_path, '[ACP_DIAG] failure stage='),
    (client_path, "'BROWSER'"),
    (client_path, "'HOME', 'PATH', 'TMPDIR'"),
    (client_path, "DISPLAY: process.env.DISPLAY || ':0'"),
    (client_path, "ANDROID_ROOT: process.env.ANDROID_ROOT || '/system'"),
    (client_path, "ANDROID_DATA: process.env.ANDROID_DATA || '/data'"),
    (client_path, "ANDROID_ROOT: '/system'"),
    (client_path, "ANDROID_DATA: '/data'"),
    (client_path, "ANDROID_STORAGE: '/storage'"),
    (client_path, "ANDROID_ART_ROOT: '/apex/com.android.art'"),
    (client_path, "ANDROID_I18N_ROOT: '/apex/com.android.i18n'"),
    (client_path, "ANDROID_TZDATA_ROOT: '/apex/com.android.tzdata'"),
    (client_path, "ANDROID_RUNTIME_ROOT: '/apex/com.android.runtime'"),
    (client_path, "PYTHONUNBUFFERED: '1'"),
    (client_path, "AGY_CLI_DISABLE_AUTO_UPDATE: '1'"),
    (client_path, 'this.lastExit = {'),
    (client_path, '[ACP_DIAG] process_exit'),
    (client_path, 'diagnostics()'),
    (installer_path, '[ACP_DIAG] install_failed stage='),
    (installer_path, 'download_retry'),
    (config_path, 'default(3600000)'),
    (index_path, 'antigravity-doctor'),
    (adapter_path, 'client: this.client.diagnostics()'),
):
    if marker not in path.read_text(encoding="utf-8"):
        raise SystemExit(f"missing ACP diagnostics marker {marker} in {path}")
print("ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK")
PY
find "$prefix/node_modules/dsh-antigravity-acp/dist" -type f \( -name '*.js' -o -name '*.mjs' \) -print0 | xargs -0 -n1 node --check
  node --input-type=module -e "await import('file://$prefix/node_modules/dsh-antigravity-acp/dist/index.js'); console.log('ANTIGRAVITY_ACP_MODULE_IMPORT_OK')"
''',
    "add full ACP install, spawn and OAuth diagnostics")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r17}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r18}"',
    "bump diagnostic runtime revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r18}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r19}"',
    "bump managed ACP browser handoff revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r19}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r20}"',
    "bump ACP process-exit diagnostics revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r20}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r21}"',
    "bump ACP subprocess environment revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r21}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r22}"',
    "bump official Google CLI ACP backend revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r22}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r23}"',
    "bump Android browser handoff environment revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r23}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r24}"',
    "bump app-mediated Google browser handoff revision")

# The model picker calls the command directly through DSH's commands/execute
# RPC. A new chat gets a blank DSH session first, giving the command an Agent.
model_sheet = root / "app/lib/ui/chat/model_sheet.dart"
replace_once(model_sheet,
    "import '../../state/models_state.dart';\n",
    "import '../../state/connection_state.dart';\nimport '../../state/hosts_state.dart';\nimport '../../state/models_state.dart';\nimport '../../state/sessions_state.dart';\n",
    "wire model picker to active DSH session and Google URL opener")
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
    String? loginSessionId;
    try {
      final sessionId = (await client.createSession()).sessionId;
      loginSessionId = sessionId;
      if (sessionId.isEmpty) throw StateError('Не удалось создать временную сессию для входа в Google.');
      final result = await client.executeCommand(sessionId, '/antigravity-login');
      if (!result.success) {
        throw StateError(result.text ?? 'Вход через Google не завершён.');
      }
      final commandText = result.text ?? '';
      const urlMarker = 'DSH_BROWSER_URL:';
      final markerIndex = commandText.indexOf(urlMarker);
      if (markerIndex >= 0) {
        final rawUrl = commandText.substring(markerIndex + urlMarker.length).trim();
        final uri = Uri.tryParse(rawUrl);
        if (uri == null ||
            uri.scheme != 'https' ||
            uri.host != 'accounts.google.com' ||
            uri.userInfo.isNotEmpty) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Сервер Google вернул недопустимую ссылку входа.');
        }
        bool opened = false;
        try {
          opened = await ref.read(urlOpenerProvider)(uri);
        } catch (_) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          rethrow;
        }
        if (!opened) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Не удалось открыть страницу входа Google.');
        }
        final finish = await client.executeCommand(sessionId, '/antigravity-login-finish');
        if (!finish.success) {
          throw StateError(finish.text ?? 'Google не завершил авторизацию.');
        }
      } else if (!commandText.toLowerCase().contains('already complete')) {
        throw StateError(commandText.isEmpty ? 'Google не вернул ссылку для входа.' : commandText);
      }
      if (!mounted) return;
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(content: Text('Google подключён. Модели Gemini обновлены.')),
      );
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.maybeOf(context)?.showSnackBar(
          SnackBar(content: Text('Не удалось войти через Google: $error')),
        );
      }
    } finally {
      if (loginSessionId != null) {
        try {
          await client.archiveSession(loginSessionId, stopActivity: true);
        } catch (_) {}
      }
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
    'RUNTIME_REVISION:-r22',
    'RUNTIME_REVISION:-r24',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'ANTIGRAVITY_ACP_LOGIN_COMMAND_OK',
    'await adapter.login(signal)',
    'await adapter.beginLogin(signal)',
    'await adapter.finishLogin(signal)',
    'oauth_url_emitted',
    'browser_url_received',
    'async login(signal)',
    'async beginLogin(signal)',
    'async waitForBrowserUrl(signal)',
    'async finishLogin(signal)',
    'DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile',
    'adapter.login(signal)',
    'adapter.listModels(resolved.provider)',
    'antigravity-login',
    'antigravity-login-finish',
    'antigravity-login-cancel',
    'ACP_DIAG',
    'ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK',
):
    if marker not in build_text:
        raise SystemExit(f"missing login integration marker: {marker}")
ui_text = model_sheet.read_text(encoding="utf-8")
for marker in ('/antigravity-login', '/antigravity-login-finish', 'DSH_BROWSER_URL:', 'urlOpenerProvider', 'Войти через Google', 'activeConnectionProvider'):
    if marker not in ui_text:
        raise SystemExit(f"missing model-picker login marker: {marker}")


# Add Google / Gemini sign-in to the same official-provider settings card as
# DeepSeek and ChatGPT. The model-picker and settings entry share one command.
providers_page = root / "app/lib/ui/providers/providers_page.dart"
replace_once(providers_page,
    "import '../../state/settings_state.dart';\n",
    "import '../../state/hosts_state.dart';\nimport '../../state/settings_state.dart';\n",
    "wire Google sign-in into official provider settings and URL opener")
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
    String? loginSessionId;
    try {
      final sessionId = (await client.createSession()).sessionId;
      loginSessionId = sessionId;
      if (sessionId.isEmpty) throw StateError('Не удалось создать временную сессию для входа в Google.');
      final result = await client.executeCommand(sessionId, '/antigravity-login');
      if (!result.success) {
        throw StateError(result.text ?? 'Вход через Google не завершён.');
      }
      final commandText = result.text ?? '';
      const urlMarker = 'DSH_BROWSER_URL:';
      final markerIndex = commandText.indexOf(urlMarker);
      if (markerIndex >= 0) {
        final rawUrl = commandText.substring(markerIndex + urlMarker.length).trim();
        final uri = Uri.tryParse(rawUrl);
        if (uri == null ||
            uri.scheme != 'https' ||
            uri.host != 'accounts.google.com' ||
            uri.userInfo.isNotEmpty) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Сервер Google вернул недопустимую ссылку входа.');
        }
        bool opened = false;
        try {
          opened = await ref.read(urlOpenerProvider)(uri);
        } catch (_) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          rethrow;
        }
        if (!opened) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Не удалось открыть страницу входа Google.');
        }
        final finish = await client.executeCommand(sessionId, '/antigravity-login-finish');
        if (!finish.success) {
          throw StateError(finish.text ?? 'Google не завершил авторизацию.');
        }
      } else if (!commandText.toLowerCase().contains('already complete')) {
        throw StateError(commandText.isEmpty ? 'Google не вернул ссылку для входа.' : commandText);
      }
      if (!mounted) return;
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(content: Text('Google подключён. Модели Gemini обновлены.')),
      );
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.maybeOf(context)?.showSnackBar(
          SnackBar(content: Text('Не удалось войти через Google: $error')),
        );
      }
    } finally {
      if (loginSessionId != null) {
        try {
          await client.archiveSession(loginSessionId, stopActivity: true);
        } catch (_) {}
      }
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
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r23}"',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'sha256 "$prefix/package-lock.json"',
    'agy_cli_version=1.5.24',
    'agy_cli_sha256=',
    '"antigravityCli":"1.5.24"',
):
    if marker not in build_text:
        raise SystemExit(f"missing runtime integration marker: {marker}")
recipe_text = recipe.read_text(encoding="utf-8")
for marker in (
    'llm-antigravity-acp',
    '/opt/dsh/node_modules/dsh-antigravity-acp/dist/index.js',
    'usr/local/bin/xdg-open',
    'BROWSER=/usr/local/bin/xdg-open',
    '/opt/dsh/antigravity-cli/antigravity',
    'autoInstall: false',
    'antigravityCli',
    'DSH_ACP_BROWSER_URL_FILE',
    'umask 077',
    'accounts.google.com/*',
    'dsh-android-browser-handoff.log',
    'event=url_queued',
    'event=missing_target',
    'event=write_failed',
):
    if marker not in recipe_text:
        raise SystemExit(f"missing Android integration marker: {marker}")
engine_upgrade_text = engine_upgrade.read_text(encoding="utf-8")
for marker in ('usr/local/bin/xdg-open',):
    if marker not in engine_upgrade_text:
        raise SystemExit(f"missing Android engine-upgrade marker: {marker}")

print("ANTIGRAVITY_ACP_ANDROID_RUNTIME_PATCH_OK")# A diagnostic code is an enum-like code only. Never log exception messages,
# causes, paths, stderr, OAuth URLs, headers, or environment contents.
once(client_path,
    "import { modelOption, selectValues } from '../models.js';\n",
    """import { modelOption, selectValues } from '../models.js';

function diagnosticCode(error) {
    for (const value of [error?.code, error?.cause?.code]) {
        if (typeof value === 'string' && /^[A-Z0-9_]{1,48}$/.test(value))
            return value;
    }
    const name = error?.name;
    return typeof name === 'string' && /^[A-Za-z][A-Za-z0-9]{0,39}$/.test(name)
        ? name.toUpperCase()
        : 'UNKNOWN';
}
""",
    "add safe ACP error classifier")
once(client_path,
    "    processStarts = 0;\n",
    """    processStarts = 0;
    browserUrlFile;
    pendingAuthentication;
    loginController;
    lastStage = 'idle';
    lastFailure;
    lastExit;
    lastBrowserHandoff;
    lastOauthUrlEmitted = false;
    browserFallbackTimer;
""",
    "add ACP diagnostic state")
once(client_path,
    "            child.stderr?.resume();",
    """            if (child.stderr) {
                let stderrBuffer = '';
                const scheduleBrowserFallback = (url) => {
                    if (this.browserFallbackTimer)
                        clearTimeout(this.browserFallbackTimer);
                    this.browserFallbackTimer = setTimeout(() => {
                        this.browserFallbackTimer = undefined;
                        if (this.lastBrowserHandoff || this.disposed || !this.connected)
                            return;
                        this.notify('[ACP_DIAG] browser_fallback_start');
                        try {
                            const opener = this.runtime.spawn({
                                argv: ['/usr/local/bin/xdg-open', url],
                                cwd: this.cwd ?? '/tmp',
                                stdio: { stdin: 'pipe', stdout: 'pipe', stderr: 'pipe' },
                                graceMs: this.config.disposeGraceMs,
                                env: {
                                    ...Object.fromEntries([
                                        'HOME', 'PATH', 'TMPDIR', 'BROWSER', 'LANG', 'LC_ALL',
                                        'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'XDG_DATA_HOME',
                                        'LD_LIBRARY_PATH', 'SSL_CERT_FILE', 'SSL_CERT_DIR',
                                        'NODE_EXTRA_CA_CERTS', 'TZ',
                                    ].filter((key) => typeof process.env[key] === 'string')
                                      .map((key) => [key, process.env[key]])),
                                    // The opener runs inside the Android-backed PRoot namespace.
                                    // Preserve the Android shell environment needed by /system/bin/am.
                                    DISPLAY: process.env.DISPLAY || ':0',
                                    ANDROID_ROOT: process.env.ANDROID_ROOT || '/system',
                                    ANDROID_DATA: process.env.ANDROID_DATA || '/data',
                                    ANDROID_STORAGE: process.env.ANDROID_STORAGE || '/storage',
                                },
                            });
                            opener.stdin?.end();
                            opener.stdout?.resume();
                            let openerBuffer = '';
                            opener.stderr?.setEncoding('utf8');
                            opener.stderr?.on('data', (chunk) => {
                                openerBuffer += chunk;
                                let openerNewline;
                                while ((openerNewline = openerBuffer.indexOf('\\n')) >= 0) {
                                    const openerLine = openerBuffer.slice(0, openerNewline).trim();
                                    openerBuffer = openerBuffer.slice(openerNewline + 1);
                                    if (openerLine.startsWith('[ACP_BROWSER]')) {
                                        this.lastBrowserHandoff = openerLine.slice(14, 142);
                                        this.notify('[ACP_DIAG] browser_' + this.lastBrowserHandoff);
                                    }
                                }
                            });
                            opener.stderr?.resume();
                            void opener.done.then((result) => {
                                if (!this.lastBrowserHandoff)
                                    this.notify('[ACP_DIAG] browser_fallback_exit exitCode=' + (Number.isInteger(result?.exitCode) ? result.exitCode : 'unknown'));
                            }, (error) => this.notify('[ACP_DIAG] browser_fallback_failed reason=' + diagnosticCode(error)));
                        } catch (error) {
                            this.notify('[ACP_DIAG] browser_fallback_failed reason=' + diagnosticCode(error));
                        }
                    }, 1500);
                };
                child.stderr.setEncoding('utf8');
                child.stderr.on('data', (chunk) => {
                    stderrBuffer += chunk;
                    let newline;
                    while ((newline = stderrBuffer.indexOf('\\n')) >= 0) {
                        const line = stderrBuffer.slice(0, newline).trim();
                        stderrBuffer = stderrBuffer.slice(newline + 1);
                        if (line.startsWith('[ACP_BROWSER]')) {
                            this.lastBrowserHandoff = line.slice(14, 142);
                            if (this.browserFallbackTimer) {
                                clearTimeout(this.browserFallbackTimer);
                                this.browserFallbackTimer = undefined;
                            }
                            this.notify('[ACP_DIAG] browser_' + this.lastBrowserHandoff);
                        } else if (this.lastStage === 'oauth_authenticate') {
                            if (/no browser is available/i.test(line))
                                this.notify('[ACP_DIAG] server_browser_unavailable');
                            const match = line.match(/https:\/\/accounts\.google\.com\/o\/oauth2\/[^\s"'<>]+/);
                            if (match) {
                                const rawUrl = match[0].replace(/[),.;]+$/, '');
                                try {
                                    const parsedUrl = new URL(rawUrl);
                                    if (parsedUrl.hostname === 'accounts.google.com' && parsedUrl.pathname.startsWith('/o/oauth2/')) {
                                        this.lastOauthUrlEmitted = true;
                                        this.notify('[ACP_DIAG] oauth_url_emitted host=accounts.google.com');
                                        scheduleBrowserFallback(parsedUrl.href);
                                    }
                                } catch {
                                    this.notify('[ACP_DIAG] oauth_url_parse_failed');
                                }
                            }
                        }
                    }
                    if (stderrBuffer.length > 4096)
                        stderrBuffer = stderrBuffer.slice(-4096);
                });
                child.stderr.resume();
            }""",
    "open official Google OAuth URL from stderr when server does not invoke browser")
once(client_path,
    """        try {
            const command = await resolveCommand(this.config, this.runtime, signal, this.notify);
            const cwd = this.cwd ?? (await mkdtemp(join(tmpdir(), 'dsh-antigravity-acp-')));""",
    """        let stage = 'resolve_command';
        this.lastStage = stage;
        this.notify('[ACP_DIAG] stage=' + stage + ' platform=' + process.platform + ' arch=' + process.arch);
        try {
            const command = await resolveCommand(this.config, this.runtime, signal, (message) => this.notify(message));
            stage = 'create_temp_dir';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const cwd = this.cwd ?? (await mkdtemp(join(tmpdir(), 'dsh-antigravity-acp-')));""",
    "instrument executable resolution and temp directory")
once(client_path,
    """            this.cwd = cwd;
            this.child = this.runtime.spawn({""",
    """            this.cwd = cwd;
            stage = 'spawn';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage + ' executable=' + String(command).split('/').pop());
            this.child = this.runtime.spawn({""",
    "instrument official process spawn")
once(client_path,
    """            const child = this.child;
            if (!child.stdin || !child.stdout)""",
    """            const child = this.child;
            stage = 'stdio_check';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage + ' stdin=' + !!child.stdin + ' stdout=' + !!child.stdout + ' stderr=' + !!child.stderr);
            if (!child.stdin || !child.stdout)""",
    "instrument subprocess stdio")
once(client_path,
    "            const connection = connectTransport(child.stdout, child.stdin, (event) => this.onUpdate?.(event), (request) => this.onPermission?.(request));",
    """            stage = 'connect_transport';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const connection = connectTransport(child.stdout, child.stdin, (event) => this.onUpdate?.(event), (request) => this.onPermission?.(request));""",
    "instrument ACP transport connection")
once(client_path,
    "            const init = await this.bounded(connection.agent.request(methods.agent.initialize, {",
    """            stage = 'initialize_request';
            this.lastStage = stage;
            this.notify('[ACP_DIAG] stage=' + stage);
            const init = await this.bounded(connection.agent.request(methods.agent.initialize, {""",
    "instrument ACP initialize request")
# The prior login patch added an exit callback. Preserve its exit facts even
# when failure cleanup has started, but do not report expected clean shutdowns.
client = client_path.read_text(encoding="utf-8")
exit_guard = "if (!this.disposed && (!this.stopping || this.lastFailure))"
if client.count(exit_guard) != 2:
    raise SystemExit(f"expected two instrumented ACP child exit guards, found {client.count(exit_guard)}")

once(client_path,
    """            this.initializeResult = init;
        }
        catch (error) {
            await this.reset();
            throw signal?.aborted ? aborted() : classify(error);
        }""",
    """            this.initializeResult = init;
            stage = 'ready';
            this.lastStage = stage;
            this.lastFailure = undefined;
            const authAvailable = !!init.authMethods?.some((method) => method.id === this.config.auth);
            this.notify('[ACP_DIAG] stage=ready protocol=' + init.protocolVersion + ' authMethodAvailable=' + authAvailable + ' mcpHttp=' + !!init.agentCapabilities?.mcpCapabilities?.http);
        }
        catch (error) {
            const reason = diagnosticCode(error);
            this.lastStage = stage;
            this.lastFailure = stage + ':' + reason;
            this.notify('[ACP_DIAG] failure stage=' + stage + ' reason=' + reason);
            try {
                await this.reset();
            }
            catch (cleanupError) {
                this.notify('[ACP_DIAG] cleanup_failure reason=' + diagnosticCode(cleanupError));
            }
            throw signal?.aborted ? aborted() : classify(error);
        }""",
    "preserve original ACP startup failure")
once(client_path,
    """    async login(signal) {
        await this.start(signal);
        const method = this.initializeResult?.authMethods?.find((m) => m.id === this.config.auth);
        if (!method || ('type' in method && method.type === 'terminal'))
            throw acpError('This server does not advertise protocol-driven oauth-personal authentication.', 'ACP_AUTH_UNSUPPORTED');
        this.notify('Authorize your Google account in the browser opened by the official Antigravity server. DSH will continue automatically.');
        await this.bounded(this.connection.agent.request(methods.agent.authenticate, { methodId: method.id }), this.config.authTimeoutMs, signal);
        this.authentications++;
    }""",
    """    async beginLogin(signal) {
        await this.start(signal);
        if (this.pendingAuthentication)
            throw acpError('A Google sign-in is already pending.', 'ACP_AUTH_IN_PROGRESS');
        const method = this.initializeResult?.authMethods?.find((m) => m.id === this.config.auth);
        if (!method || ('type' in method && method.type === 'terminal'))
            throw acpError('This server does not advertise protocol-driven Google OAuth.', 'ACP_AUTH_UNSUPPORTED');
        this.loginController = new AbortController();
        const authentication = this.bounded(
            this.connection.agent.request(methods.agent.authenticate, { methodId: method.id }),
            this.config.authTimeoutMs,
            this.loginController.signal,
        ).then(() => { this.authentications++; });
        this.pendingAuthentication = authentication;
        authentication.catch(() => {});
        this.lastStage = 'oauth_authenticate';
        this.notify('[ACP_DIAG] stage=oauth_authenticate method=oauth-personal');
        try {
            return await this.waitForBrowserUrl(signal);
        }
        catch (error) {
            await this.cancelLogin();
            throw classify(error);
        }
    }
    async waitForBrowserUrl(signal) {
        if (!this.browserUrlFile)
            throw acpError('The private Google browser handoff file is unavailable.', 'ACP_BROWSER_URL_MISSING');
        const deadline = Date.now() + 15000;
        while (Date.now() < deadline) {
            if (signal?.aborted) throw aborted();
            try {
                const raw = (await readFile(this.browserUrlFile, 'utf8')).trim();
                await unlink(this.browserUrlFile).catch(() => {});
                if (!raw || raw.length > 8192)
                    throw acpError('The Google authorization URL is invalid.', 'ACP_BROWSER_URL_INVALID');
                const url = new URL(raw);
                if (url.protocol !== 'https:' || url.hostname !== 'accounts.google.com' || url.username || url.password)
                    throw acpError('The Google authorization URL host is not allowed.', 'ACP_BROWSER_URL_INVALID');
                return url.toString();
            }
            catch (error) {
                if (error?.code !== 'ENOENT') throw error;
            }
            await new Promise((resolve) => setTimeout(resolve, 100));
        }
        throw acpError('The official ACP server did not hand off a Google authorization URL.', 'ACP_BROWSER_URL_MISSING');
    }
    async finishLogin(signal) {
        if (!this.pendingAuthentication)
            throw acpError('There is no pending Google sign-in.', 'ACP_AUTH_NOT_STARTED');
        await this.bounded(this.pendingAuthentication, this.config.authTimeoutMs, signal);
        this.pendingAuthentication = undefined;
        this.loginController = undefined;
        this.lastStage = 'authenticated';
        this.lastFailure = undefined;
        this.notify('[ACP_DIAG] stage=authenticated');
    }
    async cancelLogin() {
        this.loginController?.abort();
        await this.reset();
    }
    async login(signal) {
        throw acpError('Start Google sign-in from DSH Settings or the model picker.', 'ACP_AUTH_REQUIRED');
    }""",
    "instrument Google OAuth protocol")
once(client_path,
    """    async dispose() {
        this.disposed = true;""",
    """    diagnostics() {
        return {
            stage: this.lastStage,
            failure: this.lastFailure ?? null,
            processExit: this.lastExit ?? null,
            browserHandoff: this.lastBrowserHandoff ?? null,
            oauthUrlEmitted: this.lastOauthUrlEmitted,
            connected: this.connected,
            processStarts: this.processStarts,
            authentications: this.authentications,
            platform: process.platform,
            arch: process.arch,
        };
    }
    async dispose() {
        if (this.browserFallbackTimer)
            clearTimeout(this.browserFallbackTimer);
        this.disposed = true;""",
    "expose safe ACP diagnostic snapshot")

# The official archive is large. Give slow Android links a realistic deadline,
# retry transient transport errors, and preserve the failed stage/code.
once(config_path,
    "installTimeoutMs: z.natural().default(180000),",
    "installTimeoutMs: z.natural().default(3600000),",
    "extend official server install deadline")

once(config_path,
    "requestTimeoutMs: z.natural().default(30000),",
    "requestTimeoutMs: z.natural().default(120000),",
    "allow slow Android ACP cold starts")
once(installer_path,
    "import { chmod, lstat, mkdir, mkdtemp, readFile, rename, rm, unlink, writeFile, } from 'node:fs/promises';",
    "import { chmod, lstat, mkdir, mkdtemp, readFile, rename, rm, statfs, unlink, writeFile, } from 'node:fs/promises';",
    "import disk-space inspection")
once(installer_path,
    "function safeName(name) {",
    """function safeFailureCode(error) {
    for (const value of [error?.code, error?.cause?.code]) {
        if (typeof value === 'string' && /^[A-Z0-9_]{1,48}$/.test(value))
            return value;
    }
    const name = error?.name;
    return typeof name === 'string' && /^[A-Za-z][A-Za-z0-9]{0,39}$/.test(name)
        ? name.toUpperCase()
        : 'UNKNOWN';
}
function safeName(name) {""",
    "add installer error classifier")

once(installer_path,
    "throw Error('unsafe archive entry');",
    "throw acpError('Official ACP archive contains an unsafe entry.', 'ACP_ARCHIVE_UNSAFE');",
    "classify unsafe ACP archive entries")
once(installer_path,
    "throw Error('archive too large');",
    "throw acpError('Official ACP archive expands beyond the supported size limit.', 'ACP_ARCHIVE_TOO_LARGE');",
    "classify oversized ACP archive")

old_installer = """    let stage;
    try {
        signal.throwIfAborted();
        await mkdir(root, { recursive: true, mode: 0o700 });
        stage = await mkdtemp(join(root, '.install-'));
        const archive = join(stage, 'download.zip'), payload = join(stage, 'payload');
        options.notify?.('Preparing official Antigravity server automatically. The first download may take a few minutes.');
        const response = await (options.fetch ?? globalThis.fetch)(artifact.url, {
            signal,
            redirect: 'error',
        });
        if (!response.ok ||
            !response.body ||
            Number(response.headers.get('content-length') ?? 0) > 512 * 1024 * 1024)
            throw Error('download failed');
        let received = 0;
        const limit = new Transform({
            transform(chunk, _encoding, callback) {
                received += chunk.length;
                callback(received > 512 * 1024 * 1024 ? Error('download too large') : null, chunk);
            },
        });
        await pipeline(Readable.fromWeb(response.body), limit, createWriteStream(archive, { flags: 'wx', mode: 0o600 }), { signal });
        await mkdir(payload, { mode: 0o700 });
        const files = await unpack(archive, payload, signal);
        if (!files.some((file) => file.name === artifact.command && file.size > 0))
            throw Error('missing server');
        // The complete archive (including sibling helpers) is retained unmodified.
        await chmod(join(payload, artifact.command), 0o700);
        await writeFile(join(payload, '.dsh-ready.json'), JSON.stringify({ version: SERVER_VERSION, files }), { flag: 'wx', mode: 0o600 });
        signal.throwIfAborted();
        // Short cross-process publication lock: no installer can quarantine another
        // installer's freshly completed cache. Interrupted lock owners are detected.
        const unlock = await publicationLock(__DIR__, signal);
        try {
            if (!(await ready(directory, artifact.command))) {
                try {
                    await rename(directory, join(stage, 'obsolete'));
                }
                catch (error) {
                    if (error.code !== 'ENOENT')
                        throw error;
                }
                await rename(payload, directory);
            }
        }
        finally {
            await unlock();
        }
        if (!(await ready(directory, artifact.command)))
            throw Error('invalid cache');
        options.notify?.('Official Antigravity server is ready.');
        return join(directory, artifact.command);
    }
    catch {
        if (options.signal?.aborted)
            throw aborted();
        throw acpError('Automatic official Antigravity download failed. Check internet access and free disk space, then retry in DSH.', 'ACP_INSTALL_FAILED');
    }"""
old_installer = old_installer.replace("__DIR__", chr(96) + chr(36) + "{directory}.lock" + chr(96))
new_installer = """    let stage;
    let installStage = 'cache_root';
    let responseStatus = 0;
    let downloadedBytes = 0;
    let fileCount = 0;
    let expandedBytes = 0;
    const startedAt = Date.now();
    try {
        signal.throwIfAborted();
        await mkdir(root, { recursive: true, mode: 0o700 });
        installStage = 'disk_check';
        try {
            const space = await statfs(root);
            const freeBytes = Number(space.bavail) * Number(space.bsize);
            options.notify?.('[ACP_DIAG] disk_check freeBytes=' + freeBytes);
            if (Number.isFinite(freeBytes) && freeBytes < 1536 * 1024 * 1024)
                throw acpError('Not enough free storage for the official ACP server archive and extraction.', 'ACP_DISK_SPACE_LOW');
        }
        catch (error) {
            if (error?.code === 'ACP_DISK_SPACE_LOW')
                throw error;
            options.notify?.('[ACP_DIAG] disk_check_unavailable reason=' + safeFailureCode(error));
        }
        installStage = 'stage_create';
        stage = await mkdtemp(join(root, '.install-'));
        const archive = join(stage, 'download.zip'), payload = join(stage, 'payload');
        options.notify?.('[ACP_DIAG] install_start platform=' + process.platform + ' arch=' + process.arch + ' timeoutMs=' + (options.timeoutMs ?? 900000));
        options.notify?.('Preparing official Antigravity server automatically. The first download may take a few minutes.');
        installStage = 'download';
        let response;
        let received = 0;
        let lastDownloadError;
        let downloadAttempts = 0;
        for (let attempt = 1; attempt <= 3; attempt++) {
            downloadAttempts = attempt;
            await rm(archive, { force: true });
            responseStatus = 0;
            try {
                response = await (options.fetch ?? globalThis.fetch)(artifact.url, {
                    signal,
                    redirect: 'error',
                });
                responseStatus = response.status;
                if (!response.ok || !response.body ||
                    Number(response.headers.get('content-length') ?? 0) > 512 * 1024 * 1024) {
                    await response.body?.cancel().catch(() => {});
                    throw acpError('Official ACP download returned HTTP ' + response.status + ' or an invalid body.', 'ACP_DOWNLOAD_HTTP_' + response.status);
                }
                received = 0;
                const limit = new Transform({
                    transform(chunk, _encoding, callback) {
                        received += chunk.length;
                        callback(received > 512 * 1024 * 1024 ? acpError('Official ACP download exceeds the size limit.', 'ACP_DOWNLOAD_TOO_LARGE') : null, chunk);
                    },
                });
                await pipeline(Readable.fromWeb(response.body), limit, createWriteStream(archive, { flags: 'wx', mode: 0o600 }), { signal });
                downloadedBytes = received;
                if (downloadedBytes === 0)
                    throw acpError('Official ACP download returned an empty archive.', 'ACP_DOWNLOAD_EMPTY');
                break;
            }
            catch (error) {
                lastDownloadError = error;
                await rm(archive, { force: true }).catch(() => {});
                const reason = safeFailureCode(error);
                const retryable = ['ECONNRESET', 'ETIMEDOUT', 'EAI_AGAIN', 'ENOTFOUND', 'ECONNREFUSED', 'EHOSTUNREACH', 'ENETUNREACH', 'ECONNABORTED', 'EPIPE', 'ERR_STREAM_PREMATURE_CLOSE',
                    'UND_ERR_CONNECT_TIMEOUT', 'UND_ERR_HEADERS_TIMEOUT', 'UND_ERR_BODY_TIMEOUT', 'UND_ERR_SOCKET', 'TYPEERROR', 'FETCHERROR', 'ABORTERROR'].includes(reason) ||
                    responseStatus === 429 || responseStatus >= 500;
                if (signal.aborted || !retryable || attempt === 3)
                    throw error;
                options.notify?.('[ACP_DIAG] download_retry attempt=' + attempt + ' reason=' + reason);
                await delay(2000 * attempt, undefined, { signal });
            }
        }
        if (!downloadedBytes)
            throw lastDownloadError ?? Error('download produced no bytes');
        options.notify?.('[ACP_DIAG] download_complete http=' + responseStatus + ' bytes=' + downloadedBytes + ' attempts=' + downloadAttempts);
        installStage = 'unpack';
        await mkdir(payload, { mode: 0o700 });
        const files = await unpack(archive, payload, signal);
        fileCount = files.length;
        expandedBytes = files.reduce((total, file) => total + file.size, 0);
        options.notify?.('[ACP_DIAG] unpack_complete files=' + fileCount + ' expandedBytes=' + expandedBytes);
        installStage = 'validate_archive';
        if (!files.some((file) => file.name === artifact.command && file.size > 0))
            throw acpError('The official ACP archive does not contain its server executable.', 'ACP_SERVER_BINARY_MISSING');
        installStage = 'chmod_binary';
        await chmod(join(payload, artifact.command), 0o700);
        installStage = 'write_receipt';
        await writeFile(join(payload, '.dsh-ready.json'), JSON.stringify({ version: SERVER_VERSION, files }), { flag: 'wx', mode: 0o600 });
        signal.throwIfAborted();
        installStage = 'publish_lock';
        const unlock = await publicationLock(__DIR__, signal);
        try {
            installStage = 'publish_cache';
            if (!(await ready(directory, artifact.command))) {
                try {
                    await rename(directory, join(stage, 'obsolete'));
                }
                catch (error) {
                    if (error.code !== 'ENOENT')
                        throw error;
                }
                await rename(payload, directory);
            }
        }
        finally {
            await unlock();
        }
        installStage = 'verify_cache';
        if (!(await ready(directory, artifact.command)))
            throw acpError('The published official ACP cache failed its integrity check.', 'ACP_CACHE_INVALID');
        options.notify?.('[ACP_DIAG] install_complete files=' + fileCount + ' expandedBytes=' + expandedBytes + ' elapsedMs=' + (Date.now() - startedAt));
        options.notify?.('Official Antigravity server is ready.');
        return join(directory, artifact.command);
    }
    catch (error) {
        const reason = safeFailureCode(error);
        options.notify?.('[ACP_DIAG] install_failed stage=' + installStage + ' reason=' + reason + ' http=' + responseStatus + ' downloadedBytes=' + downloadedBytes + ' files=' + fileCount + ' expandedBytes=' + expandedBytes + ' elapsedMs=' + (Date.now() - startedAt));
        if (options.signal?.aborted)
            throw aborted();
        if (signal.aborted)
            throw acpError('Official ACP installation timed out during ' + installStage + ' (' + reason + ').', 'ACP_INSTALL_TIMEOUT');
        throw acpError('Automatic official Antigravity installation failed during ' + installStage + ' (' + reason + ', HTTP ' + (responseStatus || 0) + ').', 'ACP_INSTALL_FAILED');
    }"""
new_installer = new_installer.replace("__DIR__", chr(96) + chr(36) + "{directory}.lock" + chr(96))
once(installer_path, old_installer, new_installer, "instrument and retry official ACP installation")

# Make the diagnostics available as a DSH command and log login failures.
once(index_path,
    """                await adapter.login(signal);
                await adapter.listModels(resolved.provider);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : String(error) };
            }
        },
    }), 'antigravity-acp: Google sign-in command');""",
    """                await adapter.login(signal);
                await adapter.listModels(resolved.provider);
                ctx.emit('llm/adapters-updated');
                return { kind: 'success', text: 'Google sign-in complete. Gemini models are now available.' };
            }
            catch (error) {
                const state = adapter.diagnostics();
                ctx.logger.warn('[ACP_DIAG] login_command_failed stage=' + (state.client?.stage ?? 'unknown') + ' reason=' + (state.client?.failure ?? error?.code ?? 'UNKNOWN'));
                return { kind: 'error', text: error instanceof Error ? error.message : 'Google sign-in failed.' };
            }
        },
    }), 'antigravity-acp: Google sign-in command');
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-doctor',
        description: 'Show safe diagnostics for the official Google Gemini ACP connection',
        handler: async () => ({
            kind: 'success',
            text: JSON.stringify({
                ...adapter.diagnostics(),
                runtime: { platform: process.platform, arch: process.arch },
                install: {
                    autoInstall: resolved.autoInstall,
                    timeoutMs: resolved.installTimeoutMs,
                    commandConfigured: !!resolved.command,
                },
            }, null, 2),
        }),
    }), 'antigravity-acp: safe diagnostics command');""",
    "add safe ACP doctor command")

# The adapter already reports aggregate counters; include the detailed client
# snapshot without exposing any path, environment value, prompt or credential.
adapter_path = index_path.parent / "adapter.js"

once(adapter_path,
    """        catch (error) {
            await client.reset();
            throw classify(error);
        }
        finally {""",
    """        catch (error) {
            const reason = typeof error?.code === 'string' && /^[A-Z0-9_]{1,48}$/.test(error.code)
                ? error.code
                : (typeof error?.name === 'string' ? error.name.toUpperCase() : 'UNKNOWN');
            this.warn('[ACP_DIAG] adapter_login_failed stage=' + client.lastStage + ' reason=' + reason);
            try {
                await client.reset();
            }
            catch (cleanupError) {
                this.warn('[ACP_DIAG] adapter_login_cleanup_failed reason=' + (typeof cleanupError?.code === 'string' ? cleanupError.code : 'UNKNOWN'));
            }
            throw classify(error);
        }
        finally {""",
    "preserve Google login failure across cleanup")
once(adapter_path,
    """            idleToolProcesses: this.tools.idle,
        };""",
    """            idleToolProcesses: this.tools.idle,
            client: this.client.diagnostics(),
        };""",
    "expose ACP client diagnostics")

for path, marker in (
    (client_path, '[ACP_DIAG] failure stage='),
    (client_path, "'BROWSER'"),
    (client_path, "'HOME', 'PATH', 'TMPDIR'"),
    (client_path, "DISPLAY: process.env.DISPLAY || ':0'"),
    (client_path, "ANDROID_ROOT: process.env.ANDROID_ROOT || '/system'"),
    (client_path, "ANDROID_DATA: process.env.ANDROID_DATA || '/data'"),
    (client_path, "ANDROID_ROOT: '/system'"),
    (client_path, "ANDROID_DATA: '/data'"),
    (client_path, "ANDROID_STORAGE: '/storage'"),
    (client_path, "ANDROID_ART_ROOT: '/apex/com.android.art'"),
    (client_path, "ANDROID_I18N_ROOT: '/apex/com.android.i18n'"),
    (client_path, "ANDROID_TZDATA_ROOT: '/apex/com.android.tzdata'"),
    (client_path, "ANDROID_RUNTIME_ROOT: '/apex/com.android.runtime'"),
    (client_path, "PYTHONUNBUFFERED: '1'"),
    (client_path, "AGY_CLI_DISABLE_AUTO_UPDATE: '1'"),
    (client_path, 'this.lastExit = {'),
    (client_path, '[ACP_DIAG] process_exit'),
    (client_path, 'diagnostics()'),
    (installer_path, '[ACP_DIAG] install_failed stage='),
    (installer_path, 'download_retry'),
    (config_path, 'default(3600000)'),
    (index_path, 'antigravity-doctor'),
    (adapter_path, 'client: this.client.diagnostics()'),
):
    if marker not in path.read_text(encoding="utf-8"):
        raise SystemExit(f"missing ACP diagnostics marker {marker} in {path}")
print("ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK")
PY
find "$prefix/node_modules/dsh-antigravity-acp/dist" -type f \( -name '*.js' -o -name '*.mjs' \) -print0 | xargs -0 -n1 node --check
  node --input-type=module -e "await import('file://$prefix/node_modules/dsh-antigravity-acp/dist/index.js'); console.log('ANTIGRAVITY_ACP_MODULE_IMPORT_OK')"
''',
    "add full ACP install, spawn and OAuth diagnostics")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r17}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r18}"',
    "bump diagnostic runtime revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r18}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r19}"',
    "bump managed ACP browser handoff revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r19}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r20}"',
    "bump ACP process-exit diagnostics revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r20}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r21}"',
    "bump ACP subprocess environment revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r21}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r22}"',
    "bump official Google CLI ACP backend revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r22}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r23}"',
    "bump Android browser handoff environment revision")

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
    'RUNTIME_REVISION:-r22',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'ANTIGRAVITY_ACP_LOGIN_COMMAND_OK',
    'await adapter.login(signal)',
    'oauth_url_emitted',
    'async login(signal)',
    'adapter.login(signal)',
    'adapter.listModels(resolved.provider)',
    'antigravity-login',
    'ACP_DIAG',
    'ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK',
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
      final sessionId = (await client.createSession()).sessionId;
      if (sessionId.isEmpty) throw StateError('Не удалось создать временную сессию для входа в Google.');
      final result = await client.executeCommand(sessionId, '/antigravity-login');
      if (!result.success) {
        throw StateError(result.text ?? 'Вход через Google не завершён.');
      }
      final commandText = result.text ?? '';
      const urlMarker = 'DSH_BROWSER_URL:';
      final markerIndex = commandText.indexOf(urlMarker);
      if (markerIndex >= 0) {
        final rawUrl = commandText.substring(markerIndex + urlMarker.length).trim();
        final uri = Uri.tryParse(rawUrl);
        if (uri == null ||
            uri.scheme != 'https' ||
            uri.host != 'accounts.google.com' ||
            uri.userInfo.isNotEmpty) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Сервер Google вернул недопустимую ссылку входа.');
        }
        bool opened = false;
        try {
          opened = await ref.read(urlOpenerProvider)(uri);
        } catch (_) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          rethrow;
        }
        if (!opened) {
          await client.executeCommand(sessionId, '/antigravity-login-cancel');
          throw StateError('Не удалось открыть страницу входа Google.');
        }
        final finish = await client.executeCommand(sessionId, '/antigravity-login-finish');
        if (!finish.success) {
          throw StateError(finish.text ?? 'Google не завершил авторизацию.');
        }
      } else if (!commandText.toLowerCase().contains('already complete')) {
        throw StateError(commandText.isEmpty ? 'Google не вернул ссылку для входа.' : commandText);
      }
      if (!mounted) return;
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(content: Text('Google подключён. Модели Gemini обновлены.')),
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
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r24}"',
    'dannndouglas/dsh-antigravity-acp.git#bfd18e3',
    'sha256 "$prefix/package-lock.json"',
    'agy_cli_version=1.5.24',
    'agy_cli_sha256=',
    '"antigravityCli":"1.5.24"',
):
    if marker not in build_text:
        raise SystemExit(f"missing runtime integration marker: {marker}")
recipe_text = recipe.read_text(encoding="utf-8")
for marker in (
    'llm-antigravity-acp',
    '/opt/dsh/node_modules/dsh-antigravity-acp/dist/index.js',
    'usr/local/bin/xdg-open',
    'BROWSER=/usr/local/bin/xdg-open',
    '/opt/dsh/antigravity-cli/antigravity',
    'autoInstall: false',
    'antigravityCli',
    'DSH_ACP_BROWSER_URL_FILE',
    'umask 077',
    'accounts.google.com/*',
    'dsh-android-browser-handoff.log',
    'event=url_queued',
    'event=missing_target',
    'event=write_failed',
):
    if marker not in recipe_text:
        raise SystemExit(f"missing Android integration marker: {marker}")
engine_upgrade_text = engine_upgrade.read_text(encoding="utf-8")
for marker in ('usr/local/bin/xdg-open',):
    if marker not in engine_upgrade_text:
        raise SystemExit(f"missing Android engine-upgrade marker: {marker}")

print("ANTIGRAVITY_ACP_ANDROID_RUNTIME_PATCH_OK")
