import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
data = json.loads((ROOT / "_probe" / "se_hbs.json").read_text(encoding="utf-8"))
url = "https://api.scb.se/OV0104/v1/doris/en/ssd/HE/HE0201/HE0201D/HUThush"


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
    household, item, contents, year = (got["Hushallstyp"], got["Utgiftsslag"], got["ContentsCode"], got["Tid"])
    unit = "SEK" if contents[0] == "0000043B" else "%"
    rows.append({
        "id": f"SE-HBS-{item[0]}-{household[0]}-{contents[0]}-{year[0]}",
        "geo": "Sweden",
        "year": year[0],
        "household": household[1],
        "household_code": household[0],
        "category_code": item[0],
        "category": item[1],
        "statistic": contents[1],
        "value": value,
        "unit": unit,
        "source": "scb-hbs",
        "table": "HUThush",
        "source_url": url,
        "authority": "Statistics Sweden",
        "text_language": "en",
    })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["category_code"] == "210" and r["household_code"] == "E90" and r["unit"] == "SEK")
share = next(r for r in rows if r["category_code"] == "210" and r["household_code"] == "E90" and r["unit"] == "%")
print("food", food["category"], food["value"], "share", share["value"], flush=True)
path = ROOT / "se_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
