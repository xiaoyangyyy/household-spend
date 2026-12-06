# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
BASE = "https://www.stat.gov.az/source/budget_households/en/"
names = [
    "035_38en.xls",
    "039_40en.xls",
    "041_42en.xls",
    "043_44en.xls",
    "045_46en.xls",
    "047_50en.xls",
    "051_52en.xls",
    "053_54en.xls",
]
out = Path(r"D:\555\household-spend\_probe\az")
out.mkdir(exist_ok=True)
for name in names:
    req = urllib.request.Request(BASE + name, headers={"User-Agent": UA})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            print("OK", name, response.status, len(body), body[:4], flush=True)
            (out / name).write_bytes(body)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, flush=True)
