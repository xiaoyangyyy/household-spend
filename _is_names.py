import json
from pathlib import Path

names = set()
for table in ("VIS05302", "VIS05303", "VIS05304", "VIS05305"):
    data = json.loads(Path(rf"D:\555\household-spend\_probe\is_{table}.json").read_text(encoding="utf-8"))
    labels = data["dimension"]["COICOP"]["category"]["label"]
    for label in labels.values():
        if not label[:1].isdigit():
            names.add((table, label))
for item in sorted(names):
    print(item)
