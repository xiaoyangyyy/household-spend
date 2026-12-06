# -*- coding: utf-8 -*-
import json
from pathlib import Path

root = Path(r"D:\555\household-spend")
total = 0
for path in sorted(root.glob("*.jsonl")):
    n = 0
    ids = set()
    for line in path.open(encoding="utf-8"):
        n += 1
        row = json.loads(line)
        if row["id"] in ids:
            raise SystemExit(("dup", path.name, row["id"]))
        ids.add(row["id"])
    print(f"{path.name}\t{n}")
    total += n
print("TOTAL", total)

np = [json.loads(line) for line in (root / "np_hbs.jsonl").open(encoding="utf-8")]
share = [json.loads(line) for line in (root / "np_hbs_share.jsonl").open(encoding="utf-8")]
print("sample", json.dumps(np[0], ensure_ascii=False))
print("food", json.dumps(share[0], ensure_ascii=False))
print("1995 share", [row for row in share if row["year"] == "1995/96"])
print("billions", [row for row in np if row["id"] == "NP-NLSS-T115-6"][0]["value"])
