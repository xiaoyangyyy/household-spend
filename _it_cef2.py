import json
from pathlib import Path
data = json.loads(Path(r"D:\555\household-spend\_probe\it_cef2.json").read_text(encoding="utf-8"))
codes = data["data"]["codelists"][0]["codes"]
print("n", len(codes))
for code in codes[:25]:
    print(code["id"], "|", (code.get("names") or {}).get("it"))
print("--- totals ---")
for code in codes:
    label = ((code.get("names") or {}).get("it") or "").lower()
    if "totale" in label or "aliment" in label or code["id"] in {"0", "ALL", "TOT", "01"}:
        print(code["id"], "|", (code.get("names") or {}).get("it"))
