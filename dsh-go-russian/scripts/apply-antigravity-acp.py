#!/usr/bin/env python3
"""Add the official Antigravity ACP adapter to the Android PRoot runtime build."""
from pathlib import Path
import ast
import sys

root = Path(sys.argv[1]).resolve()
session_api = root / "packages/dsh_client/lib/src/session_api.dart"
project_root = Path(__file__).resolve().parents[1]
test_root = project_root / "tests"
runtime_patcher = root / "runtime/lib/compaction_switch_route.py"
runtime_smoke = root / "runtime/tests/smoke-compaction-switch-routing.mjs"
runtime_patcher.parent.mkdir(parents=True, exist_ok=True)
runtime_smoke.parent.mkdir(parents=True, exist_ok=True)
mcp_bridge_smoke = root / "runtime/tests/smoke-antigravity-mcp-bridge.mjs"
acp_cancel_smoke = root / "runtime/tests/smoke-antigravity-acp-cancel.mjs"
reasoning_smoke = root / "runtime/tests/smoke-antigravity-reasoning.mjs"
error_smoke = root / "runtime/tests/smoke-antigravity-error-classification.mjs"
oauth_adapter_smoke = root / "runtime/tests/smoke-antigravity-oauth-adapter.mjs"
runtime_scripts = root / "runtime/scripts"
oauth_token_store = runtime_scripts / "antigravity-oauth-token-store.mjs"
oauth_adapter = runtime_scripts / "antigravity-oauth-adapter.mjs"
runtime_scripts.mkdir(parents=True, exist_ok=True)
for source, destination in ((test_root / "patch-compaction-switch-routing.py", runtime_patcher),
                            (test_root / "smoke-compaction-switch-routing.mjs", runtime_smoke),
                            (test_root / "smoke-antigravity-mcp-bridge.mjs", mcp_bridge_smoke),
                            (test_root / "smoke-antigravity-acp-cancel.mjs", acp_cancel_smoke),
                            (test_root / "smoke-antigravity-reasoning.mjs", reasoning_smoke),
                            (test_root / "smoke-antigravity-error-classification.mjs", error_smoke),
                            (test_root / "smoke-antigravity-oauth-adapter.mjs", oauth_adapter_smoke),
                            (project_root / "scripts/antigravity-oauth-token-store.mjs", oauth_token_store),
                            (project_root / "scripts/antigravity-oauth-adapter.mjs", oauth_adapter)):
    if not source.is_file():
        raise SystemExit(f"missing tested compaction routing source: {source}")
    destination.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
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
  log "npm install dsh-antigravity-acp@0.3.8 (cpu=$cpu)"
  PATH="$bin:$PATH" npm install --prefix "$prefix" --cpu="$cpu" --os=linux --libc=glibc \
    --registry="$NPM_REGISTRY" --cache "$CACHE/npm" \
    --userconfig "$WORK/empty-user-npmrc" --globalconfig "$WORK/empty-global-npmrc" \
    --ignore-scripts --no-audit --no-fund --update-notifier=false --loglevel=warn \
    --save-exact "git+https://github.com/dannndouglas/dsh-antigravity-acp.git#62be14f86eef3f3805fdb1dee86072eec6faf5fa"
  log "npm install @cortexkit/antigravity-auth-core@3.2.14 (cpu=$cpu)"
  PATH="$bin:$PATH" npm install --prefix "$prefix" --cpu="$cpu" --os=linux --libc=glibc \
    --registry="$NPM_REGISTRY" --cache "$CACHE/npm" \
    --userconfig "$WORK/empty-user-npmrc" --globalconfig "$WORK/empty-global-npmrc" \
    --ignore-scripts --no-audit --no-fund --update-notifier=false --loglevel=warn \
    --save-exact "@cortexkit/antigravity-auth-core@3.2.14"
  local acp_got; acp_got="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
    "$prefix/node_modules/dsh-antigravity-acp/package.json")"
  [[ "$acp_got" == "0.3.8" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.8"
  log "verify packaged MCP SDK HTTP server entrypoints"
  PATH="$bin:$PATH" node "$HERE/tests/smoke-antigravity-mcp-bridge.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/mcp/bridge.js"

  local got; got="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' \
    "$prefix/node_modules/@deepseek-ai/dsh/package.json")"''',
    "install pinned Antigravity ACP package")

replace_once(build,
    r'''  [[ "$acp_got" == "0.3.8" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.8"''',
    r'''  [[ "$acp_got" == "0.3.8" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.8"
  # The standalone agy_acp_server.par 1.3.x/1.4.x aborts on 39-bit ARM64 VA.
  # Use Google's first-party Go CLI ACP mode instead (agy acp); pin and verify its release.
  local agy_cli_version=1.5.27 agy_cli_asset agy_cli_sha256
  case "$cpu" in
    arm64) agy_cli_asset=agy_cli_linux_arm64.tar.gz ;;
    x64) agy_cli_asset=agy_cli_linux_x64.tar.gz ;;
    *) die "unsupported Antigravity CLI cpu=$cpu" ;;
  esac
  local agy_release_json="$CACHE/agy-cli-${agy_cli_version}-release.json"
  mkdir -p "$CACHE"
  if [[ ! -s "$agy_release_json" ]]; then
    log "fetch official Antigravity CLI release metadata $agy_cli_version"
    local -a agy_api_auth=()
    if [[ -n "${GITHUB_TOKEN:-}" ]]; then
      agy_api_auth=(-H "Authorization: Bearer ${GITHUB_TOKEN}")
    fi
    curl -fL --retry 4 --retry-all-errors --connect-timeout 20 --max-time 120 \
      -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28' \
      "${agy_api_auth[@]}" \
      "https://api.github.com/repos/google-antigravity/antigravity-cli/releases/tags/${agy_cli_version}" \
      -o "$agy_release_json"
  fi
  agy_cli_sha256="$(python3 - "$agy_release_json" "$agy_cli_version" "$agy_cli_asset" <<'PY'
import json, re, sys
release = json.load(open(sys.argv[1], encoding="utf-8"))
version, asset_name = sys.argv[2:]
if release.get("tag_name") != version or release.get("draft") or release.get("prerelease"):
    raise SystemExit("official Antigravity CLI release metadata is not the expected stable tag")
asset = next((item for item in release.get("assets", []) if item.get("name") == asset_name), None)
digest = (asset or {}).get("digest") or ""
match = re.fullmatch(r"sha256:([0-9a-f]{64})", digest)
if not match:
    raise SystemExit(f"GitHub release API did not provide a SHA-256 digest for {asset_name}")
print(match.group(1))
PY
  )" || die "cannot verify official Antigravity CLI release digest"
  local agy_cli_archive="$CACHE/agy-cli-${agy_cli_version}-${cpu}.tar.gz"
  local agy_cli_url="https://github.com/google-antigravity/antigravity-cli/releases/download/${agy_cli_version}/${agy_cli_asset}"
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
  if [[ "$cpu" == "x64" ]]; then
    "$agy_cli_dir/antigravity" --version | grep -F "$agy_cli_version" >/dev/null || die "official Antigravity CLI version mismatch"
  fi
  local agy_cli_file_type
  agy_cli_file_type="$(file -b "$agy_cli_dir/antigravity")"
  case "$cpu:$agy_cli_file_type" in
    arm64:*aarch64*|x64:*x86-64*) ;;
    *) die "official Antigravity CLI has wrong ELF architecture: $agy_cli_file_type" ;;
  esac
  # The official CLI is bundled in /opt/dsh at build time. Keep process startup lazy:
  # DSH loads its model catalogue without starting ACP; the explicit sign-in command
  # starts agy acp and performs native Google OAuth only when the user requests it.
  ''',
    "defer ACP download until first message and expose Gemini sign-in model")

replace_once(build,
    r'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$HERE/lib/bridge_dependencies.py"',
    r'sha256 "$lockfile"; sha256 "$pnpm_lockfile"; sha256 "$prefix/package-lock.json"; sha256 "$HERE/lib/rtbuild.py"; sha256 "$HERE/build-runtime.sh"; sha256 "$HERE/lib/bridge_dependencies.py"; sha256 "$HERE/lib/compaction_switch_route.py"; sha256 "$HERE/scripts/antigravity-oauth-token-store.mjs"; sha256 "$HERE/scripts/antigravity-oauth-adapter.mjs"; sha256 "$HERE/tests/smoke-antigravity-oauth-token-store.mjs"; sha256 "$HERE/tests/smoke-antigravity-oauth-adapter.mjs"; sha256 "$HERE/tests/smoke-compaction-switch-routing.mjs"; sha256 "$HERE/tests/smoke-antigravity-mcp-bridge.mjs"; sha256 "$HERE/tests/smoke-antigravity-acp-cancel.mjs"; sha256 "$HERE/tests/smoke-antigravity-reasoning.mjs"',
    "include ACP package and recipe in runtime identity")

replace_once(build,
    r'''"dshPatches":%s,"dshGoBridge":"%s"}' \
    "$runtime_version" "$abi" "$DSH_VERSION" "$NODE_VERSION" "$PNPM_VERSION" "$UBUNTU_VERSION" "$PROOT_VERSION" \
    "$(cat "$work/dsh-patches.json")" "$bridge_version")''',
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.8","antigravityCli":"1.5.27","compactionSwitchRoute":"gemini-destination-v1"}' \
    "$runtime_version" "$abi" "$DSH_VERSION" "$NODE_VERSION" "$PNPM_VERSION" "$UBUNTU_VERSION" "$PROOT_VERSION" \
    "$(cat "$work/dsh-patches.json")" "$bridge_version")''',
    "record ACP provider in runtime metadata")

replace_once(build,
    r'''"dshPatches":%s,"dshGoBridge":"%s","build":{"inputsSha256_12":"%s"''',
    r'''"dshPatches":%s,"dshGoBridge":"%s","antigravityAcp":"0.3.8","antigravityCli":"1.5.27","compactionSwitchRoute":"gemini-destination-v1","build":{"inputsSha256_12":"%s"''',
    "record ACP provider in runtime manifest")

replace_once(build,
    r'''  "${PY[@]}" patch-dsh --prefix "$prefix" --dsh-version "$DSH_VERSION" --target android --patches "$HERE/patches" \
    --out "$work/dsh-patches.json" --target-report "$work/dsh-patch-target.json" >&2''',
    r'''  "${PY[@]}" patch-dsh --prefix "$prefix" --dsh-version "$DSH_VERSION" --target android --patches "$HERE/patches" \
    --out "$work/dsh-patches.json" --target-report "$work/dsh-patch-target.json" >&2
  log "patching destination-aware Gemini compaction routing"
  python3 -I "$HERE/lib/compaction_switch_route.py" "$prefix"
  node --check "$prefix/node_modules/@deepseek-ai/dsh-compaction-basic/lib/index.js"
  node "$HERE/tests/smoke-compaction-switch-routing.mjs" "$prefix"''',
    "apply destination-aware Gemini compaction after the pinned DSH-Go patch chain")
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
                      # Antigravity CLI 1.5.26+ advertises HTTP MCP in default single-process ACP mode.
                      # Keep DSH tools behind the adapter's authenticated loopback HTTP bridge.
                      "        toolPolicy: bridge\n"
                      # Keep the adapter's pinned 110K default. The runtime patch below
                      # routes switch summaries through the destination Gemini model;
                      # if that auxiliary call fails, ACP's 180KB projection is fallback.
                      # Never inflate this value: ACP drops old rounds at its byte cap.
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
        "antigravityCli": v.get("antigravityCli"),
        "compactionSwitchRoute": v.get("compactionSwitchRoute"),''',
    "record official Antigravity CLI backend in runtime manifest")

replace_once(recipe,
    r'''    f("etc/apt/apt.conf.d/99dsh-app-proot",''',
    r'''    # A dedicated chat agent prevents the official agent harness from selecting
    # unrelated native file/shell/browser tools; DSH MCP tools are allow-listed per session.
    f("root/.gemini/config/agents/dsh-chat/agent.md",
      "---\n"
      "name: dsh-chat\n"
      "description: DSH Gemini chat agent without native tools.\n"
      "tools: []\n"
      "mainAgent: true\n"
      "subagent: false\n"
      "commandExecutionPolicy: off\n"
      "---\n"
      "Answer the user directly. Do not invoke built-in file, shell, browser, or other native tools. Use only MCP tools explicitly supplied by the DSH client when available and needed.\n",
      0o600)
    # Google ACP invokes xdg-open directly and ignores BROWSER. It runs inside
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
    r'''] + ["usr/local/bin/" + name for name in ("dsh", "node", "npm", "npx", "corepack", *PNPM_BINS, "xdg-open")] + ["root/.gemini/config/agents/dsh-chat/agent.md"]''',
    "include ACP browser and chat-agent files in generated engine paths")

engine_source = engine_upgrade.read_text(encoding="utf-8")
engine_marker = r'''    "usr/local/bin/corepack", "usr/local/bin/pnpm", "usr/local/bin/pnpx", "usr/local/bin/pn", "usr/local/bin/pnx",
)'''
if engine_marker in engine_source:
    replace_once(engine_upgrade,
        engine_marker,
        r'''    "usr/local/bin/corepack", "usr/local/bin/pnpm", "usr/local/bin/pnpx", "usr/local/bin/pn", "usr/local/bin/pnx",
    "usr/local/bin/xdg-open",
    "root/.gemini/config/agents/dsh-chat/agent.md",
)''',
        "include ACP browser shims in Android engine paths")
elif '"usr/local/bin/xdg-open"' in engine_source:
    if '"root/.gemini/config/agents/dsh-chat/agent.md"' not in engine_source:
        replace_once(engine_upgrade,
            '    "usr/local/bin/xdg-open",',
            '    "usr/local/bin/xdg-open",\n    "root/.gemini/config/agents/dsh-chat/agent.md",',
            "include DSH chat agent in existing Android engine paths")
    else:
        print("Android engine paths already include ACP browser and DSH chat agent")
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

    @Test fun geminiChatAgentIsIncludedInEngineUpgrade() {
        installed()
        val relative = "root/.gemini/config/agents/dsh-chat/agent.md"
        val rootfsAgent = File(base, "rootfs/$relative")
        val stagingAgent = File(base, "staging/$relative")
        rootfsAgent.parentFile.mkdirs()
        stagingAgent.parentFile.mkdirs()
        rootfsAgent.writeText("old chat agent")
        stagingAgent.writeText("new chat agent")

        EngineUpgrade(base, sync = {}).activate("new", spec)

        assertEquals("new chat agent", rootfsAgent.readText())
        assertEquals("new", File(base, "rootfs.version").readText())
        assertUsers()
    }

    @Test fun everyDirectorySyncFailureCanBeRetriedWithoutLosingEitherSystemOrPayload() {''',
    "test browser handoff shim survives Android engine upgrades")


# Keep OAuth completion commands alive for the official ACP browser-auth window.
# The ordinary unary RPC deadline is shorter than a full browser sign-in; allow
# these explicit commands a bounded 12-minute timeout without changing defaults.
replace_once(session_api,
    "  Future<CommandResult> executeCommand(String sessionId, String line) async {",
    "  Future<CommandResult> executeCommand(String sessionId, String line, {Duration? timeout}) async {",
    "allow explicit timeout for long-running OAuth slash commands")
replace_once(session_api,
    "      }, compact ? const Duration(minutes: 30) : null),",
    "      }, timeout ?? (compact ? const Duration(minutes: 30) : null)),",
    "preserve compact timeout while allowing OAuth timeout")

# Patch the exact pinned ACP package after npm has installed it in the runtime.
# This exposes a real human command, not a model prompt or a decorative label.
replace_once(build,
    r'''  [[ "$acp_got" == "0.3.8" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.8"''',
    r'''  [[ "$acp_got" == "0.3.8" ]] || die "installed dsh-antigravity-acp $acp_got != 0.3.8"
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/adapter.js" "$prefix/node_modules/dsh-antigravity-acp/dist/index.js" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js" <<'PY'
import pathlib, re, sys
adapter = pathlib.Path(sys.argv[1])
index = pathlib.Path(sys.argv[2])
source = adapter.read_text(encoding="utf-8")
marker = "    async resolveModel("
login = """    async beginLogin(signal) {
        const release = await this.acquire(signal);
        const client = this.controlClient;
        try {
            // Never infer authentication from an ACP model catalogue. Some
            // unauthenticated Antigravity sessions still expose configOptions.
            // Always ask the official oauth-personal flow; it either opens the
            // browser or completes immediately when Google already has a session.
            this.bindCatalogUpdates(client);
            const url = await client.beginLogin(signal);
            if (!url) {
                await client.finishLogin(signal);
                this.bindCatalogUpdates(client);
                const session = await client.newSession(signal, false);
                const discovered = modelCatalog(session);
                if (discovered.length > 0) this.pendingCatalog = discovered;
            }
            return url;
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
            const discovered = modelCatalog(session);
            if (discovered.length > 0) this.pendingCatalog = discovered;
            if (this.config.toolPolicy === 'bridge' &&
                discovered.length &&
                client.initializeResult?.agentCapabilities?.mcpCapabilities?.http) {
                this.controlClient = new AcpClient(this.config, this.runtime, this.warn);
                this.bindCatalogUpdates(this.controlClient);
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
login_start = source.index("    async beginLogin(signal) {")
login_end = source.index("    async finishLogin(signal) {", login_start)
login_body = source[login_start:login_end]
auth_call = login_body.find("client.beginLogin(signal)")
if auth_call < 0 or "newSession(signal, false)" in login_body[:auth_call]:
    raise SystemExit("Google login must invoke official oauth-personal before creating any ACP session")
print("ANTIGRAVITY_ACP_LOGIN_ALWAYS_AUTHENTICATES_OK")

resolve_old = """        if (signal?.aborted)
            throw aborted();
        const target = model === SERVER_DEFAULT ? this.config.defaultModel : model;
        return {
            provider,
            id: model,
            name: model === SERVER_DEFAULT
                ? 'Server default'
                : (this.catalog.find((m) => m.id === model)?.name ?? model),"""
resolve_new = """        if (signal?.aborted)
            throw aborted();
        const resolvedModel = this.serviceAccessVerified ? model : SERVER_DEFAULT;
        const target = resolvedModel === SERVER_DEFAULT ? this.config.defaultModel : resolvedModel;
        return {
            provider,
            // DSH requires resolveModel() to preserve the exact requested ID.
            // The stream path independently routes unverified requests to SERVER_DEFAULT.
            id: model,
            name: resolvedModel === SERVER_DEFAULT
                ? (this.serviceAccessVerified ? 'Server default' : 'Gemini — проверить доступ')
                : (this.catalog.find((m) => m.id === resolvedModel)?.name ?? resolvedModel),"""
if source.count(resolve_old) != 1:
    raise SystemExit(f"expected one ACP model resolver, found {source.count(resolve_old)}")
source = source.replace(resolve_old, resolve_new, 1)

constructor_old = """    constructor(config, runtime, warn = () => { }) {
        super();
        this.config = config;
        this.runtime = runtime;
        this.warn = warn;
        this.controlClient = new AcpClient(config, runtime, warn);
        this.tools = new ToolSessions(config, runtime, warn);
    }"""
constructor_new = """    constructor(config, runtime, warn = () => { }, onCatalogUpdated = () => { }) {
        super();
        this.config = config;
        this.runtime = runtime;
        this.warn = warn;
        this.onCatalogUpdated = onCatalogUpdated;
        this.serviceAccessVerified = false;
        this.pendingCatalog = [];
        this.controlClient = new AcpClient(config, runtime, warn);
        this.bindCatalogUpdates(this.controlClient);
        this.tools = new ToolSessions(config, runtime, warn);
    }"""
if source.count(constructor_old) != 1:
    raise SystemExit(f"expected one adapter constructor in {adapter}, found {source.count(constructor_old)}")
source = source.replace(constructor_old, constructor_new, 1)
method_marker = "    providerInfo(provider) {"
catalog_methods = """    bindCatalogUpdates(client) {
        client.onUpdate = (event) => this.handleCatalogUpdate(event);
    }
    handleCatalogUpdate(event) {
        if (event?.update?.sessionUpdate !== 'config_option_update') return false;
        const discovered = modelCatalog({ configOptions: event.update.configOptions });
        if (!discovered.length) return true;
        if (!this.serviceAccessVerified) {
            this.pendingCatalog = discovered;
            return true;
        }
        this.catalog = discovered;
        this.onCatalogUpdated?.();
        return true;
    }
"""
if source.count(method_marker) != 1:
    raise SystemExit(f"expected one providerInfo marker in {adapter}, found {source.count(method_marker)}")
source = source.replace(method_marker, catalog_methods + method_marker, 1)
update_old = """            client.onUpdate = (event) => {
                if (event.sessionId !== sessionId || done)
                    return;
                if (event.update.sessionUpdate === 'tool_call' ||"""
update_new = """            client.onUpdate = (event) => {
                if (event.sessionId !== sessionId)
                    return;
                this.warn('[ACP_DIAG] notification_received type=' + event.update.sessionUpdate +
                    ' contentType=' + (event.update.content?.type ?? 'none') +
                    ' textLength=' + (typeof event.update.content?.text === 'string' ? event.update.content.text.length : 0) +
                    ' done=' + done);
                if (this.handleCatalogUpdate(event))
                    return;
                if (done)
                    return;
                if (event.update.sessionUpdate === 'tool_call' ||"""
if source.count(update_old) != 1:
    raise SystemExit(f"expected one run update handler in {adapter}, found {source.count(update_old)}")
source = source.replace(update_old, update_new, 1)
finally_old = """            client.onUpdate = undefined;
            client.onPermission = undefined;"""
finally_new = """            this.bindCatalogUpdates(client);
            client.onPermission = undefined;"""
if source.count(finally_old) != 1:
    raise SystemExit(f"expected one ACP update cleanup in {adapter}, found {source.count(finally_old)}")
source = source.replace(finally_old, finally_new, 1)
stream_old = """            const session = client.takeUnusedSession() ?? (await client.newSession(options.signal));
            sessionId = session.sessionId;
            this.catalog = modelCatalog(session);
            const configOptions = await client.selectModel(session, options.model, options.signal);
            await client.selectThinkingLevel(session.sessionId, configOptions, options.reasoningEffort, options.signal);"""
stream_new = """            const session = client.takeUnusedSession() ?? (await client.newSession(options.signal));
            const sessionCatalog = modelCatalog(session);
            sessionId = session.sessionId;
            const selectedModel = this.serviceAccessVerified ? options.model : SERVER_DEFAULT;
            const configOptions = await client.selectModel(session, selectedModel, options.signal);
            await client.selectThinkingLevel(session.sessionId, configOptions, options.reasoningEffort, options.signal);"""
if source.count(stream_old) != 1:
    raise SystemExit(f"expected one ACP stream session selection in {adapter}, found {source.count(stream_old)}")
source = source.replace(stream_old, stream_new, 1)
if "await client.selectThinkingLevel(session.sessionId, configOptions, options.reasoningEffort, options.signal)" not in source:
    raise SystemExit("ACP 0.3.8 stream lost DSH reasoningEffort forwarding")
success_old = """            yield* mapper.end();
            // ACP usage_update reports current context occupancy, not per-call token billing.
            completed = stop === 'end_turn';"""
success_new = """            yield* mapper.end();
            if (stop === 'end_turn') {
                this.serviceAccessVerified = true;
                if (sessionCatalog.length) this.catalog = sessionCatalog;
                else if (this.pendingCatalog.length) this.catalog = this.pendingCatalog;
                this.pendingCatalog = [];
                this.onCatalogUpdated?.();
            }
            // ACP usage_update reports current context occupancy, not per-call token billing.
            completed = stop === 'end_turn';"""
if source.count(success_old) != 1:
    raise SystemExit(f"expected one ACP successful prompt boundary in {adapter}, found {source.count(success_old)}")
source = source.replace(success_old, success_new, 1)
list_models_replacement = """    async listModels(provider) {
        // ACP model options can arrive before Gemini service access is granted.
        // Do not expose them as available until a real prompt completes successfully.
        const visible = this.serviceAccessVerified
            ? [...this.catalog, ...this.config.models.map((id) => ({ id, name: id }))]
            : [];
        const entries = new Map(visible.map((model) => [
            model.id,
            { ...model, description: 'Official ACP backend with DSH tools through MCP' },
        ]));
        entries.set(SERVER_DEFAULT, {
            id: SERVER_DEFAULT,
            name: this.serviceAccessVerified ? 'Gemini — Server default' : 'Gemini — проверить доступ',
            description: this.serviceAccessVerified
                ? 'Uses the official Antigravity server default model'
                : 'Первый запрос проверит сохранённую сессию Google и доступ к Gemini. Модели появятся только после успешного ответа сервиса.',
        });
        return [...entries.values()].map((model) => ({
            ...model,
            provider,
            inputModalities: ['text'],
            reasoning: REASONING_META,
        }));
    }
"""
list_models_pattern = r"    async listModels\(provider\) \{\n.*?\n    \}\n(?=    async (?:beginLogin|login|resolveModel)\()"
source, list_models_count = re.subn(list_models_pattern, list_models_replacement, source, count=1, flags=re.S)
if list_models_count != 1:
    raise SystemExit(f"expected one final listModels replacement in {adapter}, found {list_models_count}")
if "client.newSession(this.lifetime.signal, false)" in source:
    raise SystemExit("Gemini listModels still starts ACP during catalogue refresh")
if "this.serviceAccessVerified" not in source or "Gemini — проверить доступ" not in source:
    raise SystemExit("Gemini service access gate missing from final adapter")
print("ANTIGRAVITY_GEMINI_ACCESS_GATE_OK")
prompt_old = """            const pending = client.prompt(sessionId, prompt, options.signal).then((result) => {
                stop = result.stopReason;
                done = true;
                wake?.();
            }, (failure) => {
                error = failure;
                done = true;
                wake?.();
            });"""
prompt_new = """            const pending = client.prompt(sessionId, prompt, options.signal).then((result) => {
                stop = result.stopReason;
                this.warn('[ACP_DIAG] prompt_resolved stop_reason=' + stop);
                done = true;
                wake?.();
            }, (failure) => {
                error = failure;
                const reason = failure && typeof failure === 'object'
                    ? (failure.code ?? failure.name ?? 'unknown')
                    : 'unknown';
                this.warn('[ACP_DIAG] prompt_failed reason=' + String(reason).replace(/[^A-Za-z0-9_.-]/g, '').slice(0, 80));
                done = true;
                wake?.();
            });"""
if source.count(prompt_old) != 1:
    raise SystemExit(f"expected one prompt promise in {adapter}, found {source.count(prompt_old)}")
source = source.replace(prompt_old, prompt_new, 1)
if '[ACP_DIAG] prompt_resolved stop_reason=' not in source or '[ACP_DIAG] prompt_failed reason=' not in source:
    raise SystemExit("prompt diagnostics were not inserted")
adapter.write_text(source, encoding="utf-8")
adapter.write_text(source, encoding="utf-8")
source = index.read_text(encoding="utf-8")
old = "import { AntigravityAcpAdapter } from './adapter.js';"
new = "import { AntigravityAcpAdapter } from './adapter.js';\nimport { AntigravityOAuthAdapter } from './oauth-adapter.js';"
if source.count(old) != 1:
    raise SystemExit(f"expected one ACP adapter import in {index}, found {source.count(old)}")
source = source.replace(old, new, 1)
old = "const adapter = new AntigravityAcpAdapter(resolved, ctx.subprocess, (message) => ctx.logger.warn(message));"
new = "const adapter = new AntigravityAcpAdapter(resolved, ctx.subprocess, (message) => ctx.logger.warn(message), () => ctx.emit('llm/adapters-updated'));"
if source.count(old) != 1:
    raise SystemExit(f"expected one Antigravity adapter construction in {index}, found {source.count(old)}")
source = source.replace(old, new, 1)
old = "export const inject = ['llm', 'subprocess'];"
new = "export const inject = ['llm', 'subprocess', 'commands'];"
if source.count(old) != 1:
    raise SystemExit(f"expected one adapter inject declaration, found {source.count(old)}")
source = source.replace(old, new, 1)
old = "    ctx.llm.registerAdapter([resolved.provider], adapter);"
new = """    ctx.llm.registerAdapter([resolved.provider], adapter);
    const oauthResolved = resolveConfig({ ...resolved, provider: 'antigravity-oauth' });
    const oauthAdapter = new AntigravityOAuthAdapter(oauthResolved, (message) => ctx.logger.warn(message));
    ctx.llm.registerAdapter(['antigravity-oauth'], oauthAdapter);
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-oauth-probe',
        description: 'Check direct Google OAuth access and available Gemini models without generating content',
        handler: async () => {
            try {
                const models = await oauthAdapter.listModels('antigravity-oauth');
                const status = oauthAdapter.diagnostics();
                ctx.emit('llm/adapters-updated');
                return {
                    kind: 'success',
                    text: 'Direct OAuth access OK; models=' + models.length +
                        '; currentTier=' + (status.currentTierId || 'unknown') +
                        '; paidTier=' + (status.paidTierId || 'unknown'),
                };
            }
            catch (error) {
                return { kind: 'error', text: error instanceof Error ? error.message : 'Direct Google OAuth probe failed.' };
            }
        },
    }), 'antigravity-oauth: direct account probe command');
    ctx.effect(() => ctx.commands.register({
        name: 'antigravity-login',
        description: 'Start Google sign-in for the official Gemini provider',
        handler: async ({ signal }) => {
            try {
                const url = await adapter.beginLogin(signal);
                if (!url) {
                    await adapter.listModels(resolved.provider);
                    ctx.emit('llm/adapters-updated');
                    return { kind: 'success', text: 'Google account session found; no new browser sign-in was performed. Gemini service access is not verified; models remain hidden until a successful response.' };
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
                return { kind: 'success', text: 'Google OAuth completed. Gemini service access is still unverified; models remain hidden until a successful response.' };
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
old = "    ctx.effect(() => () => adapter.dispose());"
new = """    ctx.effect(() => () => {
        void adapter.dispose();
        void oauthAdapter.dispose();
    });"""
if source.count(old) != 1:
    raise SystemExit(f"expected one adapter disposal hook in {index}, found {source.count(old)}")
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
                        'HOME', 'GEMINI_HOME', 'PATH', 'TMPDIR', 'BROWSER', 'LANG', 'LC_ALL',
                        'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'XDG_DATA_HOME',
                        'LD_LIBRARY_PATH', 'SSL_CERT_FILE', 'SSL_CERT_DIR', 'NODE_EXTRA_CA_CERTS', 'TZ',
                    ].filter((key) => typeof process.env[key] === 'string')
                      .map((key) => [key, process.env[key]])),
                    // ACP hands the Google URL to the private temp file; Flutter opens it.
                    DISPLAY: process.env.DISPLAY || ':0',
                    DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile,
                    // Keep the authorized Antigravity OAuth session in the CLI's
                    // private file store so a same-home DSH credential adapter can
                    // consume the refreshed credential without depending on OS keyring.
                    AGY_CLI_FORCE_FILE_TOKEN_STORAGE: '1',
                    AGY_CLI_DISABLE_AUTO_UPDATE: '1',
                    PYTHONUNBUFFERED: '1',
                },"""
if source.count(env_old) != 1:
    raise SystemExit(f"expected one ACP subprocess environment block, found {source.count(env_old)}")
source = source.replace(env_old, env_new, 1)
client.write_text(source, encoding="utf-8")
for path, marker in ((adapter, "async beginLogin(signal)"), (adapter, "async finishLogin(signal)"), (index, "antigravity-login-finish"), (index, "llm/adapters-updated")):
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
  python3 - "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/installer.js" "$prefix/node_modules/dsh-antigravity-acp/dist/config.js" "$prefix/node_modules/dsh-antigravity-acp/dist/index.js" "$prefix/node_modules/dsh-antigravity-acp/dist/adapter.js" "$prefix/node_modules/dsh-antigravity-acp/dist/mcp/sessions.js" "$prefix/node_modules/dsh-antigravity-acp/dist/mcp/bridge.js" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/errors.js" <<'PY'
import pathlib, sys

client_path, installer_path, config_path, index_path, adapter_path, sessions_path, bridge_path, errors_path = map(pathlib.Path, sys.argv[1:])

def once(path, old, new, label):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one marker in {path}, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# Use a restricted custom Antigravity agent for chat, and a per-session
# allow-list containing only the DSH MCP tool names for tool-bearing turns.
once(client_path,
    "    notify;\n    connection;\n",
    "    notify;\n    agentName;\n    connection;\n",
    "add ACP custom-agent selector")
once(client_path,
    "    constructor(config, runtime, notify = () => { }) {\n        this.config = config;\n        this.runtime = runtime;\n        this.notify = notify;\n    }",
    "    constructor(config, runtime, notify = () => { }, agentName) {\n        this.config = config;\n        this.runtime = runtime;\n        this.notify = notify;\n        this.agentName = agentName;\n    }",
    "store ACP custom-agent selector")
once(client_path,
    "argv: [command, ...serverArgs(this.config, command)],",
    "argv: [command, ...serverArgs(this.config, command), ...(this.agentName ? ['--agent', this.agentName] : [])],",
    "pass restricted agent name to official CLI")
once(adapter_path,
    "this.controlClient = new AcpClient(config, runtime, warn);",
    "this.controlClient = new AcpClient(config, runtime, warn, 'dsh-chat');",
    "use no-native-tools agent for ordinary Gemini chat")
once(adapter_path,
    "this.controlClient = new AcpClient(this.config, this.runtime, this.warn);",
    "this.controlClient = new AcpClient(this.config, this.runtime, this.warn, 'dsh-chat');",
    "preserve chat-only agent after MCP capability handoff")
once(adapter_path,
    "const borrowed = this.tools.borrowReadyClient();\n        const client = borrowed ?? this.client;",
    "const borrowed = undefined;\n        const client = this.client;",
    "ordinary chat must always use the no-tools agent, never a pooled MCP agent")

once(sessions_path,
    "import { randomUUID } from 'node:crypto';\n",
    "import { createHash, randomUUID } from 'node:crypto';\nimport { chmod, mkdir, writeFile } from 'node:fs/promises';\nimport { homedir } from 'node:os';\nimport { join } from 'node:path';\n",
    "add DSH MCP agent definition writer")
once(sessions_path,
    "import { DshMcpBridge } from './bridge.js';\n",
    "import { DshMcpBridge, mcpToolName } from './bridge.js';\n",
    "derive unique DSH MCP agent profiles")
once(sessions_path,
    "    takeClient() {\n        const client = this.borrowReadyClient() ?? new AcpClient(this.config, this.runtime, this.notify);\n        this.borrowedClients.delete(client); // An active Binding takes ownership synchronously.\n        return client;\n    }",
    "    async takeClient(agentName) {\n        for (const [client, timer] of this.idleClients) {\n            this.idleClients.delete(client);\n            clearTimeout(timer);\n            await this.track(client.dispose());\n            this.account(client);\n        }\n        return new AcpClient(this.config, this.runtime, this.notify, agentName);\n    }",
    "use a fresh process for each DSH MCP tool allow-list")
once(sessions_path,
    "        const client = this.takeClient();",
    "        const allowedTools = (o.tools ?? []).map((tool) => mcpToolName(tool.name)).sort();\n        const agentName = 'dsh-bridge-' + createHash('sha256').update(allowedTools.join('|')).digest('hex').slice(0, 12);\n        const client = await this.takeClient(agentName);",
    "await restricted DSH MCP client creation")
once(sessions_path,
    "        try {\n            await client.start(b.controller.signal);",
    "        try {\n            const agentDir = join(homedir(), '.gemini', 'config', 'agents', agentName);\n            await mkdir(agentDir, { recursive: true, mode: 0o700 });\n            const agentPath = join(agentDir, 'agent.md');\n            const agentText = [\n                '---',\n                'name: ' + agentName,\n                'description: DSH MCP-only agent for tools explicitly supplied by the DSH client.',\n                'tools: []',\n                'inheritMcp: true',\n                'mainAgent: true',\n                'subagent: false',\n                'commandExecutionPolicy: off',\n                '---',\n                'Use only DSH MCP tools supplied in this ACP session. Never call built-in file, shell, browser, or other native tools. If no DSH tool is needed, answer directly.',\n            ].join('\\n') + '\\n';\n            await writeFile(agentPath, agentText, { mode: 0o600 });\n            await chmod(agentPath, 0o600);\n            this.notify('[ACP_DIAG] dsh_agent_ready toolCount=' + allowedTools.length);\n            await client.start(b.controller.signal);",
    "write a strict DSH MCP-only custom agent before ACP starts")
once(bridge_path,
    "    owns(call) {\n        const meta = call._meta?.mcp;\n        if (!meta || typeof meta !== 'object')\n            return false;\n        const { server, tool } = meta;\n        return server === 'dsh-bridge' && this.tools.some((t) => t.mcpName === tool);\n    }",
    "    owns(call) {\n        const meta = call._meta?.mcp;\n        if (meta && typeof meta === 'object') {\n            const { server, tool } = meta;\n            return server === 'dsh-bridge' && this.tools.some((t) => t.mcpName === tool);\n        }\n        // ACP agents may preserve the MCP tool name but omit optional _meta.\n        // The bridge uses a unique, hashed name, so exact catalogue matching is safe.\n        const candidate = typeof call.name === 'string' ? call.name : call.title;\n        return typeof candidate === 'string' && this.tools.some((t) => t.mcpName === candidate);\n    }",
    "accept exact DSH MCP tool names when ACP omits optional origin metadata")

once(client_path,
    "import { mkdtemp, rm } from 'node:fs/promises';\n",
    "import { mkdtemp, readFile, rm, unlink } from 'node:fs/promises';\n",
    "add private OAuth URL file reader")
once(client_path,
    "      this.cwd = cwd;\n",
    "      this.cwd = cwd;\n      this.browserUrlFile = join(this.cwd, 'browser-url.txt');\n      await unlink(this.browserUrlFile).catch(() => {});\n",
    "create private Google browser URL handoff file")
once(client_path,
    "    async reset() {\n        if (this.stopping)\n            return this.stopping;\n",
    "    async reset() {\n        if (this.stopping)\n            return this.stopping;\n        this.loginController?.abort();\n        this.loginController = undefined;\n        this.pendingAuthentication = undefined;\n        if (this.browserUrlFile) await unlink(this.browserUrlFile).catch(() => {});\n",
    "abort and clean pending ACP login")

# A diagnostic code is an enum-like code only. Never log exception messages,
# causes, paths, stderr, OAuth URLs, headers, or environment contents.
client_source = client_path.read_text(encoding="utf-8")
legacy_models_import = "import { modelOption, selectValues } from '../models.js';\n"
reasoning_models_import = "import { modelOption, selectValues, thoughtLevelOption } from '../models.js';\n"
if client_source.count(legacy_models_import) == 1:
    client_source = client_source.replace(legacy_models_import, reasoning_models_import, 1)
elif client_source.count(reasoning_models_import) != 1:
    raise SystemExit("unexpected ACP models import; thought_level support must be preserved")
if "function diagnosticCode(error)" in client_source:
    raise SystemExit("ACP diagnostic classifier was already injected")
diagnostic_helper = """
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
"""
client_source = client_source.replace(reasoning_models_import, reasoning_models_import + diagnostic_helper, 1)
client_path.write_text(client_source, encoding="utf-8")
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
    lastCancelFailure;
    browserFallbackTimer;
""",
    "add ACP diagnostic state")
once(client_path,
    """            try {
                await this.bounded(this.connection.agent.notify(methods.agent.session.cancel, { sessionId }), this.config.cancelGraceMs);
            }
            catch {
                /* reset owns cleanup */
            }""",
    """            try {
                await this.bounded(this.connection.agent.notify(methods.agent.session.cancel, { sessionId }), this.config.cancelGraceMs);
            }
            catch (error) {
                this.lastCancelFailure = 'ACP_CANCEL_FAILED';
                this.notify('[ACP_DIAG] cancel_failed code=ACP_CANCEL_FAILED reason=' + diagnosticCode(error));
                /* reset owns cleanup; never replace the original abort/error */
            }""",
    "record only actual ACP cancellation-notification failures")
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
                                    // The guest shim queues the URL for Flutter; it does not start Android activities.
                                    DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile,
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
        this.lastCancelFailure = undefined;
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
      this.browserUrlFile = join(this.cwd, 'browser-url.txt');
      await unlink(this.browserUrlFile).catch(() => {});
            this.child = this.runtime.spawn({""",
    """            this.cwd = cwd;
      this.browserUrlFile = join(this.cwd, 'browser-url.txt');
      await unlink(this.browserUrlFile).catch(() => {});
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
            const pending = this.pendingAuthentication;
            if (pending) {
                const authenticated = await Promise.race([
                    pending.then(() => true),
                    new Promise((resolve) => setTimeout(() => resolve(false), 100)),
                ]);
                if (authenticated) {
                    this.lastStage = 'authenticated_without_browser';
                    this.notify('[ACP_DIAG] stage=authenticated_without_browser');
                    return undefined;
                }
            } else {
                await new Promise((resolve) => setTimeout(resolve, 100));
            }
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
            cancelFailure: this.lastCancelFailure ?? null,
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
# ACP 0.3.8 already pins the official ACP 1.5.2 archive SHA-256 values and
# verifies downloaded bytes before extraction. Keep that upstream integrity
# implementation intact; this runtime uses the bundled official CLI with
# autoInstall:false, so the package fallback installer is not on the hot path.
installer_source = installer_path.read_text(encoding="utf-8")
if "OFFICIAL_SHA256" not in installer_source or "hash.digest('hex')" not in installer_source:
    raise SystemExit("ACP 0.3.8 official-server SHA-256 verification is missing")
print("ANTIGRAVITY_UPSTREAM_INSTALLER_SHA256_OK")


# The adapter already reports aggregate counters; include the detailed client
# snapshot without exposing any path, environment value, prompt or credential.
adapter_path = index_path.parent / "adapter.js"

adapter_source = adapter_path.read_text(encoding="utf-8")
adapter_catch = """        catch (error) {
            await client.reset();
            throw classify(error);
        }
        finally {"""
adapter_catch_replacement = """        catch (error) {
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
        finally {"""
if adapter_source.count(adapter_catch) != 2:
    raise SystemExit(f"preserve Google login failure across cleanup: expected two login catch blocks, found {adapter_source.count(adapter_catch)}")
adapter_path.write_text(adapter_source.replace(adapter_catch, adapter_catch_replacement), encoding="utf-8")
once(errors_path,
    """        if (error.code === -32601)
            return acpError('The official ACP server does not support the requested method. Check its version.', 'ACP_METHOD_UNSUPPORTED');
        return acpError(`Official ACP server returned JSON-RPC error ${error.code}.`, 'ACP_RPC_ERROR');""",
    """        if (error.code === -32601)
            return acpError('The official ACP server does not support the requested method. Check its version.', 'ACP_METHOD_UNSUPPORTED');
        // Classify only known backend conditions. Never surface raw RPC details,
        // which may contain account identifiers, URLs, or other sensitive data.
        let details = String(error.message ?? '');
        try {
            details += ' ' + JSON.stringify(error.data ?? {});
        }
        catch {
            // A non-serializable RPC payload is ignored; the generic error remains safe.
        }
        const normalized = details.toLowerCase();
        if (/individual quota reached|(?:quota|usage limit).{0,100}(?:exhausted|reached|exceeded)/i.test(normalized))
            return acpError('Google Antigravity weekly usage quota is exhausted. Google AI Plus shares the weekly baseline quota with the Free tier; wait for the quota reset before retrying.', 'ACP_QUOTA_EXHAUSTED');
        if (/location.{0,120}(?:not eligible|not supported|unsupported)|(?:not eligible|not supported).{0,120}location|location_not_eligible/i.test(normalized))
            return acpError('Google Antigravity reports that the detected location is not eligible for this service. DSH cannot override Google location eligibility; if Google is detecting your location incorrectly, resolve it through official Google support.', 'ACP_LOCATION_NOT_ELIGIBLE');
        return acpError(`Official ACP server returned JSON-RPC error ${error.code}.`, 'ACP_RPC_ERROR');""",
    "classify Google quota and location errors without exposing raw RPC details")

once(adapter_path,
    """            idleToolProcesses: this.tools.idle,
        };""",
    """            idleToolProcesses: this.tools.idle,
            client: this.client.diagnostics(),
        };""",
    "expose ACP client diagnostics")

oauth_adapter_path = adapter_path.parent / "oauth-adapter.js"
for path, marker in (
    (oauth_adapter_path, 'export class AntigravityOAuthAdapter'),
    (oauth_adapter_path, 'getAntigravityAccessToken'),
    (client_path, '[ACP_DIAG] failure stage='),
    (client_path, "'BROWSER'"),
    (client_path, "'HOME', 'PATH', 'TMPDIR'"),
    (client_path, "DISPLAY: process.env.DISPLAY || ':0'"),
    (client_path, "DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile"),
    (client_path, "async beginLogin(signal)"),
    (client_path, "async waitForBrowserUrl(signal)"),
    (client_path, "async finishLogin(signal)"),
    (client_path, "browser_url_received"),
    (client_path, "PYTHONUNBUFFERED: '1'"),
    (client_path, "AGY_CLI_DISABLE_AUTO_UPDATE: '1'"),
    (client_path, "AGY_CLI_FORCE_FILE_TOKEN_STORAGE: '1'"),
    (client_path, 'this.lastExit = {'),
    (client_path, '[ACP_DIAG] process_exit'),
    (client_path, 'diagnostics()'),
    (client_path, 'ACP_CANCEL_FAILED'),
    (client_path, "cancelFailure: this.lastCancelFailure ?? null"),
    (client_path, '[ACP_DIAG] cancel_failed code=ACP_CANCEL_FAILED'),
    (sessions_path, 'reasoningEffort: o.reasoningEffort ?? null'),
    (sessions_path, 'await client.selectThinkingLevel(session.sessionId, configOptions, o.reasoningEffort, b.controller.signal)'),
    (sessions_path, 'if (b.cleanup)'),
    (sessions_path, 'pending.resolve(unavailable())'),
    (sessions_path, 'b.trustedAcpIds.add(u.toolCallId)'),
    (sessions_path, 'b.trustedAcpIds.has(u.toolCallId)'),
    (sessions_path, "this.deadline(b, this.config.toolTimeoutMs, 'ACP_TOOL_TIMEOUT')"),
    (bridge_path, 'this.onCall({'),
    (installer_path, 'OFFICIAL_SHA256'),
    (installer_path, "hash.digest('hex')"),
    (config_path, 'default(3600000)'),
    (adapter_path, 'client: this.client.diagnostics()'),
    (errors_path, 'ACP_QUOTA_EXHAUSTED'),
    (errors_path, 'ACP_LOCATION_NOT_ELIGIBLE'),
    (adapter_path, '[ACP_DIAG] notification_received type='),
    (adapter_path, '[ACP_DIAG] prompt_resolved stop_reason='),
    (adapter_path, '[ACP_DIAG] prompt_failed reason='),
    (adapter_path, 'const url = await client.beginLogin(signal);'),
    (client_path, 'authenticated_without_browser'),
    (index_path, 'Google account session found; no new browser sign-in was performed. Gemini service access is not verified; models remain hidden until a successful response.'),
    (index_path, 'Google OAuth completed. Gemini service access is still unverified; models remain hidden until a successful response.'),
    (index_path, 'AntigravityOAuthAdapter'),
    (index_path, "ctx.llm.registerAdapter(['antigravity-oauth'], oauthAdapter)"),
    (index_path, 'antigravity-oauth-probe'),
):
    if marker not in path.read_text(encoding="utf-8"):
        raise SystemExit(f"missing ACP diagnostics marker {marker} in {path}")
print("ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK")
PY
''',
    "add full ACP install, spawn and OAuth diagnostics")

replace_once(build,
    'print("ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK")\nPY\n',
    r'''print("ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK")
PY
  cp "$HERE/scripts/antigravity-oauth-token-store.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-token-store.js"
  cp "$HERE/scripts/antigravity-oauth-adapter.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-adapter.js"
find "$prefix/node_modules/dsh-antigravity-acp/dist" -type f \( -name '*.js' -o -name '*.mjs' \) -print0 | xargs -0 -n1 node --check
  node --input-type=module -e "await import('file://$prefix/node_modules/dsh-antigravity-acp/dist/index.js'); console.log('ANTIGRAVITY_ACP_MODULE_IMPORT_OK')"
  node "$HERE/tests/smoke-antigravity-acp-cancel.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js"
  node "$HERE/tests/smoke-antigravity-reasoning.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js"
  node "$HERE/tests/smoke-antigravity-error-classification.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/errors.js"
  node --check "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-token-store.js"
  node --check "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-adapter.js"
  node "$HERE/tests/smoke-antigravity-oauth-token-store.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-token-store.js"
  node "$HERE/tests/smoke-antigravity-oauth-adapter.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/oauth-adapter.js"
  node "$HERE/tests/smoke-antigravity-oauth-file-store.mjs" "$prefix/node_modules/dsh-antigravity-acp/dist/acp/client.js"
  node --input-type=module - "$prefix/node_modules/dsh-antigravity-acp/dist/index.js" <<'NODE'
const { AntigravityAcpAdapter, Config } = await import('file://' + process.argv[2]);
let updates = 0;
const config = Config({ command: '/bin/true', autoInstall: false, toolPolicy: 'text-only' });
if (config.contextWindow !== 110000) {
  throw new Error('Antigravity default context window drifted from the reviewed 110K prompt budget');
}
const adapter = new AntigravityAcpAdapter(config, { spawn() { throw new Error('unexpected ACP process spawn'); } }, () => {}, () => { updates++; });
if (typeof adapter.beginLogin !== 'function' || typeof adapter.finishLogin !== 'function') {
  throw new Error('two-phase Google login methods are missing after final model gate patch');
}
console.log('ANTIGRAVITY_TWO_PHASE_LOGIN_METHODS_OK');
const beforeVerification = await adapter.listModels(config.provider);
if (beforeVerification.length !== 1 ||
    beforeVerification[0].id !== 'server-default' ||
    beforeVerification[0].name !== 'Gemini — проверить доступ') {
  throw new Error('unverified ACP model options were exposed to DSH');
}
const unresolved = await adapter.resolveModel(config.provider, 'gemini-4-hydrogen-high');
if (unresolved.context?.contextWindow !== 110000) {
  throw new Error('Antigravity default context budget was not propagated to DSH');
}
if (unresolved.id !== 'gemini-4-hydrogen-high') {
  throw new Error('resolveModel did not preserve the exact DSH-requested model ID');
}
const unresolvedBase = await adapter.resolveModel(config.provider, 'gemini-4-hydrogen');
if (unresolvedBase.id !== 'gemini-4-hydrogen') {
  throw new Error('legacy persisted Gemini model ID was not preserved exactly');
}
if (unresolved.name !== 'Gemini — проверить доступ' ||
    unresolvedBase.name !== 'Gemini — проверить доступ') {
  throw new Error('unverified Gemini route did not retain the access-check label');
}
adapter.client.onUpdate({
  sessionId: 'test-session',
  update: {
    sessionUpdate: 'config_option_update',
    configOptions: [{
      id: 'model',
      category: 'model',
      type: 'select',
      options: [{ value: 'gemini-4-hydrogen-high', name: 'Gemini 4 Hydrogen High' }],
    }],
  },
});
const stillUnverified = await adapter.listModels(config.provider);
if (updates !== 0 || stillUnverified.some((model) => model.id === 'gemini-4-hydrogen-high')) {
  throw new Error('provisional config_option_update became visible before a successful prompt');
}
adapter.serviceAccessVerified = true;
adapter.client.onUpdate({
  sessionId: 'test-session',
  update: {
    sessionUpdate: 'config_option_update',
    configOptions: [{
      id: 'model',
      category: 'model',
      type: 'select',
      options: [{ value: 'gemini-4-hydrogen-high', name: 'Gemini 4 Hydrogen High' }],
    }],
  },
});
const models = await adapter.listModels(config.provider);
if (updates !== 1 || !models.some((model) => model.id === 'gemini-4-hydrogen-high')) {
  throw new Error('verified ACP config_option_update did not reach DSH model catalogue');
}
await adapter.dispose();
console.log('ANTIGRAVITY_CONFIG_OPTION_UPDATE_OK');
NODE
''',
    "run Gemini access-gating smoke test after adapter patch")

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

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r24}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r25}"',
    "bump cached Google authentication handling revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r25}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r26}"',
    "bump ACP config option model update revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r26}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r27}"',
    "bump Gemini service-access verification revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r27}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r28}"',
    "bump final Gemini listModels patch revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r28}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r31}"',
    "bump destination-aware Gemini compaction routing revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r31}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r33}"',
    "bump Gemini native-tool isolation revision")

replace_once(build,
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r33}"',
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r34}"',
    "bump ACP 0.3.8 runtime revision")

# The model picker calls the command directly through DSH's commands/execute
# RPC. A new chat gets a blank DSH session first, giving the command an Agent.
model_sheet = root / "app/lib/ui/chat/model_sheet.dart"
replace_once(model_sheet,
    "import '../../state/models_state.dart';\n",
    "import '../../state/connection_state.dart';\nimport '../../state/hosts_state.dart';\nimport '../../state/models_state.dart';\n",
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
      final result = await client.executeCommand(sessionId, '/antigravity-login', timeout: const Duration(minutes: 12));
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
        final finish = await client.executeCommand(sessionId, '/antigravity-login-finish', timeout: const Duration(minutes: 12));
        if (!finish.success) {
          throw StateError(finish.text ?? 'Google не завершил авторизацию.');
        }
      } else if (!commandText.toLowerCase().contains('account session found')) {
        throw StateError(commandText.isEmpty ? 'Google не вернул ссылку для входа.' : commandText);
      }
      if (!mounted) return;
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(
          content: Text(
            commandText.toLowerCase().contains('account session found')
                ? 'Сохранённая сессия Google найдена. Новый браузерный вход не выполнялся. Доступ к Gemini не подтверждён.'
                : 'Google-вход завершён. Доступ к Gemini проверится при первом запросе.',
          ),
        ),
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
                model.id == 'server-default' && (model.name == 'Gemini — проверить доступ' || model.name == 'Gemini — войти через Google')))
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
              label: Text(_googleLoginBusy ? 'Проверяем Google…' : 'Проверить Google'),
            ),
          ),
        Padding(
""",
    "show real Google sign-in button for unauthenticated Gemini")

ast.parse(recipe.read_text(encoding="utf-8"))
build_text = build.read_text(encoding="utf-8")
for marker in (
    'RUNTIME_REVISION:-r34',
    'dannndouglas/dsh-antigravity-acp.git#62be14f86eef3f3805fdb1dee86072eec6faf5fa',
    'ACP_CANCEL_FAILED',
    'await client.selectThinkingLevel(session.sessionId, configOptions, options.reasoningEffort, options.signal)',
    'ANTIGRAVITY_ACP_LOGIN_COMMAND_OK',
    'await adapter.beginLogin(signal)',
    'await adapter.finishLogin(signal)',
    'ANTIGRAVITY_ACP_LOGIN_ALWAYS_AUTHENTICATES_OK',
    'oauth_url_emitted',
    'browser_url_received',
    'async login(signal)',
    'async beginLogin(signal)',
    'async waitForBrowserUrl(signal)',
    'async finishLogin(signal)',
    'DSH_ACP_BROWSER_URL_FILE: this.browserUrlFile',
    'adapter.listModels(resolved.provider)',
    'antigravity-login',
    'antigravity-login-finish',
    'antigravity-login-cancel',
    'ACP_DIAG',
    'config_option_update',
    'ANTIGRAVITY_CONFIG_OPTION_UPDATE_OK',
    'ANTIGRAVITY_GEMINI_ACCESS_GATE_OK',
    'ANTIGRAVITY_ACP_FULL_DIAGNOSTICS_OK',
    'compactionSwitchRoute',
    'compaction_switch_route.py',
    'smoke-compaction-switch-routing.mjs',
):
    if marker not in build_text:
        raise SystemExit(f"missing login integration marker: {marker}")
ui_text = model_sheet.read_text(encoding="utf-8")
for marker in ('/antigravity-login', '/antigravity-login-finish', 'DSH_BROWSER_URL:', 'urlOpenerProvider', 'Проверить Google', 'activeConnectionProvider', "timeout: const Duration(minutes: 12)"):
    if marker not in ui_text:
        raise SystemExit(f"missing model-picker login marker: {marker}")


# On Android, inAppBrowserView may return false without throwing when
# Custom Tabs cannot be resolved. Treat false as a signal to try the external
# browser too; otherwise Google OAuth silently never opens.
hosts_state = root / "app/lib/state/hosts_state.dart"
replace_once(hosts_state,
    """    try {
      return await launchUrl(url, mode: LaunchMode.inAppBrowserView);
    } catch (_) {
      return launchUrl(url, mode: LaunchMode.externalApplication);
    }""",
    """    try {
      final opened = await launchUrl(url, mode: LaunchMode.inAppBrowserView);
      if (opened) return true;
    } catch (_) {
      // Fall through to the external browser if Custom Tabs cannot open.
    }
    return launchUrl(url, mode: LaunchMode.externalApplication);""",
    "fall back to external browser when Custom Tabs returns false")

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
      final result = await client.executeCommand(sessionId, '/antigravity-login', timeout: const Duration(minutes: 12));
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
        final finish = await client.executeCommand(sessionId, '/antigravity-login-finish', timeout: const Duration(minutes: 12));
        if (!finish.success) {
          throw StateError(finish.text ?? 'Google не завершил авторизацию.');
        }
      } else if (!commandText.toLowerCase().contains('account session found')) {
        throw StateError(commandText.isEmpty ? 'Google не вернул ссылку для входа.' : commandText);
      }
      if (!mounted) return;
      ref.invalidate(modelCatalogProvider);
      ScaffoldMessenger.maybeOf(context)?.showSnackBar(
        SnackBar(
          content: Text(
            commandText.toLowerCase().contains('account session found')
                ? 'Сохранённая сессия Google найдена. Новый браузерный вход не выполнялся. Доступ к Gemini не подтверждён.'
                : 'Google-вход завершён. Доступ к Gemini проверится при первом запросе.',
          ),
        ),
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

for path in (model_sheet, providers_page):
    ui_text = path.read_text(encoding="utf-8")
    for marker in ("account session found", "Доступ к Gemini не подтверждён.", "/antigravity-login", "/antigravity-login-finish", "timeout: const Duration(minutes: 12)"):
        if marker not in ui_text:
            raise SystemExit(f"missing Gemini login status/timeout marker {marker} in {path}")
    if ui_text.count("Доступ к Gemini не подтверждён.") != 1:
        raise SystemExit(f"Google OAuth completion must not be presented as confirmed Gemini entitlement in {path}")
    if any(claim in ui_text.lower() for claim in ("подписка google ai plus активирована", "доступ google ai plus подтверждён")):
        raise SystemExit(f"Google account OAuth must not claim Google AI Plus entitlement before a successful inference in {path}")
hosts_text = hosts_state.read_text(encoding="utf-8")
if "if (opened) return true;" not in hosts_text or "LaunchMode.externalApplication" not in hosts_text:
    raise SystemExit("Google browser opener must fall back when Custom Tabs returns false")

ast.parse(recipe.read_text(encoding="utf-8"))
session_api_text = session_api.read_text(encoding="utf-8")
for marker in ("Duration? timeout", "timeout ?? (compact ? const Duration(minutes: 30) : null)"):
    if marker not in session_api_text:
        raise SystemExit(f"missing long-running OAuth RPC timeout marker: {marker}")
build_text = build.read_text(encoding="utf-8")
for marker in (
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r34}"',
    'dannndouglas/dsh-antigravity-acp.git#62be14f86eef3f3805fdb1dee86072eec6faf5fa',
    'sha256 "$prefix/package-lock.json"',
    'agy_cli_version=1.5.27',
    'agy_cli_sha256=',
    '"antigravityCli":"1.5.27"',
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