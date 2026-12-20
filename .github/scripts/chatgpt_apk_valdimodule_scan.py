#!/usr/bin/env python3
"""Read-only structural scan of Valdi modules; exports redacted printable strings, never raw modules."""
from __future__ import annotations
import ctypes, ctypes.util, hashlib, math, re, zipfile, zlib, gzip
from collections import Counter
from pathlib import Path
from chatgpt_apk_redaction import redact_text

APK = Path("audit/base.apk")
OUT = Path("audit/valdi-modules")
MAX_MODULE = 4 * 1024 * 1024
MAX_TOTAL = 16 * 1024 * 1024
MAX_STRINGS = 500000
MAX_TEXT_EXPORT_TOTAL = 64 * 1024 * 1024
PRIORITY = {
    'assets/oai_authentication.valdimodule',
    'assets/oai_authentication_session.valdimodule',
    'assets/oai_conversation.valdimodule',
    'assets/oai_core.valdimodule',
    'assets/oai_websocket.valdimodule',
    'assets/oai_crypto.valdimodule',
    'assets/oai_platform_services.valdimodule',
    'assets/oai_integration_fixtures.valdimodule',
    'assets/oai_web_launcher.valdimodule',
    'assets/oai_device_integrity.valdimodule',
    'assets/oai_attachments.valdimodule',
    'assets/chatgpt_application.valdimodule',
    'assets/valdi_http.valdimodule',
    'assets/chatgpt_followups.valdimodule',
    'assets/chatgpt_global_search.valdimodule',
}
ASCII_RUN = re.compile(rb"[\x20-\x7e]{5,}")
UTF16_RUN = re.compile(rb"(?:[\x20-\x7e]\x00){5,}")
SENSITIVE_HINT = re.compile(r"(?i)(token|secret|authorization|cookie|session|password|credential|bearer|oauth|client[_-]?id|refresh|access[_-]?token)")

def zstd_decompress(data: bytes) -> bytes:
    library = ctypes.util.find_library("zstd")
    if not library:
        raise RuntimeError("libzstd is unavailable")
    lib = ctypes.CDLL(library)
    lib.ZSTD_decompressBound.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.ZSTD_decompressBound.restype = ctypes.c_ulonglong
    lib.ZSTD_decompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
    lib.ZSTD_decompress.restype = ctypes.c_size_t
    lib.ZSTD_isError.argtypes = [ctypes.c_size_t]
    lib.ZSTD_isError.restype = ctypes.c_uint
    source = ctypes.create_string_buffer(data)
    capacity = int(lib.ZSTD_decompressBound(source, len(data)))
    if capacity <= 0 or capacity > 16 * 1024 * 1024:
        raise ValueError(f"unsafe Zstandard output bound: {capacity}")
    destination = ctypes.create_string_buffer(capacity)
    written = int(lib.ZSTD_decompress(destination, capacity, source, len(data)))
    if lib.ZSTD_isError(written):
        raise ValueError("Zstandard decompression failed")
    return destination.raw[:written]

def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    n = len(data)
    return round(-sum((v/n) * math.log2(v/n) for v in counts.values()), 3)

def strings_from(data: bytes):
    found = []
    for m in ASCII_RUN.finditer(data):
        found.append(("ascii", m.start(), m.group().decode("ascii", "replace")))
    for m in UTF16_RUN.finditer(data):
        try:
            found.append(("utf16le", m.start(), m.group().decode("utf-16le", "replace")))
        except UnicodeDecodeError:
            pass
    return found

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = ["path\tsize\tsha256\tmagic_hex\tentropy\tascii_strings\tutf16_strings\tdecompression\tdecompressed_bytes\tprintable_ratio\ttext_export"]
    output = ["module\tencoding\toffset\ttext"]
    total = 0
    text_total = 0
    count = 0
    with zipfile.ZipFile(APK) as zf:
        for info in sorted(zf.infolist(), key=lambda x: (0 if x.filename in PRIORITY else 1, x.filename)):
            if not info.filename.endswith(".valdimodule"):
                continue
            if info.file_size > MAX_MODULE or total + info.file_size > MAX_TOTAL:
                summary.append(f"{info.filename}\t{info.file_size}\tSKIPPED\t\t\t0\t0\tlimit\t0\t0\tnone")
                continue
            raw = zf.read(info)
            total += len(raw)
            sha = hashlib.sha256(raw).hexdigest()
            decoded = None
            decompression = "none"
            decoders = [
                ("zstd", zstd_decompress),
                ("zlib", zlib.decompress),
                ("gzip", gzip.decompress),
                ("raw-deflate", lambda b: zlib.decompress(b, -15)),
            ]
            for label, fn in decoders:
                try:
                    decoded = fn(raw)
                    if decoded and decoded != raw:
                        decompression = label
                        break
                except Exception:
                    pass
            decoded_data = decoded if decoded is not None else raw
            try:
                decoded_text = decoded_data.decode("utf-8")
                printable_ratio = sum(1 for ch in decoded_text if ch.isprintable() or ch in "\t\r\n") / max(1, len(decoded_text))
            except UnicodeDecodeError:
                decoded_text = None
                printable_ratio = 0.0
            text_export = "none"
            if decoded_text is not None and printable_ratio >= 0.85 and text_total + len(decoded_data) <= MAX_TEXT_EXPORT_TOTAL:
                safe_text = redact_text(decoded_text)
                text_name = Path(info.filename).name + ".decoded.txt"
                text_path = OUT / "decoded-text" / text_name
                text_path.parent.mkdir(parents=True, exist_ok=True)
                text_path.write_text(safe_text, encoding="utf-8")
                text_total += len(decoded_data)
                text_export = str(text_path.relative_to(OUT))
            variants = [(decompression, decoded)] if decoded is not None else [("original", raw)]
            ascii_count = utf16_count = 0
            seen = set()
            for variant, data in variants:
                for enc, offset, value in strings_from(data):
                    key = (variant, enc, offset, value)
                    if key in seen:
                        continue
                    seen.add(key)
                    if len(output) >= MAX_STRINGS + 1:
                        break
                    safe = redact_text(value)
                    # Flag potentially sensitive-looking strings even after value redaction.
                    if SENSITIVE_HINT.search(value) and safe == value:
                        safe = "[REVIEW-SENSITIVE-KEY] " + safe
                    output.append(f"{info.filename}\t{variant}:{enc}\t{offset}\t{safe.replace(chr(9),' ').replace(chr(10),' ')}")
                    if enc == "ascii": ascii_count += 1
                    else: utf16_count += 1
            summary.append(f"{info.filename}\t{len(raw)}\t{sha}\t{raw[:16].hex()}\t{entropy(raw)}\t{ascii_count}\t{utf16_count}\t{decompression}\t{len(decoded_data)}\t{printable_ratio:.3f}\t{text_export}")
            count += 1
    (OUT / "module-strings.tsv").write_text("\n".join(output) + "\n", encoding="utf-8")
    (OUT / "module-summary.tsv").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"VALDI_MODULES={count} INPUT_BYTES={total} EXTRACTED_STRINGS={len(output)-1}")
    print(f"TEXT_EXPORT_BYTES={text_total} RAW_MODULES_EXPORTED=0")
if __name__ == "__main__":
    main()
