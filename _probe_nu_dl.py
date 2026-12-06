# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://niuestatistics.nu/download/35/census/597/niue_2015_2016_hies_full_report.pdf"
dest = Path(r"D:\555\household-spend\_probe\nu_hies2016.pdf")
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=60) as response:
    data = response.read()
    print("status", response.status, "bytes", len(data), "head", data[:8], flush=True)
dest.write_bytes(data)
print("saved", dest, flush=True)
