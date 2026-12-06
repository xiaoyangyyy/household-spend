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


for name, lang in (("food", "en"), ("bread", "en"), ("per person", "en"), ("żywność", "pl"), ("gospodarstwa domowe", "pl")):
    url = "https://bdl.stat.gov.pl/api/v1/variables/search?format=json&page-size=8&lang=" + lang + "&name=" + urllib.request.quote(name)
    obj = get(url)
    print("==", name, obj.get("totalRecords"), flush=True)
    for item in obj.get("results", [])[:6]:
        parts = [item.get(k) for k in ("n1", "n2", "n3", "n4", "n5") if item.get(k)]
        print(item.get("id"), item.get("subjectId"), item.get("measureUnitName"), " | ".join(parts)[:170])
