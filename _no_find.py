import json
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html,*/*"})
    with OPENER.open(req, timeout=60) as resp:
        data = resp.read()
        print(resp.status, len(data), url[:90], flush=True)
    return data

query = urllib.parse.quote("household consumption expenditure")
url = "https://data.ssb.no/api/v0/en/table/?query=" + query
try:
    data = get(url)
    Path(r"D:\555\household-spend\_probe\no_tables.json").write_bytes(data)
    obj = json.loads(data.decode("utf-8"))
    print(type(obj).__name__, len(obj) if hasattr(obj, "__len__") else "")
    rows = obj if isinstance(obj, list) else obj.get("tables") or obj.get("data") or []
    if isinstance(obj, dict):
        print(list(obj)[:12])
    for item in (rows[:12] if isinstance(rows, list) else []):
        if isinstance(item, dict):
            print(item.get("id") or item.get("tableId"), str(item.get("title") or item.get("text") or "")[:120])
        else:
            print(str(item)[:120])
except Exception as exc:
    print("ssb", type(exc).__name__, str(exc)[:220], flush=True)
