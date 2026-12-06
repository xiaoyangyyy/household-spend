# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8") if "AT-KE-19K1-Tabelle_4-" in line and "arithm" in line and '"unit": "Euro"' in line]
print(sorted({row["statistic"].split(", ")[-1] + " " + str(row["value"]) for row in rows}))
