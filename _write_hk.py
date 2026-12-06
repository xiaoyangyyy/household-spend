import html
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
obj = json.loads((ROOT / "_probe" / "hk_hes.json").read_text(encoding="utf-8"))
url = "https://www.censtatd.gov.hk/api/get.php?id=140-09006&lang=en&full_series=1"
rows = []
for row in obj["dataSet"]:
    raw_name = html.unescape(str(row["GROUPDesc"])).replace("\xa0", " ")
    indent = len(raw_name) - len(raw_name.lstrip(" "))
    name = raw_name.strip()
    group = str(row["GROUP"]) or "TOTAL"
    housing = str(row["LQTYPE"]) or "all"
    unit = row["svDesc"]
    item = {
        "id": f"HK-HES-{group}-{housing}-{unit}",
        "geo": "Hong Kong",
        "year": "2024/25",
        "period": row["period"],
        "housing": row["LQTYPEDesc"],
        "housing_code": housing,
        "category_code": group,
        "category": name,
        "indent": indent // 4,
        "statistic": "Average monthly household expenditure",
        "unit": unit,
        "source": "censtatd-hes",
        "table": "140-09006",
        "source_url": url,
        "authority": "Census and Statistics Department",
        "text_language": "en",
    }
    figure = row["figure"]
    if figure != "" and figure is not None:
        item["value"] = figure
    if row.get("sd_value"):
        item["mark"] = row["sd_value"]
    rows.append(item)

rows.sort(key=lambda r: (r["category_code"], r["housing_code"], r["unit"]))
ids = {r["id"] for r in rows}
print("rows", len(rows), "ids", len(ids), flush=True)
rice = next(r for r in rows if r["category"] == "2. Rice" and r["housing"] == "Total" and r["unit"] == "HK$")
food = next(r for r in rows if r["category"] == "Food" and r["housing"] == "Total" and r["unit"] == "HK$")
print("rice", rice["value"], "food", food["value"], flush=True)
print("marked", sum(1 for r in rows if "mark" in r and "value" not in r), flush=True)
path = ROOT / "hk_hes.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
