import json
from pathlib import Path
root = Path(r"D:\555\household-spend\_probe")
for name in ("it_tipo.json", "it_misura.json"):
    data = json.loads((root / name).read_text(encoding="utf-8"))
    codes = data["data"]["codelists"][0]["codes"]
    print("==", name, len(codes))
    for code in codes:
        label = (code.get("names") or {}).get("en") or code.get("name")
        print(code["id"], "|", label)
print("== coicop")
data = json.loads((root / "it_coicop.json").read_text(encoding="utf-8"))
codes = data["data"]["codelists"][0]["codes"]
print("n", len(codes))
for code in codes[:8]:
    print(code["id"], "|", (code.get("names") or {}).get("it"), "|", (code.get("names") or {}).get("en"))
print("...")
for code in codes[-3:]:
    print(code["id"], "|", (code.get("names") or {}).get("it"))
