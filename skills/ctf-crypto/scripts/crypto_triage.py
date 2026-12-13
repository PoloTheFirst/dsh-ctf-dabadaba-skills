#!/usr/bin/env python3
"""Read-only cryptographic artifact triage helper (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import base64
import collections
import contextlib
import math
import pathlib
import re
import sys


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = collections.Counter(data)
    length = len(data)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def small_factors(n: int, limit: int = 10000) -> list[int]:
    factors: list[int] = []
    if n < 2:
        return factors
    for d in (2, 3):
        if n % d == 0:
            factors.append(d)
    d = 5
    while d <= limit and d * d <= n:
        if n % d == 0:
            factors.append(d)
        if n % (d + 2) == 0:
            factors.append(d + 2)
        d += 6
    return factors[:8]


def ecb_duplicates(data: bytes, block_size: int = 16) -> int:
    if len(data) < block_size * 2:
        return 0
    blocks = [data[i : i + block_size] for i in range(0, len(data) - (len(data) % block_size), block_size)]
    return len(blocks) - len(set(blocks))


def analyze_blob(raw: bytes) -> None:
    text = raw.decode("utf-8", errors="replace").strip()
    print(f"bytes={len(raw)} entropy={shannon_entropy(raw):.3f} bits/byte")
    dup16 = ecb_duplicates(raw, 16)
    dup8 = ecb_duplicates(raw, 8)
    if dup16:
        print(f"raw_ecb_indicator: {dup16} repeated 16-byte block(s)")
    if dup8:
        print(f"raw_ecb_indicator_8b: {dup8} repeated 8-byte block(s)")

    compact = re.sub(r"\s+", "", text)
    if re.fullmatch(r"[0-9a-fA-F]+", compact) and len(compact) % 2 == 0 and len(compact) >= 16:
        decoded = bytes.fromhex(compact)
        print(
            f"hex_detected: {len(decoded)} bytes, entropy={shannon_entropy(decoded):.3f}, dup16={ecb_duplicates(decoded, 16)}"
        )
    elif re.fullmatch(r"[A-Za-z0-9+/=_-]+", compact) and len(compact) >= 16:
        padded = compact + "=" * ((4 - len(compact) % 4) % 4)
        with contextlib.suppress(Exception):
            decoded = base64.b64decode(padded, validate=False)
            if decoded:
                print(
                    f"base64_candidate: {len(decoded)} bytes, entropy={shannon_entropy(decoded):.3f}, dup16={ecb_duplicates(decoded, 16)}"
                )

    ints = re.findall(r"\b\d{15,}\b", text)
    for idx, tok in enumerate(ints[:6], 1):
        val = int(tok)
        sf = small_factors(val)
        print(f"large_int[{idx}]: bits={val.bit_length()} small_factors={sf or 'none(<10000)'}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze cryptographic challenge files (read-only).")
    parser.add_argument("path", type=pathlib.Path, help="Input file to inspect")
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"error: file not found: {args.path}", file=sys.stderr)
        return 1
    analyze_blob(args.path.read_bytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
