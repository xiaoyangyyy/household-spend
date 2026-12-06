# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://stats.gov.nr/category/surveys/hies/",
    "https://stats.gov.nr/2026/04/10/nauru-2024-25-household-income-and-expenditure-survey-report-launched/",
    "https://stats.gov.nr/documents/",
]
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=20) as response:
            raw = response.read(350000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in ("pdf", "hies", "expend", "income", "household", "report", "download", "document")):
            continue
        if "wp-admin" in href or href.startswith("#"):
            continue
        print(" ", href[:170], "|", label[:110], flush=True)
        shown += 1
        if shown >= 20:
            break
    if shown == 0:
        print("  none", flush=True)
