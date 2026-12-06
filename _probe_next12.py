# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
KEYS = (
    "household", "hies", "hbs", "expenditure", "budget", "consumption", "living",
    "enquete", "enquête", "menage", "ménage", "gasto", "consumo", "orcamento",
    "إنفاق", "استهلاك", "أسرة", "ميزانية", "dépense", "depense", "budgetaire",
    "poverty", "eicv", "survey",
)
URLS = [
    "https://bsc.ly/",
    "https://icasees.org/",
    "https://www.ssnbss.org/",
    "https://www.gov.bm/department/statistics",
    "https://stats.gov.tc/",
    "https://www.cookislands.gov.ck/",
]


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=18) as response:
            body = response.read(300000)
            status, final = response.status, response.geturl()
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    print(" ", status, final, len(body), flush=True)
    shown = 0
    for href, raw in HREF.findall(text):
        label = clean(raw)
        blob = href + " " + label
        if any(key in blob.lower() or key in blob for key in KEYS):
            print("  ", href[:150], "|", label[:100], flush=True)
            shown += 1
            if shown >= 15:
                break
    if shown == 0:
        print("  no keyword links", flush=True)
