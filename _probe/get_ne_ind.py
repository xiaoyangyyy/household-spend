# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.stat-niger.org/wp-content/uploads/rapport_enquete/EHCVM/rapport_indicateurs_sociaux.pdf"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = Path(r"D:\555\household-spend\_probe\ne_indicateurs.pdf")
try:
    with OPENER.open(req, timeout=60) as response:
        body = response.read()
        print(response.status, len(body), response.headers.get("Content-Type"), flush=True)
        out.write_bytes(body)
except Exception as exc:
    print(type(exc).__name__, url, flush=True)
