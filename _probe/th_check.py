# -*- coding: utf-8 -*-
import json
from pathlib import Path

rows = [json.loads(line) for line in Path(r"D:\555\household-spend\th_ses.jsonl").open(encoding="utf-8") if '"year": "2566"' in line]
print("y66", len(rows))
total = next(row for row in rows if row["geo"] == "ทั่วราชอาณาจักร" and row["category"].startswith("ค่าใช้จ่ายทั้งสิ้น"))
home = next(row for row in rows if row["geo"] == "ทั่วราชอาณาจักร" and "อาหารปรุงที่บ้าน" in row["category"])
print("total", total["value"], "home", home["value"])
for row in rows:
    if row["geo"] == "ทั่วราชอาณาจักร" and "นอกบ้าน" in row["category"]:
        print(row["value"], row["category"][:90])
n = sum(sum(1 for _ in path.open(encoding="utf-8")) for path in Path(r"D:\555\household-spend").glob("*.jsonl"))
print("TOTAL", n)
