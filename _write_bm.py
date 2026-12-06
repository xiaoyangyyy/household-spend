# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.gov.bm/household-expenditure"
FILE = "https://www.gov.bm/files/media-library/20260413/c7d0bfb0-2013-hes-report.pdf"
NUM = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+|\d*)\.\d+")
INCOME = (
    "Total",
    "Under $1,092",
    "$1,093 - $1,657",
    "$1,658 - $2,377",
    "$2,378 - $3,611",
    "$3,612 & Over",
)
HTYPE = (
    "Total",
    "One Person",
    "One Parent",
    "Two Parents",
    "Adult Couple",
    "Extended Family",
    "Unrelated Persons",
)
RACE = (
    "All Races, Both Sexes",
    "All Races, Male",
    "All Races, Female",
    "Black, Both Sexes",
    "Black, Male",
    "Black, Female",
    "White & Other, Both Sexes",
    "White & Other, Male",
    "White & Other, Female",
)
TITLES = {
    "T1A": "Table 1A Average Household Expenditure By Broad Expenditure Division, 2013 and 2004",
    "T1B": "Table 1B Percentage Distribution Of Average Household Expenditure, 1982-2013",
    "T2": "Table 2 Main Items Of Food Expenditure, 2013 and 2004",
    "T3": "Table 3 Average Weekly Housing Expenditure By Weekly Household Income Group, 2013",
    "T4": "Table 4 Average Utilities and Household Expenses By Household Type, 2013",
    "TA.3": "Table A.3 Average Weekly Household Expenditure By Major Division and Weekly Household Income Group",
    "TA.4": "Table A.4 Detailed Household Expenditure by Major Expenditure Division & Weekly Household Income Group",
    "TA.5": "Table A.5 Summary of Weekly Household Expenditure by Race and Sex of Household Reference Person",
}
EXPECT = {"T1A": None, "T1B": 4, "T2": 5, "T3": 6, "T4": 7, "TA.3": 6, "TA.4": 6, "TA.5": 9}


def tidy(text):
    text = text.replace("\u00a0", " ")
    text = re.sub(r"T (?=[a-z])", "T", text)
    text = re.sub(r"\s+", " ", text).strip(" -")
    return text


def amount(token):
    return float(token.replace(",", ""))


def add(rows, table, geo, year, category, value, unit):
    rows.append({
        "id": "",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": TITLES[table],
        "source": "dos-hes",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Department of Statistics",
        "text_language": "en",
    })


def emit(rows, table, label, found):
    label = tidy(label)
    if not label or "income" in label.lower() or "households" in label.lower():
        return
    if table == "T1A":
        if len(found) == 5:
            add(rows, table, "Bermuda", "2013", label, amount(found[0]), "$")
            add(rows, table, "Bermuda", "2013", label, amount(found[1]), "%")
            add(rows, table, "Bermuda", "2004", label, amount(found[2]), "$")
            add(rows, table, "Bermuda", "2004", label, amount(found[3]), "%")
        elif len(found) == 3:
            add(rows, table, "Bermuda", "2013", label, amount(found[0]), "$")
            add(rows, table, "Bermuda", "2004", label, amount(found[1]), "$")
    elif table == "T1B":
        years = ("1982", "1993", "2004", "2013")
        unit = "$" if "expenditure ($)" in label.lower() else "%"
        category = "Average weekly expenditure" if unit == "$" else label
        for year, token in zip(years, found):
            add(rows, table, "Bermuda", year, category, amount(token), unit)
    elif table == "T2":
        add(rows, table, "Bermuda", "2013", label, amount(found[0]), "$")
        add(rows, table, "Bermuda", "2013", label, amount(found[1]), "%")
        add(rows, table, "Bermuda", "2004", label, amount(found[2]), "$")
        add(rows, table, "Bermuda", "2004", label, amount(found[3]), "%")
    elif table in {"T3", "TA.3", "TA.4"}:
        for geo, token in zip(INCOME, found):
            add(rows, table, geo, "2013", label, amount(token), "$")
    elif table == "T4":
        for geo, token in zip(HTYPE, found):
            add(rows, table, geo, "2013", label, amount(token), "$")
    elif table == "TA.5":
        for geo, token in zip(RACE, found):
            add(rows, table, geo, "2013", label, amount(token), "$")


def table_of(line):
    if "Table A.5" in line:
        return "TA.5"
    if "Table A.4" in line:
        return "TA.4"
    if "Table A.3" in line:
        return "TA.3"
    if "Table A.1" in line or "Table A.2" in line or "Table A.6" in line or "Table A.7" in line or "Table A.8" in line:
        return ""
    if "Table 5" in line or "Table 1 " in line:
        return ""
    if "Table 1A" in line:
        return "T1A"
    if "Table 1B" in line:
        return "T1B"
    if "Table 4" in line:
        return "T4"
    if "Table 3" in line:
        return "T3"
    if "Table 2" in line:
        return "T2"
    return None


reader = PdfReader(str(ROOT / "_probe" / "bm_hes2013.pdf"))
rows = []
current = None
label = ""
found = []
pending = []
for page in reader.pages:
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if not line:
            continue
        switched = table_of(line)
        if switched is not None and line.startswith("Table "):
            current = switched or None
            label = ""
            found = []
            pending = []
            continue
        if current is None:
            continue
        if line.startswith(("HOUSING", "UTILITIES", "HEALTH", "DETAILED", "APPENDIX", "The ", "In ", "On ", "Households ", "Persons ")):
            current = None
            label = ""
            found = []
            pending = []
            continue
        piece = NUM.findall(line)
        text = tidy(NUM.sub(" ", line))
        if not piece:
            if text and len(text) < 80:
                pending.append(text)
            continue
        if not text:
            if pending:
                label = tidy(" ".join(([label] if label else []) + pending))
        elif text[:1].islower() or text[:1] == "&":
            label = tidy(" ".join(pending + ([label] if label else []) + [text]))
        else:
            label = text
        pending = []
        found.extend(piece)
        expected = EXPECT[current]
        ready = False
        if current == "T1A" and len(found) in {3, 5}:
            ready = True
        elif expected and len(found) == expected:
            ready = True
        if ready:
            emit(rows, current, label, found)
            label = ""
            found = []
        elif expected and len(found) > expected:
            raise SystemExit(f"overflow {current} {label} {found}")

by = {}
for row in rows:
    by[(row["table"], row["category"], row["geo"], row["year"], row["unit"])] = row["value"]

assert by[("T1A", "Food and non-alcoholic beverages", "Bermuda", "2013", "$")] == 229.33
assert by[("T1A", "Food and non-alcoholic beverages", "Bermuda", "2013", "%")] == 12.69
assert by[("T1A", "Total weekly consumption", "Bermuda", "2013", "$")] == 1807.06
assert by[("T1A", "Total weekly expenditure", "Bermuda", "2013", "$")] == 2023.37
assert by[("T1A", "Entertainment, recreation and miscellaneous", "Bermuda", "2013", "$")] == 200.05
assert by[("T1A", "Fuel and power", "Bermuda", "2004", "$")] == 45.16
assert by[("T1B", "Food and non-alcoholic beverages", "Bermuda", "1982", "%")] == 17.1
assert by[("T1B", "Average weekly expenditure", "Bermuda", "1982", "$")] == 536.98
assert by[("T1B", "Average weekly expenditure", "Bermuda", "2013", "$")] == 1807.06
assert by[("T1B", "Housing", "Bermuda", "2013", "%")] == 28.8
assert by[("T2", "Meals eaten out", "Bermuda", "2013", "$")] == 94.37
assert by[("T2", "Meat and meat products", "Bermuda", "2004", "$")] == 37.13
assert by[("T3", "All housing", "Total", "2013", "$")] == 519.57
assert by[("T3", "Average rent furnished and unfurnished", "$3,612 & Over", "2013", "$")] == 1016.77
assert by[("T4", "Total weekly utilities and household expenses", "Total", "2013", "$")] == 95.24
assert by[("T4", "Fuel for heating", "Total", "2013", "$")] == 0.06
assert by[("T4", "Water delivery (trucked water)", "Unrelated Persons", "2013", "$")] == 0.67
assert by[("TA.3", "Food and non-alcoholic beverages", "Under $1,092", "2013", "$")] == 99.07
assert by[("TA.3", "Housing", "$2,378 - $3,611", "2013", "$")] == 520.45
assert by[("TA.4", "Housing", "$2,378 - $3,611", "2013", "$")] == 520.44
assert by[("TA.4", "Boys clothing", "Under $1,092", "2013", "$")] == 0.78
assert by[("TA.4", "Cycle operatioanl expenses", "Total", "2013", "$")] == 10.61
assert by[("TA.5", "Food and non-alcoholic beverages", "All Races, Both Sexes", "2013", "$")] == 229.33
assert by[("TA.5", "Total weekly expenditure", "All Races, Both Sexes", "2013", "$")] == 2023.38
assert by[("TA.5", "Housing", "Black, Female", "2013", "$")] == 403.22
assert by[("TA.4", "Gifts, contributions, life insurance & pensions", "Total", "2013", "$")] == 216.32
assert all("increased nearly" not in row["category"] for row in rows)
assert all(not row["category"].startswith("&") for row in rows)
values = {row["value"] for row in rows}
assert 195.89 not in values
assert 17.57 not in values
assert 2766.96 not in values
assert 673 not in values
assert all("income" not in row["category"].lower() for row in rows)
assert all("Stove" not in row["category"] for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"BM-HES-{row['table']}-{number}"

path = ROOT / "bm_hes.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
for table in TITLES:
    labels = []
    for row in rows:
        if row["table"] == table and row["category"] not in labels:
            labels.append(row["category"])
    print(table, len(labels), " | ".join(labels), flush=True)
