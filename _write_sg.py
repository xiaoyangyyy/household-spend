import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
obj = json.loads((ROOT / "_probe" / "sg_hes.json").read_text(encoding="utf-8"))
url = "https://tablebuilder.singstat.gov.sg/api/table/tabledata/D10071?offset=0&limit=600"
odd = Counter()
rows = []
for row in obj["Data"]["row"]:
    code = row["rowNo"]
    name = row["rowText"].strip()
    indent = code.count(".")
    for year_col in row["columns"]:
        year = year_col["key"]
        for dwelling_col in year_col["columns"]:
            dwelling = dwelling_col["key"]
            for stat in dwelling_col["columns"]:
                statistic = stat["key"]
                if statistic.startswith("Number of Households"):
                    continue
                raw = str(stat.get("value") or "").strip()
                if raw in {"", "-", "na", "nes", "nec", "–"}:
                    odd[raw or "empty"] += 1
                    continue
                try:
                    value = float(raw.replace(",", ""))
                except ValueError:
                    odd["odd:" + raw] += 1
                    continue
                rows.append({
                    "id": f"SG-HES-{code}-{year}-{dwelling}-{statistic[0]}",
                    "geo": "Singapore",
                    "year": year,
                    "dwelling": dwelling,
                    "category_code": code,
                    "category": name,
                    "indent": indent,
                    "statistic": statistic,
                    "value": value,
                    "unit": "Singapore dollars",
                    "source": "singstat-hes",
                    "table": "D10071",
                    "source_url": url,
                    "authority": "Singapore Department of Statistics",
                    "updated": "2024-11-28",
                    "text_language": "en",
                })

print("odd", odd.most_common(12), flush=True)
print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["category_code"] == "1" and r["year"] == "2023" and r["dwelling"].startswith("Total") and r["statistic"].startswith("Average"))
print("food avg", food["category"], food["value"], food["dwelling"], flush=True)
for row in rows:
    if row["year"] == "2023" and row["dwelling"].startswith("Total") and row["statistic"].startswith("Average") and "TOTAL" in row["category"].upper():
        print("total", row["category_code"], row["category"], row["value"], flush=True)
path = ROOT / "sg_hes.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
