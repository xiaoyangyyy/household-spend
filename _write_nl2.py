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
BASE = "https://opendata.cbs.nl/ODataApi/odata/85420NED"
FEED = "https://opendata.cbs.nl/ODataFeed/OData/85420NED"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=90) as resp:
        return json.loads(resp.read().decode("utf-8"))


cats = {row["Key"].strip(): row["Title"] for row in get(BASE + "/Bestedingscategorieen")["value"]}
homes = {row["Key"].strip(): row["Title"] for row in get(BASE + "/KenmerkenHuishoudens")["value"]}
print("dims", len(cats), len(homes), flush=True)
raw = []
skip = 0
seen = set()
while True:
    url = f"{FEED}/TypedDataSet?$top=10000&$skip={skip}&$format=json"
    page = get(url)["value"]
    if not page:
        break
    first = page[0]["ID"]
    if first in seen:
        break
    seen.add(first)
    raw.extend(page)
    print("page", skip, len(page), "total", len(raw), flush=True)
    if len(page) < 10000:
        break
    skip += 10000

existing = [json.loads(line) for line in (ROOT / "nl_hbs.jsonl").read_text(encoding="utf-8").splitlines()]
national = next(r for r in existing if r["category_code"] == "CPI010000" and r["year"] == "2020" and r["unit"] == "%")
rows = []
skipped = 0
for item in raw:
    if item["KenmerkenHuishoudens"].strip() == "1050010":
        continue
    value = item["Bestedingsaandeel_1"]
    if value is None or value == "" or value == ".":
        skipped += 1
        continue
    code = item["Bestedingscategorieen"].strip()
    home = item["KenmerkenHuishoudens"].strip()
    year = item["Perioden"][:4]
    rows.append({
        "id": f"NL-BO-{code}-{home}-{year}-S",
        "geo": "Nederland",
        "year": year,
        "household": homes[home],
        "category_code": code,
        "category": cats[code],
        "statistic": "Bestedingsaandeel",
        "value": value,
        "unit": "%",
        "source": "cbs-bo",
        "table": "85420NED",
        "source_url": FEED,
        "authority": "Centraal Bureau voor de Statistiek",
        "text_language": "nl",
    })

check = next(item for item in raw if item["Bestedingscategorieen"].strip() == "CPI010000" and item["KenmerkenHuishoudens"].strip() == "1050010" and item["Perioden"].startswith("2020"))
print("national share", national["value"], "table share", check["Bestedingsaandeel_1"], flush=True)
print("extra", len(rows), "ids", len({r["id"] for r in rows}), "skipped", skipped, flush=True)
single = next(r for r in rows if r["household"] == "Type: Eenpersoonshuishouden" and r["category_code"] == "CPI010000" and r["year"] == "2020")
print("one-person food share", single["value"], flush=True)
all_rows = existing + rows
if len({r["id"] for r in all_rows}) != len(all_rows):
    raise SystemExit("duplicate ids")
path = ROOT / "nl_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in all_rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", len(all_rows), flush=True)
