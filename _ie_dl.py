import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/HBA01/JSON-stat/2.0/en"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
dest = Path(r"D:\555\household-spend\_probe\ie_hba01.json")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
print("id", obj.get("id"), "size", obj.get("size"), "label", obj.get("label"), flush=True)
for key in obj.get("id", []):
    dim = obj["dimension"][key]
    cat = dim["category"]
    labels = list(cat.get("label", {}).items())
    print(key, dim.get("label"), "n", len(labels), flush=True)
    for code, text in labels[:8]:
        print(" ", code, str(text)[:120])
    if len(labels) > 8:
        print("  ...", labels[-1][0], str(labels[-1][1])[:80])
value = obj.get("value")
if isinstance(value, dict):
    print("values", len(value), flush=True)
elif isinstance(value, list):
    print("values", len(value), "nulls", sum(v is None for v in value), flush=True)
