import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


page = 0
total = None
n = 0
while True:
    obj = get(f"https://bdl.stat.gov.pl/api/v1/variables?subject-id=P1870&format=json&lang=en&page-size=100&page={page}")
    if total is None:
        total = obj.get("totalRecords")
        print("total", total, flush=True)
    rows = obj.get("results", [])
    if not rows:
        break
    for item in rows:
        parts = [item.get(k) for k in ("n1", "n2", "n3", "n4", "n5") if item.get(k)]
        print(item.get("id"), item.get("measureUnitName"), item.get("level"), " | ".join(parts)[:180])
        n += 1
    if n >= total:
        break
    page += 1
print("listed", n, flush=True)
