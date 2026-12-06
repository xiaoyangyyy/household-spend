# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

TEXT = Path(r"D:\555\household-spend\_probe\gu_cpi2026.txt")
OUT = Path(r"D:\555\household-spend\gu_cpi2026_weight.jsonl")
PDF = "https://bsp.guam.gov/wp-content/uploads/2026/10/Q1-CY-2026-Publication-Q4-2024-100.pdf"
PAGE = "https://bsp.guam.gov/CPI/"
GEO = "Guam"

GROUP = re.compile(r"^(.+?)\s+(\d+\.\d+)\s+(\d+)\s+(\d+\.\d+)\s+(\d+)\s*$")
WEIGHT = re.compile(r"^(.+?)\s+(\d+\.\d+)(?:\s+\d+\.\d+)+\s*$")
REL = re.compile(
    r"^(.+?)\s+(\d+\.\d+)\s+\d+\.\d+\s+\d+\.\d+\s+\d+\.\d+\s+-?\d+\.\d+%\s+-?\d+\.\d+%\s*$"
)


def lines_of(text):
    return [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]


HEADERS = {
    "category old group",
    "weights",
    "no. of items",
    "allocated - old",
    "new group",
    "allocated - new",
    "group",
    "relative",
    "importance",
    "relative importance",
    "for",
    "index",
    "rebased cpi",
    "consumer price index",
    "guam consumer price index",
    "special indexes",
    "table b",
    "table b (continued)",
    "(continued)",
}


def join_until(rows, pattern):
    pending = ""
    found = []
    for line in rows:
        if not line or line == ".":
            continue
        if pending.lower() in HEADERS:
            pending = ""
        alone = pattern.match(line)
        joined = pattern.match(f"{pending} {line}") if pending else None
        if joined:
            found.append(joined)
            pending = ""
        elif alone:
            found.append(alone)
            pending = ""
        elif re.search(r"\d", line):
            pending = ""
        else:
            pending = line
    return found


def as_number(token):
    value = float(token)
    if "." in token:
        return value
    return int(value)


def main():
    pages = TEXT.read_text(encoding="utf-8").split("===== PAGE ")
    page = {int(part.split("=====", 1)[0].strip()): part.split("=====", 1)[1] for part in pages if part.strip()}
    rows = []

    for match in join_until(lines_of(page[4]), GROUP):
        label = match.group(1)
        if label in {"Category Old Group Weights", "Weights"}:
            continue
        rows.append({
            "year": "2007-2024",
            "category": label,
            "value": as_number(match.group(2)),
            "unit": "Old Group Weights",
            "statistic": "Group Weights; Old Group Weights",
            "table": "W-old",
        })
        rows.append({
            "year": "2024",
            "category": label,
            "value": as_number(match.group(4)),
            "unit": "New Group Weights",
            "statistic": "Group Weights, 2025-; New Group Weights. Based on the 2024 Household Income and Expenditure Survey (HIES)",
            "table": "W-new",
        })

    capture = False
    block = []
    for line in lines_of(page[5]):
        if line.startswith("TABLE A"):
            capture = True
            continue
        if capture and line.startswith("Purchase Power"):
            break
        if capture:
            block.append(line)
    for match in join_until(block, WEIGHT):
        weight = float(match.group(2))
        if weight > 100:
            continue
        rows.append({
            "year": "2024",
            "category": match.group(1),
            "value": as_number(match.group(2)),
            "unit": "New Rebase Weight",
            "statistic": "TABLE A; New Rebase Weight",
            "table": "TA",
        })

    block = []
    for number_page in (5, 6, 7, 8):
        for line in lines_of(page[number_page]):
            if "TABLE C" in line or line.startswith("Q4 2025 CPI TABLE C"):
                break
            block.append(line)
    for match in join_until(block, REL):
        rows.append({
            "year": "2024",
            "category": match.group(1),
            "value": as_number(match.group(2)),
            "unit": "Relative Importance",
            "statistic": "TABLE B; Relative Importance. Based on the 2024 Household Income and Expenditure Survey (HIES)",
            "table": "TB",
        })

    def find(**wanted):
        return [row for row in rows if all(row[key] == value for key, value in wanted.items())]

    checks = [
        find(table="W-old", category="Food", value=15.59),
        find(table="W-new", category="Food", value=23.42),
        find(table="W-new", category="Housing", value=38.38),
        find(table="W-new", category="Total", value=100.0),
        find(table="W-old", category="Medical Care", value=20.42),
        find(table="TA", category="RECREATION", value=3.05),
        find(table="TA", category="ENERGY 1", value=25.98),
        find(table="TA", category="ALL ITEMS LESS FOOD AND ENERGY", value=50.6),
        find(table="TB", category="Meals Away from Home", value=5.83),
        find(table="TB", category="RECREATION", value=2.96),
        find(table="TB", category="Mobil Voice and Data Services", value=3.99),
        find(table="TB", category="Building Materials", value=0.08),
        find(table="TB", category="Educational Books & Supplies", value=0.06),
        find(table="TB", category="Fats and Oils", value=0.28),
        find(table="TB", category="Juice and Non-Alcoholic Drinks", value=2.29),
        find(table="TB", category="Tools, Hardware, Outdoor Equip.", value=1.2),
        find(table="TB", category="Infant's & Toddler's Apparel", value=0.13),
        find(table="TB", category="Energy 1", value=25.98),
    ]
    for index, hit in enumerate(checks):
        if len(hit) != 1:
            raise SystemExit(f"check {index} {len(hit)} {hit[:1]}")
    for row in rows:
        if "%" in str(row["value"]) or row["value"] > 100:
            raise SystemExit(row)
    with OUT.open("w", encoding="utf-8", newline="\n") as handle:
        for number, row in enumerate(rows, start=1):
            body = {
                "id": f"GU-CPI-W-{number}",
                "geo": GEO,
                "year": row["year"],
                "category": row["category"],
                "value": row["value"],
                "unit": row["unit"],
                "statistic": row["statistic"],
                "source": "bsp-hies",
                "table": row["table"],
                "source_url": PDF,
                "page": PAGE,
                "authority": "Bureau of Statistics and Plans",
                "text_language": "en",
            }
            handle.write(json.dumps(body, ensure_ascii=False) + "\n")
    print(OUT.name, len(rows), flush=True)
    for table in ("W-old", "W-new", "TA", "TB"):
        print(table, sum(1 for row in rows if row["table"] == table), flush=True)


if __name__ == "__main__":
    main()
