#!/usr/bin/env python3
"""Conservative redaction for read-only ChatGPT APK audit evidence."""
from __future__ import annotations

import re
import sys

_PATTERNS = (
    re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[A-Za-z0-9._~+/-]+=*"),
    re.compile(
        r"""(?i)((?:access[_-]?token|refresh[_-]?token|id[_-]?token|subject[_-]?token|session[_-]?token|client[_-]?secret|api[_-]?key|cookie)\s*[:=]\s*)(?P<quote>["']?)([^"'\s,;]{1,2000})(?P=quote)"""
    ),
    re.compile(
        r"""(?i)([?&](?:access_token|refresh_token|id_token|subject_token|client_secret|api_key|code|state)=)([^&\s"'<>]+)"""
    ),
    re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}(?![A-Za-z0-9_-])"),
)


def redact_text(value: str) -> str:
    value = _PATTERNS[0].sub(r"\1<redacted>", value)
    value = _PATTERNS[1].sub(lambda m: m.group(1) + m.group(2) + "<redacted>" + m.group(2), value)
    value = _PATTERNS[2].sub(r"\1<redacted>", value)
    value = _PATTERNS[3].sub("<redacted-jwt>", value)
    return value


def self_test() -> None:
    cases = (
        ("Authorization: Bearer abcdefghijklmnopqrstuvwxyz0123456789", "abcdefghijklmnopqrstuvwxyz0123456789"),
        ('access_token="secret-value-123456789"', "secret-value-123456789"),
        ("refreshToken=secret-refresh-value-123456789", "secret-refresh-value-123456789"),
        ("https://example.invalid/?client_secret=secret-client-value&other=ok", "secret-client-value"),
        ("id_token=secret-id-token-value-123456789", "secret-id-token-value-123456789"),
        ("eyJabcdefghijklmnopqrst.eyJabcdefghijklmnopqrst.abcdefghijklmnop", "eyJabcdefghijklmnopqrst.eyJabcdefghijklmnopqrst.abcdefghijklmnop"),
    )
    for raw, marker in cases:
        cleaned = redact_text(raw)
        if marker in cleaned:
            raise AssertionError(f"redaction self-test failed for {raw.split('=', 1)[0]!r}")
    print(f"APK_REDACTION_SELF_TEST=PASS cases={len(cases)}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        for line in sys.stdin:
            sys.stdout.write(redact_text(line))
