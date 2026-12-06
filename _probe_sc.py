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
    "https://www.nbs.gov.sc/robots.txt",
    "https://www.nbs.gov.sc/statistics/census-and-survey",
]


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            body = response.read(400000)
            print(" ", response.status, response.geturl(), len(body), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    if url.endswith("robots.txt"):
        for line in text.splitlines():
            if "disallow" in line.lower() or line.lower().startswith("user-agent"):
                print(" ", line[:140], flush=True)
        continue
    shown = 0
    for href, raw in HREF.findall(text):
        label = clean(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in ("household", "hbs", "hies", "expenditure", "budget", "consumption", "survey", "pdf", "living", "income")):
            print(" ", href[:190], "|", label[:110], flush=True)
            shown += 1
            if shown >= 30:
                break
    if shown == 0:
        print("  no keyword links", flush=True)
