#!/usr/bin/env python3
"""Read-only forensic artifact triage helper (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import collections
import hashlib
import math
import pathlib
import struct
import sys

MAGIC_PREFIXES: list[tuple[bytes, str]] = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"\xff\xd8\xff", "JPEG image"),
    (b"GIF87a", "GIF87a image"),
    (b"GIF89a", "GIF89a image"),
    (b"PK\x03\x04", "ZIP / OOXML / APK archive"),
    (b"\x1f\x8b\x08", "GZIP archive"),
    (b"BZh", "BZIP2 archive"),
    (b"\xfd7zXZ\x00", "XZ archive"),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip archive"),
    (b"%PDF-", "PDF document"),
    (b"\x7fELF", "ELF binary"),
    (b"MZ", "PE/MZ executable"),
    (b"RIFF", "RIFF (WAV/AVI/WebP)"),
    (b"fLaC", "FLAC audio"),
    (b"\xd4\xc3\xb2\xa1", "PCAP (little-endian)"),
    (b"\xa1\xb2\xc3\xd4", "PCAP (big-endian)"),
    (b"\x0a\x0d\x0d\x0a", "PCAPNG capture"),
    (b"SQLite format 3\x00", "SQLite 3 database"),
]


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def detect_magic(data: bytes) -> str:
    for sig, label in MAGIC_PREFIXES:
        if data.startswith(sig):
            return label
    return "unknown"


def inspect_png(data: bytes) -> None:
    pos = 8
    chunks: list[str] = []
    iend_end: int | None = None
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        ctype = data[pos + 4 : pos + 8].decode("latin1")
        next_pos = pos + 12 + length
        if next_pos > len(data):
            chunks.append(f"{ctype}(truncated:{length})")
            break
        chunks.append(f"{ctype}({length})")
        if ctype == "IEND":
            iend_end = next_pos
            break
        pos = next_pos
    print(f"png_chunks: {', '.join(chunks[:20])}")
    if iend_end is not None and iend_end < len(data):
        trailer = data[iend_end:]
        print(f"png_trailer_bytes: {len(trailer)} prefix={trailer[:16].hex()}")


def inspect_jpeg(data: bytes) -> None:
    eoi = data.rfind(b"\xff\xd9")
    if eoi != -1 and eoi + 2 < len(data):
        trailer = data[eoi + 2 :]
        print(f"jpeg_trailer_bytes: {len(trailer)} prefix={trailer[:16].hex()}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect forensic artifact headers, entropy, and trailers.")
    parser.add_argument("path", type=pathlib.Path, help="Target file path")
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"error: file not found: {args.path}", file=sys.stderr)
        return 1
    data = args.path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    magic = detect_magic(data)
    print(
        f"file={args.path.name} size={len(data)} sha256={digest[:16]}... magic={magic} entropy={shannon_entropy(data):.3f}"
    )
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        inspect_png(data)
    elif data.startswith(b"\xff\xd8\xff"):
        inspect_jpeg(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
