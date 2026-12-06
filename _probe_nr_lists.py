# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    with OPENER.open(request, timeout=18) as response:
        raw = response.read(300000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return raw.decode("utf-8", "replace")


print("ROBOTS", flush=True)
try:
    text = fetch("https://stats.gov.nr/robots.txt")
    print(text[:800], flush=True)
except Exception as error:
    print(type(error).__name__, str(error)[:150], flush=True)

for url in (
    "https://stats.gov.nr/statistics/social-statistics/",
    "https://stats.gov.nr/statistics/other-statistics/",
    "https://stats.gov.nr/category/surveys/",
):
    print("URL", url, flush=True)
    try:
        html = fetch(url)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:140], flush=True)
        continue
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        if not label or href.startswith("#") or "wp-content" in href or "xmlrpc" in href:
            continue
        if href.rstrip("/") in {
            "https://stats.gov.nr",
            "https://stats.gov.nr/statistics/social-statistics",
            "https://stats.gov.nr/statistics/other-statistics",
            "https://stats.gov.nr/category/surveys",
        }:
            continue
        print(" ", href[:140], "|", label[:90], flush=True)
        shown += 1
        if shown >= 18:
            break
    if shown == 0:
        print("  none", flush=True)
