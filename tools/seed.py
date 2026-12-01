"""Builds the first racket sheets of the catalogue from manufacturers' stringing instructions.

Needs pypdf and PyYAML (pip install pypdf pyyaml). The manufacturers' PDF files are not kept in this repository:
download them first, then run from the repository root:

    python3 tools/seed.py wilson <folder of the Wilson PDF files> <file of their URLs, one per line>
    python3 tools/seed.py head <HEAD stringing instructions PDF> "<title of the document>"

Only the facts are taken (pattern, holes, lengths, tension), with a link to their source. A sheet whose text cannot
be read (a scanned page) or that does not give the pattern is left out and listed. Every sheet starts as
"proposed": a contributor checks it against the manufacturer's sheet before it is "verified".
"""

from __future__ import annotations

import re
import sys
import unicodedata
import urllib.parse
from pathlib import Path

import yaml
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
RACKETS = ROOT / "rackets"

HOLE = r"\d{1,2}[HT]"


def slug(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


def holes(text: str) -> list[str]:
    """The holes named in [text] (8H, 10T…), in order, without repeats."""
    found = []
    for hole in re.findall(HOLE, text.replace(" ", "")):
        if hole not in found:
            found.append(hole)
    return found


def metres(text: str) -> float:
    return float(text.replace(",", "."))


class _Dumper(yaml.SafeDumper):
    """Writes every value in full: no "&id001" anchors for the parts two methods share."""

    def ignore_aliases(self, data: object) -> bool:
        return True


def mismatch_note(sheet: dict) -> dict:
    """[sheet], with a note when its manufacturer prints kilograms and pounds that do not match."""
    tension = sheet.get("tension", {})
    kg, lb = tension.get("kg"), tension.get("lb")
    if kg and lb and any(abs(k * 2.20462 - p) > 3 for k, p in zip(kg, lb)):
        note = (f"The manufacturer's sheet prints {kg[0]}-{kg[1]} kg and {lb[0]}-{lb[1]} lb, which do not match; "
                "both are kept as printed.")
        sheet = sheet | {"notes": note}
    return sheet


def write(sheet: dict, name: str) -> Path:
    sheet = mismatch_note(sheet)
    target = RACKETS / slug(sheet["brand"]) / f"{slug(name)}.yaml"
    target.parent.mkdir(parents=True, exist_ok=True)
    # Short lists on one line ([8H, 8T]), the rest as blocks.
    body = yaml.dump(sheet, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=120, default_flow_style=None)
    target.write_text(f"# {sheet['brand']} {sheet['model']}\n{body}", encoding="utf-8")
    return target


# Wilson -----------------------------------------------------------------------------------------------------------
# Wilson counts the holes from the centre of the head (H) or of the throat (T), as the club's booklet does.


def wilson_name(file: str) -> tuple[str, int | None]:
    """The model and its year, from the name of the file Wilson gives it."""
    stem = Path(file).stem
    year = None
    if match := re.match(r"(\d{4})\d{4}_", stem):
        year = int(match[1])
        stem = stem[match.end():]
    stem = re.sub(r"(_|\s)?StringingInstructions$", "", stem)
    stem = re.sub(r"_\d$", "", stem).replace("_", " ")
    stem = re.sub(r"^Wilson\s+", "", stem, flags=re.IGNORECASE)
    if match := re.search(r"\s(20\d\d)$", stem):
        year = year or int(match[1])
        stem = stem[: match.start()]
    stem = re.sub(r"StringingInstructions", "", stem)
    stem = re.sub(r"\b(Pro)(Staff)\b", r"\1 \2", stem, flags=re.IGNORECASE)
    stem = re.sub(r"\b(Blade|Ultra|Clash)(Pro)\b", r"\1 \2", stem)
    stem = re.sub(r"\b(Blade|Ultra|Clash|Burn|Juice|Shift)(\d)", r"\1 \2", stem)
    stem = re.sub(r"\b[vV](\d+)(\.0)?\b", r"v\1", stem)
    stem = re.sub(r"\s+", " ", stem).strip()
    # "Blade v10 98 16x19" reads "Blade 98 16x19 v10", as Wilson prints it on the sheet.
    if match := re.match(r"(.+?) (v\d+) (.+)$", stem):
        stem = f"{match[1]} {match[3]} {match[2]}"
    return stem, year


def readable(text: str) -> str:
    """[text] on one line, its ligatures ("ﬀ" in "Tie oﬀ") and curly quotes made plain."""
    plain = unicodedata.normalize("NFKC", text).replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", plain)


def wilson_sheet(text: str, model: str, year: int | None, url: str) -> dict | None:
    flat = readable(text)
    pattern = re.search(r"(\d{2}) Mains x (\d{2}) Crosses", flat, flags=re.IGNORECASE)
    if not pattern:
        return None
    if year is None and (match := re.search(r"©\s?(20\d\d)", flat)):
        year = int(match[1])
    sheet: dict = {"brand": "Wilson", "model": model}
    if year:
        sheet["year"] = year
    sheet["pattern"] = {"mains": int(pattern[1]), "crosses": int(pattern[2])}
    start = re.search(r"Start mains at (head|throat|top|bottom)", flat, flags=re.IGNORECASE)
    if start:
        sheet["mains_start"] = {"top": "head", "bottom": "throat"}.get(start[1].lower(), start[1].lower())
    if tension := re.search(r"(\d{2}) ?- ?(\d{2}) lbs?\.? \((\d{2}) ?- ?(\d{2}) kgs?\.?\)", flat):
        sheet["tension"] = {"kg": [int(tension[3]), int(tension[4])], "lb": [int(tension[1]), int(tension[2])]}
    skip = re.search(r"Mains skip ([^.]*)\.", flat, flags=re.IGNORECASE)
    mains_tie = re.search(r"Tie off mains at ([^.]*)\.", flat, flags=re.IGNORECASE)
    mains = {}
    if mains_tie:
        mains["tie_off"] = holes(mains_tie[1])
    if skip:
        sheet["mains_skip"] = holes(skip[1])
    if shared := re.search(r"Shared holes?:? ([^.]*)\.", flat, flags=re.IGNORECASE):
        sheet["shared_holes"] = holes(shared[1])

    def crosses(part: str) -> dict:
        found = {}
        if match := re.search(r"Start (?:crosses|X'?s) at (?:top|bottom|head|throat)?\s*(?:at )?(" + HOLE + ")",
                              part, flags=re.IGNORECASE):
            found["start"] = match[1]
        if match := re.search(r"Tie off (?:crosses|X'?s) at ([^.]*)\.", part, flags=re.IGNORECASE):
            found["tie_off"] = holes(match[1])
        return found

    one = re.search(r"One (\d{2})'? \((\d{1,2}(?:[.,]\d)?) ?m\) length", flat, flags=re.IGNORECASE)
    two = re.search(r"(\d{2})'? \((\d{1,2}(?:[.,]\d)?) ?m\) mains and (\d{2})'? \((\d{1,2}(?:[.,]\d)?) ?m\) crosses",
                    flat, flags=re.IGNORECASE)
    # Newer sheets give each method a paragraph; older ones say "If one-piece stringing" for the crosses only.
    one_part = re.search(r"ONE PIECE STRINGING(.*?)(TWO PIECE STRINGING|$)", flat)
    two_part = re.search(r"TWO PIECE STRINGING(.*?)(STRING PATTERN|$)", flat)
    if_one = re.search(r"If one-?piece stringing:(.*?)(If two|$)", flat, flags=re.IGNORECASE)
    if_two = re.search(r"If two-?piece stringing:(.*?)(Stringing Instructions|Recommended|$)", flat,
                       flags=re.IGNORECASE)
    if one:
        piece = {"length_m": metres(one[2])} | ({"mains": dict(mains)} if mains else {})
        piece["crosses"] = crosses((one_part or if_one or flat)[1] if (one_part or if_one) else flat)
        sheet["one_piece"] = piece
    if two:
        piece = {"mains_m": metres(two[2]), "crosses_m": metres(two[4])} | ({"mains": dict(mains)} if mains else {})
        if two_part or if_two:
            piece["crosses"] = crosses((two_part or if_two)[1])
        sheet["two_pieces"] = piece
    if "one_piece" not in sheet and "two_pieces" not in sheet:
        return None
    sheet["source"] = {"type": "manufacturer", "url": url}
    sheet["status"] = "proposed"
    return sheet


def seed_wilson(folder: Path, links: Path) -> None:
    urls = {urllib.parse.unquote(Path(urllib.parse.urlparse(line.strip()).path).name): line.strip()
            for line in links.read_text().splitlines() if line.strip()}
    written, left = 0, []
    for file in sorted(folder.glob("*.pdf")) + sorted(folder.glob("*.PDF")):
        text = "\n".join(page.extract_text() or "" for page in PdfReader(file).pages)
        model, year = wilson_name(file.name)
        sheet = wilson_sheet(text, model, year, urls.get(file.name, ""))
        if sheet is None:
            left.append(file.name)
            continue
        write(sheet, f"{model} {year or ''}")
        written += 1
    print(f"Wilson: {written} sheets; left out (no readable text or no pattern): {len(left)}")
    for name in left:
        print("  -", name)


# HEAD -------------------------------------------------------------------------------------------------------------
# HEAD numbers the holes of each side from the centre of the throat (1) to the centre of the head: hole k of a side
# with n holes is kT, or (n + 1 - k)H when nearer the head.


def head_hole(number: int, per_side: int) -> str:
    return f"{number}T" if number <= per_side // 2 else f"{per_side + 1 - number}H"


def head_holes(text: str, per_side: int) -> list[str]:
    found = []
    for number in re.findall(r"[LR] ?(\d{1,2})", text):
        hole = head_hole(int(number), per_side)
        if hole not in found:
            found.append(hole)
    return found


def head_sheet(text: str, model: str, document: str, page: int | None) -> dict | None:
    flat = readable(text)
    pattern = re.search(r"String Pattern: (\d{2}) Main \(([\d,]+) m.*?\) (\d{2}) Cross \(([\d,]+) m", flat)
    mains_part = re.search(r"Main Strings (.*?)(Cross Strings|$)", flat)
    crosses_part = re.search(r"Cross Strings (.*?)(\.COM|For optimum|$)", flat)
    if not pattern or not mains_part or not crosses_part:
        return None
    mains_count, crosses_count = int(pattern[1]), int(pattern[3])
    per_side = mains_count + crosses_count
    # "Radical MP 2021": the model, and its year apart.
    year = re.search(r"\s(20\d\d)$", model)
    sheet: dict = {"brand": "HEAD", "model": model[: year.start()] if year else model}
    if year:
        sheet["year"] = int(year[1])
    sheet["pattern"] = {"mains": mains_count, "crosses": crosses_count}
    sheet["mains_start"] = "head" if re.search(r"Start at the top", mains_part[1]) else "throat"
    if tension := re.search(r"Tension: (\d{2}) ?- ?(\d{2}) kg / (\d{2}) ?- ?(\d{2}) lbs", flat):
        sheet["tension"] = {"kg": [int(tension[1]), int(tension[2])], "lb": [int(tension[3]), int(tension[4])]}
    mains_text = mains_part[1]
    skip = re.search(r"skipping holes (.*?)\. Tie off", mains_text)
    tie = re.search(r"Tie off at holes? (.*?)\.", mains_text)
    crosses_text = crosses_part[1]
    knot = re.search(r"Tie on the cross strings at hole (.*?) and lace", crosses_text)
    first = re.search(r"lace string through hole (.*?)\.", crosses_text)
    cross_tie = re.search(r"Tie off at hole (.*?)\.", crosses_text)
    if skip:
        sheet["mains_skip"] = head_holes(skip[1], per_side)
    two = {"mains_m": metres(pattern[2]), "crosses_m": metres(pattern[4])}
    if tie:
        two["mains"] = {"tie_off": head_holes(tie[1], per_side)}
    crosses: dict = {}
    if knot:
        crosses["starting_knot"] = head_holes(knot[1], per_side)[0]
    if first:
        crosses["start"] = head_holes(first[1], per_side)[0]
    if cross_tie:
        crosses["tie_off"] = head_holes(cross_tie[1], per_side)
    two["crosses"] = crosses
    sheet["two_pieces"] = two
    if total := re.search(r"Total String Length: ([\d,]+) m", flat):
        sheet["length_m"] = metres(total[1])
    if string := re.search(r"performance use: (.*?) Total String", flat):
        sheet["recommended_string"] = string[1].strip()
    source = {"type": "manufacturer", "title": document}
    if page:
        source["page"] = page
    sheet["source"] = source
    sheet["status"] = "proposed"
    return sheet


def head_model(text: str) -> str | None:
    """The model printed on a page of the HEAD document, in capitals."""
    for line in text.splitlines():
        line = line.strip()
        if re.fullmatch(r"(GRAPHENE 360\+ |IG |RADICAL |AUXETIC )?[A-Z0-9 +&./-]{4,}", line) and "COM" not in line:
            if line.startswith(("RADICAL", "GRAPHENE 360+", "IG ", "AUXETIC")):
                return line
    return None


def title_case(model: str) -> str:
    words = []
    for word in model.split():
        words.append(word if re.fullmatch(r"(MP|PRO|S|IG|360\+|&)", word) else word.capitalize())
    return " ".join(words)


def seed_head(pdf: Path, document: str, skip_pages: set[int]) -> None:
    written, left = 0, []
    pages = PdfReader(pdf).pages
    for number, page in enumerate(pages, start=1):
        if number in skip_pages:
            left.append(f"page {number} (set aside)")
            continue
        text = page.extract_text() or ""
        model = head_model(text)
        sheet = head_sheet(text, title_case(model), document, number if len(pages) > 1 else None) if model else None
        if sheet is None:
            left.append(f"page {number}")
            continue
        # The models of a yearly document are that year's.
        if "year" not in sheet and document[-4:].isdigit():
            sheet = {"brand": sheet["brand"], "model": sheet["model"], "year": int(document[-4:])} | sheet
        write(sheet, f"{sheet['model']} {sheet.get('year', '')}")
        written += 1
    print(f"HEAD ({document}): {written} sheets; left out: {left}")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["wilson", folder, links]:
            seed_wilson(Path(folder), Path(links))
        case ["head", pdf, document, *skip]:
            seed_head(Path(pdf), document, {int(page) for page in skip})
        case _:
            sys.exit(__doc__)
