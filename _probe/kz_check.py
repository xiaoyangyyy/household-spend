# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\kz_hbs.jsonl").open(encoding="utf-8")]
cash = [row for row in rows if row["geo"] == "Қазақстан Республикасы" and row["value"] == 1136376]
print("cash", [(row["id"], row["category"]) for row in cash])
print("urban", sum(1 for row in rows if row["geo"].endswith("Қалалық жерде")))
print("ellipsis", sum(1 for row in rows if row["value"] in {"...", "…"}))
print("income", sum(1 for row in rows if "табыс" in row["category"].casefold()))
n = sum(sum(1 for _ in path.open(encoding="utf-8")) for path in Path(r"D:\555\household-spend").glob("*.jsonl"))
print("TOTAL", n)
