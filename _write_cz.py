import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
FILES = [
    "cz_t1.json",
    "cz_t2.json",
    "cz_t3.json",
]
rows = []
for name in FILES:
    data = json.loads((ROOT / "_probe" / name).read_text(encoding="utf-8"))
    dims = data["dimension"]
    order = data["id"]
    sizes = data["size"]
    values = data["value"]
    labels = {}
    for dim in order:
        labels[dim] = dims[dim]["category"]["label"]
    unit = dims["IndicatorType"]["category"]["unit"]
    unit_symbol = next(iter(unit.values()))["symbol"]
    statistic = next(iter(labels["IndicatorType"].values()))
    indexes = []
    for dim in order:
        codes = [None] * len(dims[dim]["category"]["index"])
        for code, index in dims[dim]["category"]["index"].items():
            codes[index] = code
        indexes.append(codes)
    for flat, value in enumerate(values):
        if value is None:
            continue
        coords = []
        rest = flat
        for size in reversed(sizes):
            coords.append(rest % size)
            rest //= size
        coords.reverse()
        chosen = {dim: indexes[i][coords[i]] for i, dim in enumerate(order)}
        year = labels["CasR"][chosen["CasR"]]
        category_code = chosen["CZCOICOPRU"]
        household = chosen["EKAKTIOCD1"]
        rows.append({
            "id": f"CZ-SRU-{household}-{category_code}-{year}",
            "geo": labels["Uz0"][chosen["Uz0"]],
            "year": year,
            "category_code": category_code,
            "category": labels["CZCOICOPRU"][category_code],
            "household": labels["EKAKTIOCD1"][household],
            "statistic": statistic,
            "value": value,
            "unit": unit_symbol,
            "source": "csu-sru",
            "table": data["label"],
            "source_url": data["href"],
            "authority": "Český statistický úřad",
            "text_language": "cs",
        })

print("rows", len(rows), "ids", len({row["id"] for row in rows}), flush=True)
for row in rows:
    if row["year"] == "2025" and row["category_code"] in {"0", "01"}:
        print(row["household"], row["category"], row["value"], flush=True)
path = ROOT / "cz_sru.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as handle:
    for row in rows:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
