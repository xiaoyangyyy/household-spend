# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.statsbots.org.bw/sites/default/files/Household%20Income%20And%20Expenditure%20Survey%202002.pdf"
PAGE = "https://www.statsbots.org.bw/census-and-survey"
reader = PdfReader(ROOT / "_probe" / "bw_hies2002.pdf")
GEOS = ("Cities/Towns", "Urban Villages", "Rural Areas", "National")
INCOME_GEOS = (
    "Low Income, 0-1500",
    "Medium Income (L), 1500-4000",
    "Medium Income (H), 4000-8000",
    "High Income, 8000+",
    "Cities/Towns",
    "Urban Villages",
    "Rural Areas",
    "All",
)
NUM = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+")


def page_text(index):
    text = reader.pages[index].extract_text() or ""
    return text.replace("\u202f", " ").replace("\u00a0", " ")


def values_of(line):
    return [float(token.replace(",", "")) if "." in token or "," in token else int(token) for token in NUM.findall(line)]


def rows_of(text, stop_prefixes):
    rows = []
    pending = ""
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line:
            continue
        if any(line.startswith(prefix) for prefix in stop_prefixes):
            break
        if "Percentage" in line or line.startswith("Table ") or line.startswith("HIES "):
            pending = ""
            continue
        found = values_of(line)
        if not found:
            pending = f"{pending} {line}".strip()
            continue
        label = NUM.split(line, 1)[0]
        label = re.sub(r"\s+", " ", f"{pending} {label}")
        label = re.sub(r"(\s*\.\.)+\s*$", "", label).strip(" -")
        pending = ""
        if not label or len(label) > 80:
            continue
        rows.append((label, found))
    return rows


means = []
shares = []


def add(bucket, table, geo, year, category, value, unit, statistic):
    bucket.append({
        "id": f"BW-HIES-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "cso-hies",
        "table": table,
        "source_url": PDF,
        "page": PAGE,
        "authority": "Central Statistics Office",
        "text_language": "en",
    })


t11_text = page_text(33).split("Consumption expenditure on goods and services", 1)[1].split("Other current", 1)[0]
t11 = rows_of(t11_text, ())
assert [(label, len(vals)) for label, vals in t11] == [
    ("Food", 8),
    ("Drink and Tobacco", 8),
    ("Clothing and Footwear", 8),
    ("Housing Costs", 8),
    ("H/hold Goods and Services", 8),
    ("Medical/Health care", 8),
    ("Transport**", 8),
    ("Communications", 4),
    ("Recreation and Culture", 4),
    ("Education", 4),
    ("Restaurants and Hotels", 4),
    ("Miscellaneous", 8),
    ("Final Consumption Exp.", 8),
], [(label, len(vals)) for label, vals in t11]
for label, vals in t11:
    years = ("2002/03",) if len(vals) == 4 else ("1993/94", "2002/03")
    for year, group in zip(years, (vals[:4],) if len(vals) == 4 else (vals[:4], vals[4:])):
        for geo, value in zip(GEOS, group):
            add(means, "T11", geo, year, label, value, "Pula", "Table 11.T Average Monthly Household Expenditure")

t12_text = page_text(34).split("Consumption Group Percentage of Total Consumption", 1)[1]
t12 = rows_of(t12_text, ("Total",))
assert t12[0] == ("Food", [16.3, 25.1, 29.3, 21.5, 19.8, 25.1, 31.3, 23.7])
assert t12[2][1][3] == 7
assert t12[4][1][0] == 12 and t12[4][1][7] == 8
assert any(label == "Restaurants and Hotels" and vals == [0.1, 0.2, 0.5, 0.2] for label, vals in t12)
for label, vals in t12:
    years = ("2002/03",) if len(vals) == 4 else ("1993/94", "2002/03")
    for year, group in zip(years, (vals[:4],) if len(vals) == 4 else (vals[:4], vals[4:])):
        for geo, value in zip(GEOS, group):
            add(shares, "T12", geo, year, label, value, "%", "Table 12.T Consumption Expenditure Patterns by Regions")

t58_text = page_text(67).split("Major Consumer Groups P % P % P % P %", 1)[1]
t58 = rows_of(t58_text, ("HIES",))
assert t58[0][0] == "Food and Non-Alcoholic Beverages"
assert t58[0][1] == [639.64, 19.76, 523.18, 25.09, 271.42, 31.27, 451.20, 23.74]
assert t58[-1][0] == "Total"
assert t58[-1][1][4:6] == [868.08, 100.0]
assert t58[-1][1][6] == 1900.57
for label, vals in t58:
    amounts = vals[0::2]
    percents = vals[1::2]
    assert len(amounts) == 4 and len(percents) == 4
    for geo, amount, percent in zip(GEOS, amounts, percents):
        add(means, "T58", geo, "2002/03", label, amount, "Pula", "Table 58 Average Monthly Consumption Expenditure by Major Consumer Groups")
        add(shares, "T58", geo, "2002/03", label, percent, "%", "Table 58 Average Monthly Consumption Expenditure by Major Consumer Groups")
hies_line = next(line for line in page_text(67).splitlines() if line.strip().startswith("HIES 93/94"))
hies_vals = values_of(hies_line)
hies_vals = hies_vals[-4:]
assert hies_vals == [1258.18, 672.44, 391.59, 716.12]
for geo, value in zip(GEOS, hies_vals):
    add(means, "T58", geo, "1993/94", "Total", value, "Pula", "Table 58 Average Monthly Consumption Expenditure by Major Consumer Groups")

detail_stat_amount = "Table 92 Average monthly expenditure by sub group, income group and stratum"
detail_stat_share = "Table 93 Average monthly expenditure as a percentage of total consumption expenditure"


def detail_rows(indexes):
    text = "\n".join(page_text(index) for index in indexes)
    text = text.split("Cereals", 1)[1]
    return rows_of("Cereals" + text, ())


t92 = [row for row in detail_rows((102, 103)) if len(row[1]) in (8, 9)]
t93 = [row for row in detail_rows((104, 105)) if len(row[1]) in (8, 9)]
assert t92[0] == ("Cereals", [114.42, 144.68, 177.13, 201.93, 147.48, 157.08, 103.54, 132.23, 48.13])
assert t92[-1][0] == "Total cons. Expenditure"
assert t92[-1][1] == [1054.37, 2261.77, 4606.33, 8889.57, 3234.55, 2084.78, 868.08, 1900.04, 716.12]
assert ("Newspapers, Books and Stationary", [1.43, 5.57, 10.69, 38.65, 10.06, 3.04, 0.59, 3.98]) in [(a, b) for a, b in t92]
assert t93[0][0] == "Cereals"
assert t93[0][1][7:] == [6.96, 6.72]
assert t93[-1] == ("Total cons. Expenditure", [100.00] * 9)
assert any(label == "Hobbies" and vals[0] == 0.00 and len(vals) == 8 for label, vals in t93)
for label, vals in t92:
    geos = INCOME_GEOS if len(vals) == 9 else INCOME_GEOS[:8]
    for geo, value in zip(geos, vals[:8]):
        add(means, "T92", geo, "2002/03", label, value, "Pula", detail_stat_amount)
    if len(vals) == 9:
        add(means, "T92", "All", "1993/94", label, vals[8], "Pula", detail_stat_amount)
for label, vals in t93:
    geos = INCOME_GEOS if len(vals) == 9 else INCOME_GEOS[:8]
    for geo, value in zip(geos, vals[:8]):
        add(shares, "T93", geo, "2002/03", label, value, "%", detail_stat_share)
    if len(vals) == 9:
        add(shares, "T93", "All", "1993/94", label, vals[8], "%", detail_stat_share)

values = [row["value"] for row in means + shares]
assert 179.1 not in values and 29.98 not in values and 38.43 not in values
assert 1901 not in values and 3237 not in values
for name, rows in (("bw_hies.jsonl", means), ("bw_hies_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), "t92", len(t92), "t93", len(t93), flush=True)
