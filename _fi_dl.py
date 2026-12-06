import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
body = {
    "query": [
        {"code": "timeperiod_y", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "coicop_46_20231201", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "alue_23_20240101", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "contentscode", "selection": {"filter": "item", "values": ["kulu_kt_hk_1_1"]}},
    ],
    "response": {"format": "json-stat2"},
}
url = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/ktutk/14q8.px"
req = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"},
)
dest = Path(r"D:\555\household-spend\_probe\fi_14q8.json")
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
print(obj.get("id"), obj.get("size"), obj.get("label", "")[:120], flush=True)
value = obj.get("value")
if isinstance(value, list):
    print("values", len(value), "nulls", sum(v is None for v in value), flush=True)
elif isinstance(value, dict):
    print("values", len(value), flush=True)
