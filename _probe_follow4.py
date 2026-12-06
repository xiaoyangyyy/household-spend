# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
URLS = [
    "https://www.dsec.gov.mo/en-US/Statistic?id=403",
    "https://www.lsb.gov.la/",
    "https://www.ine.gov.ao/",
    "https://inetl-ip.gov.tl/",
    "https://deps.mofe.gov.bn/",
    "https://nsia.gov.af/",
    "https://www.cbs.cw/",
    "https://www.eso.ky/",
    "https://stats.gov.dm/",
    "https://www.nbs.gov.sc/statistics/household-budget-survey",
]
KEYS = (
    "expend", "hies", "hbs", "budget", "consumo", "gasto", "despesa",
    "depense", "household", "menage", "survey", "inquerito", "inquérito",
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
    print("PAGE", status, len(text), final, flush=True)
    if "dsec.gov.mo" in final:
        (OUT / "mo_hbs.html").write_text(text, encoding="utf-8")
        for href in dict.fromkeys(HREF.findall(text)):
            print(" H", href[:180], flush=True)
        continue
    seen = set()
    for href in HREF.findall(text):
        low = href.lower()
        if any(key in low for key in KEYS) and href not in seen:
            seen.add(href)
            print(" ", href[:200], flush=True)
    print("links", len(seen), flush=True)
