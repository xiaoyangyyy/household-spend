# -*- coding: utf-8 -*-
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://nis.gov.kh/en/cambodia-socio-economic-survey/"
PDF = "https://nis.gov.kh/nis/CSES/Final%20Report%20of%20Cambodia%20Socio-Economic%20Survey%202023_EN.pdf"
TEXT = (ROOT / "_probe" / "kh_cons.txt").read_text(encoding="utf-8")
NOTE = "1,2,3,4: The definition coverage was changed in CSES 2019/20, see the section on consumption concepts"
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


def block(start, end):
    left = TEXT.index(start)
    right = TEXT.index(end, left + len(start))
    return TEXT[left:right]


def add(bucket, table, geo, year, category, value, unit, statistic, note=None):
    row = {
        "id": f"KH-CSES-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "nis-cses",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "National Institute of Statistics, Ministry of Planning",
        "text_language": "en",
    }
    if note:
        row["note"] = note
    bucket.append(row)


def category_name(raw):
    name = raw.strip()
    if re.fullmatch(r"(Health|Transportation|Education|Miscellaneous goods)[1-4]", name):
        return name[:-1], NOTE
    return name, None


stat1 = "Table 1. Average monthly household and per capita consumption, 2021 and 2023. In thousand riels."
for line in block("Table 1.  Average monthly household", "Figure 1").splitlines():
    found = numbers(line)
    if len(found) != 4:
        continue
    geo = label_of(line)
    for kind, year, value in (
        ("Per household", "2021", found[0]),
        ("Per household", "2023", found[1]),
        ("Per capita", "2021", found[2]),
        ("Per capita", "2023", found[3]),
    ):
        add(means, "T1", geo, year, kind, value, "thousand riels", stat1)

stat2 = "Table 2. Consumption composition, average monthly value per capita, 2021 and 2023. In thousand riels and percent."
geo = None
for raw in block("Table 2. Consumption composition", "Notes:").splitlines():
    line = re.sub(r"(Health|Transportation|Education|Miscellaneous goods)[1-4](?=\s)", r"\1", raw)
    stripped = line.strip()
    if stripped in {"Cambodia", "Phnom Penh", "Other urban", "Other rural"}:
        geo = stripped
        continue
    found = numbers(line)
    if len(found) != 4 or geo is None:
        continue
    category = label_of(line)
    note = NOTE if line != raw else None
    for year, value in (("2021", found[0]), ("2023", found[1])):
        add(means, "T2", geo, year, category, value, "thousand riels", stat2, note)
    for year, value in (("2021", found[2]), ("2023", found[3])):
        add(shares, "T2S", geo, year, category, value, "%", stat2, note)

stat3 = "Table 3. Quintile groups by consumption per capita, average values per month, 2021 and 2023. In thousand riels and percent."
geo = None
for line in block("Table 3. Quintile groups", "10.6 Monthly").splitlines():
    stripped = line.strip()
    if stripped in {"Cambodia", "Phnom Penh", "Other urban", "Other rural"}:
        geo = stripped
        continue
    found = numbers(line)
    if len(found) != 4 or geo is None:
        continue
    category = label_of(line)
    for year, value in (("2021", found[0]), ("2023", found[1])):
        add(means, "T3", geo, year, category, value, "thousand riels", stat3)
    for year, value in (("2021", found[2]), ("2023", found[3])):
        add(shares, "T3S", geo, year, category, value, "%", stat3)

stat4 = "Table 4. Total monthly consumption and food consumption, 2019/20 and 2021. In billion riels and percent."
part = "Total monthly household consumption"
domains = {"Cambodia", "Phnom Penh", "Other urban", "Other rural"}
for line in block("Table 4. Total monthly consumption", "10.7 Durable").splitlines():
    if "Monthly food consumption" in line:
        part = "Monthly food consumption"
        continue
    found = numbers(line)
    if len(found) != 4:
        continue
    geo = label_of(line)
    if geo not in domains:
        continue
    share_category = "Food shared of total consumption" if part == "Monthly food consumption" else part
    for year, value in (("2021", found[0]), ("2023", found[1])):
        add(means, "T4", geo, year, part, value, "billion riels", stat4)
    for year, value in (("2021", found[2]), ("2023", found[3])):
        add(shares, "T4S", geo, year, share_category, value, "%", stat4)

years = ("2016", "2017", "2019/20", "2021", "2023")
annex = (
    ("A81", "Table 8.1", "Table 8.2", "Table 8.1 Average monthly consumption per household by geographical domain, 2016-2023. In thousand riels.", "thousand riels", "Average monthly consumption per household"),
    ("A82", "Table 8.2", "Table 8.3", "Table 8.2 Average monthly consumption per capital by geographical domain, 2016-2023. In thousand riels.", "thousand riels", "Average monthly consumption per capital"),
    ("A83", "Table 8.3", "Table 8.4", "Table 8.3 Monthly total consumption by geographical domain, 2016-2023. In billion riels.", "billion riels", "Monthly total consumption"),
    ("A84", "Table 8.4", "===== PAGE 209", "Table 8.4 Monthly food consumption by geographical domain, 2016-2023. In billion riels.", "billion riels", "Monthly food consumption"),
)
for table, start, end, statistic, unit, category in annex:
    for line in block(start, end).splitlines():
        found = numbers(line)
        if len(found) != 5:
            continue
        geo = label_of(line)
        for year, value in zip(years, found):
            add(means, table, geo, year, category, value, unit, statistic)

checks = {
    ("T1", "means", "Cambodia", "2023", "Per household"): 2086,
    ("T1", "means", "Cambodia", "2023", "Per capita"): 489,
    ("T1", "means", "Phnom Penh", "2023", "Per household"): 3097,
    ("T2", "means", "Cambodia", "2023", "Food and non-alcoholic beverages"): 219,
    ("T2S", "shares", "Cambodia", "2023", "Food and non-alcoholic beverages"): 44.8,
    ("T2", "means", "Cambodia", "2023", "Health"): 28,
    ("T2", "means", "Cambodia", "2023", "Total"): 489,
    ("T3", "means", "Cambodia", "2023", "Highest fifth"): 987,
    ("T3S", "shares", "Cambodia", "2023", "Highest fifth"): 40.3,
    ("T4", "means", "Cambodia", "2023", "Total monthly household consumption"): 8315,
    ("T4S", "shares", "Cambodia", "2023", "Food shared of total consumption"): 46.2,
    ("A81", "means", "Cambodia", "2016", "Average monthly consumption per household"): 1840,
    ("A84", "means", "Cambodia", "2023", "Monthly food consumption"): 3840,
}
for (table, kind, geo, year, category), expected in checks.items():
    rows = means if kind == "means" else shares
    found = [row["value"] for row in rows if row["table"] == table and row["geo"] == geo and row["year"] == year and row["category"] == category]
    if found != [expected]:
        raise SystemExit((table, geo, year, category, found))
if any(row["category"].endswith(tuple("1234")) for row in means + shares):
    raise SystemExit("kept a footnote digit")
if any(row["category"] in {"Cell phone", "Jeep/Van", "Television"} or row["value"] == 95.5 for row in means + shares):
    raise SystemExit("wrote a durable")
if len({row["id"] for row in means}) != len(means) or len({row["id"] for row in shares}) != len(shares):
    raise SystemExit("duplicate id")
for name, rows in (("kh_cses.jsonl", means), ("kh_cses_share.jsonl", shares)):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
    print(name, len(rows), flush=True)
