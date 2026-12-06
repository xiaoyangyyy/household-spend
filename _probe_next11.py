# -*- coding: utf-8 -*-
import re
import ssl
import urllib.error
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
KEYS = ("household", "hies", "hbs", "expenditure", "budget", "consumption", "living", "poverty", "enquete", "enquête", "menage", "ménage", "gasto", "orcamento", "orçamento")
URLS = [
    "https://statistics.gov.rw/",
    "https://stats.gov.gd/",
    "https://www.stats.gov.kn/",
    "https://www.gov.bm/department/department-statistics",
    "https://www.ins.cd/",
    "https://cbs.gov.sd/",
    "https://www.cso-ye.org/",
    "https://www.icasees.org/",
    "https://ssnbss.org/",
    "https://bsc.ly/",
]


def open_url(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=18) as response:
        body = response.read(250000)
        return response.status, response.geturl(), body


for url in URLS:
    print("URL", url, flush=True)
    try:
        status, final, body = open_url(url)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    print(" ", status, final, len(body), flush=True)
    hrefs = HREF.findall(text)
    hits = []
    for href in hrefs:
        low = href.lower()
        if any(key in low for key in KEYS):
            hits.append(href)
    print("  hrefs", len(hrefs), "hits", len(hits), flush=True)
    for href in hits[:12]:
        print("   ", href[:180], flush=True)
