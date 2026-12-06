import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_flows.json").read_text(encoding="utf-8"))
flows = data["data"]["dataflows"]
print("flows", len(flows))
keys = ("household consumption", "consumption expenditure", "family budget", "spese", "coicop")
for flow in flows:
    names = flow.get("names") or flow.get("name") or {}
    if isinstance(names, dict):
        label = " | ".join(names.values())
    else:
        label = str(names)
    low = label.lower()
    if any(key in low for key in keys):
        print(flow.get("id"), label[:180])
