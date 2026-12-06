import json
from pathlib import Path

obj = json.loads(Path(r"D:\555\household-spend\_probe\sg_sample.json").read_text(encoding="utf-8"))
row = obj["Data"]["row"][0]
print(row.keys())
print("text", row.get("rowText"))
cols = row.get("columns") or row.get("column") or row.get("data")
print("col type", type(cols).__name__)
if isinstance(cols, list):
    print("n", len(cols))
    print(json.dumps(cols[:4], ensure_ascii=False)[:800])
    print("---")
    print(json.dumps(cols[-2:], ensure_ascii=False)[:500])
else:
    print(json.dumps(row, ensure_ascii=False)[:1500])
