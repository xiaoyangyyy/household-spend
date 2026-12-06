import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_flows.json").read_text(encoding="utf-8"))
for flow in data["data"]["dataflows"]:
    names = flow.get("names") or {}
    label = " | ".join(names.values()) if isinstance(names, dict) else str(names)
    low = (flow.get("id", "") + " " + label).lower()
    if "dccv" in low and ("spes" in low or "consum" in low or "famig" in low):
        print(flow.get("id"))
        print(" ", label[:220])
