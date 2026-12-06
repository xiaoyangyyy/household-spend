# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.dsec.gov.mo/en-US/Statistic?id=403",
    "https://www.stats.gov.lc/publications/",
    "https://nso.gov.ki/census-surveys/",
    "https://isee.nc/recherche?search_api_fulltext=depenses%20des%20menages",
    "https://www.stats.gov.lc/surveys/slc-hbs-results/",
]
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
KEYS = (
    "pdf", "xls", "xlsx", "hies", "hbs", "budget", "expend", "gasto",
    "depense", "dépense", "menage", "ménage", "household", "slc", "bdf",
)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=18) as response:
        body = response.read(400000)
        return response.status, response.geturl(), body.decode("utf-8", "replace")


for url in URLS:
    try:
        status, final, text = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    print("PAGE", status, len(text), final, flush=True)
    seen = set()
    for href in HREF.findall(text):
        low = href.lower()
        if any(key in low for key in KEYS) and href not in seen:
            seen.add(href)
            print(" ", href[:220], flush=True)
    print("links", len(seen), flush=True)
