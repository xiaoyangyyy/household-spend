# -*- coding: utf-8 -*-
import gzip
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://statistics.gov.sb/",
    headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity"},
)
with OPENER.open(request, timeout=30) as response:
    raw = response.read()
    print(response.status, response.headers.get("Content-Type"), response.headers.get("Content-Encoding"), len(raw), flush=True)
if raw[:2] == b"\x1f\x8b":
    raw = gzip.decompress(raw)
html = raw.decode("utf-8", "replace")
title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
print("TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:140] if title else "", flush=True)
shown = 0
for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"<[^>]+>", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("household", "hies", "expenditure", "budget", "consumption", "survey", "poverty", "pdf", "living")):
        print(href[:180], "|", label[:100], flush=True)
        shown += 1
        if shown >= 25:
            break
if shown == 0:
    print("no keyword links", len(html), flush=True)
    for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S)[:20]:
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label)).strip()
        print(href[:160], "|", label[:80], flush=True)
