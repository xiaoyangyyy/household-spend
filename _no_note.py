import json
from pathlib import Path

data = json.loads(Path(r"D:\555\household-spend\_probe\no_10236.json").read_text(encoding="utf-8"))
print(data.get("note"))
print("years", data["dimension"]["Tid"]["category"]["label"])
