# -*- coding: utf-8 -*-
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
URL = "https://bhas.gov.ba/data/Publikacije/VremenskeSerije/CIS_02.xls"
PAGE = "https://bhas.gov.ba/Calendar/Category/38?lang=bs"


def money(value):
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def main():
    book = xlrd.open_workbook(ROOT / "_probe" / "ba_cis02.xls")
    sheet = book.sheet_by_name("HBS_BIH_TB2")
    years = []
    for col in range(8, sheet.ncols):
        raw = sheet.cell_value(0, col)
        if raw == "":
            continue
        if isinstance(raw, float) and raw == int(raw):
            years.append((col, str(int(raw))))
        else:
            years.append((col, str(raw).strip()))
    rows = []
    for row in range(1, sheet.nrows):
        category = str(sheet.cell_value(row, 4)).strip()
        if not category:
            continue
        statistic = str(sheet.cell_value(row, 0)).strip()
        for col, year in years:
            value = sheet.cell_value(row, col)
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                continue
            rows.append({
                "id": f"BA-HBS-{year}-{row}",
                "geo": "Bosna i Hercegovina",
                "year": year,
                "category": category,
                "indent": 0 if category.casefold().startswith("ukup") else 1,
                "statistic": statistic,
                "value": money(value),
                "unit": "KM",
                "source": "bhas-hbs",
                "source_url": URL,
                "page": PAGE,
                "authority": "Agencija za statistiku Bosne i Hercegovine",
                "text_language": "bs",
            })
    total = next(row for row in rows if row["year"] == "2021/22" and row["category"] == "UKUPNI IZDACI")
    food = next(row for row in rows if row["year"] == "2021/22" and row["category"] == "UKUPNO HRANA I PIĆE")
    print("rows", len(rows), "ids", len({row["id"] for row in rows}), "total", total["value"], "food", food["value"], flush=True)
    path = ROOT / "ba_hbs.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("wrote", path.name, flush=True)


if __name__ == "__main__":
    main()
