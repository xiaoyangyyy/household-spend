# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import openpyxl

ROOT = Path(r"D:\555\household-spend")
URL = "https://stat.gov.kz/api/iblock/element/305376/file/kk/"
PAGE = "https://stat.gov.kz/industries/labor-and-income/stat-life/"
UNIT_LINE = "тоқсандағы орташа үй шаруашылығына шаққанда, теңге"
SKIP_HEAD = ("оның ішінде", "одан", "жалғасы", "в том числе")


def clean(value):
    return re.sub(r"\s+", " ", str(value).replace("\n", " ")).strip()


def amount(value):
    if isinstance(value, str):
        text = value.strip()
        if text in {"-", "–", "...", "…", "х", "x", "X", "."}:
            return None
        compact = text.replace(" ", "").replace(",", ".")
        if compact in {"0.0", "0"}:
            return 0
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def is_header_text(value):
    if not isinstance(value, str):
        return False
    text = clean(value).casefold()
    return bool(text) and not any(text == item or text.startswith(item) for item in SKIP_HEAD)


def parse(path):
    book = openpyxl.load_workbook(path, data_only=True)
    rows = []
    for sheet_name in ["1.1 ", "1.2 ", "1.3", "1.4", "1.5"]:
        sheet = book[sheet_name]
        title = clean(sheet.cell(1, 1).value)
        code = sheet_name.strip().replace(".", "")
        categories = {}
        section = "Барлығы"
        for row in range(1, sheet.max_row + 1):
            values = [sheet.cell(row, col).value for col in range(1, sheet.max_column + 1)]
            label = values[0]
            if any(isinstance(value, str) and "Жалғасы" in value for value in values):
                categories = {}
                continue
            numbers = {col: amount(value) for col, value in enumerate(values) if amount(value) is not None}
            header_bits = {
                col: clean(value)
                for col, value in enumerate(values)
                if col and is_header_text(value)
            }
            if isinstance(label, str) and not numbers and clean(label) in {"Барлығы", "Қалалық жерде", "Ауылдық жерде"}:
                section = clean(label)
                continue
            if header_bits and not numbers:
                categories.update(header_bits)
                continue
            if not isinstance(label, str) or not numbers:
                continue
            geo = clean(label)
            if geo in {"Барлығы", "Қалалық жерде", "Ауылдық жерде"} or geo.startswith("1."):
                continue
            if section != "Барлығы":
                geo = f"{geo}, {section}"
            for col, value in numbers.items():
                category = categories.get(col)
                if not category:
                    continue
                rows.append({
                    "id": f"KZ-HBS-{SLUG}-{code}-{row}-{col}",
                    "geo": geo,
                    "year": YEAR,
                    "category": category,
                    "indent": 0 if "барлығы" in category.casefold() else 1,
                    "statistic": f"{title}; {UNIT_LINE}",
                    "value": value,
                    "unit": "теңге",
                    "source": "statgov-hbs",
                    "source_url": SOURCE,
                    "page": PAGE,
                    "authority": "Қазақстан Республикасы Стратегиялық жоспарлау және реформалар агенттігінің Ұлттық статистика бюросы",
                    "text_language": "kk",
                })
    for sheet_name, geos in [
        ("1.6", {1: "Республика бойынша - барлығы", 2: "қалалық жер", 3: "ауылдық жер"}),
        ("1.7", {1: "Республика бойынша - барлығы", 2: "қалалық жер", 3: "ауылдық жер"}),
    ]:
        sheet = book[sheet_name]
        title = clean(sheet.cell(1, 1).value)
        code = sheet_name.replace(".", "")
        for row in range(6, sheet.max_row + 1):
            label = sheet.cell(row, 1).value
            if not isinstance(label, str) or not label.strip():
                continue
            category = clean(label)
            for col, geo in geos.items():
                value = amount(sheet.cell(row, col + 1).value)
                if value is None:
                    continue
                rows.append({
                    "id": f"KZ-HBS-{SLUG}-{code}-{row}-{col}",
                    "geo": geo,
                    "year": YEAR,
                    "category": category,
                    "indent": 0 if category.casefold().endswith("барлығы") else 1,
                    "statistic": f"{title}; {UNIT_LINE}",
                    "value": value,
                    "unit": "теңге",
                    "source": "statgov-hbs",
                    "source_url": SOURCE,
                    "page": PAGE,
                    "authority": "Қазақстан Республикасы Стратегиялық жоспарлау және реформалар агенттігінің Ұлттық статистика бюросы",
                    "text_language": "kk",
                })
    book.close()
    return rows


def main():
    global YEAR, SLUG, SOURCE
    rows = []
    sources = [
        (ROOT / "_probe" / "kz_hbs.xlsx", "2026-II", "2026II", "https://stat.gov.kz/api/iblock/element/305376/file/kk/"),
        (ROOT / "_probe" / "kz_hbs_q1.xlsx", "2026-I", "2026I", "https://stat.gov.kz/api/iblock/element/304145/file/kk/"),
    ]
    for path, year, slug, source in sources:
        YEAR, SLUG, SOURCE = year, slug, source
        rows.extend(parse(path))
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
    q2 = next(row for row in rows if row["year"] == "2026-II" and row["geo"] == "Қазақстан Республикасы" and row["category"] == "Тұтыну шығыстары - барлығы")
    q1 = next(row for row in rows if row["year"] == "2026-I" and row["geo"] == "Қазақстан Республикасы" and row["category"] == "Тұтыну шығыстары - барлығы")
    grain = next(row for row in rows if row["year"] == "2026-II" and row["geo"] == "Қазақстан Республикасы" and row["category"].startswith("жармалар"))
    print("q2", q2["value"], "q1", q1["value"], "grain", grain["value"], flush=True)
    path = ROOT / "kz_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
