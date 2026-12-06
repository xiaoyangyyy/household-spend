# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://stat.gov.kz/api/iblock/element/305376/file/kk/"
OUT = Path(r"D:\555\household-spend\_probe\kz_hbs.bin")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
        print(response.status, len(raw), response.headers.get("Content-Type", "")[:80], flush=True)
        print("disp", response.headers.get("Content-Disposition", "")[:160], flush=True)
        print("url", response.geturl(), flush=True)
    OUT.write_bytes(raw)
    print(raw[:8], flush=True)


if __name__ == "__main__":
    main()
