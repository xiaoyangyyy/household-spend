# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")


def one(name, sub, menu):
    url = f"https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode={sub}&type_menu={menu}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read()
    (OUT / name).write_bytes(raw)
    print(name, len(raw), raw[:200], flush=True)


if __name__ == "__main__":
    one("th_q2.json", "Q2", "2")
    one("th_esd.json", "eSD", "2")
