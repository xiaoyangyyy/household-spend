import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
queries = [
    "substringof('besteding',Title)",
    "substringof('consumptie',Title)",
    "substringof('COICOP',Title)",
    "substringof('huishouden',Title)",
]
for filt in queries:
    url = "https://opendata.cbs.nl/ODataCatalog/Tables?$filter=" + urllib.request.quote(filt) + "&$top=8&$format=json"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=40) as resp:
            obj = json.loads(resp.read().decode("utf-8"))
        print("==", filt, len(obj.get("value", [])), flush=True)
        for item in obj.get("value", [])[:8]:
            print(" ", item.get("Identifier"), (item.get("Title") or "")[:130])
    except Exception as exc:
        print("FAIL", filt, type(exc).__name__, str(exc)[:120], flush=True)
