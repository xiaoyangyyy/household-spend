# -*- coding: utf-8 -*-
import ssl
import urllib.request
import zipfile
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_Geschlecht_Staatsb_Geburtsland.ods"
ODS = Path(r"D:\555\household-spend\_probe\at_sex.ods")
XML = Path(r"D:\555\household-spend\_probe\at_sex.xml")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
        print(response.status, len(raw), response.headers.get("Content-Type", "")[:60], flush=True)
    ODS.write_bytes(raw)
    with zipfile.ZipFile(ODS) as archive:
        XML.write_bytes(archive.read("content.xml"))
    print("xml", XML.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
