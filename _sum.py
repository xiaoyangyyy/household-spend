import json
from collections import Counter
from pathlib import Path

root = Path(r"D:\555\household-spend")
for name in ("eu_hbs_share.jsonl", "eu_hbs_pps.jsonl", "ca_shs.jsonl", "jp_fies.jsonl"):
    geos, years, cats = set(), set(), set()
    n = 0
    for line in (root / name).open(encoding="utf-8"):
        row = json.loads(line)
        n += 1
        geos.add(row.get("geo") or row.get("geo_name"))
        years.add(row["year"])
        cats.add(row["coicop"] if "coicop" in row else row["category"])
    print(name, n, "geos", len(geos), "years", len(years), "cats", len(cats))
    if name == "eu_hbs_share.jsonl":
        names = sorted({json.loads(line)["geo"] + " " + json.loads(line)["geo_name"] for line in (root / name).open(encoding="utf-8")})
        print(" | ".join(names))
        print("years", sorted(years))
