# -*- coding: utf-8 -*-
import json
from pathlib import Path

path = Path(r"D:\555\household-spend\md_hbs.jsonl")
rows = [json.loads(line) for line in path.open(encoding="utf-8")]

def slug(row):
    series = row.get("series", "")
    if "2006-2018" in series:
        return "2006"
    if "2014-2018" in series:
        return "2014"
    if "2019-2024" in series:
        return "2019"
    return "2025"

for row in rows:
    prefix, index = row["id"].rsplit("-", 1)
    row["id"] = f"{prefix}-{slug(row)}-{index}"

ids = [row["id"] for row in rows]
print("rows", len(rows), "ids", len(set(ids)))
food = next(row for row in rows if row["table"] == "NIV020200" and row["year"] == "2025" and row["geo"] == "Total pe tara" and row["category"] == "Alimente si bauturi nealcoolice" and row["unit"].startswith("Lei"))
total = next(row for row in rows if row["table"] == "NIV020200" and row["year"] == "2025" and row["geo"] == "Total pe tara" and row["category"] == "Cheltuieli de consum - total" and row["unit"].startswith("Lei"))
share = next(row for row in rows if row["table"] == "NIV020200" and row["year"] == "2025" and row["geo"] == "Total pe tara" and row["category"] == "Alimente si bauturi nealcoolice" and row["unit"].startswith("Procente"))
print(total["value"], food["value"], share["value"])
print(food["authority"])
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
n = sum(sum(1 for _ in item.open(encoding="utf-8")) for item in Path(r"D:\555\household-spend").glob("*.jsonl"))
print("total", n)
