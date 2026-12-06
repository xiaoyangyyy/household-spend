# -*- coding: utf-8 -*-
import json
from pathlib import Path

years = set()
for line in Path(r"D:\555\household-spend\th_ses.jsonl").open(encoding="utf-8"):
    if line.strip():
        years.add(json.loads(line)["year"])
print(sorted(years))
