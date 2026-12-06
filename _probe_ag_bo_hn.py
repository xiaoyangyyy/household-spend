# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://statistics.gov.ag/surveys/",
    "https://ine.gob.hn/encuestas-especializadas/",
    "https://www.ine.gob.bo/",
]
KEYS = (
    "hies", "hbs", "expend", "budget", "income", "household", "consumo",
    "gasto", "living", "hogar", "presupuesto", "social", "ingreso", "encuesta",
)
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=18) as response:
            raw = response.read(250000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if url.endswith("surveys/") or any(key in blob for key in KEYS):
            if not label and "surveys/" not in url:
                continue
            print(" ", href[:150], "|", label[:100], flush=True)
            shown += 1
            if shown >= 25:
                break
    if shown == 0:
        print("  no keyword links", flush=True)
