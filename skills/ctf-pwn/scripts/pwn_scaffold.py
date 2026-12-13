#!/usr/bin/env python3
"""Local-only pwn scaffolding: cyclic offsets, integer packing, leak parsing, ROP chains.

Python 3 stdlib only, no sockets and no transport: every subcommand is a pure
function over arguments or files, so a payload can be built and checked offline.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import string
import sys
from typing import Literal, cast

ALPHABET = string.ascii_lowercase + string.ascii_uppercase + string.digits
ADDRESS = re.compile(r"0x[0-9a-fA-F]{4,16}|\b\d{6,20}\b")
_SH32 = 1 << 32
_SH40 = 1 << 40
DEFAULT_RANGES = (
    ("stack", 0x7FFC * _SH32, (1 << 63) - 1),
    ("libc", 0x7F * _SH40, 0x7FFC * _SH32 - 1),
    ("pie", 0x55 * _SH40, 0x5555 * _SH32 + 0x555FFFFF),
    ("heap", 0x5555 * _SH32 + 0x55600000, 0x56FF * _SH32 + 0xFFFFFFFF),
)


class PwnError(ValueError):
    """Invalid arguments or an unparseable input."""


def de_bruijn(order: int, alphabet: str, limit: int) -> str:
    k = len(alphabet)
    a = [0] * (k * order)
    out: list[int] = []

    def generate(t: int, period: int) -> None:
        if len(out) >= limit:
            return
        if t > order:
            if order % period == 0:
                out.extend(a[1 : period + 1])
            return
        a[t] = a[t - period]
        generate(t + 1, period)
        if len(out) >= limit:
            return
        for value in range(a[t - period] + 1, k):
            a[t] = value
            generate(t + 1, t)
            if len(out) >= limit:
                return

    generate(1, 1)
    return "".join(alphabet[index] for index in out[:limit])


def parse_needle(text: str, size: int, endian: str) -> bytes:
    order = cast(Literal["little", "big"], endian)
    body = text.strip()
    if not body:
        raise PwnError("empty needle")
    if body.lower().startswith("0x"):
        value = int(body, 16)
        try:
            return value.to_bytes(size, order)
        except OverflowError as exc:
            raise PwnError(f"{body} does not fit in {size} bytes") from exc
    if len(body) >= 4 and len(body) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", body):
        return bytes.fromhex(body)
    return body.encode("utf-8")


def cmd_offset(args: argparse.Namespace) -> dict:
    if not 1 <= args.length <= 4096:
        raise PwnError("--length must be between 1 and 4096")
    pattern = de_bruijn(3, ALPHABET, args.length)
    if args.find is None:
        return {"length": len(pattern), "pattern": pattern}
    needle = parse_needle(args.find, args.size, args.endian)
    offset = pattern.encode("utf-8").find(needle)
    return {
        "pattern_len": len(pattern),
        "needle_hex": needle.hex(),
        "offset": offset,
        "found": offset >= 0,
    }


def cmd_pack(args: argparse.Namespace) -> dict:
    if args.bits not in (32, 64):
        raise PwnError("--bits must be 32 or 64")
    size = args.bits // 8
    if args.unpack:
        if args.hex is None:
            raise PwnError("--unpack needs --hex")
        raw = bytes.fromhex(args.hex)
        if len(raw) != size:
            raise PwnError(f"--hex must hold exactly {size} bytes")
        return {
            "bits": args.bits,
            "endian": args.endian,
            "size": size,
            "hex": args.hex,
            "value": int.from_bytes(raw, args.endian),
        }
    if args.value is None:
        raise PwnError("--value is required unless --unpack is set")
    try:
        raw = args.value.to_bytes(size, args.endian, signed=False)
    except OverflowError as exc:
        raise PwnError(f"{args.value} does not fit in {args.bits} bits") from exc
    return {"bits": args.bits, "endian": args.endian, "size": size, "value": args.value, "hex": raw.hex()}


def parse_ranges(specs: list[str]) -> list[tuple[str, int, int]]:
    if not specs:
        return list(DEFAULT_RANGES)
    ranges = []
    for spec in specs:
        name, _, span = spec.partition("=")
        low, _, high = span.partition("-")
        if not name or not low or not high:
            raise PwnError(f"bad --range {spec!r}; expected name=0xLOW-0xHIGH")
        low_value, high_value = int(low, 0), int(high, 0)
        if low_value > high_value:
            raise PwnError(f"bad --range {spec!r}; low exceeds high")
        ranges.append((name, low_value, high_value))
    return ranges


def classify(value: int, ranges: list[tuple[str, int, int]]) -> str:
    for name, low, high in ranges:
        if low <= value <= high:
            return name
    return "other"


def cmd_leaks(args: argparse.Namespace) -> dict:
    ranges = parse_ranges(args.range)
    text = pathlib.Path(args.log).read_text(encoding="utf-8", errors="replace")
    leaks = []
    for number, line in enumerate(text.splitlines(), 1):
        if args.pattern and not re.search(args.pattern, line):
            continue
        for token in ADDRESS.findall(line):
            value = int(token, 16) if token.lower().startswith("0x") else int(token)
            leaks.append(
                {
                    "line": number,
                    "raw": token,
                    "value": value,
                    "hex": hex(value),
                    "class": classify(value, ranges),
                }
            )
    counts: dict[str, int] = {}
    for leak in leaks:
        counts[leak["class"]] = counts.get(leak["class"], 0) + 1
    return {
        "count": len(leaks),
        "by_class": dict(sorted(counts.items())),
        "ranges": [{"name": name, "low": hex(low), "high": hex(high)} for name, low, high in ranges],
        "leaks": leaks,
    }


def load_words(args: argparse.Namespace) -> list[int]:
    words = list(args.word or [])
    if args.from_file:
        for number, line in enumerate(
            pathlib.Path(args.from_file).read_text(encoding="utf-8").splitlines(), 1
        ):
            body = line.split("#", 1)[0].strip()
            if not body:
                continue
            try:
                words.append(int(body, 0))
            except ValueError as exc:
                raise PwnError(f"{args.from_file}:{number}: not an integer: {body!r}") from exc
    return words


def cmd_chain(args: argparse.Namespace) -> dict:
    if args.bits not in (32, 64):
        raise PwnError("--bits must be 32 or 64")
    size = args.bits // 8
    words = load_words(args)
    if not words:
        raise PwnError("pass at least one --word")
    try:
        raw = b"".join(word.to_bytes(size, args.endian, signed=False) for word in words)
    except OverflowError as exc:
        raise PwnError(f"a word does not fit in {args.bits} bits") from exc
    payload = {"count": len(words), "size": len(raw), "hex": raw.hex()}
    if args.out:
        pathlib.Path(args.out).write_bytes(raw)
        payload["written"] = str(args.out)
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Offline pwn scaffolding: cyclic offsets, integer packing, leak parsing, ROP chains.",
        epilog="Example: python3 pwn_scaffold.py offset --length 64 --find 0x61616161 --size 8",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    offset = sub.add_parser("offset", help="generate a cyclic pattern and locate a value in it")
    offset.add_argument("--length", type=int, default=128, help="pattern length (default 128)")
    offset.add_argument("--find", help="0xVALUE, hex bytes, or literal text to locate")
    offset.add_argument("--size", type=int, default=8, help="byte width for a 0xVALUE needle (default 8)")
    offset.add_argument(
        "--endian", choices=("little", "big"), default="little", help="byte order for a 0xVALUE needle"
    )
    offset.set_defaults(func=cmd_offset)

    pack = sub.add_parser("pack", help="pack or unpack a u32/u64 in either endianness")
    pack.add_argument("--bits", type=int, choices=(32, 64), default=64, help="word size (default 64)")
    pack.add_argument("--endian", choices=("little", "big"), default="little", help="byte order")
    pack.add_argument("--value", type=lambda text: int(text, 0), help="integer to pack")
    pack.add_argument("--hex", help="hex bytes to unpack with --unpack")
    pack.add_argument("--unpack", action="store_true", help="decode --hex into an integer")
    pack.set_defaults(func=cmd_pack)

    leaks = sub.add_parser("leaks", help="extract and classify addresses found in a log")
    leaks.add_argument("--log", required=True, help="text log to scan")
    leaks.add_argument(
        "--range", action="append", default=[], help="name=0xLOW-0xHIGH, repeatable; replaces the defaults"
    )
    leaks.add_argument("--pattern", help="only scan lines matching this regex")
    leaks.set_defaults(func=cmd_leaks)

    chain = sub.add_parser("chain", help="assemble gadget addresses and args into a packed chain file")
    chain.add_argument(
        "--word", action="append", type=lambda text: int(text, 0), help="integer word, repeatable"
    )
    chain.add_argument("--from-file", help="file with one integer per line, # comments allowed")
    chain.add_argument("--bits", type=int, choices=(32, 64), default=64, help="word size (default 64)")
    chain.add_argument("--endian", choices=("little", "big"), default="little", help="byte order")
    chain.add_argument("--out", help="write the raw chain to this path")
    chain.set_defaults(func=cmd_chain)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = args.func(args)
    except (PwnError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
