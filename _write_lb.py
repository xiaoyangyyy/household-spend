# -*- coding: utf-8 -*-
import json
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.cas.gov.lb/population-social-conditions/expenditure-on-goods-and-services/"
BASE = "https://www.cas.gov.lb/wp-content/uploads/2026/06/"
FILES = {
    "AVG": ("lb_avg.xls", "Detailed-Average-Expenditures-for-Households_Revised.xls"),
    "INDIV": ("lb_indiv.xls", "Expenditures-by-Individual-expenditures-categories_Revised.xls"),
    "SIZE": ("lb_size.xls", "Expenditures-by-Household-size_Revised.xls"),
    "REGION": ("lb_region.xls", "Expenditures-by-Region_Revised.xls"),
    "HHCAT": ("lb_hhcat.xls", "Expenditures-by-Household-expenditures-categories_Revised.xls"),
    "INCOME": ("lb_inc.xls", "Expenditures-by-Income-categories_Revised.xls"),
}


def text(value):
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return str(value).strip()


def number(value):
    if value == "":
        return None
    if isinstance(value, str):
        return None
    return value


means = []
shares = []


def add(bucket, table, geo, category, value, unit, statistic, source_url):
    bucket.append({
        "id": f"LB-HBS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2012",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cas-hbs",
        "table": table,
        "source_url": source_url,
        "page": PAGE,
        "authority": "Central Administration of Statistics",
        "text_language": "en",
    })


def product(sheet, row):
    code = sheet.cell_value(row, 0)
    name = sheet.cell_value(row, 1)
    if name == "" and isinstance(code, str) and code.strip():
        return code.strip()
    if name == "":
        return ""
    return str(name).strip()


avg_path, avg_file = FILES["AVG"]
avg = xlrd.open_workbook(ROOT / "_probe" / avg_path).sheet_by_index(0)
avg_stat = text(avg.cell_value(0, 0))
avg_url = BASE + avg_file
for row in range(5, avg.nrows):
    category = product(avg, row)
    if not category:
        continue
    household = number(avg.cell_value(row, 2))
    individual = number(avg.cell_value(row, 3))
    total_share = number(avg.cell_value(row, 4))
    main_share = number(avg.cell_value(row, 5))
    if household is not None:
        add(means, "AVG-HH", "Lebanon", category, household, "thousands LBP", avg_stat, avg_url)
    if individual is not None:
        add(means, "AVG-IND", "Lebanon", category, individual, "thousands LBP", avg_stat, avg_url)
    if total_share is not None:
        add(shares, "AVG-TOTAL", "Lebanon", category, total_share, "%", avg_stat, avg_url)
    if main_share is not None:
        add(shares, "AVG-MAIN", "Lebanon", category, main_share, "%", avg_stat, avg_url)

MEASURES = (("table 1", "HH", means, "thousands LBP"), ("table 2", "IND", means, "thousands LBP"), ("table 3", "SHARE", shares, "%"))
for key, (filename, remote) in FILES.items():
    if key == "AVG":
        continue
    book = xlrd.open_workbook(ROOT / "_probe" / filename)
    url = BASE + remote
    for sheet_name, suffix, bucket, unit in MEASURES:
        sheet = book.sheet_by_name(sheet_name)
        statistic = text(sheet.cell_value(0, 0))
        geos = []
        for col in range(2, sheet.ncols):
            label = sheet.cell_value(4, col)
            if label == "":
                continue
            geos.append((col, text(label)))
        for row in range(6, sheet.nrows):
            category = product(sheet, row)
            if not category:
                continue
            for col, geo in geos:
                value = number(sheet.cell_value(row, col))
                if value is None:
                    continue
                add(bucket, f"{key}-{suffix}", geo, category, value, unit, statistic, url)

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("AVG-HH", "Lebanon", "Food and Non-Alcoholic Beverages")] == 6577.31940759845
assert by_mean[("AVG-IND", "Lebanon", "Food and Non-Alcoholic Beverages")] == 1653.5960525239268
assert by_mean[("AVG-HH", "Lebanon", "Total expenditure")] == 32889.74829578993
assert by_share[("AVG-TOTAL", "Lebanon", "Food and Non-Alcoholic Beverages")] == 19.998083744655425
assert by_share[("AVG-TOTAL", "Lebanon", "Total expenditure")] == 100
assert by_mean[("REGION-HH", "Lebanon", "Total expenditure")] == 32889.74829578995
assert by_mean[("REGION-HH", "Beirut", "Total expenditure")] == 32372.63422222692
assert by_mean[("SIZE-HH", "1", "Total expenditure")] == 13841.694549045145
assert by_mean[("HHCAT-HH", "More than 50000", "Total expenditure")] == 79063.80061660391
assert by_mean[("INCOME-HH", "No reponse", "Food and Non-Alcoholic Beverages")] == 6926.297616189591
assert by_mean[("INDIV-HH", "Total", "Food and Non-Alcoholic Beverages")] == 6577.319407598463
assert all(row["year"] == "2012" for row in means + shares)
assert all("آلاف" not in row["category"] for row in means + shares)
for name, rows in (("lb_hbs.jsonl", means), ("lb_hbs_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
