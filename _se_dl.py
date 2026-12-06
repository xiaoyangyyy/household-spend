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
        {"code": "Hushallstyp", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "Utgiftsslag", "selection": {"filter": "all", "values": ["*"]}},
        {"code": "ContentsCode", "selection": {"filter": "item", "values": ["0000043B", "0000001E"]}},
        {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
    ],
    "response": {"format": "json-stat2"},
}
url = "https://api.scb.se/OV0104/v1/doris/en/ssd/HE/HE0201/HE0201D/HUThush"
req = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"User-Agent": UA, "Content-Type": "application/json"},
)
dest = Path(r"D:\555\household-spend\_probe\se_hbs.json")
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
print(obj.get("id"), obj.get("size"), flush=True)
value = obj["value"]
print("values", len(value), "nulls", sum(v is None for v in value) if isinstance(value, list) else "dict", flush=True)
