# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "Tabelle_3_1" in line]
print("n", len(rows))
print("bad", [row["category"] for row in rows if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"]])
print("years", sorted({row["year"] for row in rows}))
print("2014 total", next(row["value"] for row in rows if "Tabelle_3_1a" in row["id"] and row["year"] == "2014/15" and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro"))
print("2014 share", next(row["value"] for row in rows if "Tabelle_3_1a" in row["id"] and row["year"] == "2014/15" and row["category"] == "Ernährung, alkoholfreie Getränke" and row["unit"] == "%"))
print("size values", [(row["category"], row["statistic"], row["unit"], row["year"]) for row in rows if row["value"] in {2.2, 2.23}])
