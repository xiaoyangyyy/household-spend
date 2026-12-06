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
url = "https://www.isee.nc/consommation-inflation"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    body = response.read()
print(response.status, response.geturl(), len(body), flush=True)
open(r"D:\555\household-spend\_probe\nc_conso.html", "wb").write(body)
