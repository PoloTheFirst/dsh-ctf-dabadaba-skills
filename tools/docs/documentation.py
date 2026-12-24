"""Generate the public guide inventory without reading ignored prompt material."""

import hashlib
import json
from pathlib import Path
from typing import Any

INVENTORY = "docs/_meta/inventory.json"
CATALOG = "docs/_meta/catalog.json"
INDEX = "docs/FILE_INDEX.md"


def encode(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def entries(root: Path) -> dict[str, bytes]:
    inventory = json.loads((root / INVENTORY).read_bytes())
    previous = {item["path"]: item for item in inventory["originals"]}
    rows = []
    for name in sorted(
        (set(previous) | {p.relative_to(root).as_posix() for p in (root / "docs/maintainers").rglob("*.md")})
        - {INVENTORY, CATALOG, INDEX}
    ):
        file = root / name
        if (
            (not name.startswith("docs/") and name != "CHANGELOG.md")
            or name.startswith("docs/prompts/local/")
            or not file.is_relative_to(root)
            or file.resolve() != file
        ):
            raise ValueError(f"Unsafe catalog path {name}")
        data = file.read_bytes()
        item = previous.get(
            name,
            dict(path=name, originalPath=name, version="current-source", category="governance", frozen=False),
        )
        updated = dict(item, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
        if updated != item and (
            item["frozen"]
            or name.startswith("docs/history/")
            or (name.startswith("docs/prompts/") and not name.endswith("/INDEX.md"))
        ):
            raise ValueError(f"Archived record changed at {name}")
        rows.append(updated)
    inventory["originals"] = rows
    raw = encode(inventory)
    catalog: list[dict[str, Any]] = [
        *rows,
        dict(
            path=INVENTORY,
            originalPath=INVENTORY,
            version="current-source",
            category="reference",
            frozen=False,
            sha256=hashlib.sha256(raw).hexdigest(),
            bytes=len(raw),
        ),
    ]
    catalog.sort(key=lambda r: r["path"])
    intro, sep, old = (root / INDEX).read_text().partition("|---|---|\n")
    if not sep:
        raise ValueError("Missing file table")
    labels = {
        line.split("|")[1].strip(" `"): line.split("|")[2].strip()
        for line in old.splitlines()
        if line.startswith("| `")
    }
    table = "".join(f"| `{item['path']}` | {labels.get(item['path'], 'Current')} |\n" for item in catalog)
    return {
        INVENTORY: raw,
        CATALOG: encode(dict(files=catalog, schemaVersion=1)),
        INDEX: (intro + sep + table).encode(),
    }
