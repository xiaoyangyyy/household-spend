import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
src = ROOT / "_probe" / "es_epf.csv"
rows = []
odd = Counter()
units = {
    "Gasto medio por hogar": "EUR",
    "Gasto medio por persona": "EUR",
    "Gasto medio por unidad de consumo": "EUR",
    "Distribución porcentual": "%",
}


def number(text):
    text = text.strip().replace(" ", "")
    if text in {"", "..", ".", "-", "–"}:
        return None
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    elif text.count(".") > 1:
        text = text.replace(".", "")
    elif text.count(".") == 1:
        left, right = text.split(".")
        if len(right) == 3 and left.isdigit():
            text = left + right
    return float(text)


with src.open(encoding="utf-8-sig", newline="") as fh:
    reader = csv.DictReader(fh, delimiter="\t")
    print("fields", reader.fieldnames, flush=True)
    for row in reader:
        label = row["Códigos de gasto (5 dígitos COICOP 2018/EPF)"].strip()
        kind = row["Tipo de gasto"].strip()
        statistic = row["Gastos medios y distribución porcentual"].strip()
        year = row["Periodo"].strip()
        value = number(row["Total"])
        if value is None:
            odd[row["Total"].strip() or "empty"] += 1
            continue
        if label == "Total":
            code, name = "Total", "Total"
        elif " T " in label:
            code, name = label.split(" T ", 1)
            name = name.strip()
        else:
            odd["name:" + label[:40]] += 1
            continue
        if statistic not in units:
            odd["stat:" + statistic] += 1
            continue
        kind_code = {"Gasto total": "T", "Gasto monetario": "M"}[kind]
        stat_code = {
            "Gasto medio por hogar": "H",
            "Gasto medio por persona": "P",
            "Gasto medio por unidad de consumo": "U",
            "Distribución porcentual": "D",
        }[statistic]
        rows.append({
            "id": f"ES-EPF-{code}-{kind_code}-{stat_code}-{year}",
            "geo": "España",
            "year": year,
            "category_code": code,
            "category": name,
            "expenditure_type": kind,
            "statistic": statistic,
            "value": value,
            "unit": units[statistic],
            "source": "ine-epf",
            "table": "75006",
            "source_url": "https://www.ine.es/jaxiT3/files/t/csv_bd/75006.csv",
            "authority": "Instituto Nacional de Estadística",
            "text_language": "es",
        })

print("odd", odd.most_common(8), flush=True)
print("rows", len(rows), "ids", len({r["id"] for r in rows}), flush=True)
total = next(r for r in rows if r["category_code"] == "Total" and r["year"] == "2025" and r["expenditure_type"] == "Gasto total" and r["statistic"] == "Gasto medio por hogar")
print("total", total["value"], flush=True)
cereal = [r for r in rows if "Cereales" in r["category"] and r["year"] == "2025" and r["expenditure_type"] == "Gasto total" and r["statistic"] == "Gasto medio por hogar"]
print("cereal", cereal[:2], flush=True)
path = ROOT / "es_epf.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
