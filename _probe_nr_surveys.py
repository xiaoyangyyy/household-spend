# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://stats.gov.nr/category/surveys/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
try:
    with OPENER.open(request, timeout=18) as response:
        html = response.read(180000).decode("utf-8", "replace")
        print("status", response.status, len(html), flush=True)
except Exception as error:
    print(type(error).__name__, str(error)[:160], flush=True)
    html = ""
for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("hies", "income", "expend", "household", "survey", "pdf", "living")):
        print(href[:160], "|", label[:100], flush=True)
