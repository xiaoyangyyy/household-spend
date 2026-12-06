# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://zimstat.co.zw/",
    "https://www.nigerianstat.gov.ng/",
    "https://statinja.gov.jm/",
    "https://www.ine.gov.py/",
]
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
KEYS = ("expend", "hies", "hbs", "budget", "consumption", "living", "gasto", "consumo", "household", "ingreso", "survey", "pices", "nlss", "jslc", "eph")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=20) as response:
        return response.read(400000).decode("utf-8", "replace"), response.geturl()


for url in URLS:
    try:
        text, final = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    print("PAGE", final, flush=True)
    seen = set()
    for href in HREF.findall(text):
        low = href.lower()
        if any(key in low for key in KEYS) and href not in seen:
            seen.add(href)
            print(" ", href[:180], flush=True)
    print("links", len(seen), flush=True)
