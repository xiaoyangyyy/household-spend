# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://stats.gov.nr/statistics/social-statistics/",
    "https://stats.gov.nr/category/surveys/",
    "https://www.palaugov.pw/mof",
]
KEYS = ("hies", "income", "expend", "household", "survey", "budget", "census", "pdf", "social", "living", "poverty")
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=18) as response:
            raw = response.read(220000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:150], flush=True)
        continue
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in KEYS):
            continue
        if any(skip in href for skip in ("wp-admin", "xmlrpc", "#")):
            continue
        print(" ", href[:155], "|", label[:100], flush=True)
        shown += 1
        if shown >= 14:
            break
    if shown == 0:
        print("  none", flush=True)
