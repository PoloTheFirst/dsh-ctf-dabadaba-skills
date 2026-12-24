"""Refresh derived records or compare them in memory."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent)]
import check_layout  # noqa: E402  # Load checked-in tooling after resolving this checkout.
import documentation  # noqa: E402  # Load checked-in tooling after resolving this checkout.
import version_code  # noqa: E402  # Load checked-in tooling after resolving this checkout.


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "refresh"])
    action = parser.parse_args().action
    version_code.check(ROOT)
    check_layout.verify(ROOT)
    outputs = documentation.entries(ROOT)
    for name, data in outputs.items():
        if (ROOT / name).resolve() != ROOT / name:
            raise ValueError("Refusing redirected documentation path")
        if data != (ROOT / name).read_bytes():
            if action == "check":
                raise SystemExit(f"Refresh stale {name} with tools/docs/manage.py refresh")
            (ROOT / name).write_bytes(data)
    print("Version, navigation and documentation records agree.")


if __name__ == "__main__":
    main()
