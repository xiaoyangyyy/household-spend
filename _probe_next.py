# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.zimstat.co.zw/",
    "https://www.nigerianstat.gov.ng/",
    "https://statinja.gov.jm/",
    "https://www.ine.gov.py/",
    "https://www.ine.gob.bo/",
    "https://www.ecuadorencifras.gob.ec/",
    "https://vnso.gov.vu/",
    "https://statistics.gov.sb/",
    "https://www.ine.gob.gt/",
    "https://ine.cv/",
    "https://ansade.mr/",
    "https://sib.org.bz/",
    "https://statisticsmaldives.gov.mv/",
    "https://www.cas.gov.lb/",
    "https://www.inide.gob.ni/",
    "https://www.inec.gob.pa/",
    "https://cso.gov.tt/",
    "https://statisticsguyana.gov.gy/",
    "https://www.digestyc.gob.sv/",
    "https://www.ine.gob.hn/",
]
KEYS = ("expend", "hies", "hbs", "budget", "consumption", "living", "gasto", "consumo", "menage", "household", "ingreso", "despesa", "dépense", "depense")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=18) as response:
        body = response.read(250000)
        return response.status, response.geturl(), body


for url in URLS:
    try:
        status, final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    text = body.decode("utf-8", "replace")
    low = text.lower()
    hits = [key for key in KEYS if key in low]
    print(status, len(body), final, hits[:8], flush=True)
