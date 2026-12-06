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


for sid in ("P1870", "P1867"):
    sub = get(f"https://bdl.stat.gov.pl/api/v1/subjects/{sid}?format=json&lang=en")
    print("SUBJECT", sid, json.dumps(sub, ensure_ascii=False)[:500], flush=True)
    kids = get(f"https://bdl.stat.gov.pl/api/v1/subjects?parent-id={sid}&format=json&lang=en&page-size=100")
    print(" children", kids.get("totalRecords"), flush=True)
    for item in kids.get("results", [])[:30]:
        print(" ", item.get("id"), (item.get("name") or "")[:140])
