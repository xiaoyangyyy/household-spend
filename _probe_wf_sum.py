# -*- coding: utf-8 -*-
import json
from pathlib import Path

root = Path(r"D:\555\household-spend")
total = 0
files = 0
for path in sorted(root.glob("*.jsonl")):
    files += 1
    with path.open(encoding="utf-8") as handle:
        total += sum(1 for _ in handle)
print("files", files, "total", total)
shares = root / "wf_ebf2020_share.jsonl"
seen = []
with shares.open(encoding="utf-8") as handle:
    for line in handle:
        record = json.loads(line)
        if record["geo"] == "Wallis et Futuna":
            seen.append((record["category"], record["value"]))
print("ensemble shares", seen)
amounts = root / "wf_ebf2020.jsonl"
bad = 0
with amounts.open(encoding="utf-8") as handle:
    for line in handle:
        if "Habillement" in line and '"table": "2-5"' in line:
            bad += 1
            print(line[:160])
print("broken clothing rows", bad)
