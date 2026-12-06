# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPRedirectHandler(),
    urllib.request.HTTPSHandler(context=CTX),
)
URLS = [
    "https://www.cbs.cw/",
    "https://stat.gl/",
    "https://www.estadistica.ad/",
    "https://www.imsee.mc/",
    "https://www.statistikportal.li/",
    "https://stats.gov.bb/",
]
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=15) as response:
            raw = response.read(350000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), response.geturl()[:160], flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:140], flush=True)
    shown = 0
    for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
        low = href.lower()
        if any(key in low for key in (
            "budget", "household", "expenditure", "consum", "menage", "hies",
            "gasto", "despesa", "uitgave", "besteding", "forbrug", "hushold",
        )):
            print(" ", href[:220], flush=True)
            shown += 1
            if shown >= 15:
                break
    if shown == 0:
        print("  none", flush=True)
