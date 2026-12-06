# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
dest = OUT / "tl_hies2011.pdf"
if not (dest.exists() and dest.stat().st_size > 20000):
    url = "https://inetl-ip.gov.tl/wp-content/uploads/2023/02/HIES2011_Report_20-_20Final.pdf"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=90) as response:
        body = response.read()
    dest.write_bytes(body)
    print("SAVED tl", len(body), flush=True)
else:
    print("HAVE tl", dest.stat().st_size, flush=True)

reader = PdfReader(str(OUT / "ky_hbs2023.pdf"))
print("KY pages", len(reader.pages), flush=True)
chunks = []
for index, page in enumerate(reader.pages[:14]):
    text = page.extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text}")
path = OUT / "ky_toc.txt"
path.write_text("".join(chunks), encoding="utf-8")
print("WROTE", path.stat().st_size, flush=True)
