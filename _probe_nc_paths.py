# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.isee.nc/consommation-inflation"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    html = response.read(400000).decode("utf-8", "replace")
print("len", len(html), flush=True)
found = set()
for match in re.findall(r"/[a-z0-9][a-z0-9\-]{8,}", html, re.I):
    low = match.lower()
    if any(key in low for key in ("depense", "dépense", "budget", "consomm", "coicop", "menage")):
        found.add(match)
for item in sorted(found):
    print(item[:160], flush=True)
print("count", len(found), flush=True)
