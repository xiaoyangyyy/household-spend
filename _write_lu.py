import csv
import json
from pathlib import Path

ROOT = Path(r"D:\555\household-spend")
url = "https://lustat.statec.lu/rest/data/LU1,DSD_EBM@DF_C1305,1.0/EUR.EBM.A._T._T._T.._Z._Z._Z._Z?format=csvfilewithlabels"
text = (ROOT / "_probe" / "lu_c1305.csv").read_text(encoding="utf-8-sig")
rows = []
skipped = 0
statuses = {}
for rec in csv.reader(text.splitlines()):
    if not rec or rec[0] != "DATAFLOW":
        continue
    value = rec[28].strip()
    status = rec[32].strip()
    statuses[status] = statuses.get(status, 0) + 1
    if value == "":
        skipped += 1
        continue
    rows.append({
        "id": f"LU-C1305-{rec[16]}-{rec[26]}",
        "geo": "Luxembourg",
        "year": rec[26],
        "category_code": rec[16],
        "category": rec[17],
        "statistic": rec[7],
        "value": float(value) if "." in value else int(value),
        "unit": "EUR",
        "source": "statec-ebm",
        "table": "DF_C1305",
        "source_url": url,
        "authority": "STATEC",
        "text_language": "en",
    })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), "skipped", skipped, "status", statuses, flush=True)
years = sorted({r["year"] for r in rows})
print("years", years, flush=True)
for code in ("CP00", "CP01", "CP01111"):
    hit = [r for r in rows if r["category_code"] == code and r["year"] == years[-1]]
    if hit:
        print(years[-1], hit[0]["category"], hit[0]["value"], flush=True)
path = ROOT / "lu_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
