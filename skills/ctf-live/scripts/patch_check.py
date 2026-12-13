#!/usr/bin/env python3
"""Offline attack-defence drill grader: audit a unified patch, then replay local repro probes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

GUARD_MARKERS = (
    "realpath",
    "abspath",
    "resolve(",
    "is_relative_to",
    "startswith",
    "allowlist",
    "whitelist",
    "shlex",
    "execv",
    "subprocess.run([",
    "validate",
    "sanitiz",
    "escape",
    "bind_params",
    "parameteri",
    "placeholder",
    "int(",
    "isinstance",
    "re.fullmatch",
    "re.match",
    "try:",
)
SINK_MARKERS = (
    "os.system",
    "os.popen",
    "shell=True",
    "eval(",
    "exec(",
    "../",
    "%2e%2e",
    "pickle.loads",
    "yaml.load(",
    ".format(",
    'execute(" +',
    "query +",
    "+ query",
    'f"',
    "requests.get(" + "url)",
)


def parse_patch(text):
    files, cur, lineno = [], None, 0
    for raw in text.splitlines():
        if raw.startswith("+++"):
            cur = {
                "name": raw[4:].split("\t")[0].strip(),
                "hunks": 0,
                "added": 0,
                "removed": 0,
                "guards": [],
                "sinks": [],
            }
            files.append(cur)
            continue
        if raw.startswith(("---", "diff ", "index ", "new file", "deleted file", "similarity", "rename")):
            continue
        if cur is None:
            continue
        if raw.startswith("@@"):
            cur["hunks"] += 1
            match = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", raw)
            lineno = int(match.group(1)) if match else lineno
            continue
        if raw.startswith("+"):
            cur["added"] += 1
            body = raw[1:]
            hit = next((m for m in GUARD_MARKERS if m in body), None)
            if hit:
                cur["guards"].append((lineno, hit))
            lineno += 1
        elif raw.startswith("-"):
            cur["removed"] += 1
            hit = next((m for m in SINK_MARKERS if m in raw[1:]), None)
            if hit:
                cur["sinks"].append((hit,))
        elif raw.startswith(" "):
            lineno += 1
    return files


def verdict(rec):
    if rec["added"] == 0:
        return "deletion or move only: nothing added enforces the fix"
    if not rec["guards"]:
        return "no guard marker in added lines: filter or cosmetic change, prove the payload still fails"
    if not rec["sinks"]:
        return "guard added but no known sink line removed: look for a second path to the same sink"
    return "guard added and sink line removed: candidate root-cause fix, confirm with replay"


def cmd_audit(paths):
    issues = 0
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"error: {path}: {exc}", file=sys.stderr)
            issues += 1
            continue
        records = parse_patch(text)
        print(f"== {path} ({len(records)} file(s) touched)")
        if not records:
            print("   not a unified diff: no +++ file header found")
        for rec in records:
            print("   {}: hunks {}, +{}, -{}".format(rec["name"], rec["hunks"], rec["added"], rec["removed"]))
            print("      guards: {}".format(", ".join(f"{m}@{n}" for n, m in rec["guards"]) or "none"))
            print("      sinks removed: {}".format(", ".join(m for (m,) in rec["sinks"]) or "none"))
            print(f"      verdict: {verdict(rec)}")
    return 1 if issues else 0


def run_probe(probe, root, timeout):
    try:
        proc = subprocess.run(  # noqa: S603 -- command comes from the local probe manifest
            probe["cmd"],
            cwd=probe.get("cwd", str(root)),
            capture_output=True,
            timeout=probe.get("timeout", timeout),
            shell=False,
        )
        out = proc.stdout.decode("utf-8", "replace")
        return out, proc.returncode, False
    except subprocess.TimeoutExpired:
        return "", None, True
    except OSError as exc:
        return "", f"spawn-error: {exc}", False


def check_probe(probe, out, code, timed_out):
    if timed_out:
        return ["timed out"]
    expect = probe.get("expect", {})
    want = expect.get("exit", 0)
    if code != want:
        return [f"exit {code} != {want}"]
    reasons = []
    if "stdout" in expect and out.strip() != expect["stdout"]:
        reasons.append("stdout {!r} != {!r}".format(out.strip()[:60], expect["stdout"]))
    if "regex" in expect:
        found = re.search(expect["regex"], out) is not None
        if expect.get("invert") and found:
            reasons.append("forbidden pattern matched")
        elif not expect.get("invert") and not found:
            reasons.append("required pattern missing")
    if "sha256" in expect and hashlib.sha256(out.encode("utf-8")).hexdigest() != expect["sha256"]:
        reasons.append("stdout digest mismatch")
    return reasons


def cmd_replay(manifest, timeout):
    try:
        spec = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: {manifest}: {exc}", file=sys.stderr)
        return 2
    probes = spec.get("probes", [])
    if not probes:
        print("error: manifest has no probes", file=sys.stderr)
        return 2
    root = manifest.parent
    passed = 0
    print(f"== {manifest} ({len(probes)} probes)")
    for probe in probes:
        out, code, timed_out = run_probe(probe, root, timeout)
        reasons = check_probe(probe, out, code, timed_out)
        digest = hashlib.sha256(out.encode("utf-8")).hexdigest()[:16]
        label = probe.get("id", " ".join(str(c) for c in probe["cmd"]))
        print(
            "   {:<4} {} digest={}{}".format(
                "PASS" if not reasons else "FAIL",
                label,
                digest,
                "" if not reasons else "  " + "; ".join(reasons),
            )
        )
        passed += 0 if reasons else 1
    print(f"{passed} of {len(probes)} probes passed")
    return 0 if passed == len(probes) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit a unified patch and replay local repro probes "
        "(read-only on the patch, no sockets opened by this tool)."
    )
    sub = parser.add_subparsers(dest="mode", required=True)
    audit_p = sub.add_parser("audit", help="summarize one or more unified diffs and grade each file")
    audit_p.add_argument("patches", nargs="+", type=Path)
    replay_p = sub.add_parser("replay", help="run the probes in a JSON manifest and grade them")
    replay_p.add_argument("manifest", type=Path)
    replay_p.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args(argv)
    if args.mode == "audit":
        return cmd_audit(args.patches)
    return cmd_replay(args.manifest, args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())
