# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19A-Tabelle_2_" in line]
print("n", len(rows))
print("bad", sum(1 for row in rows if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"]))
print("sheets", sorted({row["id"].split("-")[3] for row in rows}))
print("q5", next(row["value"] for row in rows if "Tabelle_2_3a" in row["id"] and row["statistic"].startswith("5. Quintil") and row["category"] == "Haushaltsausgaben insgesamt" and row["unit"] == "Euro"))
print("q1 food", next(row["value"] for row in rows if "Tabelle_2_3a" in row["id"] and row["statistic"].startswith("1. Quintil") and row["category"].startswith("Ernährung,") and row["unit"] == "Euro"))
print("eq all", next(row["value"] for row in rows if "Tabelle_2_1b" in row["id"] and row["statistic"].startswith("Alle Haushalte") and "insgesamt" in row["category"] and row["unit"] == "Euro"))
print("sample stat", next(row["statistic"] for row in rows if "Tabelle_2_1a" in row["id"] and row["value"] == 279 and row["unit"] == "Euro"))
