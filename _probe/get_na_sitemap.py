# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://nsa.org.na/sitemap.xml"
req = urllib.request.Request(url, headers={"User-Agent": UA})
out = Path(r"D:\555\household-spend\_probe\na_sitemap.xml")
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print(response.status, len(body), flush=True)
    out.write_bytes(body)
text = body.decode("utf-8", "replace")
locs = [line.strip() for line in text.splitlines() if "<loc>" in line.lower()]
print("locs", len(locs), flush=True)
for line in locs:
    low = line.lower()
    if any(word in low for word in ("nhies", "household", "expend", "income", "survey", "publication")):
        print(line)
