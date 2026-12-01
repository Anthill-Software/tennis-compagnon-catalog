"""Builds the package the app downloads: every racket sheet in one JSON file, dist/catalog.json.

Needs PyYAML. Run from the repository root, after tools/check.py:

    python3 tools/package.py [commit]

Each racket gets its id, the path of its sheet without the extension ("wilson/blade-98-16x19-v10-2026"), so that a
racket of the app stays linked to its sheet from one package to the next.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# Changes when the app must read the package differently.
FORMAT_VERSION = 1


def main() -> None:
    rackets = []
    for file in sorted((ROOT / "rackets").glob("*/*.yaml")):
        sheet = yaml.safe_load(file.read_text(encoding="utf-8"))
        rackets.append({"id": f"{file.parent.name}/{file.stem}", **sheet})
    package = {
        "format": "tennis-compagnon-catalog",
        "version": FORMAT_VERSION,
        "generated": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "commit": sys.argv[1] if len(sys.argv) > 1 else "",
        "license": "CC-BY-4.0",
        "rackets": rackets,
    }
    target = ROOT / "dist" / "catalog.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(package, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{target.relative_to(ROOT)}: {len(rackets)} rackets, {target.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
