import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_dsd124.json").read_text(encoding="utf-8"))
dsd = data["data"]["dataStructures"][0]
print(dsd.get("id"), dsd.get("name"))
for dim in dsd["dataStructureComponents"]["dimensionList"]["dimensions"]:
    print(dim["id"], (dim.get("localRepresentation") or {}).get("enumeration"))
