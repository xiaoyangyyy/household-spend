import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\hbs_exp.json").read_text(encoding="utf-8"))
print(data["dimension"]["geo"]["category"]["label"].get("EU28"))
