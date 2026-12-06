# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.mfem.gov.ck/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    html = response.read(240000).decode("utf-8", "replace")
print("len", len(html), flush=True)
shown = 0
for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
    if not label or href.startswith("#"):
        continue
    print(href[:140], "|", label[:80], flush=True)
    shown += 1
    if shown >= 25:
        break
