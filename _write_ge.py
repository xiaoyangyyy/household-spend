# -*- coding: utf-8 -*-
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import openpyxl

ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe" / "ge"
PAGE = "https://www.geostat.ge/ka/modules/categories/51"
FILES = {
    "201": (
        "201.xlsx",
        "https://geostat.ge/media/79269/201_mosaxleobis-sashualo-tviuri-xarjebis-ganawileba.xlsx",
    ),
    "202": (
        "202.xlsx",
        "https://geostat.ge/media/79270/202_mosaxleobis-sashualo-Tviuri-xarjebis-ganawileba-qalaq-soflis-mixedvit.xlsx",
    ),
    "203": (
        "203.xlsx",
        "https://geostat.ge/media/79271/203_mosaxleobis-sashualo-tviuri-xarjebis-ganawileba-regionebis-mixedvit.xlsx",
    ),
    "204": (
        "204.xlsx",
        "https://geostat.ge/media/79272/204_ert-shinameurneobaze-sashualo-tviuri-xarjebis-ganawileba.xlsx",
    ),
    "205": (
        "205.xlsx",
        "https://geostat.ge/media/79273/205_ert-shinameurneobaze-sashualo-tviuri-xarjebis-ganawileba-qalaq-soflis-mixedvit.xlsx",
    ),
    "206": (
        "206.xlsx",
        "https://geostat.ge/media/79274/206_ert-shinameurneobaze-sashualo-tviuri-xarjebis-ganawileba-regionebis-mixedvit.xlsx",
    ),
    "207": (
        "207.xlsx",
        "https://geostat.ge/media/79275/207_ert-sulze-sashualo-tviuri-xarjebis-ganawileba.xlsx",
    ),
    "208": (
        "208.xlsx",
        "https://geostat.ge/media/79276/208_ert-sulze-sashualo-tviuri-xarjebis-ganawileba-qalaq-soflis-mixedvit.xlsx",
    ),
    "209": (
        "209.xlsx",
        "https://geostat.ge/media/79277/209_ert-sulze-sashualo-tviuri-xarjebis-ganawileba-regionebis-mixedvit.xlsx",
    ),
}
BLANK = {"", "…", "...", "..", ".", "-", "x", "X", "na", "–"}


def shown(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    quant = Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(quant)


def heading(cell):
    text = str(cell or "").replace("\r", "").strip()
    title, unit = text, ""
    match = re.search(r"\(([^)]+)\)\s*$", text, re.S)
    if match:
        unit = match.group(1).replace("\n", "").strip()
        title = text[: match.start()].replace("\n", " ").strip()
    return title, unit


def clean_geo(value):
    text = str(value).replace("\n", "").strip()
    mark = ""
    if text.endswith("**"):
        mark = "**"
        text = text[:-2].strip()
    elif text.endswith("*"):
        mark = "*"
        text = text[:-1].strip()
    return text, mark


def year_header(sheet, row):
    if sheet.cell(row, 1).value not in (None, ""):
        return None
    found = []
    for col in range(2, sheet.max_column + 1):
        value = sheet.cell(row, col).value
        if isinstance(value, (int, float)) and not isinstance(value, bool) and 1990 < value < 2100 and float(value) == int(value):
            found.append((col, str(int(value))))
        elif value not in (None, ""):
            return None
    return found or None


def footnotes(sheet):
    source = ""
    marks = {}
    for row in range(1, sheet.max_row + 1):
        value = sheet.cell(row, 1).value
        if not isinstance(value, str):
            continue
        text = value.strip()
        if text.startswith("წყარო"):
            source = text
        elif text.startswith("**"):
            marks["**"] = text
        elif text.startswith("*"):
            marks["*"] = text
    return source, marks


def region_headers(sheet):
    headers = []
    for col in range(2, sheet.max_column + 1):
        value = sheet.cell(2, col).value
        if value in (None, ""):
            continue
        name, mark = clean_geo(value)
        headers.append((col, name, mark))
    return headers


def parse(code, filename):
    sheet = openpyxl.load_workbook(PROBE / filename, data_only=True)["1"]
    title, unit = heading(sheet.cell(1, 1).value)
    source, marks = footnotes(sheet)
    headers = region_headers(sheet)
    rows = []
    geo = "საქართველო"
    geo_mark = ""
    geo_i = 0
    years = None
    year = None
    for row in range(2, sheet.max_row + 1):
        label = sheet.cell(row, 1).value
        found = year_header(sheet, row)
        if found:
            years = found
            year = None
            continue
        if isinstance(label, (int, float)) and not isinstance(label, bool) and 1990 < label < 2100:
            year = str(int(label))
            years = None
            continue
        if not isinstance(label, str):
            continue
        text = label.strip()
        if not text or text.startswith(("წყარო", "*", ".")):
            continue
        filled = [
            sheet.cell(row, col).value
            for col in range(2, sheet.max_column + 1)
            if sheet.cell(row, col).value not in (None, "")
        ]
        if not filled:
            geo, geo_mark = clean_geo(text)
            geo_i += 1
            continue
        category = text.replace("\n", " ")
        indent = 0 if re.match(r"^\d", category) else 1
        note = source
        if years:
            use_mark = geo_mark
            use_geo = geo
            use_i = geo_i
            pairs = []
            for col, one_year in years:
                pairs.append((col, use_geo, use_i, use_mark, one_year, sheet.cell(row, col).value))
        elif year and headers:
            pairs = [
                (col, name, col, mark, year, sheet.cell(row, col).value)
                for col, name, mark in headers
            ]
        else:
            continue
        for col, one_geo, one_i, mark, one_year, raw in pairs:
            if isinstance(raw, str) and raw.strip() in BLANK:
                continue
            value = shown(raw)
            if value is None:
                continue
            row_note = note
            if mark and mark in marks:
                row_note = f"{note} {marks[mark]}".strip()
            rows.append({
                "id": f"GE-HBS-{code}-{one_i}-{row}-{col}-{one_year}",
                "geo": one_geo,
                "year": one_year,
                "category": category,
                "indent": indent,
                "statistic": title,
                "value": value,
                "unit": unit,
                "source": "geostat-hbs",
                "table": code,
                "source_url": FILES[code][1],
                "authority": "საქართველოს სტატისტიკის ეროვნული სამსახური",
                "text_language": "ka",
                "note": row_note,
                "page": PAGE,
            })
    return rows


def main():
    rows = []
    for code, (filename, _url) in FILES.items():
        part = parse(code, filename)
        rows.extend(part)
        print(code, len(part), part[0]["statistic"], part[0]["unit"], flush=True)
    ids = [row["id"] for row in rows]
    print("rows", len(rows), "ids", len(set(ids)), flush=True)
    food = "სურსათზე, სასმელზე, თამბაქოს ნაწარმზე"
    total = "6. ხარჯები, სულ (3+5)"
    for code, geo in (("201", "საქართველო"), ("204", "საქართველო"), ("207", "საქართველო")):
        hit = next(row for row in rows if row["table"] == code and row["year"] == "2025" and row["geo"] == geo and row["category"] == total)
        print(code, "2025 total", hit["value"], hit["unit"], flush=True)
    food_row = next(row for row in rows if row["table"] == "204" and row["year"] == "2025" and row["category"] == food)
    print("204 food", food_row["value"], flush=True)
    regional = next(row for row in rows if row["table"] == "206" and row["year"] == "2025" and row["geo"] == "საქართველო" and row["category"] == total)
    print("206 Georgia total", regional["value"], flush=True)
    blanks = [row for row in rows if isinstance(row["value"], str)]
    print("string values", len(blanks), flush=True)
    path = ROOT / "ge_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
