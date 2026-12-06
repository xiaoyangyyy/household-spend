import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_flows.json").read_text(encoding="utf-8"))
want = {
    "31_740_DF_DCCV_SPEMEFAM_COICOP_2018_8",
    "31_214_DF_DCCV_SPEFFDETT_1",
    "31_124_DF_DCCV_SPEMMFAM_1",
}
for flow in data["data"]["dataflows"]:
    if flow.get("id") in want:
        print(json.dumps({k: flow[k] for k in flow if k != "annotations"}, ensure_ascii=False)[:800])
        print("---")
