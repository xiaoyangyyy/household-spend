# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-14K3-" in line]
print("n", len(rows), "bad", sum(1 for row in rows if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"]))
print("sheets", sorted({row["id"].split("-")[3] for row in rows}))
hit = next(row for row in rows if "Tabelle_2" in row["id"] and row["category"].startswith("Haushaltsausgaben - arithm") and row["statistic"].endswith(", 1."))
print("equiv income first", hit["statistic"], hit["value"], hit["unit"])
