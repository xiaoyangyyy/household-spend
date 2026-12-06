# -*- coding: utf-8 -*-
import ssl
import urllib.request
import zipfile
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.statistik.at/fileadmin/pages/339/WeitereTabellen_Konsumerhebung_2014_15.ods"
ODS = Path(r"D:\555\household-spend\_probe\at_14more.ods")
XML = Path(r"D:\555\household-spend\_probe\at_14more.xml")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=90) as response:
        raw = response.read()
        print(response.status, len(raw), response.headers.get("Content-Type", "")[:80], flush=True)
    if not raw.startswith(b"PK"):
        print(raw[:160], flush=True)
        return
    ODS.write_bytes(raw)
    with zipfile.ZipFile(ODS) as archive:
        XML.write_bytes(archive.read("content.xml"))
    print("xml", XML.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
