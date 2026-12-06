# -*- coding: utf-8 -*-
import json
from pathlib import Path

for line in Path(r"D:\555\household-spend\at_ke.jsonl").open(encoding="utf-8"):
    if "AT-KE-14K3-Tabelle_2-" in line and "1970" in line:
        row = json.loads(line)
        print(row["id"], row["category"], "|", row["statistic"], row["value"], row["unit"])
