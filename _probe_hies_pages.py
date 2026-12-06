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
    "https://statisticsmaldives.gov.mv/hies/",
    "https://cso.gov.tt/household-budgetary-survey-hbs/",
    "https://www.cas.gov.lb/population-social-conditions/expenditure-on-goods-and-services/",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(500000).decode("utf-8", "replace"), response.geturl()


for url in URLS:
    try:
        text, final = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    print("PAGE", final, len(text), flush=True)
    seen = set()
    for href in HREF.findall(text):
        if href in seen:
            continue
        seen.add(href)
        low = href.lower()
        if any(key in low for key in (".pdf", ".xlsx", ".xls", "hies", "hbs", "expend", "table", "publication", "report")):
            print(" ", href[:240], flush=True)
    print("---", flush=True)
