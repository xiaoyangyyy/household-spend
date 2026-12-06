import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
data = json.loads((ROOT / "_probe" / "lv_mbi151.json").read_text(encoding="utf-8"))
url = "https://data.stat.gov.lv/api/v1/en/OSP_PUB/POP/MB/MBI/MBI151"


def positions(key):
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    for code, i in index.items():
        pos[i] = (code, labels.get(code, code))
    return pos


dims = [positions(key) for key in data["id"]]
rows = []
for idx, value in enumerate(data["value"]):
    if value is None:
        continue
    rest = idx
    coords = []
    for size, dim in zip(reversed(data["size"]), reversed(dims)):
        coords.append(dim[rest % size])
        rest //= size
    coords.reverse()
    got = {data["id"][i]: coords[i] for i in range(len(coords))}
    area, category, content, year = got["AREA"], got["ECOICOP_V2"], got["ContentsCode"], got["TIME"]
    rows.append({
        "id": f"LV-MBI151-{category[0]}-{area[0]}-{content[0]}-{year[0]}",
        "geo": area[1],
        "year": year[0],
        "category_code": category[0],
        "category": category[1],
        "statistic": content[1].strip(),
        "value": value,
        "unit": "EUR",
        "source": "csp-hbs",
        "table": "MBI151",
        "source_url": url,
        "authority": "Centrālā statistikas pārvalde",
        "text_language": "en",
    })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["geo"] == "Latvia" and r["category_code"] == "01" and r["statistic"].startswith("Mean annual per household member"))
flour = next(r for r in rows if r["geo"] == "Latvia" and r["category_code"] == "01.1.1.2" and "member" in r["statistic"])
total = next(r for r in rows if r["geo"] == "Latvia" and r["category_code"] == "0" and "member" in r["statistic"])
print("member total", total["value"], "food", food["value"], "flour", flour["category"], flour["value"], flush=True)
path = ROOT / "lv_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
