# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://vnso.gov.vu/index.php/en/census-and-surveys/survey-reports"
FILE = "https://vnso.gov.vu/images/Public_Documents/Census_Surveys/2010_HIES/2010_HIES_REPORT.pdf"
PLACES = (
    "Torba", "Sanma", "Penama", "Malampa", "Shefa", "Tafea",
    "Rural", "Luganville", "Port Vila", "Urban", "Vanuatu",
)
QUINTILES = ("1st quintile", "2nd quintile", "3rd quintile", "4th quintile", "5th quintile", "Total")
NUM = re.compile(r"\d{1,3}(?:,\d{3})+")
reader = PdfReader(str(ROOT / "_probe" / "vu_hies2010.pdf"))
rows = []


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def add(table, geo, category, value, statistic):
    rows.append({
        "id": "",
        "geo": geo,
        "year": "2010",
        "category": category,
        "value": value,
        "unit": "Vatu",
        "statistic": statistic,
        "source": "vnso-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Vanuatu National Statistics Office",
        "text_language": "en",
    })


current = None
for page in reader.pages:
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if line.startswith("Table 2-10"):
            current = "T2-10"
            continue
        if line.startswith("Table 2-11"):
            current = "T2-11"
            continue
        if line.startswith("Table "):
            current = None
            continue
        if current == "T2-10":
            found = NUM.findall(line)
            if len(found) != 3:
                continue
            label = tidy(NUM.sub(" ", line))
            if label not in {str(item) for item in range(1, 11)} and label != "Average":
                continue
            for geo, token in zip(("Rural", "Urban", "Vanuatu"), found):
                add("T2-10", geo, label, int(token.replace(",", "")), "Table 2-10 Expenditure percentile, location of household and average monthly household expenditure")
        elif current == "T2-11":
            found = NUM.findall(line)
            if len(found) != 6:
                continue
            geo = tidy(NUM.sub(" ", line))
            if geo not in PLACES:
                continue
            for category, token in zip(QUINTILES, found):
                add("T2-11", geo, category, int(token.replace(",", "")), "Table 2-11 Expenditure quintile, province and average monthly household expenditure")

by = {(row["table"], row["category"], row["geo"]): row["value"] for row in rows}
assert by[("T2-10", "Average", "Vanuatu")] == 76200
assert by[("T2-10", "1", "Rural")] == 26400
assert by[("T2-10", "10", "Urban")] == 180100
assert by[("T2-11", "Total", "Vanuatu")] == 76200
assert by[("T2-11", "Total", "Port Vila")] == 102700
assert by[("T2-11", "1st quintile", "Torba")] == 29300
assert by[("T2-11", "Total", "Rural")] == 69300
assert len(rows) == 99
assert 5070 not in {row["value"] for row in rows}
assert all("income" not in row["category"].lower() for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"VU-HIES-2010-{row['table']}-{number}"

path = ROOT / "vu_hies2010.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
