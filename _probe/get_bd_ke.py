# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
out = Path(r"D:\555\household-spend\_probe")
files = {
    "ke_exp.xlsx": "https://www.knbs.or.ke/wp-content/uploads/2025/02/Labour-Retail-Prices-and-Consumer-Expenditure.xlsx",
    "bd_hies2022_tables.pdf": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2024/12/bb833d285e814b04b31bcd18b2fae7bb.pdf",
}
for name, url in files.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    dest = out / name
    try:
        with OPENER.open(req, timeout=90) as response:
            body = response.read()
            print("OK", name, response.status, len(body), response.headers.get("Content-Type"), flush=True)
            dest.write_bytes(body)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, flush=True)
