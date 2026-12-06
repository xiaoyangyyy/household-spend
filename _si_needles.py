import json
from pathlib import Path

data = json.loads(Path(r"D:\555\household-spend\_probe\si_px_data.json").read_text(encoding="utf-8"))
needles = ("potro", "anketa", "spending", "outlay", "budget survey", "consumption survey", "household budget")
for item in data:
    text = (item.get("text") or "").lower()
    if any(needle in text for needle in needles):
        print(item["id"], "|", item["text"])
