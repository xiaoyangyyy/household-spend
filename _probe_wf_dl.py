# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "wf_vol4.pdf": "https://www.statistique.wf/download/110/ebf-2019-2020/1673/wallis_and_futuna_hies_2020_vol4_tableaux.pdf",
    "wf_vol1.pdf": "https://www.statistique.wf/download/110/ebf-2019-2020/1672/wallis_and_futuna_hies_2020_vol1_rapport_depenses.pdf",
}
for name, url in FILES.items():
    dest = OUT / name
    print("GET", name, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=60) as response:
            data = response.read()
            print(" ", response.status, len(data), data[:5], flush=True)
            dest.write_bytes(data)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
