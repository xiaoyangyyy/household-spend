# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://stats.gov.nr/2026/04/10/nauru-2024-25-household-income-and-expenditure-survey-report-launched/"
FILE = "https://stats.gov.nr/download/66/2024-25/577/nauru-2024-25-hies-report-2.pdf"
SEVEN = ("Cash", "Home production", "Gifts received", "Imputed rent", "In-kind gifts", "Intermediate exp.", "Total")
SIX = ("Cash", "Home production", "Gifts received", "Imputed rent", "In-kind gifts", "Total")
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
PERCENT = re.compile(r"\d+(?:\.\d+)?%|(?<!\w)-(?!\w)")
reader = PdfReader(str(ROOT / "_probe" / "nr_hies2025.pdf"))
rows = []
current = None


def tidy(text):
    return re.sub(r"\s+", " ", text).strip(" ,")


def as_number(token):
    if "," in token:
        return int(token.replace(",", ""))
    if "." in token:
        return float(token)
    return int(token)


def add(table, category, value, unit, statistic):
    rows.append({
        "id": "",
        "geo": "Nauru",
        "year": "2024–2025",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nbs-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Nauru Bureau of Statistics",
        "text_language": "en",
    })


def cells_from_gaps(line, columns):
    matches = list(NUMBER.finditer(line))
    if len(matches) < 2:
        return None
    label = tidy(line[:matches[0].start()])
    if len(re.sub(r"[^A-Za-z]", "", label)) < 3:
        return None
    index = 0
    cells = []
    previous = None
    for match in matches:
        if previous is not None:
            gap = match.start() - previous.end()
            if gap < 1:
                return None
            index += 1 + (gap - 1) // 2
        if index >= len(columns):
            return None
        cells.append((columns[index], as_number(match.group())))
        previous = match
    if not cells or cells[-1][0] != "Total":
        return None
    return label, cells


for page in reader.pages:
    if current == "stop":
        break
    for raw in (page.extract_text() or "").splitlines():
        line = raw.strip()
        if not line or "...." in line:
            continue
        if line.startswith("6. HOUSEHOLD INCOME"):
            current = "stop"
            break
        if line.startswith("Table 7:"):
            current = "T7"
            continue
        if line.startswith("Table 8:"):
            current = "T8"
            continue
        if line.startswith("Table 9:"):
            current = "T9"
            continue
        if line.startswith("Table 10:"):
            current = "T10"
            continue
        if line.startswith("Table 11:"):
            current = "T11"
            continue
        if line.startswith("Table "):
            current = None
            continue
        if current in {"T7", "T8", "T9"}:
            parsed = cells_from_gaps(line, SEVEN if current == "T7" else SIX)
            if not parsed:
                continue
            label, cells = parsed
            if label.lower().startswith("non-consumption"):
                continue
            statistic = {
                "T7": "Table 7: Total annual household expenditure, by COICOP Division and expenditure source (AUD)",
                "T8": "Table 8: Average annual household expenditure, by COICOP Division and expenditure source (AUD)",
                "T9": "Table 9: Average per capita annual expenditure, by COICOP Division and expenditure source (AUD)",
            }[current]
            for name, value in cells:
                if name == "Intermediate exp." and label != "Total":
                    continue
                category = label if name == "Total" else label + ", " + name
                add(current, category, value, "AUD", statistic)
        elif current == "T10":
            marks = list(PERCENT.finditer(line))
            if len(marks) != 6:
                continue
            label = tidy(line[:marks[0].start()])
            if len(re.sub(r"[^A-Za-z]", "", label)) < 3 or label.lower().startswith("non-consumption"):
                continue
            for name, mark in zip(SIX, marks):
                token = mark.group()
                if token == "-":
                    continue
                add("T10", label if name == "Total" else label + ", " + name, as_number(token[:-1]), "%", "Table 10: Total annual household expenditure, by dwelling type and COICOP Division (AUD)")
        elif current == "T11":
            match = NUMBER.search(line)
            if not match or "%" not in line:
                continue
            label = tidy(line[:match.start()])
            if len(re.sub(r"[^A-Za-z]", "", label)) < 3 or "non-consumption" in label.lower():
                continue
            add("T11", label, as_number(match.group()), "AUD", "Table 11: Total annual household expenditure, by COICOP Class (AUD)")

by = {(row["table"], row["category"]): row["value"] for row in rows}
assert by[("T7", "Food and non-alcoholic beverages, Cash")] == 27315133
assert by[("T7", "Food and non-alcoholic beverages")] == 29214265
assert by[("T7", "Housing, water, electricity, gas and other fuels, Imputed rent")] == 41464837
assert by[("T7", "Health, Cash")] == 93923
assert by[("T7", "Health")] == 93923
assert by[("T7", "Education, Gifts received")] == 5072
assert by[("T7", "Total")] == 130728939
assert by[("T8", "Food and non-alcoholic beverages")] == 14455
assert by[("T8", "Health, Home production")] == 0
assert by[("T8", "Total")] == 64192
assert by[("T9", "Total")] == 11105
assert by[("T10", "Education")] == 0.0
assert by[("T10", "Health, Cash")] == 0.1
assert ("T10", "Health, Home production") not in by
assert by[("T11", "Bread and cereals")] == 6396284
assert by[("T11", "Small tools and miscellaneous accessories")] == 500
assert by[("T11", "Imputed rentals of owner occupiers")] == 41464837
assert all("non-consumption" not in row["category"].lower() for row in rows)
assert all(row["value"] != 96.6 for row in rows)
assert len({(row["table"], row["category"]) for row in rows}) == len(rows)
assert len(rows) > 200

for number, row in enumerate(rows, start=1):
    row["id"] = f"NR-HIES-2025-{row['table']}-{number}"

path = ROOT / "nr_hies2025.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
