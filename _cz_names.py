import json
from pathlib import Path
for name in ("cz_meta2.json", "cz_meta3.json"):
    data = json.loads(Path(r"D:\555\household-spend\_probe", name).read_text(encoding="utf-8"))
    print(name, data["nazev"])
