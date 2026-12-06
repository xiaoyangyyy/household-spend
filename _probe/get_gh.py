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
url = "https://statsghana.gov.gh/"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
out = Path(r"D:\555\household-spend\_probe\gh_home.html")
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print(response.status, len(body), response.geturl(), flush=True)
    out.write_bytes(body)
html = body.decode("utf-8", "replace")
seen = set()
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    key = (t[:80], href[:180])
    if key in seen:
        continue
    if re.search(r"glss|household|expend|living|poverty|survey|publication", t + " " + href, re.I):
        seen.add(key)
        print(t[:120], "=>", href[:220])
