# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend\_probe")
URL = "https://statistics-suriname.org/wp-content/uploads/2023/10/Huishoudens-in-Suriname_-Households-in-Suriname-2017-2019.pdf"
DEST = ROOT / "sr_hho_2017_2019.pdf"

request = urllib.request.Request("https://statistics-suriname.org/robots.txt", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=20) as response:
    print(response.read(4000).decode("utf-8", "replace"), flush=True)

if not DEST.exists() or DEST.stat().st_size < 10000:
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=90) as response:
        DEST.write_bytes(response.read())
print("bytes", DEST.stat().st_size, flush=True)
reader = PdfReader(str(DEST))
print("pages", len(reader.pages), flush=True)
keys = ("bested", "uitgav", "expend", "consumpt", "voedsel", "food", "inkomen", "income")
for index, page in enumerate(reader.pages):
    text = (page.extract_text() or "").lower()
    hits = [key for key in keys if key in text]
    if hits:
        print(index + 1, hits, flush=True)
