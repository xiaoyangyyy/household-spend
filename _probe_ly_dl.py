# -*- coding: utf-8 -*-
import ssl
import urllib.parse
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://bsc.ly/wp-content/uploads/2023/12/" + urllib.parse.quote("موقع-1-3.pdf")
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\ly_hies2022.pdf")
with OPENER.open(request, timeout=90) as response:
    body = response.read()
    print(response.status, len(body), body[:8], flush=True)
if body[:4] == b"%PDF":
    dest.write_bytes(body)
    print("saved", dest.stat().st_size, flush=True)
