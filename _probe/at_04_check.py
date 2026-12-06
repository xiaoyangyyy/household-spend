# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if '"id": "AT-KE-04-' in line or "AT-KE-04-" in line]
wien = [row for row in rows if row["id"].startswith("AT-KE-04-tab_1_17-") and row["statistic"] == "Wien" and row["category"].startswith("Ernährung, Alkohol")]
decile = [row for row in rows if row["id"].startswith("AT-KE-04-tab_3_12-") and row["category"] == "Äquivalenzausgaben in Euro" and "10. Dezil" in row["statistic"]]
print(wien[0]["value"], wien[0]["category"])
print(decile[0]["value"], decile[0]["statistic"][:80])
print("footnote", sum("einkommen1" in row["statistic"] for row in rows))
print("size", sum("Haushaltsgröße" in row["category"] for row in rows))
