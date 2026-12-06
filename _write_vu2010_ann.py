# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://vnso.gov.vu/index.php/en/census-and-surveys/survey-reports"
FILE = "https://vnso.gov.vu/images/Public_Documents/Census_Surveys/2010_HIES/2010_HIES_REPORT.pdf"
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
reader = PdfReader(str(ROOT / "_probe" / "vu_hies2010.pdf"))
rows = []
skipped = 0
current_group = ""
group_from = 0
stop = False


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def join_name(group, item):
    group = tidy(group)
    item = tidy(item).strip(" ,")
    if not item:
        return group
    if group.endswith(",") or item[:1].islower():
        return tidy(group + " " + item)
    return group + ", " + item


def anchors_from(header):
    def end_of(word, occurrence):
        start = -1
        for _ in range(occurrence + 1):
            start = header.find(word, start + 1)
            if start < 0:
                return None
        return start + len(word)

    holds = []
    start = -1
    while True:
        start = header.find("holds", start + 1)
        if start < 0:
            break
        holds.append(start + len("holds"))
    produced = []
    start = -1
    while True:
        start = header.find("produced", start + 1)
        if start < 0:
            break
        produced.append(start + len("produced"))
    points = [
        ("Rural", "Purchases", end_of("Purchases", 0)),
        ("Rural", "Home produced", produced[0] if produced else None),
        ("Rural", "Gifts given", end_of("Gifts given", 0)),
        ("Rural", "Gifts received", end_of("received", 0)),
        ("Rural", None, holds[0] if holds else None),
        ("Urban", "Purchases", end_of("Purchases", 1)),
        ("Urban", "Home produced", produced[1] if len(produced) > 1 else None),
        ("Urban", "Gifts given", end_of("Gifts given", 1)),
        ("Urban", "Gifts received", end_of("received", 1)),
        ("Urban", None, holds[1] if len(holds) > 1 else None),
        ("Vanuatu", "Total", header.find("Vanuatu") + len("Vanuatu") if "Vanuatu" in header else None),
    ]
    if any(item[2] is None or item[2] < 0 for item in points):
        return None
    return points


def nearest(end, points):
    best = None
    best_distance = 99
    tied = False
    for point in points:
        distance = abs(end - point[2])
        if distance < best_distance:
            best = point
            best_distance = distance
            tied = False
        elif distance == best_distance:
            tied = True
    if tied or best is None or best_distance > 6:
        return None
    return best


def add(geo, category, value):
    rows.append({
        "id": "",
        "geo": geo,
        "year": "2010",
        "category": category,
        "value": value,
        "unit": "Vatu",
        "statistic": "Annex 2, Table 1 Household monthly expenditure by expenditure item, type of transaction and region",
        "source": "vnso-hies",
        "table": "TA2-1",
        "source_url": FILE,
        "page": PAGE,
        "authority": "Vanuatu National Statistics Office",
        "text_language": "en",
    })


anchors = None
for index in range(146, 168):
    if stop:
        break
    page = reader.pages[index]
    plain = page.extract_text() or ""
    layout = page.extract_text(extraction_mode="layout") or ""
    if len(NUMBER.findall(layout)) < len(NUMBER.findall(plain)):
        anchors = None
        continue
    for raw in layout.splitlines():
        if "Purchases" in raw and "Vanuatu" in raw and "holds" in raw:
            found = anchors_from(raw)
            if found:
                anchors = found
                item_at = raw.find("Item")
                purchases_at = raw.find("Purchases")
            continue
        if anchors is None or "continued" in raw.lower():
            continue
        matches = [match for match in NUMBER.finditer(raw) if match.start() >= purchases_at - 8]
        if not matches:
            continue
        label = raw[:matches[0].start()]
        full = tidy(label)
        group_text = tidy(label[:item_at]) if item_at > 0 else ""
        item_text = tidy(label[item_at:]).strip(" ,") if item_at > 0 else ""
        if item_text[:1].islower() and not group_text[:1].isupper():
            skipped += 1
            continue
        if full.startswith("Major Group 8") or full.startswith("Major Group 9"):
            stop = True
            break
        if full.startswith("Major Group"):
            current_group = full
            group_from = len(rows)
            name = full
        elif group_text[:1].islower() and current_group:
            old = current_group
            current_group = tidy(old + " " + group_text).strip(" ,")
            prefix = (old + " ") if old.endswith(",") else (old + ", ")
            for row in rows[group_from:]:
                if row["category"].startswith(prefix):
                    row["category"] = current_group + ", " + row["category"][len(prefix):]
            name = join_name(current_group, item_text)
        elif group_text:
            current_group = group_text
            group_from = len(rows)
            name = join_name(current_group, item_text)
        elif item_text and current_group:
            name = join_name(current_group, item_text)
        else:
            name = item_text
        if not name:
            continue
        assigned = []
        bad = False
        for match in matches:
            point = nearest(match.end(), anchors)
            if point is None:
                bad = True
                break
            assigned.append((point, match.group()))
        if bad or len({point[2] for point, _ in assigned}) != len(assigned):
            skipped += 1
            continue
        for point, token in assigned:
            geo, transaction, _end = point
            if transaction is None:
                continue
            value = int(token.replace(",", ""))
            category = name + ", " + transaction
            add(geo, category, value)

by = {}
for row in rows:
    by[(row["category"], row["geo"])] = row["value"]
assert by[("Major Group 1: Food, Purchases", "Rural")] == 473678600
assert by[("Major Group 1: Food, Home produced", "Rural")] == 1015984400
assert by[("Major Group 1: Food, Total", "Vanuatu")] == 1950531000
assert by[("Fruit, Apples, Purchases", "Rural")] == 622100
assert by[("Fruit, Apples, Purchases", "Urban")] == 903000
assert by[("Fruit, Apples, Gifts received", "Urban")] == 12800
assert by[("Fruit, Apples, Total", "Vanuatu")] == 1537900
assert ("Fruit, Apples, Purchases", "Rural") in by
assert all(row["value"] != 1180 or "Apples" not in row["category"] for row in rows)
assert by[("Major Group 2: Housing, Purchases", "Rural")] == 128025700
assert by[("Major Group 2: Housing, Total", "Vanuatu")] == 263852200
assert by[("Major Group 2: Housing, Home produced", "Urban")] == 0
assert by[("Housing rents, insurance etc, Rent, Purchases", "Rural")] == 7422200
assert by[("Housing rents, insurance etc, Rent, Total", "Vanuatu")] == 63064600
assert all("Major Group 8" not in row["category"] for row in rows)
assert all("Major Group 9" not in row["category"] for row in rows)
assert all("income" not in row["category"].lower() for row in rows)
assert len(rows) > 500

for number, row in enumerate(rows, start=1):
    row["id"] = f"VU-HIES-2010-TA2-1-{number}"

path = ROOT / "vu_hies2010_items.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), "skipped", skipped, flush=True)
