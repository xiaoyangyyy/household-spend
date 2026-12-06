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
        raw = response.read(240000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return response.status, raw.decode("utf-8", "replace")


print("URL nauru", flush=True)
try:
    status, html = fetch("https://stats.gov.nr/")
    print(" ", status, len(html), flush=True)
    hrefs = []
    for href in re.findall(r'href=["\']([^"\']+)["\']', html, re.I):
        if any(skip in href for skip in ("wp-content", "wp-json", "xmlrpc", ".css", ".js", "#", "feed")):
            continue
        hrefs.append(href)
    print(" hrefs", len(hrefs), flush=True)
    for href in hrefs[:25]:
        print(" ", href[:160], flush=True)
except Exception as error:
    print(" ", type(error).__name__, str(error)[:150], flush=True)

URLS = [
    "https://www.mfem.gov.ck/",
    "https://www.palau.gov.pw/",
    "https://www.finance.gov.sb/",
    "https://stats.gov.nr/statistics/",
]
for url in URLS:
    print("URL", url, flush=True)
    try:
        status, html = fetch(url)
        print(" ", status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:150], flush=True)
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:120], flush=True)
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in ("hies", "expend", "income", "household", "survey", "statistic", "census", "budget", "social")):
            continue
        if "wp-admin" in href or href.startswith("#"):
            continue
        print(" ", href[:150], "|", label[:90], flush=True)
        shown += 1
        if shown >= 10:
            break
    if shown == 0:
        print("  none", flush=True)
