# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.stat.gov.az/source/budget_households/?lang=en"
BASE = "https://www.stat.gov.az/source/budget_households/"
FOLDER = ROOT / "_probe" / "az"


def clean(value):
    number = Decimal(str(value))
    if number == number.to_integral():
        return int(number)
    return float(number)


def label(sheet, row):
    return str(sheet.cell_value(row, 1)).strip()


def add(rows, table, url, geo, year, category, value, unit, statistic):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return
    rows.append({
        "id": f"AZ-HBS-{table}-{year}-{len(rows) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": clean(value),
        "unit": unit,
        "statistic": statistic,
        "source": "azstat-hbs",
        "table": table,
        "source_url": url,
        "page": PAGE,
        "authority": "State Statistical Committee of the Republic of Azerbaijan",
        "text_language": "en",
    })


def categories(sheet, start, end):
    found = []
    for row in range(start, end):
        name = label(sheet, row)
        if not name or name == "including:":
            continue
        found.append((row, name))
    return found


means = []
shares = []
sheet = xlrd.open_workbook(FOLDER / "e003en.xls").sheet_by_index(0)
title = label(sheet, 1)
years = []
for col in range(2, sheet.ncols):
    raw = sheet.cell_value(4, col)
    if isinstance(raw, float):
        years.append((col, str(int(raw))))
for row, name in categories(sheet, 5, sheet.nrows):
    for col, year in years:
        add(means, "E003", BASE + "en/e003en.xls", "Country total", year, name, sheet.cell_value(row, col), "manat", title)
sheet = xlrd.open_workbook(FOLDER / "030en.xls").sheet_by_index(0)
title = label(sheet, 1)
places = ((2, "Country total"), (5, "urban areas"), (8, "rural areas"))
for row, name in categories(sheet, 6, sheet.nrows):
    for col, geo in places:
        header = sheet.cell_value(5, col)
        if not isinstance(header, float):
            raise SystemExit((col, header))
        add(means, "T30", BASE + "en/030en.xls", geo, str(int(header)), name, sheet.cell_value(row, col), "manat", title)
        add(means, "T30", BASE + "en/030en.xls", geo, str(int(sheet.cell_value(5, col + 1))), name, sheet.cell_value(row, col + 1), "manat", title)
sheet = xlrd.open_workbook(FOLDER / "033_34en.xls").sheet_by_index(0)
title33 = label(sheet, 1)
if "2025" not in title33:
    raise SystemExit(title33)
regions = []
for col in range(2, sheet.ncols):
    name = str(sheet.cell_value(3, col)).strip()
    if name:
        regions.append((col, name))
for row, name in categories(sheet, 4, 19):
    for col, geo in regions:
        add(means, "T33", BASE + "en/033_34en.xls", geo, "2025", name, sheet.cell_value(row, col), "manat", title33)
title34 = label(sheet, 20)
if "2025" not in title34:
    raise SystemExit(title34)
for row, name in categories(sheet, 23, sheet.nrows):
    for col, geo in regions:
        add(shares, "T34", BASE + "en/033_34en.xls", geo, "2025", name, sheet.cell_value(row, col), "%", title34)
sheet = xlrd.open_workbook(FOLDER / "032en.xls").sheet_by_index(0)
title = label(sheet, 1)
places = ((2, "Country total"), (3, "urban areas"), (4, "rural areas"))
for row, name in categories(sheet, 5, sheet.nrows):
    for col, geo in places:
        add(shares, "T32", BASE + "en/032en.xls", geo, "2025", name, sheet.cell_value(row, col), "%", title)
total = next(row for row in means if row["table"] == "E003" and row["year"] == "2025" and row["category"].startswith("Consumption expenditures"))
food = next(row for row in means if row["table"] == "E003" and row["year"] == "2001" and row["category"] == "food products")
tobacco = [row for row in means if row["table"] == "E003" and row["year"] == "2001" and row["category"] == "tobacco products"]
urban = next(row for row in means if row["table"] == "T30" and row["geo"] == "urban areas" and row["year"] == "2025" and row["category"].startswith("Consumption expenditure"))
baku = next(row for row in means if row["table"] == "T33" and row["geo"] == "Baku city" and row["category"] == "Food products")
share = next(row for row in shares if row["table"] == "T32" and row["geo"] == "Country total" and row["category"] == "Food products")
baku_share = next(row for row in shares if row["table"] == "T34" and row["geo"] == "Baku city" and row["category"] == "Food products")
if (total["value"], food["value"], urban["value"], baku["value"], share["value"], baku_share["value"]) != (384.43, 22.5326, 398.04, 182.1, 42.9, 45.1):
    raise SystemExit((total["value"], food["value"], urban["value"], baku["value"], share["value"], baku_share["value"]))
if tobacco or any(row["value"] == 105.8 for row in means):
    raise SystemExit("kept a dash or a percent change")


def tidy_title(title):
    text = re.sub(r"\s+", " ", title).strip()
    match = re.match(r"(Table\s+\d+\.)\s+\1\s*(.*)", text)
    if match:
        text = f"{match.group(1)} {match.group(2)}".strip()
    return text


def table_blocks(sheet):
    titles = []
    for row in range(sheet.nrows):
        for col in range(sheet.ncols):
            value = sheet.cell_value(row, col)
            if isinstance(value, str) and re.match(r"Table\s+\d+\.", value.strip()):
                titles.append((row, col, value))
    blocks = []
    for row, col, title in titles:
        same = [item for item in titles if item[0] == row and item[1] > col]
        end_col = min(item[1] for item in same) if same else sheet.ncols
        end_row = sheet.nrows
        for other_row, other_col, _other in titles:
            if other_row > row and other_col == col and other_row < end_row:
                end_row = other_row
        blocks.append((row, end_row, col, end_col, tidy_title(title)))
    return blocks


def header_row(sheet, start, end, col, end_col):
    best = None
    best_count = 1
    for row in range(start, end):
        count = 0
        for geo_col in range(col + 1, end_col):
            if sheet.cell_value(row, geo_col) != "":
                count += 1
        if count > best_count:
            best = row
            best_count = count
    if best is None:
        raise SystemExit((sheet.name, start, end))
    return best


def geo_name(value):
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return str(value).strip()


def unit_of(sheet, start, end, col, end_col):
    text = []
    for row in range(start, end):
        for geo_col in range(col, end_col):
            value = sheet.cell_value(row, geo_col)
            if isinstance(value, str) and value.strip():
                text.append(value.lower())
    blob = " ".join(text)
    if "manat" in blob and "percent" not in blob:
        return "manat", means
    if "percent" in blob and "manat" not in blob:
        return "%", shares
    raise SystemExit(blob)


for filename in (
    "035_38en.xls",
    "039_40en.xls",
    "041_42en.xls",
    "043_44en.xls",
    "045_46en.xls",
    "047_50en.xls",
    "051_52en.xls",
    "053_54en.xls",
):
    book = xlrd.open_workbook(FOLDER / filename)
    for sheet in book.sheets():
        for start, end, col, end_col, title in table_blocks(sheet):
            number = re.search(r"Table\s+(\d+)\.", title).group(1)
            if "2025" not in title:
                raise SystemExit(title)
            header = header_row(sheet, start + 1, end, col, end_col)
            unit, bucket = unit_of(sheet, start + 1, header, col, end_col)
            geos = []
            for geo_col in range(col + 1, end_col):
                raw = sheet.cell_value(header, geo_col)
                if raw == "":
                    continue
                name = geo_name(raw)
                if not name or name.endswith(":"):
                    raise SystemExit((title, name))
                geos.append((geo_col, name))
            if len(geos) < 2:
                raise SystemExit((title, geos))
            for row in range(header + 1, end):
                category = str(sheet.cell_value(row, col)).strip()
                if not category or category.lower() in {"including", "including:"}:
                    continue
                for geo_col, geo in geos:
                    add(bucket, "T" + number, BASE + "en/" + filename, geo, "2025", category, sheet.cell_value(row, geo_col), unit, title)
single = next(row for row in means if row["table"] == "T35" and row["geo"] == "Single person households" and row["category"] == "Consumption expenditure, total")
single_food_share = next(row for row in shares if row["table"] == "T36" and row["geo"] == "Single person households" and row["category"] == "food products")
education_share = next(row for row in shares if row["table"] == "T36" and row["geo"] == "Single person households" and row["category"] == "education expenditures")
children = next(row for row in means if row["table"] == "T37" and row["geo"] == "Households with 4 or more children" and row["category"] == "Consumption expenditure, total")
with_children = next(row for row in means if row["table"] == "T39" and row["geo"] == "Households with children" and row["category"] == "Consumption expenditure, total")
top_decile = next(row for row in means if row["table"] == "T53" and row["geo"] == "10" and row["category"] == "Consumption expenditure, total")
bottom_decile = next(row for row in means if row["table"] == "T53" and row["geo"] == "1" and row["category"] == "Consumption expenditure, total")
if (single["value"], single_food_share["value"], education_share["value"], children["value"], with_children["value"], top_decile["value"], bottom_decile["value"]) != (870.7, 38.7, 0, 300.6, 360.2, 776.5, 252.3):
    raise SystemExit((single["value"], single_food_share["value"], education_share["value"], children["value"], with_children["value"], top_decile["value"], bottom_decile["value"]))
if len({row["id"] for row in means}) != len(means) or len({row["id"] for row in shares}) != len(shares):
    raise SystemExit("duplicate id")
for name, rows in (("az_hbs.jsonl", means), ("az_hbs_share.jsonl", shares)):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
