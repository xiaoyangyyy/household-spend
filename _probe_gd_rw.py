# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
KEYS = ("household", "hies", "hbs", "expenditure", "budget", "consumption", "living", "eicv", "poverty", "pdf", "enquete", "survey")
URLS = [
    "https://stats.gov.gd/robots.txt",
    "https://stats.gov.gd/subjects/living-conditions-and-poverty/",
    "https://stats.gov.gd/subjects/housing-and-household/",
    "https://statistics.gov.rw/robots.txt",
    "https://statistics.gov.rw/statistical-publications/",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        body = response.read(400000)
        return response.status, response.geturl(), body


for url in URLS:
    print("URL", url, flush=True)
    try:
        status, final, body = fetch(url)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    print(" ", status, final, len(body), flush=True)
    if url.endswith("robots.txt"):
        print(text[:600], flush=True)
        continue
    for href, label in HREF.findall(text):
        label = re.sub(r"<[^>]+>", " ", label)
        label = re.sub(r"\s+", " ", label).strip()
        blob = (href + " " + label).lower()
        if any(key in blob for key in KEYS):
            print("  ", href[:160], "|", label[:120], flush=True)
