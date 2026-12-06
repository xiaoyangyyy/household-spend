import json
from collections import Counter
from pathlib import Path
rows = [json.loads(line) for line in Path(r"D:\555\household-spend\pt_idef.jsonl").open(encoding="utf-8")]
print(Counter(row["table"] for row in rows))
print("T.7", sorted({row["household"] for row in rows if row["table"] == "T.7"}))
print("cats", sorted({row["category_code"] for row in rows}))
