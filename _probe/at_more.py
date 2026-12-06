# -*- coding: utf-8 -*-
import ssl
import urllib.request
import zipfile
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "at_land.ods": "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Bundeslaender_.ods",
    "at_size.ods": "https://www.statistik.at/fileadmin/pages/339/Monatliche_Verbrauchsausgaben_nach_Haushaltsgroesse_.ods",
}


def main():
    for name, url in FILES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(req, timeout=60) as response:
            raw = response.read()
        path = OUT / name
        path.write_bytes(raw)
        print(name, len(raw), raw[:4], flush=True)
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("content.xml")
        (OUT / (name.replace(".ods", ".xml"))).write_bytes(xml)
        print(" xml", len(xml), flush=True)


if __name__ == "__main__":
    main()
