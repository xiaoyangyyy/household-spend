# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://nsa.org.na/cms-media/api/media/file/p19dmrae8os57rbnfuvbrgoae1.pdf"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = Path(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
with OPENER.open(req, timeout=180) as response:
    body = response.read()
    print(response.status, len(body), response.headers.get("Content-Type"), body[:8], flush=True)
    if body[:4] == b"%PDF":
        out.write_bytes(body)
