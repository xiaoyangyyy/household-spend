import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
data = json.loads((ROOT / "_probe" / "fi_14q8.json").read_text(encoding="utf-8"))
url = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/ktutk/14q8.px"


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
    year, coicop, region, contents = (got["timeperiod_y"], got["coicop_46_20231201"], got["alue_23_20240101"], got["contentscode"])
    rows.append({
        "id": f"FI-KTUTK-{coicop[0]}-{region[0]}-{year[0]}",
        "geo": region[1],
        "geo_code": region[0],
        "year": year[0],
        "coicop": coicop[0],
        "category": coicop[1],
        "statistic": contents[1],
        "value": value,
        "unit": "EUR",
        "source": "statfin-ktutk",
        "table": "14q8",
        "source_url": url,
        "authority": "Statistics Finland",
        "text_language": "en",
    })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["coicop"] == "01" and r["geo_code"] == "SSS" and r["year"] == "2022")
flour = next(r for r in rows if r["coicop"] == "01112" and r["geo_code"] == "SSS" and r["year"] == "2022")
print("food", food["category"], food["value"], food["geo"], flush=True)
print("flour", flour["category"], flour["value"], flush=True)
path = ROOT / "fi_ktutk.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
