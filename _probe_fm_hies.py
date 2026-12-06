# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://stats.gov.fm/robots.txt",
    "https://stats.gov.fm/",
    "https://stats.gov.fm/topics/social/",
]
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            body = response.read(400000).decode("utf-8", "replace")
            print(" ", response.status, len(body), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    if url.endswith("robots.txt"):
        for line in body.splitlines():
            if "disallow" in line.lower() or line.lower().startswith("user-agent"):
                print(" ", line[:140], flush=True)
        continue
    for href in re.findall(r'href=["\']([^"\']+)["\']', body, re.I):
        if "hies" in href.lower() or "household" in href.lower() or "expenditure" in href.lower():
            print(" ", href[:200], flush=True)
