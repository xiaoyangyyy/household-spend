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

urls = [
    "https://tablebuilder.singstat.gov.sg/api/table/tabledata/D10071?seriesNoORrowNo=1&offset=0&limit=1",
    "https://tablebuilder.singstat.gov.sg/api/table/tabledata/D10071?offset=0&limit=1",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=60) as resp:
            data = resp.read()
            print("OK", resp.status, len(data), flush=True)
            (OUT / "sg_sample.json").write_bytes(data)
            print(data[:800].decode("utf-8", errors="replace"))
            break
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:200], flush=True)
