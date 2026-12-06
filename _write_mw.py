# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://nsomalawi.mw/statistical-report/ihs5-fifth-integrated-household-survey-2019-2020/"
PDF = "https://nsomalawi.mw/wp-content/uploads/2026/06/Malawi_Poverty_Report_Final.pdf"
TEXT = (ROOT / "_probe" / "mw_cons_pages.txt").read_text(encoding="utf-8")
rows = []


def clean(token):
    number = Decimal(token.replace(",", ""))
    if number == number.to_integral():
        return int(number)
    return float(number)


def numbers(line):
    return [clean(token) for token in re.findall(r"\d[\d,]{3,}", line)]


def label_of(line):
    match = re.search(r"\d[\d,]{3,}", line)
    return line[:match.start()].strip()


def block(start, end):
    left = TEXT.index(start)
    right = TEXT.index(end, left + len(start))
    return TEXT[left:right]


def add(table, geo, year, category, value, statistic):
    rows.append({
        "id": f"MW-IHS-{table}-{len(rows) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": "Malawi Kwacha",
        "statistic": statistic,
        "source": "nso-ihs",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "National Statistical Office",
        "text_language": "en",
    })


stat5 = "Table-A 5: Mean and Median Consumption per Person by Place of Residence, Region and District, Malawi 2020"
for line in block("Table-A 5:", "Source: Malawi Poverty Report 2020").splitlines():
    found = numbers(line)
    if len(found) != 4:
        continue
    geo = label_of(line)
    for year, category, value in (
        ("IHS4", "Average", found[0]),
        ("IHS5", "Average", found[1]),
        ("IHS4", "Median", found[2]),
        ("IHS5", "Median", found[3]),
    ):
        add("A5", geo, year, category, value, stat5)

stat6 = "Table-A 6: Mean and Median Consumption per Person by Rural Regions and Consumption Quintiles, Malawi 2020"
for line in block("Table-A 6:", "Source: Malawi Poverty Report 2020").splitlines():
    found = numbers(line)
    if len(found) != 4:
        continue
    geo = label_of(line)
    for year, category, value in (
        ("IHS4", "Average", found[0]),
        ("IHS5", "Average", found[1]),
        ("IHS4", "Median", found[2]),
        ("IHS5", "Median", found[3]),
    ):
        add("A6", geo, year, category, value, stat6)

checks = {
    ("A5", "Malawi", "IHS5", "Average"): 218222,
    ("A5", "Malawi", "IHS5", "Median"): 163778,
    ("A5", "Urban", "IHS5", "Average"): 395706,
    ("A5", "Rural", "IHS5", "Average"): 185418,
    ("A5", "Northern Region", "IHS5", "Average"): 269893,
    ("A5", "Blantyre City", "IHS4", "Average"): 760778,
    ("A5", "Blantyre City", "IHS5", "Average"): 432077,
    ("A6", "5th (Highest)", "IHS5", "Average"): 496998,
    ("A6", "1st (Lowest)", "IHS5", "Average"): 76823,
}
for (table, geo, year, category), expected in checks.items():
    found = [row["value"] for row in rows if row["table"] == table and row["geo"] == geo and row["year"] == year and row["category"] == category]
    if found != [expected]:
        raise SystemExit((table, geo, year, category, found))
if any(row["value"] == 269983 for row in rows):
    raise SystemExit("kept the prose figure")
if len({row["id"] for row in rows}) != len(rows):
    raise SystemExit("duplicate id")
(ROOT / "mw_ihs.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
print("mw_ihs.jsonl", len(rows), flush=True)
