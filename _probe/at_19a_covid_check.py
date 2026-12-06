# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "Tabelle_5_" in line]
print("n", len(rows), "bad_count", sum(1 for row in rows if row["value"] == 3963.7))
print("bread annual", next(row["value"] for row in rows if row["category"] == "Brot, Gebäck" and row["statistic"] == "Jahres-durchschnitt" and "Tabelle_5_1" in row["id"]))
print("roll", next((row["indent"], row["value"]) for row in rows if row["category"] == "Kleingebäck frisch" and row["statistic"] == "Abweichung vom Jahres-durchschnitt" and "Tabelle_5_1" in row["id"]))
print("white", next((row["indent"], row["value"]) for row in rows if row["category"] == "Weißbrot, Brösel" and row["statistic"] == "Covid-Zeitraum"))
