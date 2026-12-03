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
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r16}"',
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

ast.parse(recipe.read_text(encoding="utf-8"))
build_text = build.read_text(encoding="utf-8")
for marker in (
    r'RUNTIME_REVISION="${RUNTIME_REVISION:-r16}"',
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
