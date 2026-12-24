"""Verify the ignored prompt archive, optionally restoring missing pins from a trusted checkout."""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

ARCHIVE = Path("docs/prompts/local")
PINS = ARCHIVE.parent / "verbatim.txt"


def git(root: Path, *args: str) -> bytes:
    executable = shutil.which("git")
    if not executable:
        raise ValueError("Git is required to verify the committed pins")
    # Git subcommands are fixed by the caller. Variable filenames follow a -- separator.
    return subprocess.check_output([executable, *args], cwd=root)  # noqa: S603  # Argument vector without shell


def checked_path(root: Path, name: str) -> Path:
    relative = ARCHIVE / name
    target = root / relative
    if target.resolve() != target or target.is_symlink():
        raise ValueError(f"Refusing symlinks for {relative}")
    if git(root, "ls-files", "--", str(relative)):
        raise ValueError(f"Tracked private file at {relative}")
    git(root, "check-ignore", "--", str(relative))
    return target


def verify(root: Path, source: Path | None = None) -> int:
    pins = git(root, "show", f"HEAD:{PINS}")
    if (root / PINS).read_bytes() != pins:
        raise ValueError("Review changes to the committed pin list before restoring the archive")
    expected = {}
    for line in pins.decode().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        path, digest = line.split()
        path = path.removeprefix("docs/prompts/")
        if not path.startswith("local/"):
            continue
        name = path.removeprefix("local/")
        if (
            not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\.md", name)
            or not re.fullmatch(r"[a-f0-9]{64}", digest)
            or name in expected
        ):
            raise ValueError("Invalid or duplicate private pin")
        expected[name] = digest
    if not expected:
        raise ValueError("Missing private provenance records")

    # Verify the entire set before creating any files. Never replace a local edit.
    missing = {}
    for name, digest in expected.items():
        target = checked_path(root, name)
        original = target if target.exists() or source is None else checked_path(source, name)
        if not original.is_file():
            raise ValueError(f"Missing private record for {name}")
        data = original.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {name}")
        if original != target:
            missing[target] = data

    if missing:
        (root / ARCHIVE).mkdir(mode=0o700, exist_ok=True)
    for target, data in missing.items():
        with os.fdopen(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
            out.write(data)
    return verify(root) if missing else len(expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Trusted local project root, only for missing files")
    args = parser.parse_args()
    try:
        count = verify(Path(__file__).resolve().parents[2], args.source.resolve() if args.source else None)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Verified {count} ignored private records against committed SHA-256 pins.")
