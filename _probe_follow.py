# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
URLS = [
    "https://statisticsmaldives.gov.mv/",
    "https://www.cas.gov.lb/",
    "https://www.inide.gob.ni/",
    "https://www.inec.gob.pa/",
    "https://cso.gov.tt/",
]
KEYS = ("hies", "expend", "household", "consumo", "gasto", "budget", "hbs", "income", "living", ".pdf")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(400000).decode("utf-8", "replace"), response.geturl()


for url in URLS:
    try:
        text, final = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    print("PAGE", final, len(text), flush=True)
    low = text.lower()
    for key in ("hies", "household income", "expenditure", "gasto", "consumo"):
        at = low.find(key)
        if at >= 0:
            print(" ", key, text[max(0, at - 80):at + 140].replace("\n", " ")[:220], flush=True)
    seen = set()
    for href in HREF.findall(text):
        if href in seen:
            continue
        seen.add(href)
        hlow = href.lower()
        if any(key in hlow for key in KEYS):
            print(" H", href[:220], flush=True)
    print("---", flush=True)
