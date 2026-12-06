import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_dsd.json").read_text(encoding="utf-8"))
dsd = data["data"]["dataStructures"][0]
dims = dsd["dataStructureComponents"]["dimensionList"]["dimensions"]
for dim in dims:
    print(dim["id"])
    print(json.dumps(dim.get("localRepresentation"), ensure_ascii=False)[:500])
    print("---")
