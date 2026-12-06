import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
data = json.loads((ROOT / "_probe" / "ee_le201.json").read_text(encoding="utf-8"))
url = "https://andmed.stat.ee/api/v1/en/stat/sotsiaalelu/leibkonnad/leibkonna-eelarve/aasta-kulutused/LE201.PX"


def positions(key):
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    for code, i in index.items():
        pos[i] = (code, labels.get(code, code))
    return pos


dims = [positions(key) for key in data["id"]]
sizes = data["size"]
rows = []
for idx, value in enumerate(data["value"]):
    if value is None:
        continue
    coords = []
    rest = idx
    for size, dim in zip(reversed(sizes), reversed(dims)):
        coords.append(dim[rest % size])
        rest //= size
    coords.reverse()
    got = {data["id"][i]: coords[i] for i in range(len(coords))}
    year, indicator, kind, settlement = (got["Aasta"], got["Näitaja"], got["Kulutuste liik"], got["Asustusüksuse liik"])
    raw = kind[1]
    indent = len(raw) - len(raw.lstrip("."))
    name = raw.lstrip(".").strip()
    unit = "EUR" if indicator[0] == "1" else "%"
    rows.append({
        "id": f"EE-LE201-{kind[0]}-{year[0]}-{indicator[0]}-{settlement[0]}",
        "geo": "Estonia",
        "year": year[0],
        "settlement": settlement[1],
        "category_code": kind[0],
        "category": name,
        "indent": indent,
        "statistic": indicator[1],
        "value": value,
        "unit": unit,
        "source": "stat-ee-hbs",
        "table": "LE201",
        "source_url": url,
        "authority": "Statistics Estonia",
        "text_language": "en",
    })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["category"] == "Food and non-alcoholic beverages" and r["year"] == "2020" and r["settlement"] == "Total" and r["unit"] == "EUR")
bread = next(r for r in rows if r["category"] == "bread" and r["year"] == "2020" and r["settlement"] == "Total" and r["unit"] == "EUR")
print("food", food["value"], "bread", bread["value"], "indent", bread["indent"], flush=True)
path = ROOT / "ee_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
