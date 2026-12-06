# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/8078/household-income-and-expenditure-survey-report-2021-2.pdf"
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
NUM = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
RSE = re.compile(r"\d+\.\d+%")
DIV = (
    "Food, beverage",
    "Alcohol, tobacco, kava",
    "Clothing, footwear",
    "Housing, utilities",
    "Furnishings, assets",
    "Health",
    "Transport",
    "Communication",
    "Recreation, culture",
    "Education",
    "Restaurants, hotels",
    "Miscellaneous",
    "Transfers",
    "Total",
)
SRC8 = ("Cash", "Home production", "Gifts", "Imputed rents", "Exchange, barter", "Total")
SRC35 = ("Cash", "Home production", "Gifts received", "Imputed rent", "Exchange", "Total")
GEOS = (
    "Tongatapu urban",
    "Tongatapu rural",
    "Per capita expenditure quintile",
    "Without disability",
    "With disability",
    "25-59 years",
    "15-24 years",
    "60+ years",
    "Ongo Niua",
    "Ha'apai",
    "Vava'u",
    "Highest",
    "Lowest",
    "Female",
    "Urban",
    "Rural",
    "Total",
    "Male",
    "Eua",
    "4",
    "3",
    "2",
)
means = []


def norm(text):
    return (
        text.replace("\u00a0", " ")
        .replace("\u202f", " ")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("–", "-")
        .replace("—", "-")
    )


def add(table, geo, category, value, statistic):
    if category == "Transfers":
        return
    means.append({
        "id": f"TO-HIES-{table}-{len(means) + 1}",
        "geo": geo,
        "year": "2021",
        "category": category,
        "value": value,
        "unit": "TOP",
        "statistic": statistic,
        "source": "tsd-hies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Tonga Statistics Department",
        "text_language": "en",
    })


def parse_wide(raw, categories):
    raw = re.sub(r"[ \t]+", " ", raw.replace("\u00a0", " ").replace("\u202f", " ")).strip()
    line = norm(raw)
    for geo in GEOS:
        if not line.startswith(geo + " "):
            continue
        parts = line[len(geo):].strip().split(" ")
        values = []
        for part in parts:
            if not NUM.fullmatch(part):
                break
            values.append(int(part.replace(",", "")))
        if not values:
            return None
        for category, value in zip(categories, values):
            add(None, geo, category, value, None)
        return geo, values
    return None


def take_wide(text, table, categories, statistic):
    start = len(means)
    for raw in text.splitlines():
        parsed = parse_wide(raw, categories)
        if not parsed:
            continue
        for row in means[start:]:
            if row["table"] is None:
                row["table"] = table
                row["statistic"] = statistic
                row["id"] = f"TO-HIES-{table}-{means.index(row) + 1}"
        start = len(means)


def parse_rse(raw):
    line = re.sub(r"\s+", " ", norm(raw)).strip()
    if not line or line.startswith("Table ") or "COICOP" == line[:6] and " " not in line[7:20]:
        return None
    tokens = line.split(" ")
    index = 0
    while index < len(tokens) and not NUM.fullmatch(tokens[index]):
        index += 1
    if index == 0 or index == len(tokens):
        return None
    label = " ".join(tokens[:index])
    low = label.lower()
    if low.startswith("mean") or low.startswith("table ") or "rse of" in low:
        return None
    if any(word in low for word in ("non-consumption", "cash donation", "cash transfer", "intermediate", "tax, fines", "home investment")):
        return None
    found = []
    while index < len(tokens) and len(found) < 3:
        if not NUM.fullmatch(tokens[index]):
            return None
        mean = int(tokens[index].replace(",", ""))
        index += 1
        chunk = []
        while index < len(tokens) and "%" not in tokens[index - 1]:
            chunk.append(tokens[index])
            index += 1
        if not chunk or not RSE.fullmatch("".join(chunk)):
            return None
        found.append(mean)
    if len(found) != 3 or index != len(tokens):
        return None
    return label, found


def take_rse(pages):
    table = None
    titles = {
        "16": "Table 16. Average household expenditure and RSE by COICOP division",
        "17": "Table 17. Average household expenditure and RSE by COICOP group",
        "18": "Table 18. Average household expenditure and RSE by COICOP class",
    }
    for text in pages:
        for raw in text.splitlines():
            line = re.sub(r"\s+", " ", norm(raw)).strip()
            if line.startswith("Table 19"):
                return
            match = re.match(r"Table (16|17|18)\b", line)
            if match:
                table = "T" + match.group(1)
                continue
            if table is None:
                continue
            parsed = parse_rse(raw)
            if not parsed:
                continue
            label, values = parsed
            for geo, value in zip(("NATIONAL", "Urban", "Rural"), values):
                add(table, geo, label, value, titles[table[1:]])


reader = PdfReader(str(ROOT / "_probe" / "to_hies2021.pdf"))
page = {index: reader.pages[index].extract_text() or "" for index in (16, 49, 50, 81, 82, 83, 84, 85, 102, 103, 104, 105)}

take_wide(page[16], "T1", DIV, "Table 1. Average annual household expenditure (TOP) by COICOP Division")
take_wide(page[49], "T8", SRC8, "Table 8. Total annual household expenditure, by population group and expenditure source (TOP)")
take_wide(page[50], "T9", DIV, "Table 9. Total annual household expenditure, by population group and COICOP division (TOP)")
take_wide(page[102], "T35", SRC35, "Table 35. Average monthly household expenditure by source of expenditure (TOP)")
take_wide(page[103], "T36", DIV, "Table 36. Average monthly household expenditure by COICOP division (TOP)")
take_wide(page[104], "T37", SRC35, "Table 37. Average annual per capita expenditure, by source of expenditure (TOP)")
take_wide(page[105], "T38", DIV, "Table 38. Average annual per capita expenditure by COICOP division (TOP)")
take_rse([page[index] for index in (81, 82, 83, 84, 85)])

for index, row in enumerate(means, start=1):
    row["id"] = f"TO-HIES-{row['table']}-{index}"

by = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
assert by[("T36", "Total", "Food, beverage")] == 1563
assert by[("T36", "Total", "Total")] == 4679
assert by[("T36", "Urban", "Housing, utilities")] == 862
assert by[("T36", "Ongo Niua", "Health")] == 0
assert by[("T36", "Highest", "Food, beverage")] == 1967
assert ("T36", "Highest", "Total") not in by
assert ("T36", "Total", "Transfers") not in by
assert by[("T35", "Total", "Cash")] == 3248
assert by[("T35", "Total", "Total")] == 4679
assert ("T35", "Highest", "Total") not in by
assert by[("T1", "Vava'u", "Total")] == 51307
assert by[("T1", "Ongo Niua", "Health")] == 0
assert by[("T1", "Eua", "Total")] == 36904
assert ("T1", "Tongatapu urban", "Restaurants, hotels") not in by
assert by[("T8", "Ongo Niua", "Total")] == 9736734
assert ("T8", "Urban", "Total") not in by
assert by[("T9", "Ha'apai", "Total")] == 59920521
assert by[("T16", "NATIONAL", "Food and non-alcoholic beverages")] == 3531
assert by[("T16", "NATIONAL", "Total HH expenditure")] == 10567
assert by[("T16", "Urban", "Food and non-alcoholic beverages")] == 3775
assert by[("T38", "Total", "Food, beverage")] == 3531
assert by[("T38", "Total", "Total")] == 10566
assert by[("T18", "NATIONAL", "Bread and cereals")] == 485
assert by[("T18", "NATIONAL", "Materials for the maintenance, repair of dwelling")] == 0
assert by[("T17", "NATIONAL", "Food")] == 3352
assert all("non-consumption" not in row["category"].lower() for row in means)
assert all("intermediate" not in row["category"].lower() for row in means)
assert 4003 not in by.values()
assert 22383 not in by.values()
assert all(isinstance(row["value"], int) for row in means)

path = ROOT / "to_hies.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), flush=True)
