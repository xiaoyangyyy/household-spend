# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
PDF = "https://stats.gov.lc/wp-content/uploads/2019/01/Saint-Lucia-National-Report-of-Living-Conditions-2016-Final_December-2018.pdf"
PAGE = "https://www.stats.gov.lc/publications/"
STAT = "Table 4.8: Mean and Median Per Capita Consumption Expenditure in EC$, Growth, and the Gini Coefficient"
ROWS = (
    ("2006", "Urban", "Mean", 11931.9),
    ("2006", "Urban", "Median", 7917.0),
    ("2006", "Rural", "Mean", 7845.1),
    ("2006", "Rural", "Median", 6055.0),
    ("2006", "Total", "Mean", 10619.2),
    ("2006", "Total", "Median", 7352.0),
    ("2016", "Urban", "Mean", 14663.8),
    ("2016", "Urban", "Median", 10307.8),
    ("2016", "Rural", "Mean", 12592.3),
    ("2016", "Rural", "Median", 8727.6),
    ("2016", "Total", "Mean", 14063.9),
    ("2016", "Total", "Median", 9823.1),
)
means = []
for year, geo, category, value in ROWS:
    means.append({
        "id": f"LC-SLC-T48-{len(means) + 1}",
        "geo": geo,
        "year": year,
        "category": category,
        "value": value,
        "unit": "EC$",
        "statistic": STAT,
        "source": "slc-hbs",
        "table": "T48",
        "source_url": PDF,
        "page": PAGE,
        "authority": "Government of Saint Lucia",
        "text_language": "en",
    })

by = {(row["year"], row["geo"], row["category"]): row["value"] for row in means}
assert by[("2016", "Total", "Mean")] == 14063.9
assert by[("2016", "Urban", "Median")] == 10307.8
assert by[("2006", "Rural", "Mean")] == 7845.1
assert by[("2006", "Total", "Median")] == 7352.0
values = {row["value"] for row in means}
for skipped in (43.1, 43.2, 43.6, 38.0, 42.8, 43.7, 22.9, 30.2, 60.5, 44.1, 32.4, 33.6, 2123, 1250, 1000):
    assert skipped not in values
assert len(means) == 12

path = ROOT / "lc_slc.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in means:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("means", len(means), flush=True)
