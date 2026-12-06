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
SOURCE = "https://bdl.stat.gov.pl/api/v1/subjects/P1870?format=json&lang=pl"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


subject = get(SOURCE)
print("subject", subject.get("name"), flush=True)
attrs = {row["id"]: row for row in get("https://bdl.stat.gov.pl/api/v1/attributes?format=json&lang=en")["results"]}
variables = get("https://bdl.stat.gov.pl/api/v1/variables?subject-id=P1870&format=json&lang=pl&page-size=100")["results"]
rows = []
skipped = 0
for var in variables:
    unit = "PLN" if var.get("measureUnitName") == "zł" else var.get("measureUnitName")
    for level in (0, 2):
        data = get(f"https://bdl.stat.gov.pl/api/v1/data/by-variable/{var['id']}?format=json&unit-level={level}&page-size=50&lang=pl")
        print(var["id"], "level", level, data.get("totalRecords"), flush=True)
        for area in data.get("results", []):
            for cell in area.get("values", []):
                attr = attrs.get(cell.get("attrId"), {})
                if attr.get("name") != "value" or cell.get("val") is None:
                    skipped += 1
                    continue
                mark = (attr.get("symbol") or "").strip()
                row = {
                    "id": f"PL-HBS-{var['id']}-{area['id']}-{cell['year']}",
                    "geo": area["name"],
                    "year": cell["year"],
                    "category_code": str(var["id"]),
                    "category": var["n1"],
                    "value": cell["val"],
                    "unit": unit,
                    "source": "gus-bdl",
                    "table": "P1870",
                    "source_url": SOURCE,
                    "authority": "Główny Urząd Statystyczny",
                    "text_language": "pl",
                }
                if mark:
                    row["mark"] = mark
                rows.append(row)

print("rows", len(rows), "ids", len({r["id"] for r in rows}), "skipped", skipped, flush=True)
food = next(r for r in rows if r["category_code"] == "7739" and r["geo"] == "POLSKA" and r["year"] == "2024")
total = next(r for r in rows if r["category_code"] == "7737" and r["geo"] == "POLSKA" and r["year"] == "2024")
print("2024 total", total["value"], "food", food["value"], food.get("mark", ""), flush=True)
years = sorted({r["year"] for r in rows})
geos = sorted({r["geo"] for r in rows})
print("years", years[0], years[-1], len(years), "geos", len(geos), flush=True)
path = ROOT / "pl_hbs.jsonl"
with path.open("w", encoding="utf-8", newline="\n") as fh:
    for row in rows:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", path.name, flush=True)
