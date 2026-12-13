#!/usr/bin/env python3
"""Writeup reproducibility gate: verify an evidence manifest, or redact a draft before publishing."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REDACTIONS = (
    (re.compile(r"(?i)\b(flag|ctf|seckai|htb)\{[^}\n]{1,120}\}"), "<redacted-flag>"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*\b"), "<redacted-jwt>"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "<redacted-token>"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "<redacted-token>"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "<redacted-token>"),
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{16,}"), "Bearer <redacted>"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "<redacted-key>"),
    (re.compile(r"(?i)(session|cookie|authorization)([\"' :]=?\s*)[^\s\",;]{12,}"), r"\1\2<redacted>"),
    (re.compile(r"(?i)https?://[^\s/:@]+:[^\s/@]+@[^\s/]+"), "<redacted-credentials-url>"),
    (re.compile(r"(?i)https?://[a-z0-9.-]+\.(?:internal|local|lan|corp)\b[^\s\"']*"), "<redacted-host>"),
    (re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2[0-9]|3[01]))\.[0-9.]+"), "<redacted-ip>"),
    (re.compile(r"/(?:Users|home|root)/[A-Za-z0-9._-]+"), "<redacted-home>"),
)


def scan(text):
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        for pattern, repl in REDACTIONS:
            if pattern.search(line):
                hits.append((number, repl, line.strip()[:100]))
                break
    return hits


def redact_text(text):
    out = text
    for pattern, repl in REDACTIONS:
        out = pattern.sub(repl, out)
    return out


def cmd_redact(paths, write, dry_run):
    total = 0
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"error: {path}: {exc}", file=sys.stderr)
            total += 1
            continue
        hits = scan(text)
        print(f"== {path}: {len(hits)} finding(s)")
        for number, repl, line in hits:
            print(f"   line {number} -> {repl} | {line}")
        total += len(hits)
        if write and not dry_run:
            Path(write).write_text(redact_text(text), encoding="utf-8")
            print(f"   wrote redacted copy to {write}")
    return 1 if total else 0


def digest_file(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_verify(manifest, timeout):
    try:
        spec = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: {manifest}: {exc}", file=sys.stderr)
        return 2
    root = manifest.parent
    checks, passed = 0, 0

    def report(ok, label, detail=""):
        nonlocal checks, passed
        checks += 1
        passed += 1 if ok else 0
        print("   {:<4} {}{}".format("PASS" if ok else "FAIL", label, "" if ok else "  " + detail))

    print(f"== {manifest}")
    for item in spec.get("artifacts", []):
        path = root / item["path"]
        if not path.is_file():
            report(False, "artifact {}".format(item["path"]), "missing")
            continue
        got = digest_file(path)
        size_ok = "bytes" not in item or path.stat().st_size == item["bytes"]
        digest_ok = got == item.get("sha256", got)
        report(
            size_ok and digest_ok,
            "artifact {}".format(item["path"]),
            f"digest {got[:16]} != recorded" if not digest_ok else "size mismatch",
        )
    for item in spec.get("tools", []):
        try:
            proc = subprocess.run(  # noqa: S603 -- command comes from the local evidence manifest
                item["cmd"], cwd=str(root), capture_output=True, timeout=timeout
            )
            text = (proc.stdout + proc.stderr).decode("utf-8", "replace")
        except (OSError, subprocess.TimeoutExpired) as exc:
            report(False, "tool {}".format(" ".join(item["cmd"])), str(exc))
            continue
        ok = re.search(item.get("regex", "."), text) is not None
        report(ok, "tool {}".format(" ".join(item["cmd"])), text.strip()[:60])
    last = ""
    for step in spec.get("steps", []):
        try:
            proc = subprocess.run(  # noqa: S603 -- command comes from the local evidence manifest
                step["cmd"], cwd=str(root), capture_output=True, timeout=step.get("timeout", timeout)
            )
            out = proc.stdout.decode("utf-8", "replace")
        except (OSError, subprocess.TimeoutExpired) as exc:
            report(False, "step {}".format(step.get("id", "?")), str(exc))
            continue
        last = out
        reasons = []
        if proc.returncode != step.get("expect", {}).get("exit", 0):
            reasons.append(f"exit {proc.returncode}")
        want = step.get("expect", {}).get("sha256")
        got = hashlib.sha256(out.encode("utf-8")).hexdigest()
        if want and got != want:
            reasons.append(f"stdout digest {got[:16]} != recorded")
        regex = step.get("expect", {}).get("regex")
        if regex and re.search(regex, out) is None:
            reasons.append("required pattern missing")
        report(not reasons, "step {} digest={}".format(step.get("id", "?"), got[:16]), "; ".join(reasons))
    final = spec.get("final", {})
    if final:
        reasons = []
        if "sha256" in final and hashlib.sha256(last.encode("utf-8")).hexdigest() != final["sha256"]:
            reasons.append("final stdout digest differs")
        if "file" in final:
            path = root / final["file"]
            if not path.is_file():
                reasons.append("final file missing")
            elif digest_file(path) != final.get("sha256", digest_file(path)):
                reasons.append("final file digest differs")
        report(not reasons, "final", "; ".join(reasons))
    print(f"{passed} of {checks} checks passed")
    return 0 if checks and passed == checks else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Verify a writeup evidence manifest against local "
        "artifacts and recorded digests, or redact a draft "
        "before publication (no network access)."
    )
    sub = parser.add_subparsers(dest="mode", required=True)
    verify_p = sub.add_parser("verify", help="re-check artifact digests, tool versions and step digests")
    verify_p.add_argument("manifest", type=Path)
    verify_p.add_argument("--timeout", type=float, default=60.0)
    redact_p = sub.add_parser("redact", help="find flags, tokens, hosts and home paths in a draft")
    redact_p.add_argument("files", nargs="+", type=Path)
    redact_p.add_argument("--write", help="also emit a redacted copy at this path")
    redact_p.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    args = parser.parse_args(argv)
    if args.mode == "verify":
        return cmd_verify(args.manifest, args.timeout)
    return cmd_redact(args.files, args.write, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
