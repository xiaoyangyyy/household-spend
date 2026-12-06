# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://www.gbosdata.org/downloads/138-ihs-2020"
PDF = "https://www.gbosdata.org/downloads-file/518-prevalence-of-poverty-report-2020"
reader = PdfReader(ROOT / "_probe" / "gm_ihs2020.pdf")
parts = []
for index in range(40, 51):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
TEXT = "".join(parts).replace("\u202f", " ").replace("\u00a0", " ")
means = []
shares = []
TOKEN = re.compile(r"\d+\.\d+|\d+")
FOOD5 = ["Food purchases", "Own food production", "Food gifts", "Food away from home", "Total food"]
COICOP = [
    "Bread and Cereals", "Meat", "Fish", "Milk, Cheese and Eggs", "Oils and Fats", "Fruits and Nuts",
    "Vegetables, Root Crops and Tubers", "Sugar, Jam, Honey and Sweets", "Other Food Products N.E.C",
    "Non-Alcoholic Beverages", "Alcoholic Beverages", "Food Away From Home",
]
AMOUNT = [
    "Food purchases", "Own food production", "Total food", "Education", "Health", "Rent",
    "Electricity", "Total non-food", "Total food & non-food", "Per capita",
]
SHARE6 = ["Total food", "Education", "Health", "Rent", "Electricity", "Total non-food"]


def clean(token):
    number = Decimal(token)
    if number == number.to_integral():
        return int(number)
    return float(number)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"GM-IHS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2020",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "gbos-ihs",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Gambia Bureau of Statistics",
        "text_language": "en",
    })


def block(start, end):
    i = TEXT.find(start)
    j = TEXT.find(end, i + len(start)) if i >= 0 else -1
    if i < 0 or j < 0:
        raise SystemExit((start, end))
    return TEXT[i:j]


def share_rows(chunk, count):
    rows = []
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        tokens = TOKEN.findall(line)
        if len(tokens) == count:
            label = line[:line.find(tokens[0])].strip()
        elif len(tokens) == count + 1 and tokens[0] in {str(n) for n in range(1, 11)}:
            label = tokens[0]
            tokens = tokens[1:]
        else:
            continue
        if label:
            rows.append((label, [clean(token) for token in tokens]))
    return rows


def amount_rows(chunk):
    rows = []
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        tokens = TOKEN.findall(line)
        if len(tokens) == 11:
            label = line[:line.find(tokens[0])].strip()
            values = tokens[1:]
        elif len(tokens) == 12 and tokens[0] in {str(n) for n in range(1, 11)}:
            label = tokens[0]
            values = tokens[2:]
        else:
            continue
        if label and len(values) == 10:
            rows.append((label, [clean(token) for token in values]))
    return rows


for table, statistic, chunk, count in (
    ("T9", "Table 9: Food Shares by Key Components by Area of Residence and Local Government Area, 2020", block("Table 9:", "===== PAGE 42 ====="), 5),
    ("T10", "Table 10: Food Shares by Key Components and Expenditure decile, 2020", block("Table 10:", "4.4 Food"), 5),
):
    for label, values in share_rows(chunk, count):
        for category, value in zip(FOOD5, values):
            add(shares, table, label, category, value, "%", statistic)

for table, statistic, chunk in (
    ("T11", "Table 11: Consumption Shares on Food by Broad COICOP Classification, Area of Residence and Local Government Area, 2020", block("Table 11:", "===== PAGE 45 =====")),
    ("T12", "Table 12: Consumption Food Shares by Broad COICOP Classification and Expenditure Decile, 2020", block("Table 12:", "===== PAGE 46 =====")),
):
    left = share_rows(block_text(chunk, "Vegetables") if False else chunk.split("Vegetables")[0], 6)
    right = share_rows(chunk.split("Vegetables", 1)[1], 6)
    if len(left) != len(right):
        raise SystemExit((table, len(left), len(right)))
    for (label, first), (_, second) in zip(left, right):
        for category, value in zip(COICOP, first + second):
            add(shares, table, label, category, value, "%", statistic)

for table, statistic, chunk in (
    ("T13", "Table 13: Mean Monthly-Deflated Expenditure (GMD) by Key Components, Area of Residence and Local Government Area, 2020", block("Table 13:", "===== PAGE 48 =====")),
    ("T14", "Table 14: Mean monthly-deflated expenditure (GMD) by key components by Per Capita Expenditure Decile, 2020", block("Table 14:", "===== PAGE 49 =====")),
):
    for label, values in amount_rows(chunk):
        for category, value in zip(AMOUNT, values):
            add(means, table, label, category, value, "GMD", statistic)

for table, statistic, chunk in (
    ("T15", "Table 15: Percentage Share of Consumption by Key Components, Area of Residence and Local Government Area, 2020", block("Table 15:", "Shareoffood")),
    ("T16", "Table 16: Percentage Share of Consumption by Key Components by Expenditure Decile, 2020", block("Table 16:", "===== PAGE 51 =====")),
):
    for label, values in share_rows(chunk, 6):
        for category, value in zip(SHARE6, values):
            add(shares, table, label, category, value, "%", statistic)


def one(bucket, table, geo, category):
    found = [row for row in bucket if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if len(found) != 1:
        raise SystemExit((table, geo, category, len(found)))
    return found[0]["value"]


assert one(shares, "T9", "The Gambia", "Food purchases") == 71.3
assert one(shares, "T9", "Banjul", "Food away from home") == 18.7
assert one(shares, "T9", "Rural", "Own food production") == 29.2
assert one(shares, "T10", "1", "Food purchases") == 65.3
assert one(shares, "T10", "10", "Own food production") == 8.6
assert one(shares, "T11", "The Gambia", "Bread and Cereals") == 29.7
assert one(shares, "T11", "Rural", "Alcoholic Beverages") == 0
assert one(shares, "T11", "Basse", "Bread and Cereals") == 8.3
assert one(means, "T13", "The Gambia", "Per capita") == 4047.6
assert one(means, "T13", "The Gambia", "Total food & non-food") == 20173.4
assert one(means, "T13", "Banjul", "Per capita") == 6475.5
assert one(means, "T13", "Kuntaur", "Per capita") == 1854
assert one(means, "T14", "10", "Per capita") == 9848
assert one(means, "T14", "1", "Per capita") == 738.7
assert one(shares, "T15", "The Gambia", "Total food") == 58.5
assert one(shares, "T15", "Kanifing", "Rent") == 8.2
assert one(shares, "T15", "Rural", "Total food") == 68.8
assert one(shares, "T16", "10", "Total food") == 51.6
assert all(row["category"] != "Household size" for row in means)
assert all(row["value"] not in {2236.85, 1428.2, 982.9} for row in means + shares)

for path, rows in ((ROOT / "gm_ihs.jsonl", means), (ROOT / "gm_ihs_share.jsonl", shares)):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
