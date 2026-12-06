import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_dsd.json").read_text(encoding="utf-8"))
print(data["data"].keys())
dsds = data["data"].get("dataStructures") or data["data"].get("dataflows")
print(type(dsds), len(dsds) if isinstance(dsds, list) else "")
if "dataStructures" in data["data"]:
    dsd = data["data"]["dataStructures"][0]
    print(dsd.get("id"), dsd.get("name"))
    dims = dsd["dataStructureComponents"]["dimensionList"]["dimensions"]
    for dim in dims:
        print(dim.get("id"), dim.get("position"), (dim.get("names") or {}).get("en") or dim.get("name"))
    attrs = dsd["dataStructureComponents"].get("attributeList", {}).get("attributes", [])
    for attr in attrs:
        print("attr", attr.get("id"), (attr.get("names") or {}).get("en"))
    measures = dsd["dataStructureComponents"].get("measureList", {})
    print("measure", json.dumps(measures, ensure_ascii=False)[:400])
