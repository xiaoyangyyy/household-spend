# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://stats.gov.fm/topics/social/poverty-and-hardship/"
FILE = "https://stats.gov.fm/download/58/hies/812/2013_fsm_poverty_profile.pdf"
STATES = ("Yap", "Chuuk", "Pohnpei", "Kosrae", "FSM")
CATEGORIES = (
    "Food",
    "Alcohol & Tobacco",
    "Rent",
    "Household Operation",
    "Clothing",
    "Utilities",
    "Communication",
    "Transport",
    "Education",
    "Health",
    "Miscellaneous",
    "Financial",
    "Cash Contribution",
    "Total",
)
NUM = re.compile(r"\d+\.\d+")
reader = PdfReader(str(ROOT / "_probe" / "fm_poverty2013.pdf"))
rows = []
for page in reader.pages:
    text = page.extract_text() or ""
    if "Table A4" not in text:
        continue
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        for category in CATEGORIES:
            if not line.startswith(category + " "):
                continue
            found = NUM.findall(line)
            if len(found) != 10:
                continue
            for population, offset, table in (
                ("Total population", 0, "TA4"),
                ("Poor population", 5, "TA4P"),
            ):
                for state, token in zip(STATES, found[offset:offset + 5]):
                    rows.append({
                        "id": "",
                        "geo": f"{state}, {population}",
                        "year": "2013-14",
                        "category": category,
                        "value": float(token),
                        "unit": "$US",
                        "statistic": "Table A4 Mean real annual expenditure per adult-equivalent by category and state",
                        "source": "fsm-hies",
                        "table": table,
                        "source_url": FILE,
                        "page": PAGE,
                        "authority": "Statistics Division",
                        "text_language": "en",
                    })

by = {(row["table"], row["category"], row["geo"]): row["value"] for row in rows}
assert by[("TA4", "Food", "Yap, Total population")] == 1544.7
assert by[("TA4", "Food", "FSM, Total population")] == 1277.2
assert by[("TA4", "Total", "FSM, Total population")] == 2927.6
assert by[("TA4", "Total", "Yap, Total population")] == 3110.5
assert by[("TA4P", "Food", "FSM, Poor population")] == 653.1
assert by[("TA4P", "Health", "Chuuk, Poor population")] == 0.3
assert by[("TA4P", "Total", "Kosrae, Poor population")] == 1490.4
assert len(rows) == 140
values = {row["value"] for row in rows}
assert 23.6 not in values
assert 0.3485 not in values
assert 12.92 not in values
assert 2100 not in values

for number, row in enumerate(rows, start=1):
    row["id"] = f"FM-HIES-A4-{number}"

path = ROOT / "fm_hies.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
