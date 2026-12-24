"""Create a maintainer draft. Never overwrite an existing guide."""

import argparse
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("kind", choices=["guide", "report", "handoff", "prompt"])
parser.add_argument("slug", type=lambda s: s.strip())
args = parser.parse_args()
if not re.fullmatch("[a-z][a-z0-9-]{1,63}", args.slug):
    parser.error("Use a short lowercase filename without an extension")
base = root / "docs/maintainers"
template = base / "templates" / (args.kind + ".md")
if template.resolve() != template:
    raise SystemExit("Refusing redirected template")
draft = template.read_text().split("<!-- draft -->\n", 1)[1]
with (base / (args.slug + ".md")).open("x", encoding="utf-8") as out:
    out.write("# " + args.slug.replace("-", " ").capitalize() + "\n\n" + draft)
