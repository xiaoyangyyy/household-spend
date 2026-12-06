import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://lustat.statec.lu/rest/dataflow/LU1/DSD_EBM@DF_C1305?references=all"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=60) as resp:
    obj = json.loads(resp.read().decode("utf-8"))
print("keys", list(obj.keys())[:8], flush=True)
refs = obj.get("references", {})
print("refs", len(refs), flush=True)
for urn, item in refs.items():
    kind = urn.split("=")[0].split(".")[-1]
    name = item.get("name")
    if isinstance(name, dict):
        name = name.get("en") or next(iter(name.values()), "")
    print(kind, item.get("id"), str(name)[:100])
