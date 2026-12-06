import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_dsd8.json").read_text(encoding="utf-8"))
dsd = data["data"]["dataStructures"][0]
print(dsd.get("id"), dsd.get("name"))
dims = dsd["dataStructureComponents"]["dimensionList"]["dimensions"]
for dim in dims:
    enum = (dim.get("localRepresentation") or {}).get("enumeration")
    print(dim["id"], enum)
time = dsd["dataStructureComponents"]["dimensionList"].get("timeDimensions") or []
print("time", [item.get("id") for item in time])
