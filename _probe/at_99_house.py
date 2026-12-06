# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-99-Tabelle_1-" in line and "Wohnen" in line and '"unit": "Euro"' in line]
for row in rows:
    if row["statistic"] == "Haushaltsausgaben":
        print(row["value"], row["category"])
print("kilo", sum(1 for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-99-" in line and "Kilo" in line))
