# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
pages = {
    "uzpub": "https://stat.uz/en/publications",
    "uzfind": "https://stat.uz/en/component/search/?searchword=expenditure&searchphrase=all&limit=50",
    "ru": "https://rosstat.gov.ru/folder/13723",
    "vn": "https://www.gso.gov.vn/en/statistical-data/",
    "bd": "https://bbs.gov.bd/",
    "np": "https://nsonepal.gov.np/",
    "ke": "https://www.knbs.or.ke/",
}
out = Path(r"D:\555\household-spend\_probe")
for key, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    try:
        with OPENER.open(req, timeout=22) as response:
            body = response.read()
            print("OK", key, response.status, len(body), response.geturl(), flush=True)
            (out / f"next_{key}.html").write_bytes(body)
    except Exception as exc:
        print("FAIL", key, type(exc).__name__, flush=True)
