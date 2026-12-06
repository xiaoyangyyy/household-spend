# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.zamstats.gov.zm/wp-content/uploads/2023/12/2015-Living-Conditions-Monitoring-Survey.pdf"
PAGE = "https://www.zamstats.gov.zm/publications/"
reader = PdfReader(ROOT / "_probe" / "zm_lcms2015.pdf")
NUM = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+")
T115_GEOS = (
    "Total Zambia", "Rural", "Urban", "Small scale", "Medium", "Large scale", "Non-agricultural",
    "Low cost", "Medium cost", "High cost", "Central", "Copperbelt", "Eastern", "Luapula", "Lusaka",
    "Muchinga", "Northern", "North-Western", "Southern", "Western",
)
T116_GEOS = (
    "Total Zambia", "Rural", "Urban", "Small scale", "Medium", "Large scale", "Non-agricultural",
    "Low cost", "Medium cost", "High cost", "Central", "Copperbelt", "Eastern", "Luapula", "Lusaka",
    "Muchinga", "Northern", "North-Western", "Southern", "Western",
)
T118_GEOS = ("Zambia", "Small Scale", "Medium Scale", "Large Scale", "Non-Agric", "Low Cost", "Medium Cost", "High Cost")
T119_GEOS = ("Central", "Copperbelt", "Eastern", "Luapula", "Lusaka", "Muchinga", "Northern", "North Western", "Southern", "Western")


def page_lines(start, end):
    rows = []
    for index in range(start, end):
        text = reader.pages[index].extract_text() or ""
        text = text.replace("\u202f", " ").replace("\u00a0", " ")
        for raw in text.splitlines():
            line = re.sub(r"\s+", " ", raw).strip()
            if line:
                rows.append(line)
    return rows


def values(line):
    parsed = []
    for token in NUM.findall(line):
        plain = token.replace(",", "")
        parsed.append(float(plain) if "." in plain else int(plain))
    return parsed


def find(lines, prefix):
    return next(line for line in lines if line.startswith(prefix))


means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": f"ZM-LCMS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cso-lcms",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Central Statistical Office",
        "text_language": "en",
    })


lines = page_lines(104, 113)
buckets = {}
current = ""
for line in lines:
    if line.startswith("Table 11.") or line.startswith("Table11."):
        current = line.split(":", 1)[0].replace(" ", "")
        buckets[current] = []
        continue
    if current:
        buckets[current].append(line)


def row(table, prefix):
    return find(buckets[table], prefix)


stat11 = "Table 11.1 Average Monthly Household Expenditure (Kwacha) by Residence, Zambia, 2015"
for prefix, geo in (("ALL ", "ALL"), ("Rural ", "Rural"), ("Urban ", "Urban")):
    total, food, nonfood, capita = values(row("Table11.1", prefix))[:4]
    for category, value in (("Total", total), ("Food", food), ("Non-food", nonfood), ("Average per capita expenditure", capita)):
        add(means, "T111", geo, "2015", category, value, "Kwacha", stat11)

stat12 = "Table 11.2 Average Monthly Household Expenditure (Kwacha) by Stratum, Zambia, 2015"
for prefix in ("Total Zambia ", "Small Scale ", "Medium Scale ", "Large Scale ", "Non-agriculture ", "Low Cost ", "Medium Cost ", "High Cost "):
    geo = prefix.strip()
    total, food, nonfood, capita = values(row("Table11.2", prefix))[:4]
    for category, value in (("Total", total), ("Food", food), ("Non-food", nonfood), ("Average per capita expenditure", capita)):
        add(means, "T112", geo, "2015", category, value, "Kwacha", stat12)

stat13 = "Table 11.3 Average Monthly Household Expenditure (Kwacha) by Province, Zambia, 2015"
for prefix in ("Total Zambia ", "Central ", "Copperbelt ", "Eastern ", "Luapula ", "Lusaka ", "Muchinga ", "Northern ", "North-Western ", "Southern ", "Western "):
    if prefix == "Total Zambia ":
        continue
    geo = prefix.strip()
    total, food, nonfood, capita = values(row("Table11.3", prefix))[:4]
    for category, value in (("Total", total), ("Food", food), ("Non-Food", nonfood), ("Average per capita expenditure", capita)):
        add(means, "T113", geo, "2015", category, value, "Kwacha", stat13)
total_line = next(line for line in buckets["Table11.3"] if line.startswith("Total Zambia ") and values(line)[0] == 1558)
total, food, nonfood, capita = values(total_line)[:4]
for category, value in (("Total", total), ("Food", food), ("Non-Food", nonfood), ("Average per capita expenditure", capita)):
    add(means, "T113", "Total Zambia", "2015", category, value, "Kwacha", stat13)

stat14 = "Table 11.4 Household Expenditure by Quintile (Kwacha), Zambia, 2015"
for prefix in ("Lowest ", "Second ", "Third ", "Fourth ", "Highest ", "Total "):
    monthly, capita, _households, share, _size = values(row("Table11.4", prefix))[:5]
    geo = prefix.strip()
    add(means, "T114", geo, "2015", "Average Monthly expenditure", monthly, "Kwacha", stat14)
    add(means, "T114", geo, "2015", "Average Monthly per capita Expenditure", capita, "Kwacha", stat14)
    add(shares, "T114", geo, "2015", "Percentage share of expenditure", share, "%", stat14)

stat15 = "Table 11.5 Percentage Share of Household Expenditure on Food and Non-Food by Residence, Stratum and Province, Zambia, 2015"
for geo in T115_GEOS:
    line = row("Table11.5", geo + " ")
    nums = values(line)
    for year, group in (("2015", nums[:3]), ("2010", nums[3:6])):
        if len(group) < 3:
            continue
        for category, value in zip(("Food", "Non-food", "Total"), group):
            add(shares, "T115", geo, year, category, value, "%", stat15)

stat16 = "Table 11.6 Percentage Share of Total Expenditure on own Produced Food by Residence, Stratum and Province, Zambia, 2015"
for geo in T116_GEOS:
    nums = values(row("Table11.6", geo + " "))
    shares_only = nums[0::2]
    years = ("2015", "2010")
    for year, value in zip(years, shares_only):
        add(shares, "T116", geo, year, "Own Produce Share", value, "%", stat16)

stat17 = "Table 11.7 Percentage Expenditure Share of Non-Food by Non-Food Type and Residence, Zambia, 2015"
categories17 = (
    "Total", "Food", "Non-food", "Alcohol", "Clothing", "Housing", "Furnishing", "Health",
    "Transport", "Communication", "Recreation", "Education", "Restaurants *", "MISCELLANEOUS",
)
for category in categories17:
    zambia, rural, urban = values(row("Table11.7", category + " "))[:3]
    for geo, value in (("Zambia", zambia), ("Rural", rural), ("Urban", urban)):
        add(shares, "T117", geo, "2015", category, value, "%", stat17)

stat18 = "Table 11.8 Percentage Expenditure Share of Non-Food by Non-Food Type, Stratum, Zambia, 2015"
for category in (
    "Food", "Non-food", "Alcohol", "Clothing", "Housing", "Furnishing", "Health", "Transport",
    "Communication", "Recreation", "Education", "Restaurants", "Miscellaneous", "Total",
):
    for geo, value in zip(T118_GEOS, values(row("Table11.8", category + " "))[:8]):
        add(shares, "T118", geo, "2015", category, value, "%", stat18)

stat19 = "Table 11.9 Percentage Share of Expenditure on Non-Food by Non-Food Type, Province, Zambia, 2015"
for category in (
    "Food", "Non-food", "Alcohol", "Clothing", "Housing", "Furnishing", "Health", "Transport",
    "Communication", "Recreation", "Education", "Restaurants", "MISCELLANEOUS", "Total",
):
    for geo, value in zip(T119_GEOS, values(row("Table11.9", category + " "))[:10]):
        add(shares, "T119", geo, "2015", category, value, "%", stat19)

by_mean = {(row["table"], row["geo"], row["category"]): row["value"] for row in means}
by_share = {(row["table"], row["geo"], row["year"], row["category"]): row["value"] for row in shares}
assert by_mean[("T111", "ALL", "Total")] == 1588
assert by_mean[("T111", "Urban", "Total")] == 2680
assert by_mean[("T111", "Rural", "Food")] == 430
assert by_mean[("T112", "High Cost", "Average per capita expenditure")] == 2102
assert by_mean[("T112", "Small Scale", "Total")] == 698
assert by_mean[("T113", "Total Zambia", "Total")] == 1558
assert by_mean[("T113", "Lusaka", "Non-Food")] == 2026
assert by_mean[("T113", "Western", "Food")] == 368
assert by_mean[("T114", "Highest", "Average Monthly expenditure")] == 4856
assert by_share[("T114", "Lowest", "2015", "Percentage share of expenditure")] == 2.9
assert by_share[("T115", "Urban", "2015", "Food")] == 34.74
assert by_share[("T115", "Total Zambia", "2010", "Food")] == 48.5
assert ("T115", "Muchinga", "2010", "Food") not in by_share
assert by_share[("T115", "Northern", "2015", "Food")] == 56.9
assert by_share[("T116", "Total Zambia", "2015", "Own Produce Share")] == 10.8
assert by_share[("T116", "Large scale", "2015", "Own Produce Share")] == 17
assert ("T116", "Muchinga", "2010", "Own Produce Share") not in by_share
assert by_share[("T117", "Zambia", "2015", "Housing")] == 26.9
assert by_share[("T117", "Rural", "2015", "Non-food")] == 44
assert by_share[("T117", "Rural", "2015", "Restaurants *")] == 0.1
assert by_share[("T118", "Small Scale", "2015", "Food")] == 58.7
assert by_share[("T119", "Luapula", "2015", "Restaurants")] == 0.0
assert by_share[("T119", "Lusaka", "2015", "Non-food")] == 70.6
values_written = [row["value"] for row in means + shares]
assert 3014 not in values_written and 3014965 not in values_written and 996.9 not in values_written
for name, rows in (("zm_lcms.jsonl", means), ("zm_lcms_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
