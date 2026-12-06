# -*- coding: utf-8 -*-
import json
from pathlib import Path

path = Path(r"D:\555\household-spend\th_ses.jsonl")
seen = set()
for line in path.open(encoding="utf-8"):
    row = json.loads(line)
    if row["year"] != "2544":
        continue
    code = row["id"].split("-")[3]
    if code in seen:
        continue
    seen.add(code)
    print(code, repr(row["statistic"][:80]))
