# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19B-" in line]
print("n", len(rows))
print("counts", sum(1 for row in rows if row["value"] in {7139, 3969.3}))
garage = next(row for row in rows if row["geo"] == "Burgenland" and row["category"].startswith("Miete für Garage") and row["unit"] == "Euro" and row["statistic"] == "Haushaltsausgaben")
print("garage", garage["value"], garage.get("note"))
hidden = [row for row in rows if row["geo"] == "Burgenland" and row["category"] == "Betriebskosten - Eigentumswohnung" and row["statistic"] == "Haushaltsausgaben" and row["unit"] == "Euro"]
print("hidden", hidden)
print("geos", sorted({row["geo"] for row in rows}))
