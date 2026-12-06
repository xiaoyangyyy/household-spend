# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://nsb.gov.bt/blss/"
PDF = "https://nsb.gov.bt/wp-content/uploads/2026/08/BLSS-2022-for-WEB.pdf"
TEXT = (ROOT / "_probe" / "bt_ch5.txt").read_text(encoding="utf-8") + "\n" + (ROOT / "_probe" / "bt_more.txt").read_text(encoding="utf-8") + "\nEND\n"
means = []
shares = []


def clean(token):
    number = Decimal(token.replace(",", ""))
    if number == number.to_integral():
        return int(number)
    return float(number)


def numbers(line):
    return [clean(token) for token in re.findall(r"\d[\d,]*(?:\.\d+)?", line)]


def label_of(line):
    match = re.search(r"\d", line)
    return line[:match.start()].strip()


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"BT-BLSS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2022",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nsb-blss",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "National Statistics Bureau",
        "text_language": "en",
    })


def block(start, end):
    left = TEXT.index(start)
    right = TEXT.index(end, left + len(start))
    return TEXT[left:right]


def amount_and_share(lines, geos, table, statistic, unit="Nu"):
    kept = 0
    for line in lines.splitlines():
        if "Estimated" in line:
            continue
        found = numbers(line)
        if len(found) != len(geos) * 2:
            continue
        category = label_of(line)
        if not category:
            raise SystemExit(line)
        for index, geo in enumerate(geos):
            add(means, table, geo, category, found[index], unit, statistic)
            add(shares, table + "S", geo, category, found[index + len(geos)], "%", statistic)
        kept += 1
    if kept < 2:
        raise SystemExit((table, kept))


amount_and_share(
    block("Table A5.2", "Table A5.3"),
    ("Urban", "Rural", "Bhutan"),
    "A52",
    "Table A5.2 Mean Monthly Household Food Consumption Expenditure and Share of Major Food Items by Area",
)
amount_and_share(
    block("Table A5.3", "Table A5.4"),
    ("Urban", "Rural", "Bhutan"),
    "A53",
    "Table A5.3 Per Capita Household Food Consumption Expenditure and Share of Major Food Items by Area",
)
amount_and_share(
    block("Table A5.6", "Estimated value"),
    ("Urban", "Rural", "Total"),
    "A56",
    "Table A5.6 Mean Monthly Household Nonfood Consumption Expenditure and Share of Major Food Items by Area",
)
amount_and_share(
    block("Table A5.7", "Table A5.8"),
    ("Urban", "Rural", "Total"),
    "A57",
    "Table A5.7 Mean Monthly Per Capita Household Nonfood Consumption Expenditure and Share of Major Food Items by Area",
)

items = {
    "Rice",
    "Other cereals and pulses",
    "Dairy Products",
    "Fish",
    "Meat",
    "Fruits",
    "Vegetables",
    "Tea and coffee",
    "Cooking oil",
    "Spices and seasonings",
    "Alcoholic beverages",
    "Nonalcoholic beverages",
}
current = None
for line in block("Table A5.4", "Table A5.5").splitlines():
    if line.strip() in items:
        current = line.strip()
        continue
    found = numbers(line)
    if len(found) == 8 and line.strip().startswith(("Urban", "Rural", "Total")):
        geo = label_of(line)
        for index, source in enumerate(("Purchased (imported)", "Purchased (domestic)", "Received as a gift", "Total")):
            add(means, "A54", f"{geo}, {source}", current, found[index], "Nu", "Table A5.4 Mean Monthly Food Consumption Expenditure and Share of Food by Source and by Area")
            add(shares, "A54S", f"{geo}, {source}", current, found[index + 4], "%", "Table A5.4 Mean Monthly Food Consumption Expenditure and Share of Food by Source and by Area")

for line in block("Table A5.8", "Table A5.9").splitlines():
    found = numbers(line)
    if len(found) != 3:
        continue
    category = label_of(line)
    for geo, value in zip(("Purchased", "Home produced", "Received as Gift"), found):
        add(shares, "A58", geo, category, value, "%", "Table A5.8 Nonfood Household Consumption Expenditure and Share of Major Food Items by Source (Bhutan)")

for line in block("Table A5.9", "Table A5.10").splitlines():
    found = numbers(line)
    if len(found) != 4:
        continue
    category = label_of(line)
    for geo, value in zip(("Purchased", "Home Produced", "Received as Gift", "Total"), found):
        add(shares, "A59", geo, category, value, "%", "Table A5.9 Distribution of Nonfood Household Consumption Expenditure by Source (Bhutan)")

for line in block("Table A5.10", "\n\n===== PAGE 64 =====").splitlines():
    found = numbers(line)
    if len(found) != 3:
        continue
    geo = label_of(line)
    for category, value in zip(("Food", "Nonfood", "Total"), found):
        add(means, "A510", geo, category, value, "Nu", "Table A5.10 Share of Food and Nonfood Consumption Expenditure by Dzongkhag")

area = None
for line in block("Table 5.8", "Table 5.9").splitlines():
    found = numbers(line)
    if len(found) != 8:
        continue
    name = label_of(line)
    if name in {"Urban", "Rural", "Bhutan"}:
        area = name
        geo = name
    else:
        geo = f"{area}, {name}"
    for category, value in zip((
        "Mean Per Capita Expenditure",
        "Food",
        "Health",
        "Education",
        "Miscellaneous",
        "Transport and communications",
        "Rent",
        "Other Nonfood",
    ), found):
        add(means, "T58", geo, category, value, "Nu", "Table 5.8 Mean Monthly Per Capita Household Food and Nonfood Expenditure by Per Capita Household Consumption Quintile and by Area (Nu)")

for line in block("Table 5.9", "Figure 5.11").splitlines():
    found = numbers(line)
    if len(found) != 12:
        continue
    geo = label_of(line)
    pairs = (
        ("Mean Monthly Household Consumption Expenditure", "Urban"),
        ("Mean Monthly Household Consumption Expenditure", "Rural"),
        ("Mean Monthly Household Consumption Expenditure", "Bhutan"),
        ("Mean Monthly Per Capita Household Consumption Expenditure", "Urban"),
        ("Mean Monthly Per Capita Household Consumption Expenditure", "Rural"),
        ("Mean Monthly Per Capita Household Consumption Expenditure", "Bhutan"),
    )
    for (category, place), value in zip(pairs, found[:6]):
        add(means, "T59", f"{place}, {geo}", category, value, "Nu", "Table 5.9 Mean Monthly Household Consumption Expenditure, Mean Monthly Per Capita Household Consumption Expenditure, Mean Household Size, and Number of Households by Per Capita Consumption Quintile and by Area")

for table, start, end, statistic in (
    ("A51", "Table A5.1", "===== PAGE 133", "Table A5.1 Mean Monthly Household and Per Capita Food Consumption Expenditure by Area and by Sex of Household Head (Nu)"),
    ("A55", "Table A5.5", "Table A5.6", "Table A5.5 Mean Monthly Household and Per Capita Nonfood Consumption Expenditure by Area and by Sex of Household Head (Nu)"),
):
    area = None
    household = "Mean Household Food Consumption Expenditure" if table == "A51" else "Monthly Household Nonfood Consumption Expenditure"
    person = "Monthly Per Capita Household Food Consumption Expenditure" if table == "A51" else "Monthly Per Capita Household Nonfood Consumption Expenditure"
    for line in block(start, end).splitlines():
        stripped = line.strip()
        if stripped in {"Urban", "Rural", "Total"}:
            area = stripped
            continue
        found = numbers(line)
        if len(found) != 4 or area is None:
            continue
        sex = label_of(line)
        for category, value in zip((f"{household}, Mean", f"{household}, Median", f"{person}, Mean", f"{person}, Median"), found):
            add(means, table, f"{area}, {sex}", category, value, "Nu", statistic)

for line in block("Table A6.4", "Table A6.5").splitlines():
    found = numbers(line)
    if len(found) != 6:
        continue
    geo = label_of(line)
    for place, value in zip(("Urban", "Rural", "Both Areas"), (found[0], found[2], found[4])):
        add(means, "A64", f"{place}, {geo}", "Mean Monthly Rent", value, "Nu.", "Table A6.4 Mean Monthly House Rent Paid by Households by Area and Per Capita Consumption Quintile (Nu.)")

for line in block("Table A6.5", "END").splitlines():
    found = numbers(line)
    if len(found) != 3:
        continue
    geo = label_of(line)
    for place, value in zip(("Urban", "Rural", "Both Areas"), found):
        add(means, "A65", f"{place}, {geo}", "Mean House Rent Paid", value, "Nu", "Table A6.5 Mean House Rent Paid by Households by Dzongkhag and by Area (Nu)")

checks = {
    ("A52", "means", "Bhutan", "All items"): 22933,
    ("A52S", "shares", "Bhutan", "Rice"): 7.9,
    ("A53S", "shares", "Bhutan", "All items"): 100,
    ("A54", "means", "Total, Received as a gift", "Rice"): 97.0,
    ("A54S", "shares", "Total, Received as a gift", "Rice"): 3.7,
    ("A56", "means", "Total", "Transport and communications"): 7245.6,
    ("A56S", "shares", "Total", "Transport and communications"): 24.2,
    ("A58", "shares", "Home produced", "Transport and communications"): 0,
    ("A59", "shares", "Home Produced", "Educational expenses"): 0,
    ("A510", "means", "Thimphu", "Total"): 73111,
    ("A510", "means", "Pema Gatshel", "Total"): 34585,
    ("A510", "means", "Bhutan", "Total"): 52813,
    ("T58", "means", "Bhutan", "Mean Per Capita Expenditure"): 15745,
    ("T58", "means", "Bhutan, Fifth", "Mean Per Capita Expenditure"): 33992,
    ("T59", "means", "Bhutan, Fifth", "Mean Monthly Household Consumption Expenditure"): 85430,
    ("T59", "means", "Bhutan, First", "Mean Monthly Per Capita Household Consumption Expenditure"): 5289,
    ("A51", "means", "Total, Total", "Mean Household Food Consumption Expenditure, Mean"): 22933,
    ("A64", "means", "Urban, Total", "Mean Monthly Rent"): 6996,
    ("A65", "means", "Urban, Thimphu", "Mean House Rent Paid"): 9176,
    ("A65", "means", "Both Areas, Bhutan", "Mean House Rent Paid"): 6073,
}
for (table, kind, geo, category), expected in checks.items():
    rows = means if kind == "means" else shares
    found = [row["value"] for row in rows if row["table"] == table and row["geo"] == geo and row["category"] == category]
    if found != [expected]:
        raise SystemExit((table, geo, category, found))
if any(row["value"] in (164331, 66242, 98089, 5.1) for row in means + shares):
    raise SystemExit("wrote a household count or household size")
if len({row["id"] for row in means}) != len(means) or len({row["id"] for row in shares}) != len(shares):
    raise SystemExit("duplicate id")
for name, rows in (("bt_blss.jsonl", means), ("bt_blss_share.jsonl", shares)):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
