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
    ("bw_bmths.pdf", "https://www.statsbots.org.bw/sites/default/files/Botswana%20Multi-Topic%20Household%20%20Survey%202024%20%20Poverty%20and%20Inequality%20in%20Botswana%20%20Stats%20Brief.pdf"),
    ("next_sn_enq.html", "https://www.ansd.sn/enquete"),
)
for name, url in pages:
    accept = "application/pdf" if name.endswith(".pdf") else "text/html"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            (root / name).write_bytes(body)
            print("OK", name, response.status, len(body), response.headers.get("Content-Type"), flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
