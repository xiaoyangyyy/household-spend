# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
page = "https://www.zamstats.gov.zm/findings-from-the-2022-living-conditions-monitoring-survey/"
req = urllib.request.Request(page, headers={"User-Agent": UA, "Accept": "text/html"})
try:
    with OPENER.open(req, timeout=30) as resp:
        html = resp.read(400000).decode("utf-8", "replace")
    print("PAGE", len(html), flush=True)
    for match in re.finditer(r'href=["\']([^"\']+)["\']', html):
        href = match.group(1)
        if re.search(r"pdf|xlsx|xls|expenditure|consumption", href, re.I):
            print(" ", href[:200], flush=True)
except Exception as exc:
    print("PAGE FAIL", type(exc).__name__, str(exc)[:140], flush=True)

url = "https://www.zamstats.gov.zm/wp-content/uploads/2023/12/2015-Living-Conditions-Monitoring-Survey.pdf"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
with OPENER.open(req, timeout=120) as resp:
    data = resp.read()
dest = OUT / "zm_lcms2015.pdf"
dest.write_bytes(data)
print("PDF", len(data), data[:5], flush=True)
reader = PdfReader(str(dest))
print("pages", len(reader.pages), flush=True)
for index in range(min(6, len(reader.pages))):
    text = reader.pages[index].extract_text() or ""
    print("---", index, "---", flush=True)
    print(text[:900], flush=True)
