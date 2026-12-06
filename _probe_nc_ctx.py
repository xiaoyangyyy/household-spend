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
with OPENER.open(request, timeout=25) as response:
    html = response.read(500000).decode("utf-8", "replace")
print("len", len(html), flush=True)
for key in ("bdf2019-depenses-monetaires-detaillees", "bdf2019-depenses-monetaires-agregrees", "bdf2019-depenses-monetaires", "bdf2019-autoconsommation"):
    index = html.find(key)
    print("====", key, index, flush=True)
    if index >= 0:
        print(html[max(0, index - 220): index + 280].replace("\n", " ")[:520], flush=True)
