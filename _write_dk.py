import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
src = ROOT / "_probe" / "dk_fu13.csv"
meta = json.loads((ROOT / "_probe" / "dk_FU13.json").read_text(encoding="utf-8"))
household_code = {}
price_code = {}
for var in meta["variables"]:
    target = household_code if var["id"] == "HUSSTAND" else price_code if var["id"] == "PRISENHED" else None
    if target is None:
        continue
    for item in var["values"]:
        target[item["text"].strip()] = item["id"]
rows = []
odd = Counter()
code_re = re.compile(r"^(\d+(?:\.\d+)?)\s+(.*)$")
with src.open(encoding="utf-8-sig", newline="") as fh:
    reader = csv.DictReader(fh, delimiter=";")
    for row in reader:
        raw = (row.get("INDHOLD") or "").strip()
        if not raw or raw in {"..", ".", "-"}:
            odd[raw or "empty"] += 1
            continue
        try:
            value = int(raw)
        except ValueError:
            try:
                value = float(raw.replace(".", "").replace(",", "."))
            except ValueError:
                odd[raw] += 1
                continue
        match = code_re.match(row["KONSUMGRP"].strip())
        if not match:
            odd["name:" + row["KONSUMGRP"][:40]] += 1
            continue
        code, name = match.group(1), match.group(2).strip()
        year = row["TID"].strip()
        household = row["HUSSTAND"].strip()
        price = row["PRISENHED"].strip()
        rows.append({
            "id": f"DK-FU13-{code}-{household_code[household]}-{price_code[price]}-{year}",
            "geo": "Denmark",
            "year": year,
            "household": household,
            "category_code": code,
            "category": name,
            "price_unit": price,
            "value": value,
            "unit": "DKK per household",
            "source": "dst-fu",
            "table": "FU13",
            "source_url": "https://www.statbank.dk/FU13",
            "authority": "Statistics Denmark",
            "updated": "2026-02-26",
            "text_language": "en",
        })

print("odd", odd, flush=True)
print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(
    r for r in rows
    if r["category_code"] == "01" and r["year"] == "2024" and r["household"] == "Average Households" and r["price_unit"] == "Current prices"
)
print("food", food["category"], food["value"], flush=True)
path = ROOT / "dk_fu.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
