# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.palaugov.pw/",
    "https://nauru.prism.spc.int/",
    "https://niue.prism.spc.int/",
    "https://statistics.gov.ag/subjects/",
    "https://www.ine.gob.bo/index.php/estadisticas-sociales/",
]
KEYS = (
    "statistic", "budget", "planning", "survey", "census", "publication",
    "economic", "social", "hies", "household", "income", "expend", "gasto",
    "consumo", "hogar", "document", "report", "data",
)
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=18) as response:
            raw = response.read(200000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:140], flush=True)
    shown = 0
    for href, label_html in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", label_html)).strip()
        blob = (href + " " + label).lower()
        if not any(key in blob for key in KEYS):
            continue
        if href.startswith("#") or "wp-admin" in href or "javascript" in href:
            continue
        print(" ", href[:150], "|", label[:90], flush=True)
        shown += 1
        if shown >= 16:
            break
    if shown == 0:
        print("  no keyword links", flush=True)
