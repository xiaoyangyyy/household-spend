# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.ispf.pf/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=18) as response:
    html = response.read().decode("utf-8", "replace")
print("len", len(html), flush=True)
for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
    if href.startswith("#") or "javascript" in href:
        continue
    print(href[:160], flush=True)
