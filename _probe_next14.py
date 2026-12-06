# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
URLS = [
    "https://hagstova.fo/fo",
    "https://stats.gov.fm/",
    "https://www.statistica.sm/",
    "https://www.gov.je/",
]


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=20) as response:
            body = response.read(300000)
            final = response.geturl()
            print(" ", response.status, final, len(body), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    print(" TITLE", clean(title.group(1))[:120] if title else "", flush=True)
    seen = set()
    count = 0
    for href, raw in HREF.findall(text):
        label = clean(raw)
        if not label or href in seen:
            continue
        seen.add(href)
        if len(label) < 3:
            continue
        print("  ", href[:140], "|", label[:80], flush=True)
        count += 1
        if count >= 25:
            break
