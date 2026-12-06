# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.gbosdata.org/downloads-file/520-socioeconomic-characteristics-report-2015-2016"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = Path(r"D:\555\household-spend\_probe\gm_ihs2015_se.pdf")
with OPENER.open(req, timeout=90) as response:
    body = response.read()
    print(response.status, len(body), response.headers.get("Content-Type"), flush=True)
    out.write_bytes(body)
reader = PdfReader(str(out))
print("pages", len(reader.pages), flush=True)
for index in range(min(6, len(reader.pages))):
    text = reader.pages[index].extract_text() or ""
    print(index + 1, " ".join(text.split())[:150], flush=True)
