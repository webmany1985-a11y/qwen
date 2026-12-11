#!/usr/bin/env python3
"""Check that the Android updater, runtime descriptor and archive own the same paths."""
import json
import posixpath
import re
import runpy
import sys
import tarfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
rtbuild = runpy.run_path(str(root / "runtime/lib/rtbuild.py"))
runtime_paths = rtbuild["ENGINE_PATHS"]

kotlin_path = root / "app/android/app/src/main/kotlin/io/github/ccch1mneyyy/dsh_app/runtime/EngineUpgrade.kt"
kotlin = kotlin_path.read_text(encoding="utf-8")
match = re.search(r"internal val ENGINE_PATHS = listOf\((.*?)\n\)", kotlin, re.S)
if not match:
    raise SystemExit("Android ENGINE_PATHS declaration not found")
android_paths = re.findall(r'"([^"]+)"', match.group(1))
if runtime_paths != android_paths:
    raise SystemExit(
        "Android/runtime engine path mismatch:\n"
        f"Android: {android_paths!r}\nRuntime: {runtime_paths!r}"
    )

out = root / "runtime/out/arm64-v8a/assets/runtime"
manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
if manifest.get("upgrade", {}).get("paths") != runtime_paths:
    raise SystemExit("runtime manifest upgrade paths do not match rtbuild ENGINE_PATHS")

archive_path = out / manifest["rootfs"]
with tarfile.open(archive_path, "r:xz") as archive:
    members = {member.name.rstrip("/"): member for member in archive.getmembers()}
    missing = [path for path in runtime_paths if path not in members]
    if missing:
        raise SystemExit(f"upgrade paths missing from rootfs archive: {missing}")
    link = members.get("usr/local/bin/xdg-open")
    if link is None or not link.issym():
        raise SystemExit("usr/local/bin/xdg-open must be packaged as a symlink")
    resolved = posixpath.normpath(posixpath.join("usr/local/bin", link.linkname))
    if resolved != "opt/dsh/node_modules/open/xdg-open":
        raise SystemExit(f"unexpected xdg-open link target: {link.linkname!r} -> {resolved!r}")
    if resolved not in members or not members[resolved].isfile():
        raise SystemExit(f"xdg-open link target is missing from rootfs: {resolved}")
    runtime_info = json.loads(archive.extractfile("etc/dsh-app/runtime.json").read())

if runtime_info.get("upgrade") != manifest.get("upgrade"):
    raise SystemExit("embedded runtime.json upgrade descriptor differs from APK manifest")

print(f"RUNTIME_UPGRADE_PATH_CONTRACT_OK paths={len(runtime_paths)} xdg-open=present")
