"""Checks every racket sheet of the catalogue: its format (schema/racket.schema.json), then that it holds together.

Needs PyYAML and jsonschema (pip install pyyaml jsonschema). Run from the repository root:

    python3 tools/check.py

Prints each problem and ends with a non-zero status if there is any: the check of every proposal.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "racket.schema.json").read_text(encoding="utf-8"))


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def holes_of(sheet: dict) -> list[str]:
    """Every hole the sheet names."""
    found = list(sheet.get("mains_skip", [])) + list(sheet.get("shared_holes", []))
    for method in ("one_piece", "two_pieces"):
        part = sheet.get(method, {})
        found += part.get("mains", {}).get("tie_off", [])
        crosses = part.get("crosses", {})
        found += crosses.get("tie_off", [])
        found += [crosses[key] for key in ("start", "starting_knot") if key in crosses]
    return found


def coherence(sheet: dict) -> list[str]:
    """What the schema cannot see: holes beyond the frame, a range upside down, two methods that disagree."""
    problems = []
    mains, crosses = sheet["pattern"]["mains"], sheet["pattern"]["crosses"]
    # Counted from the centre of the head or of the throat, a side has (mains + crosses) holes: no hole number is
    # beyond that.
    last = mains + crosses
    for hole in holes_of(sheet):
        if int(hole[:-1]) > last:
            problems.append(f"hole {hole} beyond the {last} holes of a side")
    for unit, values in sheet.get("tension", {}).items():
        if values[0] > values[1]:
            problems.append(f"tension in {unit}: low above high")
    kg, lb = sheet.get("tension", {}).get("kg"), sheet.get("tension", {}).get("lb")
    # Some manufacturers print kilograms and pounds that do not match: kept as printed, with a note saying so.
    if kg and lb and any(abs(k * 2.20462 - p) > 3 for k, p in zip(kg, lb)) and "notes" not in sheet:
        problems.append(f"tension: {kg} kg is not {lb} lb (if the manufacturer prints it so, say it in notes)")
    if not ("one_piece" in sheet or "two_pieces" in sheet or "head_size" in sheet):
        problems.append("nothing to string with: neither one piece, two pieces, nor head size")
    return problems


def main() -> int:
    validator = Draft202012Validator(SCHEMA)
    problems = 0
    seen: dict[tuple, Path] = {}
    files = sorted((ROOT / "rackets").glob("*/*.yaml"))
    for file in files:
        name = file.relative_to(ROOT)
        sheet = yaml.safe_load(file.read_text(encoding="utf-8"))
        errors = [f"{'/'.join(map(str, error.path)) or 'sheet'}: {error.message}" for error in validator.iter_errors(sheet)]
        if not errors:
            errors = coherence(sheet)
            if file.parent.name != slug(sheet["brand"]):
                errors.append(f"in rackets/{file.parent.name}/, but the brand is {sheet['brand']}")
            key = (sheet["brand"].lower(), sheet["model"].lower(), sheet.get("year"))
            if key in seen:
                errors.append(f"the same racket as {seen[key].relative_to(ROOT)}")
            seen[key] = file
        for error in errors:
            print(f"{name}: {error}")
        problems += len(errors)
    print(f"{len(files)} sheets, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
