# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://stats.gov.fm/download/58/hies/812/2013_fsm_poverty_profile.pdf"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\fm_poverty2013.pdf")
with OPENER.open(request, timeout=90) as response:
    body = response.read()
    print(response.status, len(body), body[:8], flush=True)
if body[:4] != b"%PDF":
    raise SystemExit("not pdf")
dest.write_bytes(body)
reader = PdfReader(str(dest))
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:300], flush=True)
for index, page in enumerate(reader.pages[:25]):
    text = page.extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if "table" in low and any(key in low for key in ("expend", "consum", "food", "income")):
            print(index + 1, line[:180], flush=True)
