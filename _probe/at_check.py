# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8")]
for row in rows:
    if row["category_code"] == "01" and "Haushaltsausgaben" in row["statistic"] and row["unit"] == "%":
        print(row["id"], row["value"], row["statistic"])
    if row["category"] == "Getreide" and row["unit"] == "%":
        print(row["id"], row["value"], row["statistic"])
print("paren sample")
shown = 0
for row in rows:
    if row.get("note") == "()" and row["category"] == "Andere Gesundheitsdienstleistungen":
        print(row["id"], row["value"], row["unit"], row["statistic"])
        shown += 1
        if shown >= 4:
            break
n = sum(sum(1 for _ in path.open(encoding="utf-8")) for path in Path(r"D:\555\household-spend").glob("*.jsonl"))
print("TOTAL", n)
