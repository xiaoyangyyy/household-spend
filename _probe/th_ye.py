# -*- coding: utf-8 -*-
import ssl
import urllib.request
import zipfile
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe\th")
URL = "https://www.nso.go.th/nsoweb/storage/survey_detail/2026/20250619101248_63224.zip"


def main():
    dest = OUT / "YE_20250619101248_63224.zip"
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=120) as response:
        raw = response.read()
    dest.write_bytes(raw)
    print("bytes", len(raw), raw[:4], flush=True)
    with zipfile.ZipFile(dest) as archive:
        for info in archive.infolist():
            print(info.file_size, info.filename, flush=True)


if __name__ == "__main__":
    main()
