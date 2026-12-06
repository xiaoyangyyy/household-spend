import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://tablebuilder.singstat.gov.sg/api/table/tabledata/D10071?offset=0&limit=600"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
dest = Path(r"D:\555\household-spend\_probe\sg_hes.json")
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
dest.write_bytes(data)
obj = json.loads(data.decode("utf-8"))
rows = obj["Data"]["row"]
print("rows", len(rows), "limit", obj["Data"].get("limit"), flush=True)
print(rows[0]["rowText"], rows[-1]["rowText"])
