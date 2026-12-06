import json
from pathlib import Path

data = json.loads(Path(r"D:\555\household-spend\_probe\si_px_data.json").read_text(encoding="utf-8"))
print("items", len(data))
keys = ("household", "expenditure", "consumption", "budget", "coicop", "hbs")
for item in data:
    text = item.get("text") or ""
    ident = item.get("id") or ""
    blob = (ident + " " + text).lower()
    if any(key in blob for key in keys):
        print(ident, "|", text)
