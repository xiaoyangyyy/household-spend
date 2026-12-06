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
    "https://vnso.gov.vu/index.php/en/census-and-surveys/survey-reports",
    "https://vnso.gov.vu/index.php/en/",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(800000).decode("utf-8", "replace"), response.geturl()


for url in URLS:
    text, final = fetch(url)
    print("PAGE", final, len(text), flush=True)
    low = text.lower()
    for key in ("hies", "household income", "expenditure"):
        at = low.find(key)
        print(" key", key, at, flush=True)
        if at >= 0:
            print(text[max(0, at - 120):at + 180].replace("\n", " "), flush=True)
    print("HREFS", flush=True)
    seen = set()
    for href in HREF.findall(text):
        if href in seen:
            continue
        seen.add(href)
        if "survey" in href.lower() or "hies" in href.lower() or href.lower().endswith(".pdf"):
            print(" ", href[:240], flush=True)
    print("---", flush=True)
