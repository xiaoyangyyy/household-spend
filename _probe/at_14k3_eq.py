# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-14K3-Tabelle_2-" in line and "arithm" in line]
for row in rows:
    if row["unit"] == "Euro":
        print(row["statistic"], row["value"])
