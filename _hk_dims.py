import json
from collections import Counter
from pathlib import Path

obj = json.loads(Path(r"D:\555\household-spend\_probe\hk_hes.json").read_text(encoding="utf-8"))
header = obj["header"]
print(json.dumps(header, ensure_ascii=False, indent=2)[:2500])
rows = obj["dataSet"]
print("n", len(rows))
for key in ("GROUP", "GROUPDesc", "LQTYPE", "LQTYPEDesc", "sv", "svDesc", "period", "freq"):
    vals = Counter(str(r.get(key)) for r in rows)
    print("---", key, len(vals))
    for name, count in vals.most_common(40):
        print(f"  {count:4} {name}")
print("sd", Counter(str(r.get("sd_value")) for r in rows))
food = [r for r in rows if "ice" in str(r.get("GROUPDesc")) or str(r.get("GROUPDesc")) == "Food"]
print("food-like", len(food))
print(food[:3])
