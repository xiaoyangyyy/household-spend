import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://andmed.stat.ee/api/v1/en/stat/sotsiaalelu/leibkonnad/leibkonna-eelarve/aasta-kulutused/LE201.PX"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=40) as resp:
    obj = json.loads(resp.read().decode("utf-8"))
print(obj.get("title"), flush=True)
for var in obj.get("variables", []):
    print(var.get("code"), var.get("text"), "n", len(var.get("values", [])))
    for code, label in list(zip(var.get("values", []), var.get("valueTexts", [])))[:6]:
        print(" ", code, str(label)[:90])
    if len(var.get("values", [])) > 6:
        print("  ...", var["values"][-1], str(var["valueTexts"][-1])[:70])
