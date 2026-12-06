# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.eso.ky/storage/page_docums/uploadFilePdf/927/The%20Cayman%20Islands%27%20Household%20Budget%20Survey%202023%20Report%20Final.pdf"
PAGE = "https://www.eso.ky/household-budget-survey-report.html"
AMOUNT = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
SHARE = re.compile(r"\d+\.\d+")
TABLE = re.compile(r"Table\s+(\d+\.\d+[A-Z]?)")
GEOS3 = ("Cayman Islands", "Grand Cayman", "Sister Islands")
QUINTILES = ("I", "II", "III", "IV", "V", "Total")
QTABLE = {
    "5.1A": "Quintile 1",
    "5.1B": "Quintile 2",
    "5.1C": "Quintile 3",
    "5.1D": "Quintile 4",
    "5.1E": "Quintile 5",
}
SIX = {"4.3", "5.2A", "5.2B", "5.2C", "5.2D", "5.2E", "5.2F"}
means = []
shares = []
titles = {}


def clean(text):
    text = text.replace("\u00a0", " ").replace("\u202f", " ").replace("$", " ")
    return re.sub(r"\s+", " ", text).strip()


def add(bucket, table, geo, year, category, value, unit):
    bucket.append({
        "id": "",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": titles.get(table, "Table " + table),
        "source": "eso-hbs",
        "table": "T" + table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Economics and Statistics Office",
        "text_language": "en",
    })


def number(token):
    if AMOUNT.fullmatch(token):
        return int(token.replace(",", ""))
    if SHARE.fullmatch(token):
        return float(token)
    return None


def split_label(line):
    tokens = line.split(" ")
    for index, token in enumerate(tokens):
        if number(token) is not None or token in {"-", "–"} or "(" in token or ")" in token:
            label = " ".join(tokens[:index]).strip(" -")
            return label, tokens[index:]
    return None, None


def parse_tail(tokens):
    pairs = []
    amounts = []
    share_row = []
    index = 0
    if tokens and all(SHARE.fullmatch(token) for token in tokens):
        if len(tokens) == 6:
            return "shares", [float(token) for token in tokens]
        return None, None
    if tokens and all(AMOUNT.fullmatch(token) for token in tokens):
        if len(tokens) == 6:
            return "amounts", [int(token.replace(",", "")) for token in tokens]
        return None, None
    while index < len(tokens):
        token = tokens[index]
        if token in {"-", "–"} or "(" in token or ")" in token:
            break
        if AMOUNT.fullmatch(token) and index + 1 < len(tokens) and SHARE.fullmatch(tokens[index + 1]):
            pairs.append((int(token.replace(",", "")), float(tokens[index + 1])))
            index += 2
            continue
        break
    if not pairs:
        return None, None
    return "pairs", pairs


def emit(table, label, kind, values):
    if not label or label in {"Mean", "Change"} or label.startswith("Table "):
        return
    if kind == "pairs":
        if table in {"4.2A", "4.2B"} and len(values) == 3:
            for geo, (amount, share) in zip(GEOS3, values):
                add(means, table, geo, "2023", label, amount, "CI$")
                add(shares, table, geo, "2023", label, share, "%")
            return
        geo = QTABLE.get(table, "Cayman Islands")
        years = ("2023", "2015")
        for year, (amount, share) in zip(years, values):
            add(means, table, geo, year, label, amount, "CI$")
            add(shares, table, geo, year, label, share, "%")
        return
    if table not in SIX or len(values) != 6:
        return
    bucket = shares if kind == "shares" else means
    unit = "%" if kind == "shares" else "CI$"
    for geo, value in zip(QUINTILES, values):
        add(bucket, table, geo, "2023", label, value, unit)


def lines_of(reader):
    raw = []
    for page in reader.pages:
        raw.extend((page.extract_text() or "").splitlines())
    merged = []
    index = 0
    while index < len(raw):
        line = clean(raw[index])
        index += 1
        if not line:
            continue
        while index < len(raw):
            nxt = clean(raw[index])
            if not nxt:
                index += 1
                continue
            label, tail = split_label(line)
            starts = bool(re.match(r"(\d{2,4}\.|Total\b|Caymanian|PR -|Non |Not |Male|Female|Employed|Unemployed|With |Without |Owned|Rented|Other\b|1 person|2 persons|3 persons|4 persons|5 or more)", line))
            header = (set(nxt.split()) <= {"%"} and "%" in nxt) or nxt.startswith("I II")
            if starts and tail is None and len(line.split()) <= 14 and not nxt.startswith("Table ") and not header and not re.match(r"(\d{2,4}\.|Total\b)", nxt):
                line = line + " " + nxt
                index += 1
                continue
            break
        merged.append(line)
    return merged


reader = PdfReader(str(ROOT / "_probe" / "ky_hbs2023.pdf"))
current = None
for line in lines_of(reader):
    match = TABLE.match(line)
    if match:
        table_id = match.group(1)
        if table_id.startswith("4") or table_id.startswith("5"):
            current = table_id
            titles[table_id] = line
        continue
    if (set(line.split()) <= {"%"} and "%" in line) or line.startswith("I II"):
        continue
    if current is None:
        continue
    label, tail = split_label(line)
    if not label or tail is None:
        continue
    if not re.match(r"(\d{2,4}\.|Total\b|Caymanian|PR -|Non |Not |Male|Female|Employed|Unemployed|With |Without |Owned|Rented|Other\b|1 person|2 persons|3 persons|4 persons|5 or more)", label):
        continue
    kind, values = parse_tail(tail)
    if kind:
        emit(current, label, kind, values)

def keep_last(rows):
    seen = {}
    for row in rows:
        seen[(row["table"], row["geo"], row["year"], row["category"])] = row
    return list(seen.values())


means[:] = keep_last(means)
shares[:] = keep_last(shares)
for bucket in (means, shares):
    for index, row in enumerate(bucket, start=1):
        row["id"] = f"KY-HBS-{row['table']}-{index}"

STATUS = {"Total", "Caymanian", "PR - WRW", "Non Caymanian", "Not Stated"}
KEEP = {"T4.2A", "T4.2B", "T4.2C", "T4.2D", "T4.3", "T4.16", "T5.1A", "T5.2A"}
means[:] = [
    row for row in means
    if row["table"] in KEEP and len(row["category"]) <= 90
    and (row["table"] != "T5.2A" or row["category"] in STATUS)
]
shares[:] = [
    row for row in shares
    if row["table"] in KEEP and row["table"] != "T4.3" and len(row["category"]) <= 90
    and (row["table"] != "T5.2A" or row["category"] in STATUS)
]
for bucket in (means, shares):
    for index, row in enumerate(bucket, start=1):
        row["id"] = f"KY-HBS-{row['table']}-{index}"
by_mean = {(row["table"][1:], row["geo"], row["year"], row["category"]): row["value"] for row in means}
by_share = {(row["table"][1:], row["geo"], row["year"], row["category"]): row["value"] for row in shares}
assert by_mean[("4.2C", "Cayman Islands", "2023", "Total")] == 3055254302
assert by_share[("4.2C", "Cayman Islands", "2023", "01. Food and non-alcoholic beverages")] == 9.9
assert by_mean[("4.2C", "Cayman Islands", "2015", "07. Transport")] == 278191966
assert by_mean[("4.2B", "Cayman Islands", "2023", "Total")] == 36284
assert by_mean[("4.2B", "Sister Islands", "2023", "Total")] == 25536
assert by_mean[("5.1A", "Quintile 1", "2023", "Total")] == 131520506
assert by_mean[("4.2A", "Grand Cayman", "2023", "Total")] == 2997481708
assert by_mean[("4.2A", "Sister Islands", "2023", "Total")] == 57772594
assert by_mean[("4.16", "Cayman Islands", "2023", "022. Alcohol production services")] == 104702
assert by_share[("4.16", "Cayman Islands", "2023", "022. Alcohol production services")] == 0.0
assert by_mean[("5.2A", "I", "2023", "Caymanian")] == 22905
assert by_mean[("4.2D", "Cayman Islands", "2023", "Total")] == 36284
assert by_mean[("4.2D", "Cayman Islands", "2015", "Total")] == 28411
assert by_mean[("4.3", "I", "2023", "Total Expenditure")] == 11739
assert by_mean[("4.3", "V", "2023", "Total Expenditure")] == 69199
values = {row["value"] for row in means + shares}
assert 84204 not in values
assert 59733 not in values
assert all("mortage" not in row["category"] or row["category"].startswith("Owned") for row in means)

for name, rows in (("ky_hbs.jsonl", means), ("ky_hbs_share.jsonl", shares)):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
