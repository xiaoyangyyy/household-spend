import html
import json
from pathlib import Path

obj = json.loads(Path(r"D:\555\household-spend\_probe\hk_hes.json").read_text(encoding="utf-8"))
names = []
seen = set()
for row in obj["dataSet"]:
    name = html.unescape(row["GROUPDesc"]).replace("\xa0", " ")
    if name not in seen:
        seen.add(name)
        names.append((row["GROUP"], name))
print("names", len(names))
for code, name in names:
    print(repr(code), repr(name))
print("--- marks")
for row in obj["dataSet"]:
    if row.get("sd_value"):
        print(row["GROUPDesc"], row["LQTYPEDesc"], row["svDesc"], row["figure"], row["sd_value"])
