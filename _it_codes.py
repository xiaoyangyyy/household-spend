import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_codes.json").read_text(encoding="utf-8"))
print(data["data"].keys())
for item in data["data"].get("codelists", []):
    codes = item.get("codes") or []
    name = item.get("name") or (item.get("names") or {}).get("en")
    print(item.get("id"), len(codes), name)
