# -*- coding: utf-8 -*-
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
for url in (
    "https://www.geostat.ge/en",
    "https://statistica.gov.md/en",
    "https://www.armstat.am/en/",
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_str_t211?format=JSON&lang=en",
):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=20) as response:
            raw = response.read(200)
            print(response.status, len(raw), url, flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
