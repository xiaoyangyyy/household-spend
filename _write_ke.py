# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.knbs.or.ke/wp-content/uploads/2023/09/2015-2016-Kenya-Integrated-Household-Budget-Survey-Basic-Report-On-Well-Being-In-Kenya.pdf"
reader = PdfReader(ROOT / "_probe" / "ke_well.pdf")


def lines(index):
    text = reader.pages[index].extract_text() or ""
    text = text.replace("\u202f", " ").replace("\u00a0", " ")
    out = []
    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            out.append(line)
    return out


def amount(token):
    return int(token.replace(",", ""))


t31 = []
for line in lines(40):
    match = re.match(r"(.+?) (\d+\.\d+) (\d+\.\d+) (\d+\.\d+) (\d+\.\d+) (100)$", line)
    if match:
        t31.append((match.group(1), [float(match.group(i)) for i in range(2, 6)] + [100]))
t32 = []
for line in lines(41):
    match = re.match(
        r"(.+?) (\d{1,3}(?:,\d{3})*) (\d{1,3}(?:,\d{3})*) (\d{1,3}(?:,\d{3})*) (\d+\.\d+) (\d+\.\d+)$",
        line,
    )
    if match:
        t32.append((match.group(1), [amount(match.group(i)) for i in range(2, 5)] + [float(match.group(5)), float(match.group(6))]))
t48 = []
for line in lines(61):
    match = re.match(
        r"(.+?) (\d{1,3}(?:,\d{3})*) (\d{1,3}(?:,\d{3})*) (\d+\.\d+) (\d+\.\d+) (\d+\.\d+) (\d+\.\d+) (\d+\.\d+)$",
        line,
    )
    if match:
        t48.append((match.group(1), [amount(match.group(2)), amount(match.group(3))] + [float(match.group(i)) for i in range(4, 9)]))
assert len(t31) == 51, len(t31)
assert len(t32) == 51, [row[0] for row in t32]
assert len(t48) == 51, len(t48)
assert t31[0] == ("National", [68.3, 8.4, 18.0, 5.2, 100])
assert t31[1][0] == "Rural" and t31[1][1][2] == 27.7
assert dict(t31)["Mombasa"] == [88.9, 7.5, 0.4, 3.0, 100]
assert dict(t31)["West Pokot"][0] == 44.4
assert dict(t31)["homa bay"][3] == 17.0
assert dict(t31)["Nairobi City"][2] == 1.6
assert t32[0][1][:3] == [4239, 3572, 7811]
assert t32[0][1][3:] == [54.3, 45.7]
assert 4239 + 3572 == 7811
assert dict((geo, vals) for geo, vals in t32)["Core-urban"][2] == 11900
assert dict((geo, vals) for geo, vals in t32)["Peri-urban"][2] == 6540
assert dict((geo, vals) for geo, vals in t32)["Nairobi City"][:3] == [6153, 8158, 14311]
assert dict((geo, vals) for geo, vals in t32)["Wajir"][3] == 71.0
assert t48[0][1][:2] == [7811, 5830]
assert t48[0][1][2:] == [3.6, 6.6, 10.7, 19.7, 59.4]
assert round(sum(t48[0][1][2:]), 1) == 100.0
assert dict((geo, vals) for geo, vals in t48)["Peri-urban"][0] == 6541
assert dict((geo, vals) for geo, vals in t48)["Nairobi City"][1] == 11381
assert 3159 not in [value for _, vals in t48 for value in vals]

means = []
shares = []


def add(bucket, table, geo, category, value, unit, statistic):
    bucket.append({
        "id": f"KE-KIHBS-{table}-{len(bucket) + 1}",
        "geo": geo,
        "year": "2015/16",
        "category": category,
        "value": value,
        "unit": unit,
        "statistic": statistic,
        "source": "knbs-kihbs",
        "table": table,
        "source_url": PDF,
        "page": PDF,
        "authority": "Kenya National Bureau of Statistics",
        "text_language": "en",
    })


stat31 = "Table 3.1: Percentage Distribution of Household Food Consumption by Source and residence"
stat32 = "Table 3.2: Mean Monthly Food and Non-Food Expenditure per Adult Equivalent"
stat48 = "Table 4.8: The Mean and Median Per Capita Consumption Expenditure (in KShs) and Quintile Distribution by Place of residence and County"
for geo, vals in t31:
    for category, value in zip(("Purchases", "Stock", "Own production", "Gifts", "Total"), vals):
        add(shares, "T31", geo, category, value, "%", stat31)
for geo, vals in t32:
    for category, value in zip(("Food", "Non-food", "Total"), vals[:3]):
        add(means, "T32", geo, category, value, "KSh", stat32)
    for category, value in zip(("Food", "Nonfood"), vals[3:]):
        add(shares, "T32", geo, category, value, "%", stat32)
for geo, vals in t48:
    for category, value in zip(("Mean", "Median"), vals[:2]):
        add(means, "T48", geo, category, value, "KSh", stat48)
    for category, value in zip(("Q1", "Q2", "Q3", "Q4", "Q5"), vals[2:]):
        add(shares, "T48", geo, category, value, "%", stat48)
assert len(means) == 255
assert len(shares) == 612
for name, rows in (("ke_kihbs.jsonl", means), ("ke_kihbs_share.jsonl", shares)):
    with (ROOT / name).open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), "shares", len(shares), flush=True)
