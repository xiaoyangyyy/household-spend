import json
from pathlib import Path
root = Path(r"D:\555\household-spend\_probe")
for name in ("it_ncomp.json", "it_tfam.json", "it_cond.json"):
    data = json.loads((root / name).read_text(encoding="utf-8"))
    codes = data["data"]["codelists"][0]["codes"]
    print("==", name, len(codes))
    for code in codes:
        label = ((code.get("names") or {}).get("it") or "")
        if "totale" in label.lower() or "tutte" in label.lower() or code["id"] in {"0", "ALL", "TOT", "TOTAL"}:
            print(code["id"], "|", label)
