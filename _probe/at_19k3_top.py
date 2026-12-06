# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19K3-Tabelle_1-" in line and "arithm" in line]
top = [row for row in rows if row["statistic"].endswith(", 10.")]
print("top", [(row["value"], row["unit"]) for row in top])
food = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19K3-Tabelle_1-" in line and "alkoholfreie" in line and ", 10." in line]
print("food", [(row["value"], row["unit"]) for row in food])
spell = sum(1 for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "Äquvalenzeinkommen" in line)
print("spelling", spell)
