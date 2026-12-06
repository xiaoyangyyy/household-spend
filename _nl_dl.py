import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://opendata.cbs.nl/ODataApi/odata/83676NED/TypedDataSet?$filter=Marges%20eq%20%27MW00000%27&$top=5000&$format=json"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
dest = Path(r"D:\555\household-spend\_probe\nl_83676.json")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
rows = obj.get("value", [])
print("rows", len(rows), "next", bool(obj.get("odata.nextLink")), flush=True)
print(rows[0], flush=True)
print(rows[1], flush=True)
