# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://tongastats.gov.to/survey/hies-survey/"
FILE = "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf"
T8 = (
    "Total household expenditure",
    "Average household expenditure",
    "Median household expenditure",
    "Average per capita expenditure",
    "Median per capita expenditure",
)
KEEP = (
    "Food & non-alcohol beverage",
    "Alcohol beverage, tobacco & narcotics",
    "Clothing & footwear",
    "Housing, water, electricity, gas, etc",
    "Furnishings, HH equipment & maintenance",
    "Health",
    "Transport",
    "Communication",
    "Recreation and culture",
    "Education",
    "Restaurants and hotels",
    "Miscellaneous goods & services",
    "Total consumption expenditure",
)
GEOS = (
    "Tongatapu - urban",
    "Tongatapu - rural",
    "Vava'u",
    "Ha'apai",
    "'Eua",
    "Ongo Niua",
    "Total",
)
NUM = re.compile(r"\d{1,3}(?:,\d{3})+")
PCT = re.compile(r"\d+%")
reader = PdfReader(str(ROOT / "_probe" / "to_hies2016.pdf"))
rows = []


def tidy(text):
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", text).strip()


def add(table, geo, category, value, unit, statistic):
    rows.append({
        "id": "",
        "geo": geo,
        "year": "2015/2016",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "tsd-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Tonga Statistics Department",
        "text_language": "en",
    })


current = None
pending = ""
for page in reader.pages:
    text = page.extract_text() or ""
    if "List of tables" in text or text.strip().startswith("vi"):
        continue
    for raw in text.splitlines():
        line = tidy(raw)
        if not line:
            continue
        if line.startswith("Table 8:"):
            current = "T8"
            pending = ""
            continue
        if line.startswith("Table 9:"):
            current = "T9"
            pending = ""
            continue
        if line.startswith("Table ") or line.startswith("Expenditure type"):
            if current == "T9" and line.startswith("Expenditure type"):
                current = None
            elif line.startswith("Table "):
                current = None
            pending = ""
            continue
        if current == "T8":
            found = NUM.findall(line)
            if len(found) != 5:
                continue
            geo = tidy(NUM.sub(" ", line))
            if geo not in {"Tongatapu - urban", "Tongatapu - rural", "Vava'u", "Ha'apai", "'Eua", "Ongo Niua", "Total"}:
                continue
            for category, token in zip(T8, found):
                add("T8", geo, category, int(token.replace(",", "")), "TOP", "Table 8 Total, average and median annual HH and per capita expenditure, by strata")
        elif current == "T9":
            if line.startswith("Non-consumption") or line.startswith("Investment") or line.startswith("TOTAL"):
                current = None
                pending = ""
                continue
            found = [int(token[:-1]) for token in PCT.findall(line)]
            label = tidy(PCT.sub(" ", line))
            if len(found) != 7:
                if label and len(label) < 70:
                    pending = tidy(pending + " " + label)
                continue
            if any(label.startswith(item[:12]) for item in KEEP):
                name = label
                pending = ""
            else:
                name = tidy(pending + " " + label)
                pending = ""
            matched = next((item for item in KEEP if name.startswith(item[:18]) or item.startswith(name[:18])), None)
            if matched is None:
                continue
            for geo, value in zip(GEOS, found):
                add("T9", geo, matched, value, "%", "Table 9 Composition of HH expenditure, by expenditure category and strata")

by = {(row["table"], row["category"], row["geo"]): row["value"] for row in rows}
assert by[("T8", "Total household expenditure", "Tongatapu - urban")] == 136646540
assert by[("T8", "Average household expenditure", "Total")] == 30520
assert by[("T8", "Median household expenditure", "Ongo Niua")] == 17120
assert by[("T8", "Average per capita expenditure", "Total")] == 5520
assert by[("T8", "Median per capita expenditure", "Ha'apai")] == 3730
assert by[("T9", "Food & non-alcohol beverage", "Total")] == 33
assert by[("T9", "Health", "Total")] == 0
assert by[("T9", "Clothing & footwear", "'Eua")] == 0
assert by[("T9", "Total consumption expenditure", "Ha'apai")] == 80
assert by[("T9", "Housing, water, electricity, gas, etc", "Tongatapu - urban")] == 25
assert len([row for row in rows if row["table"] == "T8"]) == 35
assert len([row for row in rows if row["table"] == "T9"]) == 91
assert all("donation" not in row["category"].lower() for row in rows)
assert all("income" not in row["category"].lower() for row in rows)
assert all(row["category"] != "Plant" for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"TO-HIES-2016-{row['table']}-{number}"

path = ROOT / "to_hies2016.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
