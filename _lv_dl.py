import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://data.stat.gov.lv/api/v1/en/OSP_PUB/POP/MB/MBI/MBI151"
body = {
    "query": [
        {"code": "AREA", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "ECOICOP_V2", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "ContentsCode", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "TIME", "selection": {"filter": "all", "values": ["*"]}},
    ],
    "response": {"format": "json-stat2"},
}
req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"User-Agent": UA, "Content-Type": "application/json"})
dest = Path(r"D:\555\household-spend\_probe\lv_mbi151.json")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
print(obj.get("id"), obj.get("size"), flush=True)
value = obj["value"]
print("values", len(value), "nulls", sum(v is None for v in value), flush=True)
