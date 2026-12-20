#!/usr/bin/env python3
"""Read only the package/version identity from an APK binary AndroidManifest.xml."""
import argparse
import hashlib
import json
import struct
import zipfile
from pathlib import Path

RES_STRING_POOL_TYPE = 0x0001
RES_XML_TYPE = 0x0003
RES_XML_START_ELEMENT_TYPE = 0x0102
NO_INDEX = 0xFFFFFFFF
UTF8_FLAG = 0x00000100
TYPE_STRING = 0x03
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11


def u16(data, off):
    return struct.unpack_from("<H", data, off)[0]


def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]


def read_len8(data, off):
    first = data[off]
    off += 1
    if first & 0x80:
        second = data[off]
        off += 1
        return ((first & 0x7F) << 8) | second, off
    return first, off


def read_len16(data, off):
    first = u16(data, off)
    off += 2
    if first & 0x8000:
        second = u16(data, off)
        off += 2
        return ((first & 0x7FFF) << 16) | second, off
    return first, off


def parse_string_pool(data, off, header_size):
    string_count = u32(data, off + 8)
    flags = u32(data, off + 16)
    strings_start = u32(data, off + 20)
    offsets_start = off + header_size
    strings_base = off + strings_start
    is_utf8 = bool(flags & UTF8_FLAG)
    strings = []
    for i in range(string_count):
        pos = strings_base + u32(data, offsets_start + 4 * i)
        if is_utf8:
            _, pos = read_len8(data, pos)
            byte_len, pos = read_len8(data, pos)
            value = data[pos:pos + byte_len].decode("utf-8", errors="strict")
        else:
            char_len, pos = read_len16(data, pos)
            value = data[pos:pos + char_len * 2].decode("utf-16le", errors="strict")
        strings.append(value)
    return strings


def typed_value(data, attr_off, strings):
    raw_idx = u32(data, attr_off + 8)
    data_type = data[attr_off + 15]
    value_data = u32(data, attr_off + 16)
    if raw_idx != NO_INDEX:
        return strings[raw_idx]
    if data_type == TYPE_STRING:
        return strings[value_data]
    if data_type in (TYPE_INT_DEC, TYPE_INT_HEX):
        return value_data
    return {"type": data_type, "data": value_data}


def parse_manifest_bytes(data):
    if len(data) < 8 or u16(data, 0) != RES_XML_TYPE:
        raise ValueError("Not an Android binary XML document")
    declared_size = u32(data, 4)
    if declared_size > len(data) or declared_size < 8:
        raise ValueError("Invalid binary XML size")

    strings = []
    result = {}
    off = 8
    while off + 8 <= declared_size:
        chunk_type = u16(data, off)
        header_size = u16(data, off + 2)
        chunk_size = u32(data, off + 4)
        if chunk_size < header_size or off + chunk_size > declared_size:
            raise ValueError(f"Invalid XML chunk at offset {off}")

        if chunk_type == RES_STRING_POOL_TYPE:
            strings = parse_string_pool(data, off, header_size)
        elif chunk_type == RES_XML_START_ELEMENT_TYPE:
            if not strings:
                raise ValueError("Start element appeared before string pool")
            ext = off + header_size
            element_name = strings[u32(data, ext + 4)]
            attr_start = u16(data, ext + 8)
            attr_size = u16(data, ext + 10)
            attr_count = u16(data, ext + 12)
            if attr_size < 20:
                raise ValueError("Unexpected Android XML attribute size")
            attrs_off = ext + attr_start
            attrs = {}
            for i in range(attr_count):
                attr_off = attrs_off + i * attr_size
                attr_name = strings[u32(data, attr_off + 4)]
                attrs[attr_name] = typed_value(data, attr_off, strings)
            if element_name == "manifest":
                for key in ("package", "versionName", "versionCode", "versionCodeMajor"):
                    if key in attrs:
                        result[key] = attrs[key]
            elif element_name == "uses-sdk":
                for key in ("minSdkVersion", "targetSdkVersion", "maxSdkVersion"):
                    if key in attrs:
                        result[key] = attrs[key]
        off += chunk_size

    if "package" not in result:
        raise ValueError("Manifest package attribute not found")
    return result


def parse_apk(apk_path):
    apk_path = Path(apk_path)
    apk_hash = hashlib.sha256(apk_path.read_bytes()).hexdigest()
    with zipfile.ZipFile(apk_path) as zf:
        manifest = zf.read("AndroidManifest.xml")
    parsed = parse_manifest_bytes(manifest)
    return {
        "apk_sha256": apk_hash,
        "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "manifest_size_bytes": len(manifest),
        "package_name": parsed.get("package"),
        "version_name": parsed.get("versionName"),
        "version_code": parsed.get("versionCode"),
        "version_code_major": parsed.get("versionCodeMajor"),
        "min_sdk_version": parsed.get("minSdkVersion"),
        "target_sdk_version": parsed.get("targetSdkVersion"),
    }


def self_test():
    strings = ["manifest", "package", "com.example.test", "versionName", "1.2.3",
               "versionCode", "uses-sdk", "minSdkVersion", "targetSdkVersion"]

    def len8(n):
        if n < 0x80:
            return bytes([n])
        return bytes([((n >> 8) & 0x7F) | 0x80, n & 0xFF])

    blob = b""
    offsets = []
    for value in strings:
        offsets.append(len(blob))
        raw = value.encode("utf-8")
        blob += len8(len(value)) + len8(len(raw)) + raw + b"\x00"
    header_size = 28
    strings_start = header_size + 4 * len(strings)
    pool_size = strings_start + len(blob)
    pool = (struct.pack("<HHI", RES_STRING_POOL_TYPE, header_size, pool_size)
            + struct.pack("<IIIII", len(strings), 0, UTF8_FLAG, strings_start, 0)
            + b"".join(struct.pack("<I", x) for x in offsets) + blob)

    def start_element(name_idx, attrs):
        chunk_size = 36 + 20 * len(attrs)
        node_header = struct.pack("<HHIII", RES_XML_START_ELEMENT_TYPE, 16, chunk_size, 1, NO_INDEX)
        ext = struct.pack("<IIHHHHHH", NO_INDEX, name_idx, 20, 20, len(attrs), 0, 0, 0)
        encoded_attrs = b""
        for name_idx, raw_idx, data_type, value_data in attrs:
            encoded_attrs += struct.pack("<IIIHBBI", NO_INDEX, name_idx, raw_idx, 8, 0, data_type, value_data)
        return node_header + ext + encoded_attrs

    manifest = start_element(0, [(1, 2, TYPE_STRING, 2),
                                 (3, 4, TYPE_STRING, 4),
                                 (5, NO_INDEX, TYPE_INT_DEC, 42)])
    uses_sdk = start_element(6, [(7, NO_INDEX, TYPE_INT_DEC, 24),
                                 (8, NO_INDEX, TYPE_INT_DEC, 35)])
    body = pool + manifest + uses_sdk
    xml = struct.pack("<HHI", RES_XML_TYPE, 8, 8 + len(body)) + body
    result = parse_manifest_bytes(xml)
    expected = {"package": "com.example.test", "versionName": "1.2.3",
                "versionCode": 42, "minSdkVersion": 24, "targetSdkVersion": 35}
    if result != expected:
        raise AssertionError(f"AXML self-test mismatch: {result!r}")
    print("AXML_SELF_TEST_OK", json.dumps(result, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", default="audit/base.apk")
    parser.add_argument("--out", default="audit/manifest-summary.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    summary = parse_apk(args.apk)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("APK_MANIFEST_SUMMARY", json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
