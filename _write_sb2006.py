# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://statistics.gov.sb/category/statistics/demographic-statistics/household-income-and-expenditure-survey/"
FILE = "https://statistics.gov.sb/download/58/hies_2005-2006/778/2005-06_si_hies_national-report-final"
HEAD = (
    "Average annual household expenditure",
    "Median annual household expenditure",
    "Average annual per capita expenditure",
    "Median annual per capita expenditure",
)
AREAS = ("Urban", "Rural", "Solomon Islands")
BROKEN = re.compile(r"\d,\d{1,2}(?!\d)|\d\.\s+\d")
TOKEN = re.compile(r"\d{1,3}(?:,\d{3})+|\d+\.\d+|\d+")
reader = PdfReader(str(ROOT / "_probe" / "sb_hies2006.pdf"))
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
        "year": "2005/6",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "siso-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Solomon Islands Statistics Office",
        "text_language": "en",
    })


def which(line):
    if line.startswith("Table 0.2:"):
        return "T0.2"
    if line.startswith("Table 0.4:"):
        return "T0.4"
    if line.startswith("Table 0.5:"):
        return "T0.5"
    if line.startswith("Table 3.1:"):
        return "T3.1"
    if line.startswith("Table 3.2:"):
        return "T3.2"
    if line.startswith("Table 3.3:"):
        return "T3.3"
    if line.startswith("Table ") or line.startswith("Figure ") or line.startswith("2.3"):
        return ""
    return None


def six(line):
    if BROKEN.search(line):
        return None
    found = TOKEN.findall(line)
    if len(found) != 6:
        return None
    return found


current = None
pending = ""
area = ""
bucket = []
for page in reader.pages:
    if "LIST OF TABLES" in (page.extract_text() or "") or "List of Tables" in (page.extract_text() or ""):
        continue
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if not line or line.startswith("HIES National Report"):
            continue
        switched = which(line)
        if switched is not None:
            current = switched or None
            pending = ""
            area = ""
            bucket = []
            continue
        if current in {"T0.2", "T3.1"}:
            found = TOKEN.findall(line)
            words = tidy(TOKEN.sub(" ", line))
            if words in {"Urban", "Rural", "Solomon", "Islands"} or words.startswith("Solomon"):
                area = "Solomon Islands" if "Solomon" in (area + " " + words) else words
                if words == "Islands":
                    area = "Solomon Islands"
            bucket.extend(found)
            if area in AREAS and len(bucket) >= 5:
                values = bucket[:5]
                bucket = bucket[5:]
                for category, token in zip(HEAD, (values[0], values[1], values[3], values[4])):
                    add(current, area, category, number(token), "SBD", "Table " + current[1:] + " Average annual household and per capita expenditure by area")
                area = ""
                if len(bucket) < 5:
                    bucket = []
        elif current in {"T0.4", "T3.2"}:
            found = six(line)
            label = tidy(TOKEN.sub(" ", line)) if BROKEN.search(line) is None else ""
            if found is None:
                if label and len(label) < 60 and not label.startswith(("Urban", "Rural", "Expenditure", "Amount")):
                    pending = tidy(pending + " " + label)
                continue
            name = tidy(pending + " " + label).strip(" -")
            pending = ""
            if name.startswith(("Urban", "Expenditure", "Amount", "Average total")):
                name = "Average total" if "Average" in name or name == "" else name
            if not name:
                continue
            statistic = "Table " + current[1:] + " Average annual household expenditure by major category and area"
            for geo, amount, share in zip(("Urban", "Rural", "Total"), found[0::2], found[1::2]):
                add(current, geo, name, number(amount), "SBD", statistic)
                add(current, geo, name, number(share), "%", statistic)
        elif current in {"T0.5", "T3.3"}:
            if BROKEN.search(line):
                pending = ""
                continue
            found = re.findall(r"\d+\.\d+", line)
            label = tidy(re.sub(r"\d+\.\d+", " ", line))
            if len(found) != 3:
                if label and len(label) < 70:
                    pending = tidy(pending + " " + label)
                continue
            name = tidy(pending + " " + label)
            pending = ""
            if not name or name in {"Urban", "Rural", "Solomon Islands", "Food Items"}:
                continue
            statistic = "Table " + current[1:] + " Structure of annual average food consumption expenditure by area"
            for geo, token in zip(("Urban", "Rural", "Solomon Islands"), found):
                add(current, geo, name, number(token), "%", statistic)

by = {(row["table"], row["category"], row["geo"], row["unit"]): row["value"] for row in rows}
assert by[("T0.2", "Average annual household expenditure", "Solomon Islands", "SBD")] == 30069
assert by[("T0.2", "Median annual household expenditure", "Urban", "SBD")] == 52726
assert by[("T0.2", "Average annual per capita expenditure", "Rural", "SBD")] == 4871
assert by[("T3.1", "Median annual per capita expenditure", "Solomon Islands", "SBD")] == 3256
assert by[("T0.4", "Food purchases", "Urban", "SBD")] == 21812
assert by[("T0.4", "Food purchases", "Total", "%")] == 27.20
assert by[("T0.4", "Rent", "Urban", "SBD")] == 9555
assert by[("T0.4", "Average total", "Rural", "SBD")] == 23363
assert by[("T0.4", "Average total", "Total", "SBD")] == 30069
assert by.get(("T3.2", "Household bills", "Total", "SBD")) == 2204
assert by[("T0.5", "132 Cereal & cereal products", "Solomon Islands", "%")] == 40.84
assert by[("T3.3", "123 Fish (incl. Shellfish)", "Urban", "%")] == 16.90
assert by[("T0.5", "Total", "Rural", "%")] == 100.00
values = {row["value"] for row in rows}
assert 6.9 not in values
assert 6.2 not in values
assert 6.0 not in values
assert all("Food 24,687" not in row["category"] for row in rows)
assert ("T0.4", "Food", "Urban", "SBD") not in by
assert ("T0.4", "Household Operations", "Urban", "SBD") not in by

for number, row in enumerate(rows, start=1):
    row["id"] = f"SB-HIES-2006-{row['table']}-{number}"

path = ROOT / "sb_hies2006.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
for table in ("T0.2", "T0.4", "T0.5", "T3.1", "T3.2", "T3.3"):
    print(table, sum(1 for row in rows if row["table"] == table), flush=True)
