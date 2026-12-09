# R33 runtime-only validation run 680 passed; the next gated artifact is the final ARM64 APK.
#!/usr/bin/env python3
"""Guard Gemini model identity and R33 restricted Gemini MCP agent before final APK release."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
patch = root / "scripts" / "apply-antigravity-acp.py"
source = patch.read_text(encoding="utf-8")

match = re.search(r'resolve_new = """(.*?)"""', source, re.S)
if not match:
    raise SystemExit("Antigravity resolveModel replacement block is missing")
resolver = match.group(1)

if not re.search(r"^\s*id: model,\s*$", resolver, re.M):
    raise SystemExit("resolveModel must preserve the exact model ID requested by DSH")
if re.search(r"^\s*id: resolvedModel,\s*$", resolver, re.M):
    raise SystemExit("resolveModel must not return SERVER_DEFAULT as a replacement model ID")
if "const resolvedModel = this.serviceAccessVerified ? model : SERVER_DEFAULT;" not in resolver:
    raise SystemExit("unverified requests must still resolve internally to the safe server-default route")
if "const target = resolvedModel === SERVER_DEFAULT ? this.config.defaultModel : resolvedModel;" not in resolver:
    raise SystemExit("context-window lookup must follow the actual internal target model")
if "const selectedModel = this.serviceAccessVerified ? options.model : SERVER_DEFAULT;" not in source:
    raise SystemExit("stream must continue routing unverified requests to SERVER_DEFAULT")
if '"        toolPolicy: bridge\\n"' not in source:
    raise SystemExit("Cordis integration must enable the authenticated DSH HTTP MCP bridge")
if "toolPolicy: text-only" in source:
    raise SystemExit("Cordis integration must not leave Gemini on the text-only tool-less route")
if "local agy_cli_version=1.5.27" not in source:
    raise SystemExit("runtime recipe must pin Antigravity CLI 1.5.27 or newer HTTP MCP support")
if 'RUNTIME_REVISION="${RUNTIME_REVISION:-r33}"' not in source:
    raise SystemExit("Gemini native-tool isolation must produce R33 for Android engine upgrade")
if "allowedTools.map((name) => '  - ' + name)" in source or "allowedTools.length ? ['tools:'" in source:
    raise SystemExit("DSH MCP tool names must never be placed in Antigravity native tools allowlist")
if "GitHub release API did not provide a SHA-256 digest" not in source:
    raise SystemExit("official Antigravity CLI archive must be verified against GitHub's published SHA-256 digest")
if 'agy_api_auth=(-H "Authorization: Bearer ${GITHUB_TOKEN}")' not in source:
    raise SystemExit("runtime release digest lookup must use the scoped GitHub Actions token when available")
if 'smoke-antigravity-mcp-bridge.mjs' not in source:
    raise SystemExit("runtime recipe must execute the HTTP MCP bridge smoke test")
for marker in (
    "tools: []",
    "name: dsh-chat",
    "mainAgent: true",
    "commandExecutionPolicy: off",
    "new AcpClient(config, runtime, warn, 'dsh-chat')",
    "new AcpClient(this.config, this.runtime, this.warn, 'dsh-chat')",
    "const borrowed = undefined;\\n        const client = this.client;",
    "ordinary chat must always use the no-tools agent, never a pooled MCP agent",
    "root/.gemini/config/agents/dsh-chat/agent.md",
    "new AcpClient(this.config, this.runtime, this.notify, agentName)",
    "'tools: []'",
    "'inheritMcp: true'",
    "const agentName = 'dsh-bridge-' + createHash('sha256')",
    "map((tool) => mcpToolName(tool.name)).sort()",
    "agents', agentName",
    "import { DshMcpBridge, mcpToolName } from './bridge.js';",
    "return typeof candidate === 'string' && this.tools.some((t) => t.mcpName === candidate)",
    "const candidate = typeof call.name === 'string' ? call.name : call.title",
):
    if marker not in source:
        raise SystemExit(f"missing Gemini native-tool isolation marker: {marker}")
if 'sha256 "$HERE/tests/smoke-antigravity-mcp-bridge.mjs"' not in source:
    raise SystemExit("runtime recipe identity must include the HTTP MCP bridge smoke test")
if not (root / "tests" / "smoke-antigravity-mcp-bridge.mjs").is_file():
    raise SystemExit("HTTP MCP bridge end-to-end smoke test is missing")
smoke = root / "scripts" / "smoke-agy-acp.mjs"
smoke_text = smoke.read_text(encoding="utf-8")
if "mcpCapabilities?.http !== true" not in smoke_text:
    raise SystemExit("official ACP smoke must require HTTP MCP capability")
if "['acp', '--agent', 'dsh-chat']" not in smoke_text or "tools: []" not in smoke_text:
    raise SystemExit("official ACP smoke must launch the restricted DSH chat agent")
if "const bridgeAgentName = 'dsh-bridge-smoke'" not in smoke_text or "AGY_ACP_DSH_BRIDGE_AGENT_OK" not in smoke_text:
    raise SystemExit("official ACP smoke must accept the DSH MCP-only profile with no native tools")
bridge_smoke = (root / "tests" / "smoke-antigravity-mcp-bridge.mjs").read_text(encoding="utf-8")
if "bridge.owns({ name: bridge.tools[0].mcpName })" not in bridge_smoke:
    raise SystemExit("MCP bridge smoke must test ACP tool-name fallback when _meta is absent")
for model_id in ("gemini-4-hydrogen", "gemini-4-hydrogen-high"):
    if f"unresolved{'Base' if model_id == 'gemini-4-hydrogen' else ''}.id !== '{model_id}'" not in source:
        raise SystemExit(f"embedded ACP smoke test does not guard exact model ID {model_id}")

print("ANTIGRAVITY_EXACT_MODEL_AND_HTTP_MCP_CONTRACT_OK")
