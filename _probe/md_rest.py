# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

sys.path.insert(0, r"D:\555\household-spend")
import _write_md as md

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
folder = "30 Statistica sociala/04 NIV/NIV020/Serii intrerupte/04 NIV_2006-2018/"
items = md.listing(folder)
out = Path(r"D:\555\household-spend\md_hbs.jsonl")
have = set()
for line in out.open(encoding="utf-8"):
    row = json.loads(line)
    if row.get("series", "").startswith("Cheltuielile gospodariilor (2006-2018"):
        have.add(row["table"])
print("already", sorted(have), flush=True)
added = []
for item in items:
    if item.get("type") != "t":
        continue
    table_id = item["id"].replace(".px", "")
    if table_id in have:
        print("skip", table_id, flush=True)
        continue
    path = folder + item["id"]
    url = md.api_url(path)
    meta = md.fetch(url)
    if not isinstance(meta, dict) or "variables" not in meta:
        print("no meta", table_id, flush=True)
        continue
    data = md.fetch(url, md.query_for(meta))
    if not isinstance(data, dict) or "id" not in data:
        print("no data", table_id, flush=True)
        continue
    series = "Cheltuielile gospodariilor (2006-2018, in baza populatiei stabile)"
    part = md.walk(data, meta, table_id, item.get("text", table_id), series, url)
    added.extend(part)
    print(table_id, len(part), item.get("text", "")[:80], flush=True)
if added:
    with out.open("a", encoding="utf-8", newline="\n") as handle:
        for row in added:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("added", len(added), "ids", len({row["id"] for row in added}), flush=True)
