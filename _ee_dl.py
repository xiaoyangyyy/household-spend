import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://andmed.stat.ee/api/v1/en/stat/sotsiaalelu/leibkonnad/leibkonna-eelarve/aasta-kulutused/LE201.PX"
body = {
    "query": [
        {"code": "Aasta", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "Näitaja", "selection": {"filter": "item", "values": ["1", "2"]}},
        {"code": "Kulutuste liik", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "Asustusüksuse liik", "selection": {"filter": "all", "values": ["*"]}},
    ],
    "response": {"format": "json-stat2"},
}
req = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"User-Agent": UA, "Content-Type": "application/json"},
)
dest = Path(r"D:\555\household-spend\_probe\ee_le201.json")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
print(obj.get("id"), obj.get("size"), flush=True)
value = obj["value"]
print("values", len(value), "nulls", sum(v is None for v in value), flush=True)
