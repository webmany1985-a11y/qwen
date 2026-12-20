#!/usr/bin/env python3
"""Priority and dependency-aware export of redacted official ChatGPT APK sources."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import hashlib
import re
import sys

sys.path.insert(0, str(Path(".github/scripts").resolve()))
from chatgpt_apk_redaction import redact_text

SOURCE_ROOTS = sorted(Path("audit/decompiled").glob("*/sources"))
OUTPUT_ROOT = Path("audit/auth-sources")

HIGH = re.compile(
    r"(?i)auth\.openai\.com|api/accounts/authorize|oauth/token|app_hash|"
    r"_preauth_playintegrity|_playintegrity|X-Sentinel-Payload|"
    r"resume_sse_endpoint|subscribe_ws_topic|ChatGPT-Account-ID|"
    r"backend-api/f/conversation|backend-api/conversation|"
    r"WebRedirectActivity|WebAuthenticationActivity|"
    r"ConversationStreamingService|PlayIntegrityTokenGenerator|"
    r"ConversationIntegrityTokenGenerator|rate-limit-reset-credits/consume|"
    r"wham/usage|auth_session_logging_id|DeviceIntegrityService|"
    r"DeviceIntegrityRequest|DeviceIntegrityNativeModuleFactoryImpl|"
    r"AuthenticatedValdiApiService|OAIAPIRequest"
)
MEDIUM = re.compile(
    r"(?i)client[_-]?id|redirect[_-]?uri|code[_-]?challenge|code[_-]?verifier|"
    r"DPoP|StandardIntegrity|IntegrityToken|requestHash|cloudProjectNumber|"
    r"Authorization|Bearer |Cookie|Set-Cookie|ChatGPT-Account-Id|"
    r"conversation_id|parent_message_id|message_id|model_slug|"
    r"rate.?limit|usage.?limit|resetAfterSeconds|dailyUsageBuckets|"
    r"response\.completed|SSE|EventSource|backend-api|backend-anon"
)
PACKAGE_PREFIXES = (
    "com/openai/auth/",
    "com/openai/network/",
    "com/openai/integrity/",
    "com/openai/feature/auth/",
    "com/openai/feature/conversations/",
    "com/openai/feature/conversation/",
    "com/openai/feature/valdiapphost/",
    "com/openai/valdi/integrity/",
    "com/openai/valdi/oai/platform/",
    "com/openai/valdi/crypto/",
)
EXACT_CLASSES = {
    "t9h", "bg8", "xep0", "md8", "py2", "t651", "pdd0", "z58",
    "dng", "gax", "zp",
    "mmp0", "whk0", "gjk0", "rg8", "zsq0", "vdp0", "ci8", "di8",
    "z68", "m5j1", "r6j1", "s6j1", "uaw", "q7j1", "ob8", "v6j1",
    "z5j1", "w4k0", "vmd", "x9e", "dgt", "oy2", "ejk0", "qb8",
    "DeviceIntegrityService", "DeviceIntegrityRequest",
    "DeviceIntegrityResponse", "DeviceIntegrityTask",
    "ytp0", "p68", "tp", "k68", "i68", "o68", "aic1",
    "sn8", "zvz0", "rn8", "qn8", "yvz0", "xvz0", "zhc1", "yhc1",
    "xle1", "wle1", "yrp", "u7y",
    "DeviceIntegrityNativeModuleFactoryImpl", "ConversationStreamingService",
    "OAIAPIService", "OAIAPIRequest", "OAIAPIRequestMethod",
    "OAIAPIFailureKind",
}
IDENTIFIER = re.compile(r"\b[A-Za-z_$][A-Za-z0-9_$]*\b")
CALLER_REFERENCE = re.compile(
    r"\b(?:new\s+(?:yrp|u7y)\s*\(|(?:yrp|u7y)\s+[A-Za-z_$][A-Za-z0-9_$]*|(?:yrp|u7y)::)"
)


def main() -> None:
    if not SOURCE_ROOTS:
        raise SystemExit("No decompiled source roots found")

    # Keep paths and metadata only. Retaining ~90k decompiled source strings
    # simultaneously can exhaust the GitHub runner's memory before export.
    by_simple_name: dict[str, list[tuple[str, Path, str]]] = defaultdict(list)
    selected: dict[tuple[str, str], tuple[int, Path]] = {}
    counts: dict[str, dict[str, int | bool]] = {}
    reverse_reference_items: list[tuple[str, Path, str]] = []

    for root in SOURCE_ROOTS:
        dex_name = root.parent.name
        matches: list[tuple[int, str, Path]] = []
        package_items: list[tuple[str, Path, str]] = []
        exact_items: list[tuple[str, Path, str]] = []
        for src in root.rglob("*.java"):
            try:
                data = src.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            rel = str(src.relative_to(root))
            simple = src.stem
            if CALLER_REFERENCE.search(data):
                reverse_reference_items.append((dex_name, src, rel))
            by_simple_name[simple].append((dex_name, src, rel))
            if "$" in simple:
                by_simple_name[simple.split("$", 1)[0]].append((dex_name, src, rel))
            if HIGH.search(data):
                matches.append((100, rel, src))
            elif MEDIUM.search(data):
                matches.append((50, rel, src))
            if rel.startswith(PACKAGE_PREFIXES):
                package_items.append((dex_name, src, rel))
            if src.stem in EXACT_CLASSES:
                exact_items.append((dex_name, src, rel))

        matches.sort(key=lambda x: (-x[0], x[1]))
        high_count = sum(1 for item in matches if item[0] == 100)
        medium_count = len(matches) - high_count
        medium_added = 0
        for score, rel, src in matches:
            if score == 100:
                selected[(dex_name, rel)] = (score, src)
            elif medium_added < 250:
                selected[(dex_name, rel)] = (score, src)
                medium_added += 1

        for _, src, rel in package_items:
            selected[(dex_name, rel)] = (80, src)
        for _, src, rel in exact_items:
            selected[(dex_name, rel)] = (100, src)

        counts[dex_name] = {
            "high_matches": high_count,
            "medium_matches": medium_count,
            "package_includes": len(package_items),
            "exact_includes": len(exact_items),
        }

    # Include source files that reference the synthetic usage request classes.
    for dex_name, src, rel in reverse_reference_items:
        selected[(dex_name, rel)] = (100, src)
    for dex_name in counts:
        counts[dex_name]["reverse_reference_includes"] = sum(
            1 for item_dex, _, _ in reverse_reference_items if item_dex == dex_name
        )

    # Include one-hop class dependencies of high-priority and package source files.
    dependency_keys: set[tuple[str, str]] = set()
    dependency_sources: dict[tuple[str, str], Path] = {}
    for (dex_name, rel), (score, src) in list(selected.items()):
        if score < 80:
            continue
        try:
            data = src.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        identifiers = set(IDENTIFIER.findall(data))
        for name in identifiers:
            if len(name) < 3:
                continue
            if not (any(ch.isdigit() for ch in name) or (name[0].isupper() and len(name) >= 5)):
                continue
            for dep_dex, dep_src, dep_rel in by_simple_name.get(name, []):
                key = (dep_dex, dep_rel)
                if key not in selected:
                    dependency_keys.add(key)
                    dependency_sources[key] = dep_src

    # Bound dependency expansion per DEX and preserve deterministic ordering.
    for dex_name in sorted(root.parent.name for root in SOURCE_ROOTS):
        dex_deps = sorted(key for key in dependency_keys if key[0] == dex_name)
        for key in dex_deps[:1500]:
            dep_src = dependency_sources[key]
            dep_rel = key[1]
            selected[key] = (70, dep_src)
        counts[dex_name]["dependency_includes"] = min(len(dex_deps), 1500)
        counts[dex_name]["dependency_truncated"] = len(dex_deps) > 1500
        counts[dex_name]["copied"] = sum(1 for key in selected if key[0] == dex_name)

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    index_rows: list[tuple[str, str, int, str]] = []
    for (dex_name, rel), (score, src) in sorted(selected.items()):
        dst = OUTPUT_ROOT / dex_name / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_text(encoding="utf-8", errors="replace")
        safe = redact_text(data)
        dst.write_text(safe, encoding="utf-8")
        index_rows.append((dex_name, rel, score, hashlib.sha256(dst.read_bytes()).hexdigest()))

    with Path("audit/auth-source-index.txt").open("w", encoding="utf-8") as f:
        f.write("Priority, package, one-hop dependency and yrp/u7y reverse-reference JADX sources; exported source text is redacted.\n")
        for dex_name in sorted(counts):
            values = counts[dex_name]
            f.write(
                f"{dex_name}: high_matches={values['high_matches']} "
                f"medium_matches={values['medium_matches']} "
                f"package_includes={values['package_includes']} "
                f"exact_includes={values['exact_includes']} "
                f"dependency_includes={values['dependency_includes']} "
                f"dependency_truncated={values['dependency_truncated']} "
                f"reverse_reference_includes={values['reverse_reference_includes']} "
                f"copied={values['copied']}\n"
            )
        f.write(f"total_copied: {len(index_rows)}\n")
        for dex_name, rel, score, digest in index_rows:
            f.write(f"{digest}  priority={score}  {dex_name}/{rel}\n")

    print("SOURCE_COUNTS", counts)
    print("COPIED", len(index_rows))


if __name__ == "__main__":
    main()
