# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
root = Path(r"D:\555\household-spend\_probe")
pages = (
    ("next_tz.html", "https://www.nbs.go.tz/"),
    ("next_zm.html", "https://www.zamstats.gov.zm/"),
    ("next_mw.html", "https://www.nsomalawi.mw/"),
)
for name, url in pages:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=20) as response:
            body = response.read()
            (root / name).write_bytes(body)
            print("OK", name, response.status, len(body), response.geturl(), flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
