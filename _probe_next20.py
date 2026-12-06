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
        raw = response.read(220000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return response.status, raw.decode("utf-8", "replace")


for url in ("https://nauru.prism.spc.int/", "https://niue.prism.spc.int/"):
    print("URL", url, flush=True)
    try:
        status, html = fetch(url)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:140], flush=True)
        continue
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html, re.I)
    print(" ", status, "hrefs", len(hrefs), flush=True)
    shown = 0
    for href in hrefs:
        if href.startswith("#") or any(skip in href for skip in ("wp-content", "wp-json", "xmlrpc", ".css", ".js", "font")):
            continue
        print(" ", href[:160], flush=True)
        shown += 1
        if shown >= 20:
            break

URLS = [
    "https://www.palaugov.pw/executive-branch/ministries/",
    "https://www.nso.gov.pg/",
    "https://statistics-suriname.org/",
    "https://statinja.gov.jm/",
    "https://sib.org.bz/",
]
KEYS = ("hies", "hbs", "expend", "income", "household", "budget", "survey", "gasto", "consum", "statistic", "census", "social")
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
        if not any(key in blob for key in KEYS):
            continue
        if "wp-admin" in href:
            continue
        print(" ", href[:150], "|", label[:90], flush=True)
        shown += 1
        if shown >= 12:
            break
    if shown == 0:
        print("  no keyword links", flush=True)
