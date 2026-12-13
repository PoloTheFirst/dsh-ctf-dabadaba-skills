#!/usr/bin/env python3
"""Bounded multi-layer encoding detector and decoder (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import base64
import codecs
import contextlib
import pathlib
import re
import sys
import urllib.parse


def printable_ratio(data: bytes) -> float:
    if not data:
        return 0.0
    printable = sum(1 for b in data if 32 <= b <= 126 or b in (9, 10, 13))
    return printable / len(data)


def try_decoders(text: str) -> list[tuple[str, bytes]]:
    compact = re.sub(r"\s+", "", text)
    candidates: list[tuple[str, bytes]] = []

    if re.fullmatch(r"[01]{8,}", compact) and len(compact) % 8 == 0:
        raw = bytes(int(compact[i : i + 8], 2) for i in range(0, len(compact), 8))
        candidates.append(("binary", raw))

    if re.fullmatch(r"[0-9a-fA-F]{4,}", compact) and len(compact) % 2 == 0:
        candidates.append(("hex", bytes.fromhex(compact)))

    if re.fullmatch(r"[A-Z2-7=]{8,}", compact):
        padded = compact + "=" * ((8 - len(compact) % 8) % 8)
        with contextlib.suppress(Exception):
            candidates.append(("base32", base64.b32decode(padded, casefold=False)))

    if re.fullmatch(r"[A-Za-z0-9+/=_-]{8,}", compact):
        padded = compact + "=" * ((4 - len(compact) % 4) % 4)
        raw = (
            base64.urlsafe_b64decode(padded)
            if ("-" in compact or "_" in compact)
            else base64.b64decode(padded)
        )
        with contextlib.suppress(Exception):
            candidates.append(("base64", raw))

    if len(compact) >= 8 and all(33 <= ord(c) <= 117 for c in compact):
        with contextlib.suppress(Exception):
            candidates.append(("ascii85", base64.a85decode(compact)))

    if "%" in text and re.search(r"%[0-9a-fA-F]{2}", text):
        unquoted = urllib.parse.unquote(text).encode("utf-8")
        if unquoted != text.encode("utf-8"):
            candidates.append(("url", unquoted))

    return [(name, raw) for name, raw in candidates if raw and printable_ratio(raw) >= 0.85]


def run_chain(initial: str, max_depth: int) -> None:
    current = initial.strip()
    seen: set[str] = {current}
    print(f"[depth 0] len={len(current)} sample={current[:80]!r}")
    for depth in range(1, max_depth + 1):
        hits = try_decoders(current)
        if not hits:
            rot = codecs.decode(current, "rot_13")
            if rot != current and depth == 1:
                print(f"[rot13] {rot[:120]!r}")
            break
        name, raw = max(hits, key=lambda item: printable_ratio(item[1]))
        decoded = raw.decode("utf-8", errors="replace").strip()
        if decoded in seen:
            break
        seen.add(decoded)
        print(f"[depth {depth} | {name}] len={len(decoded)} -> {decoded[:120]!r}")
        current = decoded


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect and iteratively decode common CTF text encodings.")
    parser.add_argument("target", help="Input string or path to a text file")
    parser.add_argument("--max-depth", type=int, default=8, help="Maximum decode iterations (default: 8)")
    args = parser.parse_args()

    maybe_path = pathlib.Path(args.target)
    if maybe_path.is_file():
        payload = maybe_path.read_text(encoding="utf-8", errors="replace")
    else:
        payload = args.target

    if not payload.strip():
        print("error: empty input", file=sys.stderr)
        return 1

    run_chain(payload, max(1, min(args.max_depth, 16)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
