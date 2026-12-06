# -*- coding: utf-8 -*-
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
TABLE = "hbs_str_t223"
data = json.loads((ROOT / "_probe" / "hbs_str_t223.json").read_text(encoding="utf-8"))
dims = []
for key in data["id"]:
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    for code, place in index.items():
        pos[place] = (code, labels.get(code, code))
    dims.append(pos)
rows = []
for key, value in data["value"].items():
    if value is None:
        continue
    idx = int(key)
    coords = []
    for size, dim in zip(reversed(data["size"]), reversed(dims)):
        coords.append(dim[idx % size])
        idx //= size
    coords.reverse()
    got = {data["id"][i]: coords[i] for i in range(len(coords))}
    quintile, coicop, geo, time = got["quant_inc"], got["coicop"], got["geo"], got["time"]
    rows.append({
        "id": f"EU-HBS-Q-{geo[0]}-{quintile[0]}-{coicop[0]}-{time[0]}",
        "geo": geo[0],
        "geo_name": geo[1],
        "year": time[0],
        "quintile": quintile[0],
        "quintile_name": quintile[1],
        "coicop": coicop[0],
        "category": coicop[1],
        "value": value,
        "unit": got["unit"][1],
        "frequency": got["freq"][1],
        "source": "eurostat-hbs",
        "table": TABLE,
        "source_url": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/" + TABLE + "?format=JSON&lang=en",
        "authority": "Eurostat",
        "updated": (data.get("updated") or "")[:10],
        "text_language": "en",
    })
if len(rows) != len(data["value"]) or len({row["id"] for row in rows}) != len(rows):
    raise SystemExit((len(rows), len(data["value"])))
food = next(row for row in rows if row["geo"] == "FR" and row["quintile"] == "QU1" and row["coicop"] == "CP01" and row["year"] == "2020")
high = next(row for row in rows if row["geo"] == "FR" and row["quintile"] == "QU5" and row["coicop"] == "CP01" and row["year"] == "2020")
if food["unit"] != "Per mille" or food["quintile_name"] != "First quintile" or high["quintile_name"] != "Fifth quintile":
    raise SystemExit((food["unit"], food["quintile_name"], high["quintile_name"]))
print("FR food Q1", food["value"], "FR food Q5", high["value"], "updated", food["updated"], flush=True)
rows.sort(key=lambda row: (row["geo"], row["quintile"], row["coicop"], row["year"]))
path = ROOT / "eu_hbs_quintile.jsonl"
path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8", newline="\n")
print("wrote", len(rows), flush=True)
