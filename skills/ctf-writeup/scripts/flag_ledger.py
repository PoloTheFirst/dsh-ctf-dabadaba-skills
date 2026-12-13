#!/usr/bin/env python3
"""Append-only CTF flag ledger: candidates, their SHA-256, and verification evidence.

A flag is only *verified* when an evidence reference is supplied (a platform submission
echo, a local checker run, or a service transcript). Unverified candidates stay labelled
`unverified` so a guessed or remembered literal can never be reported as solved.
"""

import argparse
import hashlib
import json
import pathlib
import sys
from datetime import UTC, datetime

DEFAULT_LEDGER = "out/flag-ledger.jsonl"


def read_rows(path):
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def write_rows(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, sort_keys=True) + chr(10) for r in rows), encoding="utf-8")


def candidate_text(value):
    if value == "-":
        return sys.stdin.read().strip()
    if value.startswith("@"):
        return pathlib.Path(value[1:]).read_text(encoding="utf-8").strip()
    return value.strip()


def cmd_add(args):
    text = candidate_text(args.candidate)
    if not text:
        print("error: empty candidate", file=sys.stderr)
        return 2
    row = {
        "ts": datetime.now(UTC).isoformat(timespec="seconds"),
        "challenge": args.challenge,
        "module": args.module,
        "candidate_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "candidate_len": len(text),
        "status": "unverified",
        "evidence": None,
    }
    rows = read_rows(args.ledger)
    rows.append(row)
    write_rows(args.ledger, rows)
    print(json.dumps(row, sort_keys=True))
    return 0


def cmd_verify(args):
    evidence = args.evidence.strip()
    if not evidence:
        print("error: --evidence must name a submission echo, checker output, or transcript", file=sys.stderr)
        return 2
    maybe_path = pathlib.Path(evidence)
    if not maybe_path.exists() and not evidence.startswith("text:"):
        print(
            f"error: evidence {evidence!r} does not exist; pass a file path or text:<note>", file=sys.stderr
        )
        return 2
    rows = read_rows(args.ledger)
    target = None
    for row in reversed(rows):
        if row["challenge"] == args.challenge:
            target = row
            break
    if target is None:
        print(f"error: no ledger row for challenge {args.challenge!r}", file=sys.stderr)
        return 2
    target["status"] = "verified"
    target["evidence"] = evidence
    target["verified_at"] = datetime.now(UTC).isoformat(timespec="seconds")
    write_rows(args.ledger, rows)
    print(json.dumps(target, sort_keys=True))
    return 0


def cmd_list(args):
    rows = read_rows(args.ledger)
    selected = [r for r in rows if args.status == "all" or r["status"] == args.status]
    for row in selected:
        print(json.dumps(row, sort_keys=True))
    print(f"# {len(selected)} row(s), filter={args.status}", file=sys.stderr)
    return 0


def cmd_report(args):
    rows = read_rows(args.ledger)
    latest = {}
    for row in rows:
        latest[row["challenge"]] = row
    lines = ["| challenge | module | sha256 | status | evidence |", "| --- | --- | --- | --- | --- |"]
    for name in sorted(latest):
        row = latest[name]
        lines.append(
            "| {} | {} | {} | {} | {} |".format(
                name, row["module"], row["candidate_sha256"][:16], row["status"], row["evidence"] or "-"
            )
        )
    text = chr(10).join(lines) + chr(10)
    if args.out:
        out = pathlib.Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out} ({len(latest)} challenges)", file=sys.stderr)
    else:
        sys.stdout.write(text)
    unverified = [n for n, r in latest.items() if r["status"] != "verified"]
    if unverified:
        print("unverified: {}".format(", ".join(sorted(unverified))), file=sys.stderr)
        return 1 if args.strict else 0
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Append-only CTF flag ledger: candidates, SHA-256 digests, and verification evidence.",
        epilog="Example: python3 flag_ledger.py add --challenge web-easy --module web --candidate @candidate.txt",
    )
    ap.add_argument(
        "--ledger",
        type=pathlib.Path,
        default=pathlib.Path(DEFAULT_LEDGER),
        help="ledger path (default: %(default)s)",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record a candidate flag as unverified")
    add.add_argument("--challenge", required=True, help="challenge name used across the ledger")
    add.add_argument("--module", default="unknown", help="category, e.g. web, pwn, crypto")
    add.add_argument("--candidate", required=True, help="flag literal, @file, or - for stdin")
    add.set_defaults(func=cmd_add)

    ver = sub.add_parser("verify", help="mark the latest candidate for a challenge verified against evidence")
    ver.add_argument("--challenge", required=True)
    ver.add_argument(
        "--evidence", required=True, help="submission echo or checker output file, or text:<note>"
    )
    ver.set_defaults(func=cmd_verify)

    lst = sub.add_parser("list", help="list ledger rows")
    lst.add_argument("--status", choices=("verified", "unverified", "all"), default="all")
    lst.set_defaults(func=cmd_list)

    rep = sub.add_parser("report", help="emit a Markdown table of the latest row per challenge")
    rep.add_argument("--out", help="write the table to this path instead of stdout")
    rep.add_argument("--strict", action="store_true", help="exit 1 when any challenge is unverified")
    rep.set_defaults(func=cmd_report)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
