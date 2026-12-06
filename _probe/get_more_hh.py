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
    ("next_mw_ihs4.html", "https://nsomalawi.mw/statistical-report/ihs4-fourth-integrated-household-survey-2016-2017/"),
    ("next_bw.html", "https://www.statsbots.org.bw/"),
    ("next_mz.html", "https://www.ine.gov.mz/"),
    ("next_sn.html", "https://www.ansd.sn/"),
)
for name, url in pages:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=22) as response:
            body = response.read()
            (root / name).write_bytes(body)
            print("OK", name, response.status, len(body), response.geturl(), flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
