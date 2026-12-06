# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PDF = "https://www.knbs.or.ke/wp-content/uploads/2023/09/2015-2016-Kenya-Integrated-Household-Budget-Survey-Basic-Report.pdf"
reader = PdfReader(ROOT / "_probe" / "ke_kihbs.pdf")
text = reader.pages[193].extract_text() or ""
text = text.replace("\u202f", " ").replace("\u00a0", " ")
categories = (
    "Transport",
    "Food and Beverages",
    "Accommodation",
    "Entertainment/Amusement",
    "Parks Entry Fees",
    "Shopping for personal use",
    "Shopping for goods to sell",
    "Medical",
    "Gifts/Presents",
    "*Package",
    "Other",
)
rows = []
for line in text.splitlines():
    line = re.sub(r"\s+", " ", line).strip()
    match = re.match(r"(.+?) ((?:\d+\.\d+ ){10}\d+\.\d+) (\d{1,3}(?:,\d{3})*)$", line)
    if not match:
        continue
    geo = match.group(1).strip(" .…")
    values = [float(token) for token in match.group(2).split()]
    rows.append((geo, values))
assert [geo for geo, _ in rows] == ["National", "Rural", "Urban", "0-17", "18-35", "36-64", "65+"]
by = dict(rows)
assert by["National"][0] == 38.4
assert by["National"][5] == 12.9
assert by["National"][8] == 11.5
assert round(sum(by["National"]), 1) == 100.0
assert by["0-17"][6] == 0.0
assert by["Urban"][5] == 15.2
assert 6097 not in [value for _, values in rows for value in values]
stat = "Table 10.7: Share of Expenditure (%) on Domestic Tourism by Category, Age Group and Residence"
shares = []
for geo, values in rows:
    for category, value in zip(categories, values):
        shares.append({
            "id": f"KE-KIHBS-T107-{len(shares) + 1}",
            "geo": geo,
            "year": "2015/16",
            "category": category,
            "value": value,
            "unit": "%",
            "statistic": stat,
            "source": "knbs-kihbs",
            "table": "T107",
            "source_url": PDF,
            "page": PDF,
            "authority": "Kenya National Bureau of Statistics",
            "text_language": "en",
        })
assert len(shares) == 77
path = ROOT / "ke_kihbs_share.jsonl"
with path.open("a", encoding="utf-8", newline="\n") as handle:
    for row in shares:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("shares", len(shares), flush=True)
