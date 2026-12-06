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
TEXT = "\n".join(
    f"\n===== PAGE {index + 1} =====\n" + (reader.pages[index].extract_text() or "")
    for index in range(68, 77)
)
TEXT = TEXT.replace("\u202f", " ").replace("\u00a0", " ")
TOKEN = re.compile(r"\d+\.\d+|\d+")
LGAS = {"Banjul", "Kanifing", "Brikama", "Mansakonko", "Kerewan", "Kuntaur", "Janjanbureh", "Basse"}
FOOD = ["Food purchases", "Own food production", "Food gifts", "Food away from home", "Total food"]
AMOUNT = [
    "Food purchases", "Own food production", "Total food", "Education", "Health", "Rent",
    "Electricity", "Total non-food", "Total food & non-food", "Per capita",
]
SHARE6 = ["Total food", "Education", "Health", "Rent", "Electricity", "Total non-food"]
means = []
shares = []


def clean(token):
    number = Decimal(token)
    if number == number.to_integral():
        return int(number)
    return float(number)


def block(start, end):
    i = TEXT.find(start)
    j = TEXT.find(end, i + len(start))
    if i < 0 or j < 0:
        raise SystemExit((start, end))
    return TEXT[i:j]


def parse(chunk, count, drop_size=False):
    parent = ""
    seen_lga = set()
    seen_urban = False
    rows = []
    need = count + (1 if drop_size else 0)
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        if "National Decile" in line:
            parent = "Decile"
            continue
        if not line or line.startswith("=====") or line.startswith("A."):
            continue
        tokens = TOKEN.findall(line)
        if parent == "Decile" and tokens and tokens[0] in {str(n) for n in range(1, 11)} and len(tokens) == need + 1:
            label = tokens[0]
            tokens = tokens[1:]
        elif len(tokens) == need:
            label = line[:line.find(tokens[0])].strip()
        else:
            continue
        if not label:
            continue
        if drop_size:
            tokens = tokens[1:]
        if label in {"The Gambia", "Rural"} or (label == "Urban" and not seen_urban):
            geo = label
            if label == "Urban":
                seen_urban = True
            parent = ""
        elif label in LGAS and label not in seen_lga:
            seen_lga.add(label)
            parent = label
            geo = label
        elif parent == "Decile":
            geo = label
        elif parent:
            geo = f"{parent}, {label}"
        else:
            geo = label
        rows.append((geo, [clean(token) for token in tokens]))
    return rows


def store(bucket, table, rows, categories, unit, statistic):
    for label, values in rows:
        if len(values) != len(categories):
            raise SystemExit((table, label, len(values)))
        for category, value in zip(categories, values):
            bucket.append({
                "id": f"GM-IHS-{table}-{len([row for row in bucket if row['table'] == table]) + 1}",
                "geo": label,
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


store(means, "A1", parse(block("A.1:", "A.2:"), 5), FOOD, "GMD", "A.1: Food Expenditures (deflated) Components by Area of Residence, Local Government Area, District and Expenditure Decile, 2020")
store(shares, "A2", parse(block("A.2:", "A.3:"), 5), FOOD, "%", "A.2: Food Shares by Key Components by Area of Residence, Local Government Area and District, 2020")
store(means, "A3", parse(block("A.3:", "A.4:"), 10, drop_size=True), AMOUNT, "GMD", "A.3: Mean Monthly Food and Non-food Expenditure (deflated) by Area of Residence, Local Government Area and District, 2020")
store(shares, "A4", parse(block("A.4:", "A.5:"), 6), SHARE6, "%", "A.4: Mean Percentage Share of Consumption by Area of Residence, Local Government Area and District, 2020")


def one(bucket, table, geo, category):
    found = [row for row in bucket if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if len(found) != 1:
        raise SystemExit((table, geo, category, len(found)))
    return found[0]["value"]


assert one(means, "A1", "The Gambia", "Food purchases") == 7710.1
assert one(means, "A1", "The Gambia", "Total food") == 10990.9
assert one(means, "A1", "Banjul, Urban", "Food purchases") == 9318.6
assert one(means, "A1", "Janjanbureh, Janjanbureh", "Food purchases") == 9513.7
assert one(means, "A1", "Basse, Basse", "Food purchases") == 9052.7
assert one(means, "A1", "1", "Total food") == 6441
assert one(shares, "A2", "The Gambia", "Food purchases") == 71.3
assert one(shares, "A2", "Kuntaur, UpperSaloum", "Own food production") == 36.2
assert one(means, "A3", "The Gambia", "Per capita") == 4047.6
assert one(means, "A3", "Kuntaur, UpperSaloum", "Electricity") == 0
assert one(means, "A3", "Janjanbureh, Janjanbureh", "Per capita") == 22253.4
assert one(shares, "A4", "The Gambia", "Total food") == 58.5
assert all(row["value"] != 0.38779 for row in means + shares)
assert all(row["category"] != "Household size" for row in means)

with (ROOT / "gm_ihs.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
with (ROOT / "gm_ihs_share.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
    for row in shares:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
