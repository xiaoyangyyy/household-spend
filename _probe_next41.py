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
    "https://www.ine.gob.gt/",
    "https://www.statinja.gov.jm/",
    "https://www.ecuadorencifras.gob.ec/",
]
for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=20) as response:
            body = response.read(80000)
            print(url, response.status, response.geturl(), len(body), flush=True)
            text = body.decode("utf-8", "replace")
            print(text[:400].replace("\n", " "), flush=True)
    except Exception as exc:
        print(url, type(exc).__name__, exc, flush=True)
