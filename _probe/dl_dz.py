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
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "dz_consfinal.pdf": "https://www.ons.dz/IMG/pdf/consfinal.pdf",
    "dz_enq2011.pdf": "https://www.ons.dz/IMG/pdf/Donnee_statistique_Avril_2013_TER3_1_.pdf",
}
for name, url in FILES.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
    try:
        with OPENER.open(req, timeout=90) as resp:
            data = resp.read()
        (OUT / name).write_bytes(data)
        print("OK", name, len(data), data[:5], flush=True)
        if data[:4] == b"%PDF":
            reader = PdfReader(str(OUT / name))
            print(" pages", len(reader.pages), flush=True)
            for index in range(min(4, len(reader.pages))):
                text = reader.pages[index].extract_text() or ""
                print("---", index, "---", flush=True)
                print(text[:1200], flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, str(exc)[:160], flush=True)
