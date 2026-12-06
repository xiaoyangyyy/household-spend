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
    "https://statisticsmaldives.gov.mv/hies-2019/",
    "https://statisticsmaldives.gov.mv/household-income-expenditure-survey-2016/",
    "https://statisticsmaldives.gov.mv/hies-2009-2010/",
    "https://statisticsmaldives.gov.mv/hies-2002-2003-2/",
]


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
    seen = set()
    for href in HREF.findall(text):
        low = href.lower()
        if href in seen:
            continue
        if any(key in low for key in (".pdf", ".xlsx", ".xls", "expend", "table", "report")):
            seen.add(href)
            print(" ", href[:220], flush=True)
    print("---", flush=True)
