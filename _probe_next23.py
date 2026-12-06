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
        raw = response.read(180000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return raw.decode("utf-8", "replace")


print("CK", flush=True)
try:
    html = fetch("https://www.mfem.gov.ck/")
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html, re.I)
    print(" hrefs", len(hrefs), flush=True)
    for href in hrefs:
        if any(skip in href for skip in (".css", ".js", "#", "wp-content", "xmlrpc")):
            continue
        print(" ", href[:150], flush=True)
except Exception as error:
    print(type(error).__name__, str(error)[:140], flush=True)

for url in (
    "https://www.doc.as.gov/",
    "https://www.palaugov.pw/executive-branch/ministries/finance/",
):
    print("URL", url, flush=True)
    try:
        html = fetch(url)
        print(" ", len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:140], flush=True)
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:100], flush=True)
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in ("statistic", "census", "survey", "hies", "expend", "income", "household", "economic", "budget", "planning")):
            continue
        print(" ", href[:140], "|", label[:80], flush=True)
        shown += 1
        if shown >= 12:
            break
    if shown == 0:
        print("  none", flush=True)
