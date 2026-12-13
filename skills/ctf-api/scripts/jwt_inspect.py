#!/usr/bin/env python3
"""Read-only JWT / JWS header, claims, and hygiene inspector (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import sys


def b64url_decode(segment: str) -> bytes:
    padded = segment + "=" * ((4 - len(segment) % 4) % 4)
    return base64.urlsafe_b64decode(padded.encode("ascii"))


def format_epoch(value: object) -> str:
    if isinstance(value, (int, float)):
        dt = datetime.datetime.fromtimestamp(value, tz=datetime.UTC)
        return f"{value} ({dt.isoformat()})"
    return repr(value)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Decode and inspect a JWT without verifying or modifying signatures."
    )
    parser.add_argument("token", help="Compact JWS/JWT string (header.payload.signature)")
    args = parser.parse_args()

    parts = args.token.strip().split(".")
    if len(parts) not in (3, 5):
        print(f"error: expected 3 (JWS) or 5 (JWE) dot-separated segments, got {len(parts)}", file=sys.stderr)
        return 1

    try:
        header = json.loads(b64url_decode(parts[0]).decode("utf-8"))
    except Exception as exc:
        print(f"error: failed to decode JWT header: {exc}", file=sys.stderr)
        return 1

    print("=== HEADER ===")
    print(json.dumps(header, indent=2, ensure_ascii=False))

    if len(parts) == 5:
        print("type=JWE (encrypted payload; inspect enc/alg and decrypt with authorized key)")
        return 0

    try:
        payload = json.loads(b64url_decode(parts[1]).decode("utf-8"))
        print("=== PAYLOAD ===")
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    except Exception:
        print(f"=== PAYLOAD (non-JSON bytes, {len(b64url_decode(parts[1]))}B) ===")
        payload = {}

    sig_bytes = b64url_decode(parts[2]) if parts[2] else b""
    print(f"=== SIGNATURE ===\nbytes={len(sig_bytes)} empty={len(sig_bytes) == 0}")

    notes: list[str] = []
    alg = str(header.get("alg", ""))
    if alg.lower() == "none" or not sig_bytes:
        notes.append("alg=none or empty signature — check whether server rejects unsigned tokens")
    for hdr_key in ("kid", "jku", "x5u", "jwk", "x5c"):
        if hdr_key in header:
            notes.append(f"header includes {hdr_key!r} — verify strict server-side key allowlist")
    if isinstance(payload, dict):
        for ts_key in ("iat", "nbf", "exp"):
            if ts_key in payload:
                notes.append(f"{ts_key}={format_epoch(payload[ts_key])}")
        if "exp" not in payload:
            notes.append("missing exp claim — check token expiration enforcement")
    if notes:
        print("=== AUDIT NOTES ===")
        for note in notes:
            print(f"- {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
