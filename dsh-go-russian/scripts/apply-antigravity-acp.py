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
                        'LD_LIBRARY_PATH', 'SSL_CERT_FILE', 'SSL_CERT_DIR', 'NODE_EXTRA_CA_CERTS', 'TZ',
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

