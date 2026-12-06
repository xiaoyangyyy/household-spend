# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.gbosdata.org/downloads/137-ihs-2015-2016"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
out = Path(r"D:\555\household-spend\_probe\next_gm_ihs2015.html")
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print(response.status, len(body), flush=True)
    out.write_bytes(body)
html = body.decode("utf-8", "replace")
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if "downloads-file" in href or re.search(r"ihs|poverty|expend|report|survey", t, re.I):
        if href.startswith("/downloads-file") or "IHS" in t or "Poverty" in t or "Report" in t:
            print(t[:140], "=>", href[:200])
