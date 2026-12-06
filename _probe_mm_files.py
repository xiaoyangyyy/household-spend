# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.csostat.gov.mm/PublicationAndRelease/StatisticalYearbook",
    "https://www.csostat.gov.mm/PublicationAndRelease/MonthlyPublication",
]
for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=40) as response:
            html = response.read(900000).decode("utf-8", "replace")
            print("PAGE", response.status, response.geturl(), len(html), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    found = sorted(set(re.findall(r"(?:href|src|data-[\w-]+)=[\"']([^\"']+)[\"']", html, flags=re.I)))
    hits = [item for item in found if re.search(r"pdf|xls|year|book|file|upload|download|household", item, re.I)]
    print("hits", len(hits), flush=True)
    for item in hits[:40]:
        print(" ", item[:220], flush=True)
    for needle in ("household", "expenditure", "income", "HIES", "yearbook", "Year Book"):
        if needle.lower() in html.lower():
            print(" word", needle, flush=True)
