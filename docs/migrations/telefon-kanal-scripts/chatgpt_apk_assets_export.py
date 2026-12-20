#!/usr/bin/env python3
"""Bounded inventory/export of textual APK assets for read-only Valdi research."""
from __future__ import annotations
import hashlib, re, zipfile
from pathlib import Path
from chatgpt_apk_redaction import redact_text

APK = Path("audit/base.apk")
OUT = Path("audit/embedded-assets")
TEXT_EXT = {".js", ".mjs", ".cjs", ".json", ".map", ".html", ".htm", ".xml",
            ".txt", ".properties", ".proto", ".graphql", ".gql", ".yaml", ".yml",
            ".css", ".plist", ".strings", ".toml"}
NAME_HINT = re.compile(r"(?i)(valdi|javascript|(^|[/_.-])js([/_.-]|$)|bundle|assets?/|config|localization|strings)")
MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_FILES = 3000

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    exported = 0
    rows = ["path\tsize\tcrc32\text\tcandidate\tstatus"]
    index = ["path\toriginal_sha256\tredacted_sha256\tbytes"]
    with zipfile.ZipFile(APK) as zf:
        infos = sorted(zf.infolist(), key=lambda x: x.filename)
        for info in infos:
            name = info.filename
            ext = Path(name).suffix.lower()
            candidate = ext in TEXT_EXT or bool(NAME_HINT.search(name))
            status = "not-selected"
            if candidate:
                if info.is_dir():
                    status = "directory"
                elif info.file_size > MAX_FILE:
                    status = "skipped-file-size"
                elif exported >= MAX_FILES:
                    status = "skipped-file-count"
                elif total + info.file_size > MAX_TOTAL:
                    status = "skipped-total-size"
                else:
                    try:
                        raw = zf.read(info)
                        if b"\x00" in raw[:65536]:
                            status = "skipped-binary"
                        else:
                            decoded = raw.decode("utf-8")
                            if "\ufffd" in decoded:
                                status = "skipped-non-utf8"
                            else:
                                safe = redact_text(decoded)
                                rel = Path(name)
                                if rel.is_absolute() or ".." in rel.parts:
                                    status = "skipped-unsafe-path"
                                else:
                                    dst = OUT / rel
                                    dst.parent.mkdir(parents=True, exist_ok=True)
                                    encoded = safe.encode("utf-8")
                                    dst.write_bytes(encoded)
                                    index.append(f"{name}\t{hashlib.sha256(raw).hexdigest()}\t{hashlib.sha256(encoded).hexdigest()}\t{len(raw)}")
                                    total += len(raw)
                                    exported += 1
                                    status = "exported"
                    except (KeyError, OSError, UnicodeDecodeError, RuntimeError):
                        status = "read-or-decode-error"
            rows.append(f"{name}\t{info.file_size}\t{info.CRC:08x}\t{ext}\t{int(candidate)}\t{status}")
    Path("audit/apk-entry-inventory.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    Path("audit/embedded-asset-index.tsv").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"APK_ENTRIES={len(rows)-1} EXPORTED_TEXT_ASSETS={exported} BYTES={total}")
    print(f"ASSET_LIMITS max_file={MAX_FILE} max_total={MAX_TOTAL} max_files={MAX_FILES}")

if __name__ == "__main__":
    main()
