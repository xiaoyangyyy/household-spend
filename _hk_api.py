import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
url = "https://www.censtatd.gov.hk/api/get.php?id=140-09006&lang=en&full_series=1"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,*/*"})
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
(OUT / "hk_hes.json").write_bytes(data)
obj = json.loads(data.decode("utf-8-sig"))
print(type(obj).__name__)
if isinstance(obj, dict):
    print(list(obj)[:30])
    for key, value in obj.items():
        if isinstance(value, list):
            print(key, "list", len(value))
            if value:
                print(json.dumps(value[0], ensure_ascii=False)[:500])
                if len(value) > 1:
                    print(json.dumps(value[1], ensure_ascii=False)[:500])
        elif isinstance(value, dict):
            print(key, "dict", list(value)[:12])
        else:
            print(key, str(value)[:200])
elif isinstance(obj, list):
    print("len", len(obj))
    print(json.dumps(obj[0], ensure_ascii=False)[:800])
