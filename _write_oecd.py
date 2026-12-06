import csv
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
src = ROOT / "_probe" / "oecd_xdc.csv"
url = (
    "https://sdmx.oecd.org/public/rest/data/"
    "OECD.SDD.NAD,DSD_NAMAIN10@DF_TABLE5_T501,1.0/"
    "A..S14.S1.P31DC._Z._Z..XDC.V.N.T0117"
    "?startPeriod=2000&endPeriod=2023"
    "&dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
)
rows = []
status = {}
years = set()
areas = set()
cats = set()
with src.open(encoding="utf-8-sig", newline="") as fh:
    reader = csv.DictReader(fh)
    for row in reader:
        raw = (row.get("OBS_VALUE") or "").strip()
        if not raw:
            continue
        value = float(raw)
        geo = row["REF_AREA"]
        name = row["Reference area"]
        code = row["EXPENDITURE"]
        year = row["TIME_PERIOD"]
        years.add(year)
        areas.add((geo, name))
        cats.add((code, row["Expenditure"]))
        status[row.get("Observation status", "")] = status.get(row.get("Observation status", ""), 0) + 1
        item = {
            "id": f"OECD-COICOP-{geo}-{code}-{year}",
            "geo": geo,
            "geo_name": name,
            "year": year,
            "coicop": code,
            "category": row["Expenditure"],
            "value": value,
            "unit": row["Unit of measure"],
            "unit_multiplier": row["Unit multiplier"],
            "currency": row["Currency"],
            "currency_code": row["CURRENCY"],
            "price_base": row["Price base"],
            "transaction": row["Transaction"],
            "table": row["Table identifier"],
            "source": "oecd-namain",
            "table_id": "DSD_NAMAIN10@DF_TABLE5_T501",
            "source_url": url,
            "authority": "OECD",
            "text_language": "en",
        }
        if row.get("Observation status") and row["Observation status"] != "Normal value":
            item["observation_status"] = row["Observation status"]
        rows.append(item)

rows.sort(key=lambda r: (r["geo"], r["coicop"], r["year"]))
ids = {r["id"] for r in rows}
print("rows", len(rows), "ids", len(ids), "areas", len(areas), "cats", len(cats), flush=True)
print("years", min(years), max(years), len(years), flush=True)
print("status", status, flush=True)
print("areas", sorted(name for _, name in areas), flush=True)
food = [r for r in rows if r["geo"] == "FIN" and r["coicop"] == "CP01" and r["year"] == "2022"]
print("fin food", food, flush=True)
print("cat sample", sorted(cats)[:8], flush=True)
path = ROOT / "oecd_coicop.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
