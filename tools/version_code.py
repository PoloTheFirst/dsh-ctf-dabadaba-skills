"""Check the existing BCM identity of the package and documentation."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def version_code(name: str) -> int:
    match = re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d?)\.(0|[1-9]\d?)(?:-dev\.([1-9]\d?))?", name, re.ASCII)
    if not match:
        raise ValueError(f"Invalid version {name}")
    major, minor, patch, development = (int(x) for x in match.groups("100"))
    if patch == 0 and development != 100:
        raise ValueError("A development patch must follow an existing patch")
    return (major * 10000 + minor * 100 + patch) * 100 + development - 100


def check(root: Path) -> str:
    name = (root / "version.txt").read_text().strip()
    code = version_code(name)
    registry = json.loads((root / "docs/_meta/versions.json").read_bytes())
    package = json.loads((root / "package.json").read_bytes())
    matches = [v for v in registry["versions"] if v["id"] == name]
    if len(matches) != 1 or matches[0]["versionName"] != name or matches[0]["versionCode"] != code:
        raise ValueError("Review the current registry row")
    if registry["current"] != name or package["version"] != name:
        raise ValueError("Registry and package must use version.txt")
    notes = (root / "CHANGELOG.md").read_text()
    if not notes.startswith(f"## v{name} (") or not notes.rstrip().endswith(
        f"**Version code/name: {code} / {name}.**"
    ):
        raise ValueError("Check the current changelog heading and footer")
    return name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    current = check(ROOT) if args.check else (ROOT / "version.txt").read_text().strip()
    print(version_code(current))
