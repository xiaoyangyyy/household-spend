# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.stat.gov.kg/en/statistics/download/dynamic/534/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
out = Path(r"D:\555\household-spend\_probe\next_kg_exp.html")
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print("OK", response.status, len(body), response.geturl(), flush=True)
    out.write_bytes(body)
text = body.decode("utf-8", errors="replace")
for href in sorted(set(re.findall(r'href="([^"]+)"', text))):
    low = href.lower()
    if any(token in low for token in ("xls", "csv", "pdf", "download", "file", "media")):
        print(href[:200], flush=True)
