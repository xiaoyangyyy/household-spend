# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

path = Path(r"D:\555\household-spend\th_ses.jsonl")
counts = Counter()
hits = []
for line in path.open(encoding="utf-8"):
    row = json.loads(line)
    counts[row["year"]] += 1
    if row["value"] in (30463.6, 9750.88, 22282.28, 7570.44):
        hits.append((row["id"], row["year"], row["geo"], row["category"][:40], row["value"]))
print(dict(counts), sum(counts.values()))
for item in hits:
    print(item)
