# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(url, accept="text/html"):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0", "Accept": accept},
    )
    with OPENER.open(request, timeout=18) as response:
        raw = response.read(280000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return response.status, raw.decode("utf-8", "replace")


def links(html, keys, limit=18):
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if keys and not any(key in blob for key in keys):
            continue
        if any(skip in href for skip in ("wp-admin", "xmlrpc", "#")):
            continue
        print(" ", href[:155], "|", label[:100], flush=True)
        shown += 1
        if shown >= limit:
            break
    if shown == 0:
        print("  none", flush=True)


pages = [
    ("https://niuestatistics.nu/census/other-surveys/", ("survey", "hies", "income", "expend", "household", "pdf", "report", "budget")),
    ("https://niuestatistics.nu/category/economic/", ("hies", "income", "expend", "household", "pdf", "survey", "consum")),
    ("https://niuestatistics.nu/documents-library/", ("hies", "income", "expend", "household", "pdf", "survey", "budget")),
    ("https://stats.gov.nr/", ("hies", "income", "expend", "household", "survey", "census", "publication", "social")),
]
for url, keys in pages:
    print("URL", url, flush=True)
    try:
        status, html = fetch(url)
        print(" ", status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:150], flush=True)
        continue
    links(html, keys)

print("URL palau ministries", flush=True)
try:
    status, html = fetch("https://www.palaugov.pw/executive-branch/ministries/")
    print(" ", status, flush=True)
    links(html, ("financ", "budget", "plan", "statistic", "ministr"), 20)
except Exception as error:
    print(" ", type(error).__name__, str(error)[:150], flush=True)
