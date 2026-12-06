# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://inetl-ip.gov.tl/wp-content/uploads/2023/02/HIES2011_Report_20-_20Final.pdf"
PAGE = "https://inetl-ip.gov.tl/2023/02/21/household-income-and-expenditure-survey-2011/"
NUM = re.compile(r"\$?\s*\d*\.\d+")
SKIP = ("income", "quantity", "kilogram", "ownership", "population", "fertility", "crime", "smoking", "school", "employment", "labour", "labor", "food needs", "medical")
CAT5 = (
    "Food bought",
    "Food obtained free",
    "Non-food material expenditure",
    "Non-food immaterial expenditure",
    "Total household expenditure",
)
CAT6 = (
    "Food bought",
    "Food obtained free",
    "Non-food material expenditure",
    "Non-food immaterial expenditure",
    "Total per capita expenditure",
)
means = []
shares = []


def clean(text):
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def amount(token):
    token = token.replace("$", "").replace(" ", "")
    if token.startswith("."):
        token = "0" + token
    return float(token)


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": "",
        "geo": geo,
        "year": "2011",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nsd-hies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "National Statistics Directorate",
        "text_language": "en",
    })


def wanted(title):
    low = title.lower()
    if any(word in low for word in SKIP):
        return False
    return "expenditure" in low or "consumption/" in low


def numbers(line):
    return [(amount(match.group()), "$" in match.group()) for match in NUM.finditer(line)]


def label_of(line):
    match = NUM.search(line)
    if not match:
        return line.strip()
    return line[: match.start()].strip(" -")


def lines_of(reader):
    raw = []
    for page in reader.pages:
        for line in (page.extract_text() or "").splitlines():
            line = clean(line)
            if line and "Household Income and Expenditure Survey 2011" not in line:
                raw.append(line)
    merged = []
    index = 0
    while index < len(raw):
        line = raw[index]
        index += 1
        while index < len(raw) and not numbers(line) and not line.startswith("Table "):
            nxt = raw[index]
            first = nxt.split()[0] if nxt.split() else ""
            nxt_label = label_of(nxt)
            if nxt[:1].isupper() and not line.endswith((" and", " of", " the", " for", "(", "excluding")):
                break
            if nxt.startswith("Table ") or first in {"Urban", "Rural", "Total", "Combined", "Median", "Percentiles", "District", "Environment"} or re.match(r"E[FN]", first):
                break
            if numbers(nxt) and nxt_label and nxt_label[0].isupper():
                break
            if len(line.split()) > 18:
                break
            line = line + " " + nxt
            index += 1
            if numbers(line):
                break
        merged.append(line)
    return merged


def parse_section(table, title, body):
    geos = ("Urban", "Rural", "Combined") if any("Combined" in line for line in body[:12]) else ("Urban", "Rural", "Total")
    money = "Percentages" not in title
    for line in body:
        if line.startswith("Table ") or line.startswith("Graph "):
            continue
        found = numbers(line)
        if not found:
            continue
        label = re.sub(r"\s+", " ", label_of(line)).strip()
        if not label or len(label) > 90 or label.lower().startswith(("environment", "mean mean", "urban rural")):
            continue
        values = [value for value, _dollar in found]
        if table == "T5.1.4" and values:
            district = label[9:].strip() if label.lower().startswith("district ") else label
            district = re.sub(r"(\s+\d+%)+", "", district).strip()
            if len(district.split()) != 1:
                continue
            add(means, table, district, "Median value", values[-1], "$", title)
            continue
        if table == "T5.1.8" and len(values) == 1:
            category = "Median" if label.lower().startswith("median") else "Percentile " + label.split()[-1]
            add(means, table, "Timor-Leste", category, values[0], "$", title)
            continue
        if table in {"T5.1.5", "T5.1.6"} and label in {"Urban", "Rural", "Total"} and len(values) == 5:
            cats = CAT5 if table == "T5.1.5" else CAT6
            for category, value in zip(cats, values):
                add(means, table, label, category, value, "$", title)
            continue
        if len(values) != 3:
            continue
        bucket = means if money and any(dollar for _value, dollar in found) else shares
        unit = "$" if bucket is means else "%"
        for geo, value in zip(geos, values):
            add(bucket, table, geo, label, value, unit, title)


reader = PdfReader(str(ROOT / "_probe" / "tl_hies2011.pdf"))
sections = []
current = None
for line in lines_of(reader):
    if line.startswith("Table "):
        current = [line, []]
        sections.append(current)
        continue
    if current is not None:
        current[1].append(line)

for title, body in sections:
    match = re.match(r"Table\s+([\d.]+)", title)
    if not match or not wanted(title):
        continue
    parse_section("T" + match.group(1).rstrip("."), title, body)

for bucket in (means, shares):
    for index, row in enumerate(bucket, start=1):
        row["id"] = f"TL-HIES-{row['table']}-{index}"

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["category"]): row["value"] for row in shares}
assert by_mean[("T5.1.5", "Total", "Total household expenditure")] == 297.28
assert by_mean[("T5.1.5", "Urban", "Food bought")] == 206.04
assert by_mean[("T5.1.5", "Rural", "Food obtained free")] == 54.94
assert by_mean[("T5.1.6", "Total", "Total per capita expenditure")] == 48.89
assert by_mean[("T5.1.8", "Timor-Leste", "Median")] == 203.5
assert by_share[("T5.1.12", "Total", "Food")] == 66.9
assert by_share[("T5.1.13", "Rural", "Food")] == 78.0
assert by_share[("T5.1.13", "Total", "Tax and insurance")] == 0.0
assert by_mean[("T5.1.14", "Combined", "Sum of expenditures food one week")] == 38.13
assert by_mean[("T5.1.16", "Urban", "Sum of expenditures housing and household last month")] == 149.09
assert by_mean[("T5.3.1", "Total", "Cereals consumed")] == 10.93
assert by_mean[("T5.3.1", "Total", "EFA070B Maize flour consumed")] == 0.0
assert by_mean[("T5.4.1", "Total", "ENFA010 Rentfree, estimated rent")] == 40.36
assert by_mean[("T5.1.4", "Dili", "Median value")] == 2.5
assert by_mean[("T5.1.4", "Oecusse", "Median value")] == 0.8
values = {row["value"] for row in means + shares}
assert 184652 not in values
assert 634.86 not in values
assert 2.42 not in values
assert by_mean[("T5.1.5", "Urban", "Total household expenditure")] == 531.6
assert by_mean[("T5.1.5", "Rural", "Total household expenditure")] == 218.71
assert by_share[("T5.1.13", "Total", "Food")] == 74.3
assert by_share[("T5.1.12", "Urban", "Food")] == 52.3
assert by_mean[("T5.1.4", "Ainaro", "Median value")] == 1.2
assert by_mean[("T5.1.4", "Total", "Median value")] == 1.1
assert all("tax" in row["category"].lower() or "income" not in row["category"].lower() for row in means + shares)
assert all("income" not in row["statistic"].lower() for row in means + shares)

for name, rows in (("tl_hies.jsonl", means), ("tl_hies_share.jsonl", shares)):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
