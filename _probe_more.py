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
    "https://stats.gov.bb/",
    "https://www.stats.gov.lc/",
    "https://tongastats.gov.to/",
    "https://www.nbs.gov.sc/",
    "https://cbs.aw/",
    "https://www.isee.nc/",
    "https://www.one.gob.do/",
    "https://statistics-suriname.org/",
    "https://www.ncsi.gov.om/",
    "https://www.psa.gov.qa/en/Pages/default.aspx",
    "https://nso.gov.ki/",
    "https://statistics.gov.ag/",
    "https://stats.gov.vc/",
    "https://www.ispf.pf/",
]
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
KEYS = (
    "expend", "hies", "hbs", "budget", "consumption", "gasto", "despesa",
    "depense", "dépense", "menage", "ménage", "household", "orcamento",
    "orçamento", "ingreso", "income", "survey", "enquete", "enquête",
)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=16) as response:
        body = response.read(350000)
        return response.status, response.geturl(), body.decode("utf-8", "replace")


for url in URLS:
    try:
        status, final, text = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    low = text.lower()
    hits = [key for key in KEYS if key in low]
    print("PAGE", status, len(text), final, hits[:6], flush=True)
    seen = set()
    for href in HREF.findall(text):
        href_low = href.lower()
        if any(key in href_low for key in KEYS) and href not in seen:
            seen.add(href)
            print(" ", href[:200], flush=True)
    print("links", len(seen), flush=True)
