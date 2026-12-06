# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-14K2-" in line]
print("n", len(rows))
print("bad", sum(1 for row in rows if row["category"].startswith("Anzahl") or "Haushaltsgröße" in row["category"] or "Unterschiede" in row["statistic"] or "mehr/weniger" in row["statistic"]))
lone = next(row for row in rows if "erwachsen" in row["statistic"] and "Kind" in row["statistic"] and row["category"] == "Haushaltsausgaben - Median")
print("lone", lone["statistic"], lone["value"])
print("sheets", sorted({row["id"].split("-")[3] for row in rows}))
