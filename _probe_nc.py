# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.isee.nc/consommation-inflation",
    "https://www.isee.nc/nos-publications-et-notre-actualite",
]
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=20) as response:
            html = response.read(250000).decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:150], flush=True)
        continue
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in ("dépense", "depense", "ménage", "menage", "budget", "consomm", "pdf", "synth")):
            continue
        print(" ", href[:150], "|", label[:100], flush=True)
        shown += 1
        if shown >= 16:
            break
    if shown == 0:
        print("  none", flush=True)
