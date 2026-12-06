# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://ec.europa.eu/eurostat/api/dissemination/catalogue/toc/txt?lang=en"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/plain"})
out = Path(r"D:\555\household-spend\_probe\eu_toc.txt")
try:
    with OPENER.open(req, timeout=60) as response:
        body = response.read()
        print("OK", response.status, len(body), flush=True)
        out.write_bytes(body)
except Exception as exc:
    print("FAIL", type(exc).__name__, flush=True)
    raise SystemExit(0)
text = out.read_text(encoding="utf-8", errors="replace")
for line in text.splitlines():
    low = line.lower()
    if "hbs_" in low or "household budget" in low:
        print(line[:220], flush=True)
