import json
from pathlib import Path
root = Path(r"D:\555\household-spend\_probe")
for name in ("it_dich.json", "it_quant.json", "it_tip.json"):
    data = json.loads((root / name).read_text(encoding="utf-8"))
    codes = data["data"]["codelists"][0]["codes"]
    print("==", name, len(codes))
    for code in codes:
        label = (code.get("names") or {}).get("it") or code.get("name")
        print(code["id"], "|", label)
print("== num")
data = json.loads((root / "it_num.json").read_text(encoding="utf-8"))
codes = data["data"]["codelists"][0]["codes"]
print("n", len(codes))
for code in codes:
    label = ((code.get("names") or {}).get("it") or "").lower()
    if "totale" in label or code["id"] in {"0", "99", "TOT", "ALL", "1"}:
        print(code["id"], "|", (code.get("names") or {}).get("it"))
