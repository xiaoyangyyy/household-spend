# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8")]
wien = next(row for row in rows if row["geo"] == "Wien" and row["category_code"] == "00" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
bg = next(row for row in rows if row["geo"] == "Burgenland" and row["category_code"] == "00" and row["unit"] == "Euro" and row["statistic"].startswith("Alle Haushalte, Haushalts"))
print("wien", wien["value"], "bg", bg["value"])
print("count leak", any(row["value"] == 6689 for row in rows))
n = sum(sum(1 for _ in path.open(encoding="utf-8")) for path in Path(r"D:\555\household-spend").glob("*.jsonl"))
print("TOTAL", n, "at", len(rows))
