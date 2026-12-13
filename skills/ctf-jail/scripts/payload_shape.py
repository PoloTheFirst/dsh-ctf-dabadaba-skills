#!/usr/bin/env python3
"""Validate and pad constrained CTF payloads (Python 3 stdlib only).

Checks length, alphabet, dot/whitespace bans and per-character power-of-two
frequencies, and plans the shortest padding that makes every frequency a power
of two.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys


class PayloadError(ValueError):
    """Raised for unusable input or an unsatisfiable padding plan."""


def char_counts(text: str) -> dict[str, int]:
    return dict(sorted(collections.Counter(text).items()))


def is_power_of_two(value: int) -> bool:
    return value > 0 and value & (value - 1) == 0


def next_power_of_two(value: int) -> int:
    if value <= 1:
        return 1
    return 1 << (value - 1).bit_length()


def load_text(source: str) -> tuple[str, bool]:
    stripped = False
    if source == "-":
        text = sys.stdin.read()
    elif source.startswith("@"):
        path = pathlib.Path(source[1:])
        if not path.is_file():
            raise PayloadError(f"file not found: {path}")
        text = path.read_text(encoding="utf-8")
    else:
        return source, False
    if text.endswith("\r\n"):
        text, stripped = text[:-2], True
    elif text.endswith("\n"):
        text, stripped = text[:-1], True
    return text, stripped


def evaluate(
    text: str,
    max_len: int | None,
    alphabet: str | None,
    no_dot: bool,
    no_whitespace: bool,
    freq_pow2: bool,
) -> tuple[dict[str, int], list[dict]]:
    counts = char_counts(text)
    checks: list[dict] = []
    if max_len is not None:
        checks.append(
            {
                "constraint": "max_len",
                "ok": len(text) <= max_len,
                "detail": f"{len(text)}/{max_len}",
            }
        )
    if alphabet is not None:
        extra = sorted(set(text) - set(alphabet))
        checks.append(
            {
                "constraint": "alphabet",
                "ok": not extra,
                "detail": "disallowed=" + "".join(extra),
            }
        )
    if no_dot:
        checks.append(
            {
                "constraint": "no_dot",
                "ok": "." not in text,
                "detail": f"dot_count={text.count('.')}",
            }
        )
    if no_whitespace:
        bad = sorted({char for char in text if char.isspace()})
        checks.append(
            {
                "constraint": "no_whitespace",
                "ok": not bad,
                "detail": "whitespace=" + ",".join(repr(char) for char in bad),
            }
        )
    if freq_pow2:
        bad_counts = {char: count for char, count in counts.items() if not is_power_of_two(count)}
        checks.append(
            {
                "constraint": "frequency_pow2",
                "ok": not bad_counts,
                "detail": "non_pow2=" + json.dumps(bad_counts, sort_keys=True),
            }
        )
    return counts, checks


def plan_padding(text: str, alphabet: str | None) -> tuple[str, dict[str, int]]:
    counts = char_counts(text)
    targets: dict[str, int] = {}
    parts: list[str] = []
    for char in sorted(counts):
        count = counts[char]
        if is_power_of_two(count):
            continue
        target = next_power_of_two(count)
        targets[char] = target
        parts.append(char * (target - count))
    padding = "".join(parts)
    if alphabet is not None:
        missing = [char for char in sorted(targets) if char not in alphabet]
        if missing:
            raise PayloadError("padding characters outside the alphabet: " + "".join(missing))
    return padding, targets


def _emit(payload: dict) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def cmd_check(args: argparse.Namespace) -> int:
    text, stripped = load_text(args.target)
    counts, checks = evaluate(
        text,
        args.max_len,
        args.alphabet,
        args.no_dot,
        args.no_whitespace,
        args.freq_pow2,
    )
    ok = all(check["ok"] for check in checks)
    _emit(
        {
            "ok": ok,
            "length": len(text),
            "counts": counts,
            "checks": checks,
            "stripped_trailing_newline": stripped,
        }
    )
    return 0 if ok else 1


def cmd_powers(args: argparse.Namespace) -> int:
    text, stripped = load_text(args.target)
    if not text:
        raise PayloadError("cannot report character frequency for empty input")
    counts = char_counts(text)
    flags = {char: is_power_of_two(count) for char, count in counts.items()}
    _emit(
        {
            "ok": True,
            "length": len(text),
            "counts": counts,
            "power_of_two": flags,
            "all_power_of_two": all(flags.values()),
            "stripped_trailing_newline": stripped,
        }
    )
    return 0


def cmd_pad(args: argparse.Namespace) -> int:
    text, stripped = load_text(args.target)
    padding, targets = plan_padding(text, args.alphabet)
    padded = text + padding
    ok = args.max_len is None or len(padded) <= args.max_len
    _emit(
        {
            "ok": ok,
            "length": len(text),
            "padded_length": len(padded),
            "added": len(padding),
            "padding": padding,
            "padded": padded,
            "targets": targets,
            "stripped_trailing_newline": stripped,
        }
    )
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="payload_shape.py",
        description="Validate and pad constrained CTF payloads (stdlib only).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Validate a candidate against the supplied constraints")
    check.add_argument("target", help="Literal payload, - for stdin, or @file to read a file")
    check.add_argument("--max-len", type=int, default=None, help="Maximum payload length")
    check.add_argument("--alphabet", default=None, help="Exact set of allowed characters")
    check.add_argument("--no-dot", action="store_true", help="Reject a payload containing a dot")
    check.add_argument("--no-whitespace", action="store_true", help="Reject any whitespace character")
    check.add_argument(
        "--freq-pow2", action="store_true", help="Require every character count to be a power of two"
    )
    check.set_defaults(handler=cmd_check)

    powers = sub.add_parser("powers", help="Report per-character frequency and power-of-two status")
    powers.add_argument("target", help="Literal payload, - for stdin, or @file to read a file")
    powers.set_defaults(handler=cmd_powers)

    pad = sub.add_parser("pad", help="Emit the shortest padding that makes every frequency a power of two")
    pad.add_argument("target", help="Literal payload, - for stdin, or @file to read a file")
    pad.add_argument("--alphabet", default=None, help="Only pad with characters from this set")
    pad.add_argument("--max-len", type=int, default=None, help="Fail when the padded length exceeds this cap")
    pad.set_defaults(handler=cmd_pad)

    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (PayloadError, OSError) as exc:
        _emit({"ok": False, "error": str(exc)})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
