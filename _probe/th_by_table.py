# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

counts = Counter()
for line in Path(r"D:\555\household-spend\th_ses.jsonl").open(encoding="utf-8"):
    row = json.loads(line)
    if row["year"] == "2544":
        counts[row["id"].split("-")[3]] += 1
print(sorted(counts.items()))
