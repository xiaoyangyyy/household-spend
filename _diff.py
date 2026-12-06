import json
from pathlib import Path

root = Path(r"D:\555\household-spend")

def geos(name):
    out = {}
    for line in (root / name).open(encoding="utf-8"):
        row = json.loads(line)
        out[row["geo"]] = row.get("geo_name", row["geo"])
    return out

a = geos("eu_hbs_share.jsonl")
b = geos("eu_hbs_pps.jsonl")
print("only pps", sorted(set(b) - set(a)))
print("only share", sorted(set(a) - set(b)))
c = geos("ca_shs.jsonl")
print("CA", sorted(c))
n = sum(1 for p in root.glob("*.jsonl") for _ in p.open(encoding="utf-8"))
print("total", n)
