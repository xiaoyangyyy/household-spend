# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.ine.gob.bo/index.php?xml_sitemap=params=page-sitemap",
    "https://www.ine.gob.bo/index.php?xml_sitemap=params=category-sitemap",
]
NEEDLE = re.compile(r"gasto|consumo|presupuesto|condicion|condición|hogar|familia", re.I)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=40) as response:
        return response.read(2500000)


for url in URLS:
    try:
        body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    text = body.decode("utf-8", "replace")
    locs = re.findall(r"<loc>([^<]+)</loc>", text)
    print(url, "locs", len(locs), "bytes", len(body), flush=True)
    if len(locs) < 5:
        print(text[:800], flush=True)
    for loc in locs:
        if NEEDLE.search(loc):
            print(" ", loc, flush=True)
