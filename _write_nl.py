import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend")
URL = "https://opendata.cbs.nl/ODataApi/odata/83676NED"


def get(path):
    req = urllib.request.Request(URL + path, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


cats = {row["Key"].strip(): row["Title"] for row in get("/Bestedingscategorieen")["value"]}
raw = json.loads((ROOT / "_probe" / "nl_83676.json").read_text(encoding="utf-8"))["value"]
rows = []
skipped = 0
for item in raw:
    code = item["Bestedingscategorieen"].strip()
    year = item["Perioden"][:4]
    title = cats[code]
    for field, statistic, unit, kind in (
        ("GemiddeldBesteedBedrag_1", "Gemiddeld besteed bedrag", "EUR", "A"),
        ("Bestedingsaandeel_2", "Bestedingsaandeel", "%", "S"),
    ):
        value = item[field]
        if value is None or value == "" or value == ".":
            skipped += 1
            continue
        rows.append({
            "id": f"NL-BO-{code}-{year}-{kind}",
            "geo": "Nederland",
            "year": year,
            "household": "Particuliere huishoudens",
            "category_code": code,
            "category": title,
            "statistic": statistic,
            "value": value,
            "unit": unit,
            "source": "cbs-bo",
            "table": "83676NED",
            "source_url": URL,
            "authority": "Centraal Bureau voor de Statistiek",
            "text_language": "nl",
        })

print("rows", len(rows), "ids", len({r["id"] for r in rows}), "skipped", skipped, flush=True)
food = next(r for r in rows if r["category_code"] == "CPI010000" and r["year"] == "2020" and r["unit"] == "EUR")
rice = next(r for r in rows if r["category_code"] == "CPI011110" and r["year"] == "2020" and r["unit"] == "EUR")
total = next(r for r in rows if r["category_code"] == "T001112" and r["year"] == "2020" and r["unit"] == "EUR")
print("total", total["value"], "food", food["category"], food["value"], "rice", rice["category"], rice["value"], flush=True)
path = ROOT / "nl_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
