# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://stats.gov.nr/download/66/2024-25/577/nauru-2024-25-hies-report-2.pdf"
dest = Path(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=90) as response:
    data = response.read()
    print("status", response.status, "bytes", len(data), "head", data[:8], flush=True)
dest.write_bytes(data)
