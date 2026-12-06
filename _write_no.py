import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")


def positions(data, key):
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    for code, i in index.items():
        pos[i] = (code, labels.get(code, code))
    return pos


def cells(data):
    dims = [positions(data, key) for key in data["id"]]
    sizes = data["size"]
    values = data["value"]
    if isinstance(values, dict):
        pairs = ((int(k), v) for k, v in values.items())
    else:
        pairs = enumerate(values)
    for idx, value in pairs:
        if value is None:
            continue
        coords = []
        rest = idx
        for size, dim in zip(reversed(sizes), reversed(dims)):
            coords.append(dim[rest % size])
            rest //= size
        coords.reverse()
        yield coords, value


rows = []
for table, path in (("14225", ROOT / "_probe" / "no_14225.json"), ("10236", ROOT / "_probe" / "no_10236.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    print(table, "updated", data.get("updated"), "source", data.get("source"), flush=True)
    note = data.get("note")
    if note:
        print(" note", str(note)[:300], flush=True)
    url = f"https://data.ssb.no/api/v0/en/table/{table}"
    for coords, value in cells(data):
        got = {data["id"][i]: coords[i] for i in range(len(coords))}
        content = got["ContentsCode"]
        if content[0] == "Standardfeil":
            continue
        commodity = got.get("VareTjenesteGruppe") or got.get("Forbruksundersok")
        household = got.get("HusholdsStor") or got.get("HusholdType")
        year = got["Tid"]
        unit = "NOK" if content[0] in {"Utgift", "Belop"} else "%"
        rows.append({
            "id": f"NO-FBU-{table}-{commodity[0]}-{household[0]}-{content[0]}-{year[0]}",
            "geo": "Norway",
            "year": year[0],
            "household": household[1],
            "household_code": household[0],
            "category_code": commodity[0],
            "category": commodity[1],
            "statistic": content[1],
            "value": value,
            "unit": unit,
            "source": "ssb-fbu",
            "table": table,
            "source_url": url,
            "authority": "Statistics Norway",
            "updated": (data.get("updated") or "")[:10],
            "text_language": "en",
        })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["table"] == "14225" and r["category_code"] == "01" and r["household_code"] == "00" and r["unit"] == "NOK")
print("food", food["category"], food["value"], food["year"], food["household"], flush=True)
path = ROOT / "no_fbu.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
