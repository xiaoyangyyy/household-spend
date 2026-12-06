import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
TABLES = ["VIS05302", "VIS05303", "VIS05304", "VIS05305"]


def positions(data, key):
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    for code, i in index.items():
        pos[i] = (code, labels.get(code, code))
    return pos


rows = []
for table in TABLES:
    data = json.loads((ROOT / "_probe" / f"is_{table}.json").read_text(encoding="utf-8"))
    url = f"https://px.hagstofa.is/pxen/api/v1/en/Efnahagur/visitolur/4a_neyslarannsokn/{table}.px"
    dims = [positions(data, key) for key in data["id"]]
    sizes = data["size"]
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
        category = got["COICOP"]
        if not (category[1].lstrip()[:1].isdigit() or category[1].strip() == "Total expenditure"):
            continue
        year = got["Year"]
        unit = got["Unit"]
        extra_key = [key for key in data["id"] if key not in {"COICOP", "Year", "Unit"}][0]
        extra = got[extra_key]
        rows.append({
            "id": f"IS-HBS-{table}-{category[0]}-{year[0]}-{unit[0]}-{extra[0]}",
            "geo": "Iceland",
            "year": year[1],
            "breakdown": extra[1],
            "breakdown_kind": extra_key,
            "category_code": category[0],
            "category": category[1],
            "value": value,
            "unit": "ISK" if unit[1] == "ISK" else "%",
            "source": "statice-hbs",
            "table": table,
            "source_url": url,
            "authority": "Statistics Iceland",
            "text_language": "en",
        })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(
    r for r in rows
    if r["table"] == "VIS05302" and r["category"].startswith("01 ") and r["breakdown"] == "Total" and r["year"] == "2013-2016" and r["unit"] == "ISK"
)
print("food", food["category"], food["value"], flush=True)
path = ROOT / "is_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
