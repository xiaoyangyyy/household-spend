import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.nsi.bg/en/statistical-data/254"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
dest = Path(r"D:\555\household-spend\_probe\bg_254.html")
try:
    with OPENER.open(req, timeout=40) as resp:
        data = resp.read()
        print("OK", resp.status, len(data), flush=True)
    dest.write_bytes(data)
except Exception as exc:
    print("FAIL", type(exc).__name__, str(exc)[:140], flush=True)
