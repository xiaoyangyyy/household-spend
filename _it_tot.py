import json
from pathlib import Path
root = Path(r"D:\555\household-spend\_probe")
for name in ("it_giud.json", "it_edu.json", "it_lab.json"):
    data = json.loads((root / name).read_text(encoding="utf-8"))
    codes = data["data"]["codelists"][0]["codes"]
    print("==", name, len(codes))
    for code in codes:
        label = ((code.get("names") or {}).get("it") or "")
        low = label.lower()
        if "totale" in low or "tutte" in low or code["id"] in {"ALL", "TOT", "TOTAL", "0"}:
            print(code["id"], "|", label)
