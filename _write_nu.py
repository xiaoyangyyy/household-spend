# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://niuestatistics.nu/census/other-surveys/"
FILE = "https://niuestatistics.nu/download/35/census/597/niue_2015_2016_hies_full_report.pdf"
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)%")
CONTINUATION = {
    "Beverages", "confectionary", "Repair", "Accessorie", "Personal", "Transp",
    "Trans", "Recording A", "Equipme", "Open Ai", "Groomin",
}
TITLES = {
    "T6": "Table 6: Total, average and median annual HH and per capita expenditure (NZD)",
    "T7": "Table 7: Composition of HH expenditure, by expenditure category",
    "T8": "Table 8: Composition of HH expenditure, by expenditure type",
    "T9": "Table 9: Total, average and median annual HH and per capita expenditure on COICOP division 1 (NZD)",
    "T10": "Table 10: Composition of HH expenditure on COICOP division 1, by COICOP class",
    "T11": "Table 11: Distribution of total HH expenditure on food and non-alcoholic beverages, by the top 12 food items",
    "T12": "Table 12: Distribution of total HH expenditure on food and non-alcoholic beverages, by the top 12 food items and expenditure type",
    "T13": "Table 13: Total, average and median annual HH and per capita expenditure on COICOP division 4 (NZD)",
    "T14": "Table 14: Composition of HH expenditure on COICOP division 4",
    "T15": "Table 15: Total, average and median annual HH and per capita expenditure on COICOP division 7 (NZD)",
    "T16": "Table 16: Composition of HH expenditure on COICOP division 7",
    "T17": "Table 17: Proportion of total expenditure that top 22 items account for",
    "T18": "Table 18: Proportion of total cash expenditure that top 22 cash items account for",
    "T19": "Table 19: Proportion of total subsistence items (home production expenditure)",
    "T20": "Table 20: Total annual HH expenditure (NZD)",
    "T21": "Table 21: Aveage annual HH expenditure (NZD)",
    "T22": "Table 22: Average annual per capita expenditure (NZD)",
    "T23": "Table 23: National HH total expenditure, by COICOP division and class (NZD)",
}
PERCENT_TABLES = {"T7", "T8", "T10", "T11", "T12", "T14", "T16", "T17", "T18", "T19"}
FIVE = {"T6", "T9", "T13", "T15"}
SEVEN = {"T20", "T21", "T22", "T23"}
FIVE_NAMES = ("Total", "Average", "Median", "Per capita average", "Per capita median")
SEVEN_NAMES = ("Cash", "Subsistence", "Cash - gifts", "Home produced", "Imputed rents", "Income in kind", "Total")
TWELVE_NAMES = ("Cash", "Home produced", "Total")
SKIP_SHARE = {
    "land & house", "Land & house", "Current Cash transfer to Church",
    "Current cash transfer to another HH", "Current cash transfer to the village / community",
}
reader = PdfReader(str(ROOT / "_probe" / "nu_hies2016.pdf"))
rows = []
current = None
pending = ""
division = ""
skipping = False


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def as_number(token):
    if "," in token:
        return int(token.replace(",", ""))
    if "." in token:
        return float(token)
    return int(token)


def add(table, category, value, unit):
    rows.append({
        "id": "",
        "geo": "Niue",
        "year": "2015/2016",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": TITLES[table],
        "source": "nso-hies",
        "table": table,
        "source_url": FILE,
        "page": PAGE,
        "authority": "Niue Statistics Office",
        "text_language": "en",
    })


def skip_amount(label):
    low = label.lower()
    return "donation" in low or low.startswith((
        "non-consumption", "taxes", "investment expenditure",
        "land & house", "land and house", "plant", "current transfer",
        "hh investment", "total non-consumption", "total investment",
    ))


def incomplete(text):
    return text.endswith((
        " and", " And", " For", " Of", " Non-Alcoholic", " Miscellaneous",
        " Personal", " Cinematographic", ",",
    ))


for page in reader.pages:
    for raw in (page.extract_text() or "").splitlines():
        line = tidy(raw)
        if not line:
            continue
        matched = re.match(r"Table (\d+):", line)
        if matched and matched.group(1) in {item[1:] for item in TITLES}:
            current = "T" + matched.group(1)
            pending = ""
            division = ""
            skipping = False
            continue
        if line.startswith("Table ") or line.startswith("Figure ") or line.startswith("SECTION"):
            current = None
            pending = ""
            skipping = False
            continue
        if current is None:
            continue
        if current in PERCENT_TABLES:
            found = PERCENT.findall(line)
            if not found:
                continue
            label = tidy(PERCENT.sub(" ", line))
            if current in {"T17", "T18", "T19"}:
                label = re.sub(r"^\d{1,2}\s+", "", label)
            label = tidy(label)
            if len(re.sub(r"[^A-Za-z]", "", label)) < 2:
                continue
            if current == "T7" and label.lower().startswith("non-consumption"):
                current = None
                continue
            if current == "T7" and label.lower().startswith(("donation", "other donation", "taxes", "investment", "land", "plant", "total non", "total investment", "total annual")):
                continue
            if label in SKIP_SHARE:
                continue
            if current == "T12":
                if len(found) != 3:
                    continue
                for name, token in zip(TWELVE_NAMES, found):
                    add(current, label + ", " + name, as_number(token), "%")
            else:
                add(current, label, as_number(found[-1]), "%")
            continue
        found = [token for token in NUMBER.findall(line) if not (current in FIVE and token.startswith("20"))]
        label = tidy(NUMBER.sub(" ", line))
        if current in SEVEN and len(found) != 7:
            if label and incomplete(label):
                pending = label
            elif label.lower().startswith("non-consumption"):
                skipping = True
            elif current == "T23" and label.lower() in {
                "food and non-alcoholic beverages", "alcoholic beverages, tobacco",
                "clothing and footwear", "housing, water, electricity, gas",
                "furnishings, hh equipment", "health", "transport", "communication",
                "recreation and culture", "education", "restaurants and hotels",
                "miscellaneous goods and services",
            }:
                division = label
            continue
        if current in FIVE and len(found) != 5:
            continue
        if current in SEVEN:
            use_pending = pending and (incomplete(pending) or label in CONTINUATION)
            if use_pending:
                label = tidy(pending + " " + label)
            pending = ""
            if not label or skip_amount(label):
                if label.lower().startswith("non-consumption") or label.lower().startswith("investment expenditure"):
                    skipping = True
                continue
            if skipping and not label.startswith("TOTAL") and label != "Total":
                continue
            if label in {"Consumption expenditure", "expenditure"}:
                continue
            if current == "T23" and label == "Sub-total" and division:
                label = division + ", Sub-total"
            for name, token in zip(SEVEN_NAMES, found):
                category = label if name == "Total" else label + ", " + name
                add(current, category, as_number(token), "NZD")
            if label.startswith("TOTAL") or (current == "T23" and label == "Total"):
                skipping = False
        elif current in FIVE and label in {"Niue", "National", "Total"}:
            for name, token in zip(FIVE_NAMES, found):
                add(current, name, as_number(token), "NZD")

by = {(row["table"], row["category"]): row["value"] for row in rows}
assert by[("T6", "Total")] == 19282670
assert by[("T6", "Average")] == 37590
assert by[("T6", "Per capita median")] == 10120
assert by[("T7", "1 - Food And Non-Alcoholic Beverages")] == 26.5
assert by[("T7", "6 - Health")] == 0.1
assert by[("T7", "Total consumption expenditure")] == 87.3
assert by[("T8", "In kind (employer)")] == 0.0
assert by[("T8", "Cash")] == 73.7
assert by[("T9", "Total")] == 5118690
assert by[("T10", "Meat")] == 24
assert by[("T12", "Bread, Home produced")] == 0
assert by[("T13", "Total")] == 3282510
assert by[("T14", "Other Actual Rentals")] == 0.0
assert by[("T14", "Water Supply")] == 0.0
assert by[("T16", "Bicycles")] == 0.1
assert by[("T19", "Tuber")] == 49.4
assert by[("T20", "Food And Non-Alcoholic Beverages, Cash")] == 3524870
assert by[("T20", "Food And Non-Alcoholic Beverages")] == 5118690
assert by[("T20", "Total consumption expenditure")] == 16827270
assert by[("T20", "TOTAL EXPENDITURE")] == 19282690
assert by[("T21", "Food And Non-Alcoholic Beverages")] == 9980
assert by[("T22", "TOTAL EXPENDITURE")] == 11970
assert by[("T23", "Bread and cereals, Cash")] == 749850
assert by[("T23", "Food and non-alcoholic beverages, Sub-total, Cash")] == 3524870
assert by[("T23", "Alcoholic beverages, tobacco, Sub-total, Cash")] == 1649200
assert by[("T23", "Housing, water, electricity, gas, Sub-total")] == 3282510
assert by[("T23", "Furnishings, HH equipment, Sub-total, Cash")] == 953670
assert by[("T23", "Recreation and culture, Sub-total")] == 421530
assert by[("T23", "Total")] == 19282680
assert by[("T6", "Total")] != by[("T20", "TOTAL EXPENDITURE")]
assert all("donation" not in row["category"].lower() for row in rows)
assert all("wage" not in row["category"].lower() for row in rows)
assert all(not row["category"].lower().startswith("land") for row in rows)
assert len(rows) > 400

for number, row in enumerate(rows, start=1):
    row["id"] = f"NU-HIES-2016-{row['table']}-{number}"

path = ROOT / "nu_hies2016.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
