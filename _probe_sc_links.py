# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://www.nbs.gov.sc/statistics/census-and-survey",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
seen = set()
for href, raw in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip()
    if not label or href in seen:
        continue
    seen.add(href)
    if href.startswith("#") or "facebook" in href or "twitter" in href:
        continue
    print(href[:160], "|", label[:100], flush=True)
