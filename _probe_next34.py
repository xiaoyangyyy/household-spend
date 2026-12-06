# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPRedirectHandler(),
    urllib.request.HTTPSHandler(context=CTX),
)
URLS = [
    "https://www.ine.gov.py/",
    "https://www.inec.gob.pa/",
    "https://www.digestyc.gob.sv/",
    "https://www.lsb.gov.la/",
    "https://www.one.gob.do/",
]
for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=25) as response:
            body = response.read(120000)
            print(url, response.status, response.geturl(), len(body), body[:80], flush=True)
    except Exception as exc:
        print(url, type(exc).__name__, exc, flush=True)
