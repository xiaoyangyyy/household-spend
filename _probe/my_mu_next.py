# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\my_hes_file.bin")
print(reader.pages[1].extract_text(), flush=True)
print("---- links in saved DOSM page", flush=True)
html = Path(r"D:\555\household-spend\_probe\my_hies.html").read_text(encoding="utf-8", errors="replace")
for href in sorted(set(re.findall(r'href="([^"]+)"', html))):
    low = href.lower()
    if any(token in low for token in ("xls", "csv", "hies", "expend", "household")):
        print(href[:180], flush=True)

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://statsmauritius.govmu.org/Pages/Statistics/By_Subject/Household/Household.aspx"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with OPENER.open(req, timeout=40) as response:
        body = response.read()
        print("MU", response.status, len(body), response.geturl(), flush=True)
        Path(r"D:\555\household-spend\_probe\next_mu.html").write_bytes(body)
except Exception as exc:
    print("MU", type(exc).__name__, flush=True)
