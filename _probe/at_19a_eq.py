# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "Tabelle_4_1b" in line and line.find('"indent": 0') > 0]
for row in rows:
    if row["indent"] == 0 and row["geo"] == "Österreich" and row["unit"] == "Euro":
        print(row["category"], row["statistic"], row["value"])
        if row["category"].startswith("Ernährung"):
            break
print("--- size/count ---")
allrows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19A-" in line]
print("size", sum(1 for row in allrows if "Haushaltsgröße" in row["category"] or row["category"].startswith("Anzahl")))
print("eq state", next(row["value"] for row in allrows if "Tabelle_4_3b" in row["id"] and row["geo"] == "Österreich" and row["category"].startswith("Haushaltsausgaben insgesamt") and row["unit"] == "Euro"))
print("wien muni", next(row["value"] for row in allrows if "Tabelle_4_1a" in row["id"] and row["geo"] == "Wien" and row["category"].startswith("Ernährung") and row["unit"] == "Euro"))
