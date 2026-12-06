# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
URL = "https://monstat.org/uploads/files/apd/2025/Ispravka%20Podaci/Anketa%20o%20potro%C5%A1nji%20doma%C4%87instava.xls"
PAGE = "https://www.monstat.org/cg/page.php?id=72&pageid=71"
SKIP = (
    "anketirani",
    "ocijenjeni",
    "prosječan broj",
    "ukupna raspoloživa",
    "zarade",
    "prihodi",
    "primanja",
    "ostala primanja",
    "donacije",
    "pokloni",
    "ostala raspoloživa",
    "tabela 2",
    "domaćinstva sva",
    "šporet",
    "električni šporet",
    "električna peć",
    "bojler",
    "frižider",
    "zamrzivač",
    "mašina",
    "pegla",
    "fen",
    "usisivač",
    "klima",
    "televizor",
    "satelitska",
    "radio",
    "personalni",
    "priključak",
    "fotografski",
    "telefon",
    "mobilni",
    "putnički",
)


def clean(value):
    return re.sub(r"\s+", " ", str(value).replace("\n", " ")).strip()


def number(value):
    if value == "" or value is None:
        return None
    if isinstance(value, str):
        text = value.strip().replace(" ", "")
        if text.lower() in {"", ".", "..", "-", "x"}:
            return None
        text = text.replace(",", ".")
        try:
            value = float(text)
        except ValueError:
            return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if float(value) == int(value):
        return int(value)
    return float(value)


def skip_label(label):
    low = label.casefold()
    return any(low.startswith(prefix) for prefix in SKIP)


def side_by_side(sheet):
    for row in range(min(sheet.nrows, 3)):
        for col in range(sheet.ncols):
            value = sheet.cell_value(row, col)
            if isinstance(value, str) and "Tabela 3" in value:
                return True
    return False


def geos_from(sheet, row, start, end):
    found = []
    for col in range(start, end):
        value = sheet.cell_value(row, col)
        if isinstance(value, str) and value.strip():
            found.append((col, clean(value)))
    return found


def add(rows, **row):
    rows.append(row)


def parse_side(sheet, year, rows):
    left_title = clean(sheet.cell_value(1, 1))
    right_title = ""
    for col in range(1, sheet.ncols):
        value = sheet.cell_value(1, col)
        if isinstance(value, str) and "Tabela 3" in value:
            right_title = clean(value)
    note = ""
    for row in range(sheet.nrows - 1, max(sheet.nrows - 4, 0), -1):
        for col in range(sheet.ncols):
            value = sheet.cell_value(row, col)
            if isinstance(value, str) and value.strip().startswith("1Klasifikacija"):
                note = clean(value)
    header = None
    for row in range(2, 6):
        found = geos_from(sheet, row, 2, 6)
        if found and any(name.startswith("Crna") for _, name in found):
            header = found
            break
    for row in range(3, sheet.nrows):
        label = sheet.cell_value(row, 1)
        if isinstance(label, str) and label.strip() and header and not skip_label(clean(label)):
            category = clean(label)
            if category.casefold().startswith("tabela"):
                continue
            for col, geo in header:
                value = number(sheet.cell_value(row, col))
                if value is None:
                    continue
                add(rows,
                    id=f"ME-HBS-{year}-S-{row}-{col}",
                    geo=geo, year=year, category=category,
                    indent=0 if category.casefold().startswith("ukupna") else 1,
                    statistic=left_title, value=value, unit="%",
                    table="struktura")
        code = sheet.cell_value(row, 7)
        name = sheet.cell_value(row, 8)
        raw = sheet.cell_value(row, 9)
        if not isinstance(name, str) or not name.strip():
            continue
        if isinstance(code, str) and code.strip().startswith("1Klasifikacija"):
            continue
        value = number(raw)
        if value is None:
            continue
        category = clean(name)
        code_text = clean(code) if isinstance(code, str) else ""
        row_out = {
            "id": f"ME-HBS-{year}-E-{row}",
            "geo": "Crna Gora",
            "year": year,
            "category": category,
            "indent": 1,
            "statistic": right_title,
            "value": value,
            "unit": "EUR",
            "table": "eur",
        }
        if code_text:
            row_out["category_code"] = code_text
        if note:
            row_out["note"] = note
        rows.append(row_out)


def parse_old(sheet, year, rows):
    title = clean(sheet.cell_value(1, 1))
    header = None
    unit = "EUR"
    for row in range(2, min(sheet.nrows, 15)):
        found = geos_from(sheet, row, 2, sheet.ncols)
        if found and any(name.startswith("Crna") for _, name in found):
            header = found
        value = sheet.cell_value(row, 1)
        if isinstance(value, str) and "€" in value:
            unit = "EUR"
    if not header:
        return
    for row in range(3, sheet.nrows):
        label = sheet.cell_value(row, 1)
        if not isinstance(label, str) or not label.strip():
            continue
        category = clean(label)
        if skip_label(category) or category.casefold().startswith(("mjesečni", "tabela")):
            continue
        for col, geo in header:
            value = number(sheet.cell_value(row, col))
            if value is None:
                continue
            rows.append({
                "id": f"ME-HBS-{year}-H-{row}-{col}",
                "geo": geo,
                "year": year,
                "category": category,
                "indent": 0 if category.casefold().startswith("ukupna") else 1,
                "statistic": title,
                "value": value,
                "unit": unit,
                "table": "domacinstvo",
            })


def main():
    book = xlrd.open_workbook(ROOT / "_probe" / "me_hbs.xls")
    rows = []
    for name in book.sheet_names():
        sheet = book.sheet_by_name(name)
        year = name.strip()
        before = len(rows)
        if side_by_side(sheet):
            parse_side(sheet, year, rows)
        else:
            parse_old(sheet, year, rows)
        print(year, len(rows) - before, flush=True)
    for row in rows:
        row["source"] = "monstat-hbs"
        row["source_url"] = URL
        row["page"] = PAGE
        row["authority"] = "UPRAVA ZA STATISTIKU"
        row["text_language"] = "cnr"
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    food = next(row for row in rows if row["year"] == "2025" and row["unit"] == "%" and row["geo"] == "Crna Gora" and row["category"].startswith("Hrana"))
    cereals = next(row for row in rows if row["year"] == "2025" and row.get("category_code") == "01.1.1")
    old = next(row for row in rows if row["year"] == "2005" and row["geo"] == "Crna Gora" and row["category"].startswith("Hrana"))
    print("2025 share", food["value"], "cereals", cereals["value"], "2005 food", old["value"], flush=True)
    path = ROOT / "me_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
