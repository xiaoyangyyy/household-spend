# -*- coding: utf-8 -*-
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
URL = "https://www.stat.gov.kg/en/statistics/download/dynamic/534/"
PAGE = "https://www.stat.gov.kg/en/statistics/uroven-zhizni-naseleniya/"
book = xlrd.open_workbook(ROOT / "_probe" / "kg_exp.xls", formatting_info=True)
sheet = book.sheet_by_index(0)


def stored_number(value, fmt):
    if fmt == "General":
        number = Decimal(str(value))
    else:
        places = len(fmt.split(".")[1]) if "." in fmt else 0
        if not set(fmt.split(".")[-1]) <= set("0#"):
            raise SystemExit(fmt)
        quantum = Decimal("1").scaleb(-places)
        number = Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP)
    if number == number.to_integral():
        return int(number)
    return float(number)


def cell_text(row, col):
    return " ".join(str(sheet.cell_value(row, col)).split())


title = cell_text(0, 0) + " " + cell_text(1, 0)
if not title.startswith("5.04.00.03"):
    raise SystemExit(title)
rows = []
for row in range(6, 20):
    category = cell_text(row, 0)
    if not category:
        continue
    for col in range(3, sheet.ncols):
        year_cell = sheet.cell_value(4, col)
        value = sheet.cell_value(row, col)
        if not isinstance(year_cell, float) or not isinstance(value, (int, float)) or isinstance(value, bool):
            continue
        fmt = book.format_map[book.xf_list[sheet.cell(row, col).xf_index].format_key].format_str
        stored = stored_number(value, fmt)
        rows.append({
            "id": f"KG-HBS-{int(year_cell)}-{row}",
            "geo": "Kyrgyz Republic",
            "year": str(int(year_cell)),
            "category": category,
            "category_ru": cell_text(row, 1),
            "category_en": cell_text(row, 2),
            "value": stored,
            "unit": "som",
            "statistic": title,
            "source": "nsc-hbs",
            "table": "5.04.00.03",
            "source_url": URL,
            "page": PAGE,
            "authority": "National Statistical Committee of the Kyrgyz Republic",
            "text_language": "ky",
        })
if len(rows) != len({row["id"] for row in rows}):
    raise SystemExit("duplicate id")
total_1990 = next(row for row in rows if row["year"] == "1990" and row["category_en"] == "Total")
food_2025 = next(row for row in rows if row["year"] == "2025" and row["category_en"] == "Food products")
total_2025 = next(row for row in rows if row["year"] == "2025" and row["category_en"] == "Total")
education_1992 = next(row for row in rows if row["year"] == "1992" and row["category_en"] == "Education services")
if total_1990["value"] != 4.52 or education_1992["value"] != 0:
    raise SystemExit((total_1990["value"], education_1992["value"]))
if total_1990["category"] != "Бардыгы" or food_2025["category_ru"] != "Продукты питания":
    raise SystemExit((total_1990["category"], food_2025["category_ru"]))
print("2025 total", total_2025["value"], "food", food_2025["value"], "rows", len(rows), flush=True)
path = ROOT / "kg_hbs.jsonl"
path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
print("wrote", path.name, flush=True)
