# -*- coding: utf-8 -*-
import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(r"D:\555\household-spend")
PAGE = "https://statistics.gov.rw/data-sources/surveys/EICV/integrated-household-living-conditions-survey-7-eicv-7/eicv7-poverty-profile-report-202324"
FILE = "https://statistics.gov.rw/sites/default/files/documents/2025-05/EICV7_Tables_Rwanda_Poverty_Profile.xlsx"
UNIT = "RWF pa in Jan 2024 prices"
book = load_workbook(ROOT / "_probe" / "rw_eicv7_poverty.xlsx", data_only=True)
sheet = book["Table 5.3."]
rows = []
for raw in sheet.iter_rows(values_only=True):
    if not raw or not isinstance(raw[0], str):
        continue
    geo = raw[0].strip()
    if geo in {"Area of residence", "Province", "Quintile"}:
        continue
    if not isinstance(raw[1], (int, float)) or isinstance(raw[1], bool):
        continue
    pairs = (
        ("Median", "2024", raw[1]),
        ("Median", "2017", raw[2]),
        ("Mean", "2024", raw[4]),
        ("Mean", "2017", raw[5]),
    )
    for kind, year, value in pairs:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        rows.append({
            "id": "",
            "geo": geo,
            "year": year,
            "category": "Consumption per adult equivalent",
            "value": int(value) if isinstance(value, int) else value,
            "unit": UNIT,
            "statistic": f"Table 5.3 {kind} real consumption per adult equivalent",
            "source": "nisr-eicv",
            "table": "T5.3",
            "source_url": FILE,
            "page": PAGE,
            "authority": "National Institute of Statistics of Rwanda",
            "text_language": "en",
        })

by_key = {(row["statistic"], row["geo"], row["year"]): row["value"] for row in rows}
assert by_key[("Table 5.3 Median real consumption per adult equivalent", "Rwanda", "2024")] == 750
assert by_key[("Table 5.3 Mean real consumption per adult equivalent", "Rwanda", "2024")] == 1011
assert by_key[("Table 5.3 Median real consumption per adult equivalent", "Urban", "2024")] == 1084
assert by_key[("Table 5.3 Median real consumption per adult equivalent", "Rural", "2024")] == 686
assert by_key[("Table 5.3 Median real consumption per adult equivalent", "Kigali City", "2024")] == 1289
assert by_key[("Table 5.3 Median real consumption per adult equivalent", "Q1: lowest", "2024")] == 414
assert by_key[("Table 5.3 Mean real consumption per adult equivalent", "Q5: highest", "2017")] == 1845
assert len(rows) == 52
assert all(row["value"] >= 334 for row in rows)
assert all(row["value"] not in {5, 6, 15, 16, 22, 23, 25} for row in rows)

for number, row in enumerate(rows, start=1):
    row["id"] = f"RW-EICV7-T5.3-{number}"

path = ROOT / "rw_eicv7.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("rows", len(rows), flush=True)
