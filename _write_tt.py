# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

import xlrd

ROOT = Path(r"D:\555\household-spend")
PROBE = ROOT / "_probe"
PAGE = "https://cso.gov.tt/household-budgetary-survey-hbs/"
EXP_URL = "https://cso.gov.tt/wp-content/uploads/2021/09/Expenditure.xls"
SPAN = {
    "Expenditure Division",
    "Expenditure Group",
    "Expenditure Class",
    "Area of Residence",
    "Income Group",
    "Household Income Group",
    "Age Group",
    "Quantiles of Expenditure",
}


def label(value):
    if not isinstance(value, str):
        return ""
    return re.sub(r"\s+", " ", value).strip()


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic, source_url):
    bucket.append({
        "id": f"TT-HBS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cso-hbs",
        "table": table,
        "source_url": source_url,
        "page": PAGE,
        "authority": "Central Statistical Office",
        "text_language": "en",
    })


def headers(sheet):
    found = {}
    for col in range(sheet.ncols):
        lower = label(sheet.cell_value(4, col))
        upper = label(sheet.cell_value(3, col))
        if lower and lower not in SPAN:
            found[col] = lower
        elif upper and upper not in SPAN:
            found[col] = upper
    return found


def category_of(sheet, row, value_cols):
    texts = []
    for col in range(sheet.ncols):
        if col in value_cols:
            continue
        text = label(sheet.cell_value(row, col))
        if text and text not in SPAN:
            texts.append(text)
    return texts[-1] if texts else ""


def write_sheet(sheet, source_url, year):
    if sheet.name.strip().lower().startswith("table of contents"):
        return
    statistic = label(sheet.cell_value(1, 0)) or label(sheet.cell_value(0, 0))
    printed = label(sheet.cell_value(0, 0))
    table = printed if printed.lower().startswith("table") else sheet.name.strip()
    percent = "percentage" in statistic.lower()
    unit = "%" if percent else "$TT"
    bucket = shares if percent else means
    geos = headers(sheet)
    quantile = "quantiles of expenditure" in statistic.lower()
    for row in range(6, sheet.nrows):
        numbers = {col: sheet.cell_value(row, col) for col in geos if is_number(sheet.cell_value(row, col))}
        if not numbers:
            continue
        if all(isinstance(value, float) and value < 0 and value == int(value) for value in numbers.values()):
            continue
        name = category_of(sheet, row, set(geos))
        if not name:
            continue
        for col, value in numbers.items():
            if quantile:
                add(bucket, table, name, year, geos[col], value, unit, statistic, source_url)
            else:
                add(bucket, table, geos[col], year, name, value, unit, statistic, source_url)


html = (PROBE / "tt_hbs.html").read_text(encoding="utf-8")
hrefs = re.findall(r'href="(https://cso.gov.tt/wp-content/uploads/[^"]+/(5_\d+[^"]+\.xls))"', html)
files = [(PROBE / "tt_exp.xls", EXP_URL)]
for url, name in hrefs:
    files.append((PROBE / ("tt_" + name), url))

for path, url in files:
    book = xlrd.open_workbook(path)
    for sheet in book.sheets():
        write_sheet(sheet, url, "2008/2009")

start = html.find('id="wpdtSimpleTable-8"')
chunk = html[start:html.find("</table>", start)]
stat = "Percentage Share of Consumption Expenditure"
for row in re.findall(r"<tr[\s\S]*?</tr>", chunk)[2:]:
    cells = [re.sub(r"\s+", " ", cell).strip() for cell in re.findall(r">([^<]*)</td>", row)]
    cells = [cell for cell in cells if cell]
    category, earlier, later = cells
    add(shares, "HL", "Trinidad and Tobago", "1997/98", category, float(earlier), "%", stat, PAGE)
    add(shares, "HL", "Trinidad and Tobago", "2008/09", category, float(later), "%", stat, PAGE)

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["year"], row["category"]): row["value"] for row in shares}
assert by_mean[("Table 5.1", "Trinidad and Tobago", "Total Consumption Expenditure")] == 7223.3911227080425
assert by_mean[("Table 5.1", "Trinidad and Tobago", "Food and Non Alcoholic Beverages")] == 1204.2056671368164
assert by_mean[("Table 5.1", "Trinidad and Tobago", "Housing, Water, Electricity, Gas and Other Fuels")] == 1910.9533244005718
assert by_share[("Table 5.2", "Trinidad and Tobago", "2008/2009", "Food and Non Alcoholic Beverages")] == 16.67091877873229
assert by_mean[("Table 6.1", "All Income Groups", "Total Consumption Expenditure")] == 2150.207456885669
assert by_mean[("Table 6.1", "25, 000 and Over", "Total Consumption Expenditure")] == 15453.138750000006
assert by_mean[("Table 6.2", "All Age Groups", "Total Consumption Expenditure")] == 2150.207456885669
assert "Davison" in next(row["statistic"] for row in means if row["table"] == "Table 6.2")
assert by_mean[("Table 5.15", "Trinidad and Tobago", "Total Consumption Expenditure (excluding Home Produced Food and Gifts)")] == 7052.138366713696
assert by_mean[("Table 5.18", "Trinidad and Tobago", "Bread and Cereals")] > 0
assert by_mean[("Table 5.21", "Trinidad and Tobago", "Lowest Decile")] == 2401.53
assert by_share[("HL", "Trinidad and Tobago", "1997/98", "Food and Non Alcoholic Beverages")] == 16.0
assert by_share[("HL", "Trinidad and Tobago", "2008/09", "Food and Non Alcoholic Beverages")] == 16.7
assert by_share[("HL", "Trinidad and Tobago", "2008/09", "Miscellaneous Goods")] == 8.4
written = {row["value"] for row in means + shares}
assert -1 not in written and -1.0 not in written and 9201.9 not in written
for name, rows in (("tt_hbs.jsonl", means), ("tt_hbs_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), "files", len(files), flush=True)
