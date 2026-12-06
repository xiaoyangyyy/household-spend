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


attrs = get("https://bdl.stat.gov.pl/api/v1/attributes?format=json&lang=en")
print(type(attrs), flush=True)
if isinstance(attrs, dict):
    rows = attrs.get("results", attrs.get("value", []))
    print(list(attrs.keys())[:8], "n", len(rows) if isinstance(rows, list) else "")
    print(json.dumps(rows[:8] if isinstance(rows, list) else attrs, ensure_ascii=False)[:800])
else:
    print(json.dumps(attrs[:8], ensure_ascii=False)[:800])

vars_pl = get("https://bdl.stat.gov.pl/api/v1/variables?subject-id=P1870&format=json&lang=pl&page-size=20")
for item in vars_pl["results"]:
    print(item["id"], item.get("measureUnitName"), item.get("n1"))
