# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read().decode("utf-8", "replace")
for match in re.finditer(r"<form[^>]*>", html, flags=re.I):
    print(match.group()[:500], flush=True)
print("--- ashx ---", flush=True)
for match in re.findall(r"[^\"']+\.ashx[^\"']*", html):
    print(match[:300], flush=True)
