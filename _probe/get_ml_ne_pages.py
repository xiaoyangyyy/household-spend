# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend\_probe")
pages = {
    "next_ne_ehcvm.html": "https://www.stat-niger.org/?rapport_enquete=enquete-harmonisee-sur-les-conditions-de-vie-des-menages-ehcvm",
    "next_ml_cv.html": "https://www.instat-mali.org/fr/publications?category=73",
    "next_ml_emop.html": "https://www.instat-mali.org/fr/publications/enquete-modulaire-et-permanente-aupres-des-menages-emop",
}
for name, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            print(response.status, len(body), response.geturl(), flush=True)
            (ROOT / name).write_bytes(body)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
