# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://stats.gov.nr/2014/07/10/hies-2012-13-analytical-report/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    html = response.read(250000).decode("utf-8", "replace")
print("len", len(html), flush=True)
for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
    if "pdf" in href.lower() or "download" in href.lower() or "hies" in (href + label).lower():
        if "wp-admin" in href or "{{" in href:
            continue
        print(href[:170], "|", label[:100], flush=True)
