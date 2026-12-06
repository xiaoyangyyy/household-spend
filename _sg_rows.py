import json
from pathlib import Path

obj = json.loads(Path(r"D:\555\household-spend\_probe\sg_meta.json").read_text(encoding="utf-8"))
data = obj["Data"]
print(data.keys())
records = data["records"]
print(records.keys())
print("columns", len(records.get("column1", [])), len(records.get("column2", [])))
rows = records.get("row") or records.get("rows") or records.get("data")
print("row type", type(rows).__name__ if rows is not None else None)
if isinstance(rows, list):
    print("nrows", len(rows))
    print(json.dumps(rows[0], ensure_ascii=False)[:600])
    print(json.dumps(rows[1], ensure_ascii=False)[:600] if len(rows) > 1 else "")
    print("--- last")
    print(json.dumps(rows[-1], ensure_ascii=False)[:400])
elif isinstance(rows, dict):
    print(list(rows)[:20])
else:
    for key, value in records.items():
        if key.startswith("column"):
            continue
        print(key, type(value).__name__, (len(value) if hasattr(value, "__len__") and not isinstance(value, str) else str(value)[:80]))
