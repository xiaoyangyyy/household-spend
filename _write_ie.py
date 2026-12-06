import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
FIELDS = {
    "Urban and Rural": "area",
    "Tenure": "tenure",
    "Household Disposable Income Quintiles": "income_quintile",
    "Household Size": "household_size",
    "Household Composition": "household",
    "NUTS 2 Region": "region",
    "Principal Economic Status": "economic_status",
    "Household Income Decile": "income_decile",
}


def positions(obj, key):
    cat = obj["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    pos = [None] * len(index)
    if isinstance(index, list):
        pairs = enumerate(index)
    else:
        pairs = index.items()
    for code, i in pairs:
        if isinstance(index, list):
            code, i = i, code
        pos[i] = (str(code), labels.get(code, labels.get(str(code), str(code))))
    return pos


rows = []
for n in range(1, 11):
    code = f"HBS{n:02d}"
    obj = json.loads((ROOT / "_probe" / f"ie_{code}.json").read_text(encoding="utf-8"))
    url = f"https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/2.0/en"
    dims = [positions(obj, key) for key in obj["id"]]
    units = {}
    stat_dim = obj["dimension"]["STATISTIC"]["category"]
    for stat_code, meta in stat_dim.get("unit", {}).items():
        label = meta.get("label")
        units[stat_code] = "EUR" if label == "Euro" else label
    unknown = [obj["dimension"][key]["label"] for key in obj["id"] if obj["dimension"][key]["label"] not in FIELDS and obj["dimension"][key]["label"] not in ("Statistic", "Year", "Expenditure")]
    if unknown:
        raise SystemExit(f"unknown dimensions {code} {unknown}")
    values = obj["value"]
    for idx, value in enumerate(values):
        if value is None:
            continue
        rest = idx
        coords = []
        for size, dim in zip(reversed(obj["size"]), reversed(dims)):
            coords.append(dim[rest % size])
            rest //= size
        coords.reverse()
        got = {obj["id"][i]: coords[i] for i in range(len(coords))}
        stat = got["STATISTIC"]
        year = got["TLIST(A1)"]
        extra = []
        row = {
            "id": f"IE-{code}-{stat[0]}-{year[0]}",
            "geo": "Ireland",
            "year": year[1],
            "statistic": stat[1],
            "value": value,
            "unit": units.get(stat[0], "EUR"),
            "source": "cso-hbs",
            "table": code,
            "source_url": url,
            "authority": "Central Statistics Office",
            "text_language": "en",
        }
        for key, (dim_code, dim_label) in got.items():
            label = obj["dimension"][key]["label"]
            if label == "Expenditure":
                row["category_code"] = dim_code
                row["category"] = dim_label
                extra.append(dim_code)
            elif label in FIELDS:
                row[FIELDS[label]] = dim_label
                extra.append(dim_code)
        row["id"] += "-" + "-".join(extra)
        rows.append(row)

print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
food = next(r for r in rows if r["table"] == "HBS01" and r.get("area") == "All Areas" and r["category"].startswith("Total food (01)"))
bread = next(r for r in rows if r["table"] == "HBS01" and r.get("area") == "All Areas" and r["category"].startswith("Bread "))
total = next(r for r in rows if r["table"] == "HBS01" and r.get("area") == "All Areas" and r["category"].startswith("Total average"))
print(total["year"], "total", total["value"], "food", food["value"], "bread", bread["value"], flush=True)
path = ROOT / "ie_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
