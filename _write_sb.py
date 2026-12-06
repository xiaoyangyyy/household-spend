# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://statistics.gov.sb/category/statistics/demographic-statistics/household-income-and-expenditure-survey/"
FILE = "https://statistics.gov.sb/download/59/hies_2012-2013/781/2012-13_si_hies_national-analysis-report"
NAMES = (
    "Food and non-alcoholic beverages",
    "Alcoholic beverages, tobacco & narcotics",
    "Clothing and footwear",
    "Housing and utilities",
    "Furnishings, equipment & maintenance",
    "Health",
    "Transportation",
    "Communication",
    "Recreation & culture",
    "Education",
    "Restaurants & hotels",
    "Miscellaneous good & services",
    "Total consumption expenditure (COICOP)",
    "Ceremonies",
    "Cash donations to households",
    "Cash donations to church",
    "Cash donations to village",
    "Taxes and fines",
    "Cash donations to associations",
    "Other charitable",
    "Total non-consumption expenditure",
    "Purchase of land or house",
    "House construction",
    "Major improvements to house",
    "Plant or equipment",
    "Mortgage payment",
    "Total household investment expenditure",
    "TOTAL EXPENDITURE",
)
TYPES = (
    "Cash",
    "Home produced",
    "Gift (cash & purchased goods)",
    "Gift (home produced)",
    "Imputed Rent",
    "Total",
)
T5 = (
    "Total expenditure",
    "Average expenditure per household",
    "Average expenditure per capita",
    "Median expenditure per household",
    "Median expenditure per capita",
)
T13 = (
    "Average expenditure per household",
    "Average expenditure per capita",
    "Median expenditure per household",
    "Median expenditure per capita",
)
TOKEN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+|(?<![\w,])-(?![\w,])")
reader = PdfReader(str(ROOT / "_probe" / "sb_hies2013.pdf"))
rows = []


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def number(token):
    if "." in token:
        return float(token.replace(",", ""))
    return int(token.replace(",", ""))


def add(table, geo, category, value, unit, statistic):
    rows.append({
        "id": "",
        "geo": geo,
        "year": "2012/13",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "sinso-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Solomon Islands National Statistics Office",
        "text_language": "en",
    })


def tokens(line):
    return TOKEN.findall(line)


def which(line):
    if line.startswith("Table 5:"):
        return "T5"
    if line.startswith("Table 6:"):
        return "T6"
    if line.startswith("Table 7:"):
        return "T7"
    if line.startswith("Table 8:"):
        return "T8"
    if line.startswith("Table 13:"):
        return "T13"
    if line.startswith("Table 14:"):
        return "T14"
    if line.startswith("Table 15:"):
        return "T15"
    if line.startswith("Table ") or line.startswith("Figure ") or line.startswith("APPENDIX"):
        return ""
    return None


current = None
pending = ""
got8 = []
for page in reader.pages:
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if not line:
            continue
        switched = which(line)
        if switched is not None:
            current = switched or None
            pending = ""
            continue
        if current is None:
            continue
        found = tokens(line)
        if current == "T5" and line.startswith(("Urban", "Rural", "Total")) and len(found) == 8:
            geo = line.split()[0]
            for category, token in zip(T5, found[3:]):
                add("T5", geo, category, number(token), "SBD", "Table 5 Annual total, average, median and per capita expenditure (excl. imputed rents) by area")
        elif current == "T6" and len(found) == 12 and found[0] != "-":
            name = tidy(TOKEN.sub(" ", line))
            matched = next((item for item in NAMES if name.startswith(item)), None)
            if matched is None:
                continue
            for index, kind in enumerate(TYPES):
                amount, share = found[index * 2], found[index * 2 + 1]
                if amount != "-":
                    add("T6", "Solomon Islands", f"{matched}, {kind}", number(amount), "SBD '000", "Table 6 Total household expenditure in main and sub-category by expenditure type")
                if share != "-":
                    add("T6", "Solomon Islands", f"{matched}, {kind}", number(share), "%", "Table 6 Total household expenditure in main and sub-category by expenditure type")
        elif current == "T7":
            if len(found) != 6 or line.startswith("SBD"):
                if not found:
                    pending = line
                continue
            blob = tidy(pending + " " + line)
            pending = ""
            if "COICOP" in blob:
                name = "Total consumption expenditure (COICOP)"
            elif "non-consumption" in blob:
                name = "Total non-consumption expenditure"
            elif "investment" in blob:
                name = "Total household investment expenditure"
            elif line.startswith("TOTAL"):
                name = "TOTAL EXPENDITURE"
            else:
                continue
            for geo, amount, share in zip(("National", "Urban", "Rural"), found[0::2], found[1::2]):
                add("T7", geo, name, number(amount), "SBD '000", "Table 7 Total household expenditure in main expenditure category by area")
                add("T7", geo, name, number(share), "%", "Table 7 Total household expenditure in main expenditure category by area")
        elif current == "T8" and len(found) == 6:
            got8.append(found)
        elif current == "T13" and line.startswith(("Urban", "Rural", "Total")) and len(found) == 4:
            geo = line.split()[0]
            for category, token in zip(T13, found):
                add("T13", geo, category, number(token), "SBD", "Table 13 Annual average, median and per capita expenditure (excluding imputed rents) by area")
        elif current == "T14" and len(found) == 6:
            label = tidy(TOKEN.sub(" ", line)).rstrip("*").strip()
            if label.startswith("Annual average"):
                name = "Annual average consumption expenditure"
            elif "Housing" in label:
                name = "Housing and utilities*"
            elif label.startswith(("SBD", "Major", "Total")):
                continue
            else:
                name = label
            for geo, amount, share in zip(("Total", "Urban", "Rural"), found[0::2], found[1::2]):
                add("T14", geo, name, number(amount), "SBD", "Table 14 Annual average consumption expenditure by area")
                add("T14", geo, name, number(share), "%", "Table 14 Annual average consumption expenditure by area")
        elif current == "T15":
            label = line.split()[0]
            if label not in {str(item) for item in range(1, 11)} and label != "Total":
                continue
            values = found[1:] if found and found[0] == label else found
            if len(values) != 6:
                continue
            for geo, amount, share in zip(("National", "Urban", "Rural"), values[0::2], values[1::2]):
                add("T15", geo, label, number(amount), "SBD '000", "Table 15 Total annual expenditure in deciles by area")
                add("T15", geo, label, number(share), "%", "Table 15 Total annual expenditure in deciles by area")

if len(got8) != len(NAMES):
    print("table 8", len(got8), flush=True)
    for found in got8:
        print(found[0], found[2], found[4], flush=True)
    raise SystemExit(f"table 8 rows {len(got8)}")
for name, found in zip(NAMES, got8):
    for geo, amount, share in zip(("Total", "Urban", "Rural"), found[0::2], found[1::2]):
        add("T8", geo, name, number(amount), "SBD '000", "Table 8 Total annual expenditure in main expenditure categories")
        add("T8", geo, name, number(share), "%", "Table 8 Total annual expenditure in main expenditure categories")

by = {(row["table"], row["category"], row["geo"], row["unit"]): row["value"] for row in rows}
assert by[("T5", "Total expenditure", "Total", "SBD")] == 5830053500
assert by[("T5", "Average expenditure per household", "Urban", "SBD")] == 99007
assert by[("T5", "Median expenditure per household", "Total", "SBD")] == 39546
assert by[("T5", "Average expenditure per capita", "Rural", "SBD")] == 7874
assert by[("T6", "Food and non-alcoholic beverages, Cash", "Solomon Islands", "SBD '000")] == 1425185
assert by[("T6", "Food and non-alcoholic beverages, Total", "Solomon Islands", "%")] == 100.0
assert by[("T6", "Housing and utilities, Home produced", "Solomon Islands", "SBD '000")] == 216
assert by[("T6", "Housing and utilities, Imputed Rent", "Solomon Islands", "SBD '000")] == 1082671
assert by[("T6", "Communication, Gift (cash & purchased goods)", "Solomon Islands", "%")] == 0.0
assert by[("T6", "TOTAL EXPENDITURE, Total", "Solomon Islands", "SBD '000")] == 6912725
assert ("T6", "Housing and utilities, Home produced", "Solomon Islands", "%") not in by
assert by[("T7", "TOTAL EXPENDITURE", "Rural", "SBD '000")] == 4692869
assert by[("T7", "Total consumption expenditure (COICOP)", "National", "%")] == 92.1
assert by[("T8", "Food and non-alcoholic beverages", "Total", "SBD '000")] == 2919894
assert by[("T8", "Food and non-alcoholic beverages", "Urban", "%")] == 29.9
assert by[("T8", "Transportation", "Rural", "SBD '000")] == 356440
assert by[("T13", "Median expenditure per capita", "Urban", "SBD")] == 12443
assert by[("T14", "Food and non-alcoholic beverages", "Total", "SBD")] == 27026
assert by[("T14", "Housing and utilities*", "Urban", "SBD")] == 31548
assert by[("T14", "Annual average consumption expenditure", "Rural", "SBD")] == 48587
assert by[("T15", "10", "National", "SBD '000")] == 1690253
assert by[("T15", "1", "Urban", "%")] == 5.9
values = {row["value"] for row in rows}
assert 19015 not in values
assert 108041 not in values
assert 615804 not in values
assert all("size" not in row["category"].lower() for row in rows)
assert all("income" not in row["category"].lower() for row in rows)
assert all("Gini" not in row["statistic"] for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"SB-HIES-{row['table']}-{number}"

path = ROOT / "sb_hies.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
for table in ("T5", "T6", "T7", "T8", "T13", "T14", "T15"):
    print(table, sum(1 for row in rows if row["table"] == table), flush=True)
