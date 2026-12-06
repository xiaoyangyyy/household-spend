# -*- coding: utf-8 -*-
import gzip
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://statistics.gov.sb/category/statistics/demographic-statistics/household-income-and-expenditure-survey/",
    "https://statistics.gov.sb/sinso-and-world-bank-release-hies-2024-2025-and-poverty-analysis-reports/",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity"})
    with OPENER.open(request, timeout=30) as response:
        raw = response.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", "replace")


for url in URLS:
    print("URL", url, flush=True)
    try:
        html = fetch(url)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    print(" ", len(html), flush=True)
    for href, label in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label)).strip()
        blob = (href + " " + label).lower()
        if any(key in blob for key in (".pdf", "hies", "expenditure", "report", "table", "download", "poverty")):
            if "newsletter" in blob or "facebook" in blob or "worldbank.org/mpi" in blob:
                continue
            print(" ", href[:200], "|", label[:110], flush=True)
